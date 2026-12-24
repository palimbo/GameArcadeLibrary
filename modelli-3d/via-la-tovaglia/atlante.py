# -*- coding: utf-8 -*-
"""
Via la Tovaglia! - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/tovaglia-sprite/grezzi/ (PNG + meta.json) e scrive in .prove/tovaglia-sprite/pacco/:
  - atlante.webp, atlante-1.webp, ...   gli sprite in pagine da al più 2048 x 2048 px;
  - fondale-<nome>-<v|o>.webp           i fondali a tutto schermo (1,5 px per px del canvas);
  - sprite.json                         sprite, animazioni, griglie, tavoli e inquadrature;
e in .prove/tovaglia-sprite/foglio.png il foglio di controllo (croce rossa = ancora, cerchietti
azzurri = punti; ogni sprite alla misura del canvas verticale e accanto alla misura dell'atlante).

Le ombre si disegnano qui, dai poligoni proiettati sul piano da sprite.py: sfumate, lilla scuro,
a 1 px per px del canvas. Una per oggetto (ombra-<nome>), con la stessa ancora dell'oggetto.
"""
import json
import os
import re
from PIL import Image, ImageChops, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "tovaglia-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "84"))
Q_ALFA = int(os.environ.get("Q_ALFA", "85"))
Q_FONDALI = int(os.environ.get("Q_FONDALI", "72"))
VELO = float(os.environ.get("VELO", "0.16"))       # quanto si schiariscono i fondali (poco contrasto)
U = 200
U_OMBRA = 100
OMBRA = (84, 58, 122)                              # lilla scuro
FORZA = {"tavolo": 0.36, "": 0.42}

# Geometria dei tavoli (unità; origine al centro, y verso il fondo): vedi README.md
TAVOLI = {
    "tondo": {"forma": "cerchio", "r": 1.5, "oro": [1.16, 1.44], "stoffa": [4.10, 4.27]},
    "lungo": {"forma": "rettangolo", "a": 2.5, "b": 1.0, "raggio": 0.35, "oro": [0.06, 0.34], "stoffa": [6.10, 3.27]},
}
ANIMAZIONI = {"gatto-dorme": ["gatto-dorme-%d" % k for k in (0, 1, 2, 3, 2, 1)]}


def ombra_da_poligoni(poligoni, forza, u=U_OMBRA, sfuma=0.035):
    """Poligoni [[alfa, [u, v, ...]], ...] in unità -> (immagine, ancora)."""
    s = 4
    xs = [q for _, p in poligoni for q in p[0::2]]
    ys = [-q for _, p in poligoni for q in p[1::2]]
    m = 0.12
    x0, y0 = min(xs) - m, min(ys) - m
    w, h = int((max(xs) + m - x0) * u) + 1, int((max(ys) + m - y0) * u) + 1
    tot = Image.new("L", (w * s, h * s), 0)
    for alfa in sorted({a for a, _ in poligoni}):
        im = Image.new("L", tot.size, 0)
        d = ImageDraw.Draw(im)
        for a, p in poligoni:
            if a == alfa:
                d.polygon([((p[i] - x0) * u * s, (-p[i + 1] - y0) * u * s) for i in range(0, len(p), 2)], fill=round(255 * a))
        tot = ImageChops.lighter(tot, im)
    tot = tot.filter(ImageFilter.GaussianBlur(sfuma * u * s)).resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), OMBRA + (0,))
    out.putalpha(tot.point(lambda v: round(v * forza)))
    return out, [-x0 * u, -y0 * u]


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def ritaglia(img, ancora, punti):
    box = img.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    sp = lambda p: [round(p[0] - x0, 1), round(p[1] - y0, 1)]
    return img.crop((x0, y0, x1, y1)), sp(ancora), {k: sp(p) for k, p in (punti or {}).items()}


