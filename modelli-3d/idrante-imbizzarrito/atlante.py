# -*- coding: utf-8 -*-
"""
L'Idrante Imbizzarrito - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/idrante-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/idrante-sprite/pacco/:
  - atlante.webp, atlante-1.webp ...    i pezzi con la trasparenza, in pagine di al più 2048 x 2048;
  - atlante-N.webp                      una pagina opaca per ogni piazza e orientamento (il gioco decodifica solo quella che serve);
  - sprite.json                         la descrizione;
e in .prove/idrante-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura vera sul canvas e a quella
dell'atlante; croce rossa = ancora, cerchietti blu = punti.

Qui si fanno anche: le ombre a terra tinte di prugna (Blender le dà nere) e il contrasto del selciato: dalla riga delle case in giù
la luminosità L fra il 2 e il 98 per cento dei pixel deve stare entro CONTRASTO punti su 100.
"""
import glob
import json
import os
import re
from PIL import Image, ImageChops, ImageCms, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "idrante-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "85"))
Q_ALFA = int(os.environ.get("Q_ALFA", "80"))
Q_PIAZZE = int(os.environ.get("Q_PIAZZE", "83"))
CONTRASTO = 20.0
PRUGNA = (52, 26, 48)
_sRGB, _LAB = ImageCms.createProfile("sRGB"), ImageCms.createProfile("LAB")
IN_LAB = ImageCms.buildTransform(_sRGB, _LAB, "RGB", "LAB")
DA_LAB = ImageCms.buildTransform(_LAB, _sRGB, "LAB", "RGB")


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


def ombra_prugna(g):
    """Le ombre raccolte da Blender sono nere e semitrasparenti: diventano prugna, un po' più leggere e senza il velo appena visibile che riempie il riquadro. Il modello non si tocca."""
    r, v, b, a = g.split()
    luce = ImageChops.lighter(ImageChops.lighter(r, v), b)
    nero = ImageChops.multiply(luce.point(lambda q: 255 if q < 14 else 0), a.point(lambda q: 255 if q < 236 else 0))
    pieno = Image.new("RGB", g.size, PRUGNA)
    rgb = Image.composite(pieno, Image.merge("RGB", (r, v, b)), nero)
    return Image.merge("RGBA", (*rgb.split(), Image.composite(a.point(lambda q: round(max(0, q - 14) * .86)), a, nero)))


def campo(q):
    h = q.histogram()
    tot, s, p2, p98 = sum(h), 0, None, None
    for i, v in enumerate(h):
        s += v
        if p2 is None and s >= tot * 0.02:
            p2 = i
        if p98 is None and s >= tot * 0.98:
            p98 = i
    return p2 / 2.55, p98 / 2.55, sum(i * v for i, v in enumerate(h)) / tot / 2.55


def contrasto(img, riga, vuoto):
    """Avvicina alla media la luminosità del selciato (sotto la riga delle case, sfumando) se supera CONTRASTO; misura nel rettangolo vuoto."""
    lab = ImageCms.applyTransform(img, IN_LAB)
    l, a, b = lab.split()
    lo, hi, med = campo(l.crop(vuoto))
    prima = hi - lo
    k = min(1.0, CONTRASTO / prima)
    piatto = l.point(lambda v: round(max(0, min(255, med * 2.55 + (v - med * 2.55) * k))))
    m = Image.new("L", (1, img.height))
    for y in range(img.height):
        m.putpixel((0, y), max(0, min(255, round((y - riga) / 60 * 255))))
    l2 = Image.composite(piatto, l, m.resize(img.size))
    lo, hi, _ = campo(l2.crop(vuoto))
    return ImageCms.applyTransform(Image.merge("LAB", (l2, a, b)), DA_LAB), prima, hi - lo


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json")), key=os.path.getmtime):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, avvisi, piazze = {}, {}, [], []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        info[nome] = {"u": m["u"]}
        if "punti" in m:
            info[nome]["punti"] = m["punti"]
        if m.get("piazza"):
            s, u = m["ancora"][0], m["u"]
            riga = round(s + (m["case"] + 8) * u)
            vuoto = tuple(round(s + v * u) for v in ((60, 420, 300, 560) if nome.endswith("v") else (90, 140, 560, 320)))
            q, prima, dopo = contrasto(g.convert("RGB"), riga, vuoto)
            print("  %-22s contrasto del selciato L %.1f -> %.1f" % (nome, prima, dopo))
            img[nome] = q
            info[nome].update(ancoraX=m["ancora"][0], ancoraY=m["ancora"][1])
            piazze.append(nome)
            continue
        g = g.convert("RGBA")
        if m.get("ombra"):                                      # il filtro antirumore a volte lascia un punto scuro nell'angolo
            g = g.crop((4, 4, g.width - 4, g.height - 4))
            m["ancora"] = [v - 4 for v in m["ancora"]]
        if tocca_bordo(g):
            avvisi.append(nome)
        if m.get("ombra"):
            g = ombra_prugna(g)
        g, anc = ritaglia(g, m["ancora"])
        img[nome] = g
        info[nome].update(ancoraX=anc[0], ancoraY=anc[1])
    pos, pagine = impila({n: g for n, g in img.items() if n not in piazze})
    np = len(pagine)
    for n in piazze:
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
            t.save(f, "WEBP", quality=Q_PIAZZE, method=6)
    atlanti = [{"w": t.width, "h": t.height} for t in tele]
    json.dump({"atlanti": atlanti, "pezzi": np, "sprite": out}, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio({n: s for n, s in out.items() if n not in piazze}, tele)


def foglio(out, tele):
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        if re.match(r"giostrina-(0[1-35-9]|1\d)$", nome):                     # del giro basta qualcuno
            continue
        s = out[nome]
        k = 1 / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (184, 112, 82, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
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
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(20, 20, 60, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
