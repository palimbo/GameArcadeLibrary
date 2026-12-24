# -*- coding: utf-8 -*-
"""
La Palla di Zia Berta - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/zberta-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/zberta-sprite/pacco/:
  - atlante.webp, atlante-1.webp, ...   gli sprite in pagine da al più 2048 x 2048 px;
  - fondo-<zona>-<strato>.webp          le sagome dei fondali;
  - sprite.json                         sprite, animazioni, quadri (misure dei due formati);
e in .prove/zberta-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura del canvas
verticale e a quella dell'atlante; croce rossa = ancora, cerchietti = punti.
"""
import glob
import json
import os
import re
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "zberta-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "86"))
Q_ALFA = int(os.environ.get("Q_ALFA", "88"))
Q_FONDI = int(os.environ.get("Q_FONDI", "80"))

# Disposizione nei due formati. P = punti per blocco; suolo = y del canvas della linea di terra;
# fascia = altezza dei comandi in basso; gruX = asse della gru; torri e tratti = quante sezioni;
# edificioX = bordo sinistro della colonna 0; carrello = x minima e massima del gancio.
QUADRI = {
    "v": {"W": 360, "H": 640, "P": 30, "suolo": 490, "fascia": 130, "gruX": 46, "torri": 13, "tratti": 11,
          "edificioX": 172, "colonne": 6, "righe": 10, "carrello": [74, 326], "fondoK": 1.15},
    "o": {"W": 640, "H": 360, "P": 26, "suolo": 282, "fascia": 80, "gruX": 42, "torri": 9, "tratti": 25,
          "edificioX": 368, "colonne": 10, "righe": 7, "carrello": [68, 608], "fondoK": 1.06},
}
# fasce di cielo: quota da terra (blocchi) e colore, dal basso
CIELO = [[0, "#F6E3B4"], [4.4, "#DDE2C9"], [8.2, "#BFE0DC"]]


def ritaglia(img, ancora, fisso=False):
    if fisso:                                      # pezzi che si accostano: la misura non si tocca
        return img, [round(a, 1) for a in ancora]
    box = img.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    return img.crop((x0, y0, x1, y1)), [round(ancora[0] - x0, 1), round(ancora[1] - y0, 1)]


ALONI = {"salva": ("#2EC4C6", 5), "vetro": ("#2A6F77", 2)}      # colore e spessore (px dell'atlante)


def alone(img, ancora, tipo):
    """Bordo pieno e regolare tutto attorno alla sagoma: turchese per le cose da salvare."""
    colore, r = ALONI[tipo]
    m = r + 2
    g = Image.new("RGBA", (img.width + 2 * m, img.height + 2 * m), (0, 0, 0, 0))
    g.paste(img, (m, m))
    # sagoma allargata di r px a doppia misura, per avere il bordo morbido
    a = g.getchannel("A").point(lambda v: 255 if v > 90 else 0).resize((g.width * 2, g.height * 2), Image.BICUBIC)
    for _ in range(r):
        a = a.filter(ImageFilter.MaxFilter(5 if _ % 3 else 3)).filter(ImageFilter.GaussianBlur(0.8)).point(lambda v: 255 if v > 100 else 0)
    a = a.resize(g.size, Image.BOX)
    b = Image.new("RGBA", g.size, colore)
    b.putalpha(a)
    b.alpha_composite(g)
    return b, [ancora[0] + m, ancora[1] + m]


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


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
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json"))):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, fondi, avvisi = {}, {}, {}, []
    for nome in sorted(meta):
        m = meta[nome]
        g = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("fondo"):
            g.save(os.path.join(PACCO, nome + ".webp"), "WEBP", quality=Q_FONDI, alpha_quality=80, method=6)
            fondi[nome[6:]] = {"w": g.width, "h": g.height, "u": m["u"]}
            continue
        if not m.get("fisso") and tocca_bordo(g):
            avvisi.append(nome)
        anc = m["ancora"]
        if m.get("alone"):
            g, anc = alone(g, anc, m["alone"])
        g, anc = ritaglia(g, anc, m.get("fisso"))
        v = {"ancoraX": anc[0], "ancoraY": anc[1], "u": m["u"]}
        for k in ("punti", "celle", "passo", "raggio", "alto"):
            if m.get(k) is not None:
                v[k] = m[k]
        img[nome], info[nome] = g, v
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
    for n in sorted(out, key=lambda n: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", n)]):
        q = re.match(r"(.*\D)-(\d+)$", n)
        if q:
            anim.setdefault(q.group(1), []).append(n)
    dati = {"quadri": QUADRI, "cielo": CIELO, "sottosuolo": "#8C6A40", "atlanti": atlanti, "fondi": fondi, "sprite": out, "animazioni": anim}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-40s %7.1f kB" % (f, b / 1024))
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
        k = QUADRI["v"]["P"] / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (217, 219, 187, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        fg.alpha_composite(im, (x2, y))
        ax, ay, u = x2 + s["ancoraX"], y + s["ancoraY"], s["u"]
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 0, 80, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 0, 80, 255), width=2)
        for q, p in s.get("punti", {}).items():
            px, py = ax + p[0] * u, ay + p[1] * u
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(200, 0, 255, 255), width=2)
        d.text((x, y + s["h"] + 4), nome, fill=(30, 30, 40, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