def impila(voci):
    """Scaffali in pagine di al più LATO x LATO px."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, -voci[n].width, n))
    scaffali, pagine, pos = [], [], {}
    for n in ordine:
        im = voci[n]
        sc = next((s for s in scaffali if s[3] + im.width <= LATO and im.height <= s[2]), None)
        if sc is None:
            pg = next((k for k, p in enumerate(pagine) if p[1] + SPAZIO + im.height <= LATO), None)
            if pg is None:
                pagine.append([0, -SPAZIO])
                pg = len(pagine) - 1
            sc = [pg, pagine[pg][1] + SPAZIO, im.height, 0]
            pagine[pg][1] = sc[1] + im.height
            scaffali.append(sc)
        pos[n] = (sc[0], sc[3], sc[1])
        sc[3] += im.width + SPAZIO
        pagine[sc[0]][0] = max(pagine[sc[0]][0], min(LATO, sc[3]))
    return pos, pagine


def principale():
    meta = json.load(open(os.path.join(GREZZI, "meta.json")))
    scena = meta.pop("_scena")
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, fondali, avvisi = {}, {}, {}, []
    for nome in sorted(meta):
        m = meta[nome]
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        if "fondale" in m:
            g = g.convert("RGB")
            g = Image.blend(g, Image.new("RGB", g.size, (251, 247, 240)), VELO)
            g.save(os.path.join(PACCO, nome + ".webp"), "WEBP", quality=Q_FONDALI, method=6)
            fondali.setdefault(m["fondale"], {})[m["vista"]] = nome
            continue
        g = g.convert("RGBA")
        if tocca_bordo(g):
            avvisi.append(nome)
        g, anc, punti = ritaglia(g, m["ancora"], m.get("punti"))
        v = {"ancoraX": anc[0], "ancoraY": anc[1]}
        if m["u"] != U:
            v["u"] = m["u"]
        if punti:
            v["punti"] = punti
        for k in ("base", "alto", "gradi", "griglia"):
            if m.get(k):
                v[k] = m[k]
        img[nome], info[nome] = g, v
        for chiave, coda in (("ombra", ""), ("ombra_vestito", "-vestito")):
            if m.get(chiave):
                tav = nome.startswith("tavolo")
                o, a = ombra_da_poligoni(m[chiave], FORZA["tavolo" if tav else ""], 50 if tav else U_OMBRA, 0.07 if tav else 0.03)
                o, a, _ = ritaglia(o, a, None)
                n = "ombra-" + re.sub(r"-0$", "", nome.replace("-tranquillo", "")) + coda
                if nome.startswith("sposo"):
                    n = "ombra-invitato"
                img[n], info[n] = o, {"ancoraX": a[0], "ancoraY": a[1], "u": 50 if tav else U_OMBRA}
    pos, pagine = impila(img)
    tele = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for w, h in pagine]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        v = {"x": x, "y": y, "w": img[n].width, "h": img[n].height}
        if pg:
            v["a"] = pg
        v.update(info[n])
        out[n] = v
    atlanti = []
    for pg, t in enumerate(tele):
        f = "atlante.webp" if pg == 0 else "atlante-%d.webp" % pg
        t.save(os.path.join(PACCO, f), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
        atlanti.append({"w": t.width, "h": t.height})
    anim = {}
    for n in sorted(out):
        q = re.match(r"(.*\D)-(\d)$", n)
        if q and not n.startswith("torta"):
            anim.setdefault(q.group(1), []).append(n)
    anim.update(ANIMAZIONI)
    dati = {"u": U, "ky": 0.5, "kz": 0.86603, "hTavolo": 0.9, "scena": scena, "tavoli": TAVOLI, "atlanti": atlanti,
            "sprite": out, "animazioni": anim, "fondali": fondali}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-28s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (
        " + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("ATTENZIONE, sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio(out, len(atlanti))


def foglio(out, n):
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA") for a in range(n)]
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = 100 / s.get("u", U)
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (168, 206, 160, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        fg.alpha_composite(im, (x2, y))
        ax, ay = x2 + s["ancoraX"], y + s["ancoraY"]
        d.line([(ax - 5, ay), (ax + 5, ay)], fill=(255, 0, 0, 255))
        d.line([(ax, ay - 5), (ax, ay + 5)], fill=(255, 0, 0, 255))
        if s.get("base"):
            r = s["base"] / 2 * s.get("u", U)
            d.ellipse([ax - r, ay - r / 2, ax + r, ay + r / 2], outline=(255, 0, 0, 255))
        for p in s.get("punti", {}).values():
            d.ellipse([x2 + p[0] - 3, y + p[1] - 3, x2 + p[0] + 3, y + p[1] + 3], outline=(0, 90, 255, 255))
        d.text((x, y + s["h"] + 4), nome, fill=(40, 30, 60, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
