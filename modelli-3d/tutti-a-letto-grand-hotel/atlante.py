# -*- coding: utf-8 -*-
"""
Tutti a Letto al Grand Hotel - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/letto-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/letto-sprite/pacco/:
  - atlante.webp, atlante-1.webp ...    i pezzi con la trasparenza, in pagine di al più 2048 x 2048;
  - atlante-N.webp                      una pagina opaca per ogni ala e verso (il gioco decodifica solo quella che serve);
  - sprite.json                         la descrizione;
e in .prove/letto-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura vera sul canvas e a quella
dell'atlante, sul rosso del tappeto; croce gialla = ancora, cerchietti celesti = punti.

Qui le frecce prendono il doppio bordo, scuro e poi avorio, che le stacca da un tappeto di qualunque colore; e gli ospiti
un filo d'avorio, che stacca il frac del baritono dal blu e dal verde.
"""
import glob
import json
import os
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "letto-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "88"))
Q_ALFA = int(os.environ.get("Q_ALFA", "80"))
Q_ALI = int(os.environ.get("Q_ALI", "88"))
SCURO, AVORIO = (33, 22, 27), (246, 233, 210)


def bordo(img, raggio, colore, forza=1.0):
    """Contorno liscio di `raggio` pixel attorno alla sagoma: media di dischi, senza scalini."""
    a = img.getchannel("A")
    g = 4
    grande = a.resize((a.width * g, a.height * g), Image.BICUBIC)
    r = raggio
    while r > 0:                                               # il massimo su un disco, a passi piccoli
        p = min(r * g, 4)
        grande = grande.filter(ImageFilter.MaxFilter(2 * max(1, round(p * 0.75)) + 1)).filter(ImageFilter.GaussianBlur(max(0.6, p * 0.3)))
        r -= p / g
    m = grande.resize(a.size, Image.LANCZOS).point(lambda v: max(0, min(255, round((v - 90) * 2.4 * forza))) if forza == 1 else max(0, min(round(255 * forza), round((v - 90) * 2.4 * forza))))
    out = Image.new("RGBA", img.size, colore + (0,))
    out.putalpha(m)
    out.alpha_composite(img)
    return out


def largo(img, m):
    q = Image.new("RGBA", (img.width + 2 * m, img.height + 2 * m), (0, 0, 0, 0))
    q.paste(img, (m, m))
    return q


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
    """Scaffali in pagine di al più LATO x LATO px; sopra gli sprite più bassi di uno scaffale se ne impilano altri."""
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
        dx, dy = z[4] - w, z[3] - h                           # taglio a ghigliottina: il pezzo che avanza più grande resta intero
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
    img, info, avvisi, ali = {}, {}, [], []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        info[nome] = {"u": m["u"]}
        if "punti" in m:
            info[nome]["punti"] = m["punti"]
        if m.get("ala"):
            img[nome] = g.convert("RGB")
            info[nome].update(ancoraX=m["ancora"][0], ancoraY=m["ancora"][1])
            ali.append(nome)
            continue
        g = g.convert("RGBA")
        if tocca_bordo(g):
            avvisi.append(nome)
        anc = m["ancora"]
        if m.get("bordo") or m.get("peso"):
            g = largo(g, 14)
            anc = [v + 14 for v in anc]
            if m.get("bordo"):
                g = bordo(bordo(g, 1.6 * m["u"], SCURO), 1.5 * m["u"], AVORIO)
            else:
                g = bordo(g, 0.55 * m["u"], AVORIO, 0.62)
        g, anc = ritaglia(g, anc)
        img[nome] = g
        info[nome].update(ancoraX=anc[0], ancoraY=anc[1])
    pos, pagine = impila({n: g for n, g in img.items() if n not in ali})
    np = len(pagine)
    for n in ali:
        pos[n] = (len(pagine), 0, 0)
        pagine.append(list(img[n].size))
    tele = [Image.new("RGBA" if p < np else "RGB", tuple(d)) for p, d in enumerate(pagine)]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    for p, t in enumerate(tele):
        f = os.path.join(PACCO, "atlante.webp" if p == 0 else "atlante-%d.webp" % p)
        if p < np:
            t.save(f, "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
        else:
            t.save(f, "WEBP", quality=Q_ALI, method=6)
    atlanti = [{"w": t.width, "h": t.height} for t in tele]
    json.dump({"atlanti": atlanti, "pezzi": np, "sprite": out}, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio({n: s for n, s in out.items() if n not in ali}, tele)


def foglio(out, tele):
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = 1 / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (163, 38, 58, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        fg.alpha_composite(im, (x2, y))
        ax, ay = x2 + s["ancoraX"], y + s["ancoraY"]
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 230, 0, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 230, 0, 255), width=2)
        for p in s.get("punti", {}).values():
            px, py = ax + p[0] * s["u"], ay + p[1] * s["u"]
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(120, 220, 255, 255), width=2)
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(255, 240, 220, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
