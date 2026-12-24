# -*- coding: utf-8 -*-
"""
Etciù, Zenzero! - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/etciu-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/etciu-sprite/pacco/:
  - atlante.webp, atlante-1.webp, ...   gli sprite in pagine da al più 2048 x 2048 px;
  - sfondo-<nome>.webp                  le strisce delle corti e il cielo;
  - sprite.json                         sprite, animazioni e misure;
e in .prove/etciu-sprite/ i fogli di controllo: foglio.png (ogni sprite sul muro scuro, alla misura
del canvas verticale e a quella dell'atlante; croce rossa = ancora, linea verde = appoggio,
cerchietti = punti) e giunte.png (strisce ripetute due volte e fronte di pepe ripetuto).

Sfondi e arredi del fondo si scuriscono qui, verso l'indaco, così gli appoggi si staccano.
"""
import glob
import json
import os
import re
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "etciu-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "86"))
Q_ALFA = int(os.environ.get("Q_ALFA", "88"))
Q_SFONDI = int(os.environ.get("Q_SFONDI", "86"))
BUIO = (24, 17, 66)                                # l'indaco verso cui si spengono i fondi
VELO = float(os.environ.get("VELO", "0.40"))       # quanto
P = {"v": 45, "o": 56.25}                          # px del canvas per metro nei due orientamenti


def spegni(im, t=VELO, luce=1.0):
    """Verso l'indaco scuro, tenendo la trasparenza."""
    rgb = im.convert("RGB")
    if luce != 1.0:
        rgb = rgb.point(lambda v: round(v * luce))
    out = Image.blend(rgb, Image.new("RGB", im.size, BUIO), t)
    if im.mode == "RGBA":
        out.putalpha(im.getchannel("A"))
    return out


def ritaglia(img, ancora, fisso=False):
    box = img.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    if fisso:                                      # strisce: la larghezza non si tocca
        x0, x1 = 0, img.width
    return img.crop((x0, y0, x1, y1)), [round(ancora[0] - x0, 1), round(ancora[1] - y0, 1)]


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def veloce(img, ancora):
    """La girandola che gira forte: media di molte rotazioni attorno al mozzo."""
    r = int(max(ancora[0], ancora[1], img.width - ancora[0], img.height - ancora[1])) + 2
    q = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    q.alpha_composite(img, (round(r - ancora[0]), round(r - ancora[1])))
    n = 14                                         # 3 colori ripetuti due volte: bastano pochi gradi di scia
    tot = None
    for k in range(n):
        g = q.rotate(-46.0 * k / n, Image.BICUBIC).convert("RGBa")
        tot = g if tot is None else Image.blend(tot, g, 1 / (k + 1))
    return tot.convert("RGBA"), [r, r]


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
    img, info, sfondi, avvisi = {}, {}, {}, []
    for nome in sorted(meta):
        m = meta[nome]
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        if "sfondo" in m:
            g = g.convert("RGB")
            if m["sfondo"] != "cielo":
                g = spegni(g)
            g.save(os.path.join(PACCO, nome + ".webp"), "WEBP", quality=Q_SFONDI, method=6)
            sfondi[m["sfondo"]] = {"w": g.width, "h": g.height, "margine": m["margine"]}
            continue
        g = g.convert("RGBA")
        striscia = "passo" in m or nome in ("cimasa", "base-corte", "case-lontane")
        if m.get("fondo") or m.get("case"):
            g = spegni(g, 0.30 if m.get("case") else 0.52 if nome == "corda-stoffe" else 0.42 if nome == "vasca-tintori" else 0.25)
        if tocca_bordo(g) and not striscia:
            avvisi.append(nome)
        g, anc = ritaglia(g, m["ancora"], striscia)
        v = {"ancoraX": anc[0], "ancoraY": anc[1], "u": m["u"]}
        for k in ("linea", "larga", "rimbalza", "punti", "giro", "proboscide", "angolo", "scalaTesta", "passo", "margine"):
            if k in m and m[k] not in (None, False):
                v[k] = m[k]
        img[nome], info[nome] = g, v
        if nome == "girandola-ruota":
            g, a = veloce(g, anc)
            g, a = ritaglia(g, a)
            img[nome + "-veloce"], info[nome + "-veloce"] = g, {"ancoraX": a[0], "ancoraY": a[1], "u": m["u"]}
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
        if q:
            anim.setdefault(q.group(1), []).append(n)
    # il colore pieno che continua sotto il fronte di pepe
    f = img["fronte-pepe"]
    riga = f.crop((0, f.height - 12, f.width, f.height - 3)).convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0))
    dati = {"P": P, "larga": 8, "passo": round(64 / 9, 5), "uSfondo": 90, "pepe": "#%02x%02x%02x" % riga, "atlanti": atlanti, "sfondi": sfondi, "sprite": out, "animazioni": anim}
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
    giunte(out)


def foglio(out, n):
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA") for a in range(n)]
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = P["v"] / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (58, 32, 66, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        fg.alpha_composite(im, (x2, y))
        ax, ay, u = x2 + s["ancoraX"], y + s["ancoraY"], s["u"]
        if s.get("linea"):
            d.line([(ax + p[0] * u, ay + p[1] * u) for p in s["linea"]], fill=(40, 255, 90, 255), width=2)
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 40, 40, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 40, 40, 255), width=2)
        for q, p in s.get("punti", {}).items():
            px, py = ax + p[0] * u, ay + p[1] * u
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(0, 255, 255, 255), width=2)
            d.text((px + 5, py - 5), q[:1] + q[-1:], fill=(255, 255, 0, 255))
        d.text((x, y + s["h"] + 4), nome, fill=(255, 240, 220, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


def giunte(out):
    nomi = ["cesti", "tintori", "lampade", "tetti", "cielo"]
    k = 0.5
    tela = Image.new("RGB", (int(5 * 370), int(640 * k * 2 + 170)), (255, 0, 255))
    for i, n in enumerate(nomi):
        g = Image.open(os.path.join(PACCO, "sfondo-%s.webp" % n)).convert("RGB")
        due = Image.new("RGB", (720, 1280))
        for j in (0, 1):
            due.paste(g.crop((0, 4, 720, 644)), (0, 640 * j))
        tela.paste(due.resize((360, 640), Image.LANCZOS), (i * 370, 0))
    s = out["fronte-pepe"]
    a = Image.open(os.path.join(PACCO, "atlante.webp" if not s.get("a") else "atlante-%d.webp" % s["a"])).convert("RGBA")
    f = a.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
    riga = Image.new("RGBA", (1850, 290), (90, 60, 110, 255))
    for j in range(5):
        riga.alpha_composite(f, (j * (f.width - 4), 5))
    tela.paste(riga.convert("RGB").resize((1233, 160)), (0, 645))
    tela.save(os.path.join(BASE, "giunte.png"))


if __name__ == "__main__":
    principale()
