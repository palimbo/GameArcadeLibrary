# -*- coding: utf-8 -*-
"""
Biscotti col Bungee - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/biscbungee-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/biscbungee-sprite/pacco/:
  - atlante.webp, atlante-1.webp, ...   gli sprite in pagine da al più 2048 x 2048 px;
  - sprite.json                         sprite e animazioni;
e in .prove/biscbungee-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura vera sul canvas e a
quella dell'atlante; croce rossa = ancora, cerchietti blu = punti.

Le maschere «-pasta» diventano solo alfa. I fondali si sfocano (continuandoli specchiati ai lati, così nel gioco la
giunta non si vede) e si scuriscono verso l'alto.
"""
import glob
import json
import os
import re
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "biscbungee-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
ORLO = 4                           # le mattonelle hanno un orlo che continua dal lato opposto
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "86"))
Q_ALFA = int(os.environ.get("Q_ALFA", "92"))
SFOCA = 2.4                        # px, a 100 px per unità


def fondale(g):
    """Sfocato e scuro, perché la tazza resti la cosa più luminosa."""
    g, b = g.convert("RGB"), 40
    m = ImageOps.mirror(g)
    t = Image.new("RGB", (g.width + 2 * b, g.height + 2 * b))
    for y, giu in ((b, None), (0, "su"), (b + g.height, "giu")):
        for x, q in ((b - g.width, m), (b, g), (b + g.width, m)):
            if giu is None:
                t.paste(q, (x, y))
            else:
                riga = q.crop((0, 0, q.width, 1) if giu == "su" else (0, q.height - 1, q.width, q.height)).resize((q.width, b))
                t.paste(riga, (x, y))
    g = t.filter(ImageFilter.GaussianBlur(SFOCA)).crop((b, b, b + g.width, b + g.height))
    luci = g.point(lambda v: max(0, v - 150) * 2)               # alone attorno alle lampade
    alone = luci.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.9))
    g = ImageChops.screen(g, alone)
    velo = Image.linear_gradient("L").resize((g.width, g.height)).point(lambda v: int(150 + 105 * min(1, v / 110)))
    g = ImageChops.multiply(g, Image.merge("RGB", (velo,) * 3)).point(lambda v: int(v * LUCE_FONDO))
    return g.convert("RGBA")


LUCE_FONDO = 0.92


def maschera(g):
    a = ImageChops.multiply(g.convert("RGB").convert("L"), g.getchannel("A")).point(lambda v: 0 if v < 70 else min(255, int((v - 70) * 1.6)))
    return Image.merge("RGBA", (Image.new("L", g.size, 255),) * 3 + (a,))


def ritaglia(img, ancora):
    box = img.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    return img.crop((x0, y0, x1, y1)), [round(ancora[0] - x0, 1), round(ancora[1] - y0, 1)]


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def impila(voci):
    """Scaffali in pagine di al più LATO x LATO px; sopra gli sprite più bassi di uno scaffale se ne impilano altri."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, -voci[n].width, n))
    libere, pagine, pos = [], [], {}
    for n in ordine:
        w, h = voci[n].width + SPAZIO, voci[n].height + SPAZIO
        while True:
            q = [(min(z[3] - h, z[4] - w), i) for i, z in enumerate(libere) if z[3] >= h and z[4] >= w]
            if q:
                break
            libere.append((len(pagine), 0, 0, LATO + SPAZIO, LATO + SPAZIO))
            pagine.append([0, 0])
        z = libere.pop(min(q)[1])
        pos[n] = (z[0], z[1], z[2])
        pagine[z[0]] = [max(pagine[z[0]][0], z[1] + w - SPAZIO), max(pagine[z[0]][1], z[2] + h - SPAZIO)]
        dx, dy = z[4] - w, z[3] - h                           # taglio a ghigliottina: il pezzo che avanza più grande resta intero
        if dx * z[3] > dy * z[4]:
            resto = [(z[0], z[1] + w, z[2], z[3], dx), (z[0], z[1], z[2] + h, dy, w)]
        else:
            resto = [(z[0], z[1] + w, z[2], h, dx), (z[0], z[1], z[2] + h, dy, z[4])]
        libere += [r for r in resto if r[3] > 8 and r[4] > 8]
    return pos, pagine


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json"))):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, avvisi = {}, {}, []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("fondale"):
            g, anc = fondale(g), [0, 0]
        elif m.get("pieno"):
            anc = [0, 0]
            t = Image.new("RGBA", (g.width + 2 * ORLO, g.height + 2 * ORLO))
            for dx in (-1, 0, 1):
                for dy in ((-1, 0, 1) if "y" in m["pieno"] else (0,)):
                    t.paste(g, (ORLO + dx * g.width, ORLO + dy * g.height))
            g = t
        else:
            if tocca_bordo(g):
                avvisi.append(nome)
            if m.get("maschera"):
                g = maschera(g)
            g, anc = ritaglia(g, m["ancora"])
        v = {"ancoraX": anc[0], "ancoraY": anc[1], "u": round(m["u"], 3)}
        for k in ("punti", "misura", "misure", "corpo", "alto", "raggio", "passo", "sopra"):
            if m.get(k) is not None:
                v[k] = m[k]
        img[nome], info[nome] = g, v
    pos, pagine = impila(img)
    tele = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for w, h in pagine]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
        if meta[n].get("pieno"):
            out[n].update(x=x + ORLO, y=y + ORLO, w=img[n].width - 2 * ORLO, h=img[n].height - 2 * ORLO)
    atlanti = []
    for pg, t in enumerate(tele):
        t.save(os.path.join(PACCO, "atlante.webp" if pg == 0 else "atlante-%d.webp" % pg), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
        atlanti.append({"w": t.width, "h": t.height})
    anim = {}
    for n in sorted(out):
        q = re.match(r"(.*\D)-(\d+)$", n)
        if q:
            anim.setdefault(q.group(1), []).append(n)
    json.dump({"atlanti": atlanti, "sprite": out, "animazioni": anim}, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-40s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio(out, len(atlanti))


PUNTI = {"schizzo": 85, "panna": 60, "schiuma": 106, "cucchiaino": 100, "vapore": 70, "lapide": 62, "carrellino": 80, "zuccheriera": 60, "medardo": 88,
         "signora": 86, "vigile": 86, "ragazzina": 86, "nonno": 86, "mensola": 74.4, "asta": 74.4, "vetrina": 66, "banco": 92, "fondale": 72, "tazza": 106, "tazzona": 106, "bicchiere": 106}


def scala(n, s):
    """Punti del canvas per px dell'immagine, come li usa il gioco in verticale."""
    return PUNTI.get(n.split("-")[0], 74) / s["u"]


def foglio(out, n):
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA") for a in range(n)]
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = scala(nome, s)
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (118, 134, 140, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        fg.alpha_composite(im, (x2, y))
        ax, ay = x2 + s["ancoraX"], y + s["ancoraY"]
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 0, 80, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 0, 80, 255), width=2)
        for p in s.get("punti", {}).values():
            px, py = ax + p[0] * s["u"], ay + p[1] * s["u"]
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(0, 90, 255, 255), width=2)
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(255, 255, 255, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
