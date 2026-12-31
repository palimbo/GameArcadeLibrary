# -*- coding: utf-8 -*-
"""
Toc Toc, Sei Sveglio? - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/toctoc-sprite/grezzi/ (PNG e meta-*.json) e scrive in .prove/toctoc-sprite/pacco/ una o più pagine
atlante*.webp (al più 2048 x 2048) e sprite.json; in .prove/toctoc-sprite/ il foglio di controllo foglio.png (croce
gialla = ancora). Le ombre diventano di un colore solo: resta la loro trasparenza. Stampa anche quanto si somigliano
fra loro le sagome delle ombre alla misura del gioco, senza colore.
"""
import glob
import json
import os
from PIL import Image, ImageChops, ImageDraw, ImageStat

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "toctoc-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO, SPAZIO = 2048, 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "86"))
Q_ALFA = int(os.environ.get("Q_ALFA", "85"))
OMBRA = (0x3B, 0x1A, 0x0C)
INTERI = ("tavoletta", "casella", "zona", "tronco", "ramo", "radici")        # arrivano al bordo apposta


def ritaglia(img, ancora):
    box = img.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    return img.crop((x0, y0, x1, y1)), [round(ancora[0] - x0, 1), round(ancora[1] - y0, 1)]


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def impila(voci):
    """Scaffali in pagine di al più LATO x LATO px, tagliati a ghigliottina."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, -voci[n].width, n))
    libere, pagine, pos = [], [], {}
    for n in ordine:
        w, h = voci[n].width + SPAZIO, voci[n].height + SPAZIO
        while True:
            q = [(z[0], min(z[3] - h, z[4] - w), i) for i, z in enumerate(libere) if z[3] >= h and z[4] >= w]
            if q:
                break
            libere.append((len(pagine), 0, 0, LATO + SPAZIO, LATO + SPAZIO))
            pagine.append([0, 0])
        z = libere.pop(min(q)[2])
        pos[n] = (z[0], z[1], z[2])
        pagine[z[0]] = [max(pagine[z[0]][0], z[1] + w - SPAZIO), max(pagine[z[0]][1], z[2] + h - SPAZIO)]
        dx, dy = z[4] - w, z[3] - h
        if dx * z[3] > dy * z[4]:
            resto = [(z[0], z[1] + w, z[2], z[3], dx), (z[0], z[1], z[2] + h, dy, w)]
        else:
            resto = [(z[0], z[1] + w, z[2], h, dx), (z[0], z[1], z[2] + h, dy, z[4])]
        libere += [r for r in resto if r[3] > 8 and r[4] > 8]
    return pos, pagine


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json")), key=os.path.getmtime):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, avvisi = {}, {}, []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if nome.startswith("ombra-"):
            a = g.getchannel("A")
            g = Image.new("RGBA", g.size, OMBRA + (0,))
            g.putalpha(a)
        if not nome.startswith(INTERI) and tocca_bordo(g):
            avvisi.append(nome)
        g, anc = ritaglia(g, m["ancora"])
        img[nome], info[nome] = g, {"q": m["q"], "ax": anc[0], "ay": anc[1]}
    pos, pagine = impila(img)
    tele = [Image.new("RGBA", tuple(d)) for d in pagine]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    for p, t in enumerate(tele):
        t.save(os.path.join(PACCO, "atlante.webp" if p == 0 else "atlante-%d.webp" % p), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
    json.dump({"atlanti": [{"w": t.width, "h": t.height} for t in tele], "sprite": out}, open(os.path.join(PACCO, "sprite.json"), "w"), ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % t.size for t in tele), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    somiglianze(img, info)
    foglio(out, tele)


def somiglianze(img, info):
    """Parte in comune fra ogni coppia di sagome centrate, alla misura del gioco (1 = identiche)."""
    m = {}
    for n in img:
        if n.startswith("ombra-"):
            a = img[n].getchannel("A")
            k = info[n]["q"]
            a = a.resize((round(a.width / k), round(a.height / k)), Image.BOX)
            t = Image.new("L", (130, 130))
            t.paste(a, ((130 - a.width) // 2, (130 - a.height) // 2))
            m[n[6:]] = t
    nn, riga = sorted(m), []
    for i, a in enumerate(nn):
        for b in nn[i + 1:]:
            s, u = (ImageStat.Stat(f(m[a], m[b])).sum[0] for f in (ImageChops.darker, ImageChops.lighter))
            riga.append((s / u, a, b))
    print("  ombre, somiglianza più alta: " + ", ".join("%s/%s %.2f" % (a, b, s) for s, a, b in sorted(riga, reverse=True)[:4]))


def foglio(out, tele):
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        if x + max(s["w"], 90) > W:
            x, y, alta = 8, y + alta + 20, 0
        lay.append((nome, s, x, y))
        x += max(s["w"], 90) + 12
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (196, 128, 70, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, x, y in lay:
        fg.alpha_composite(tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"])), (x, y))
        ax, ay = x + s["ax"], y + s["ay"]
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 255, 0, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 255, 0, 255), width=2)
        d.text((x, y + s["h"] + 4), nome, fill=(255, 255, 255, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
