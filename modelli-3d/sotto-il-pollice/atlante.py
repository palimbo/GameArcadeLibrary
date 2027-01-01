# -*- coding: utf-8 -*-
"""
Sotto il Pollice - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow e numpy, non serve Blender):
    python3 atlante.py

Legge .prove/pollice-sprite/grezzi/ (PNG e meta-*.json) e scrive in .prove/pollice-sprite/pacco/ le pagine atlante*.webp
(al più 2048 x 2048) e sprite.json; in .prove/pollice-sprite/ il foglio di controllo foglio.png (croce gialla = ancora).
Prima di impacchettare:
  - gli occhi diventano toppe: resta solo la parte diversa dal corpo, con il bordo sfumato;
  - le ombre diventano un velo di un colore solo, senza il nero del contatto (si vedrebbe quando la cosa salta).
Il fondo (scena, casa, cassetti, sfondi) sta in pagine sue: il gioco lo dipinge una volta e poi non lo tocca più.
"""
import glob
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "pollice-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO, SPAZIO = 2048, 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "86"))
Q_FONDO = int(os.environ.get("Q_FONDO", "80"))
Q_ALFA = int(os.environ.get("Q_ALFA", "80"))
OMBRA = (0x24, 0x33, 0x2C)
FONDO = ("scena", "casa-v", "casa-o", "cassetto", "sfondo")


def e_fondo(n):
    return n.startswith(FONDO)


def ritaglia(img, ancora, nome=""):
    box = img.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto: " + nome)
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    return img.crop((x0, y0, x1, y1)), [round(ancora[0] - x0, 1), round(ancora[1] - y0, 1)]


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def pre(img):
    a = np.asarray(img, dtype=np.float32) / 255
    return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])


def da_pre(p):
    a = np.clip(p[..., 3:], 0, 1)
    rgb = np.where(a > 1e-3, p[..., :3] / np.maximum(a, 1e-3), 0)
    return Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


def toppa(img, base, dx, dy):
    """Solo quello che cambia rispetto al corpo, nello stesso riquadro."""
    b = Image.new("RGBA", img.size)
    b.paste(base, (-dx, -dy))
    a, b = pre(img), pre(b)
    d = np.abs(a - b).max(axis=2)
    m = Image.fromarray(((d > .07) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.1))
    return da_pre(a * (np.asarray(m, dtype=np.float32) / 255)[..., None])


def velo(img):
    """L'ombra: un colore solo, al più mezza piena, senza la nebbiolina che sta tutt'intorno."""
    a = np.asarray(img.getchannel("A").filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
    a = np.clip((a - .09) / .55, 0, 1) * .50
    f = Image.new("RGBA", img.size, OMBRA + (0,))
    f.putalpha(Image.fromarray((a * 255 + .5).astype(np.uint8)))
    return f


def impila(voci, prima=0):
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
        pos[n] = (z[0] + prima, z[1], z[2])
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
    apri = lambda n: Image.open(os.path.join(GREZZI, n + ".png")).convert("RGBA")
    img, info, avvisi = {}, {}, []
    for nome, m in sorted(meta.items()):
        g, anc = apri(nome), m["ancora"]
        if m.get("intera"):
            pass
        else:
            if tocca_bordo(g) and nome != "pollice" and not m.get("base") and not nome.startswith("ombra"):
                avvisi.append(nome)
            if m.get("base"):
                b = meta[m["base"]]["ancora"]
                g = toppa(g, apri(m["base"]), round(b[0] - anc[0]), round(b[1] - anc[1]))
            elif nome.startswith("ombra"):
                g = velo(g)
            g, anc = ritaglia(g, anc, nome)
        img[nome] = g
        info[nome] = {"q": m["q"], "ax": anc[0], "ay": anc[1], **{k: v for k, v in m.items() if k not in ("q", "ancora", "base", "intera")}}
    vive, fondo = {n: g for n, g in img.items() if not e_fondo(n)}, {n: g for n, g in img.items() if e_fondo(n)}
    pos, pagine = impila(vive)
    pos2, pagine2 = impila(fondo, len(pagine))
    pos.update(pos2)
    tele = [Image.new("RGBA", tuple(d)) for d in pagine + pagine2]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    nomi = []
    for p, t in enumerate(tele):
        nomi.append("atlante-%d.webp" % p)
        t.save(os.path.join(PACCO, nomi[-1]), "WEBP", quality=Q_ATLANTE if p < len(pagine) else Q_FONDO, alpha_quality=Q_ALFA, method=6)
    json.dump({"atlanti": [{"w": t.width, "h": t.height, "file": n} for t, n in zip(tele, nomi)], "sprite": out}, open(os.path.join(PACCO, "sprite.json"), "w"), ensure_ascii=False)
    tot = 0
    for n, t in zip(nomi, tele):
        b = os.path.getsize(os.path.join(PACCO, n))
        tot += b
        print("  %-16s %4dx%-4d %7.1f kB" % (n, t.width, t.height, b / 1024))
    gruppi = {}
    for n in img:
        gruppi[n.split("-")[0]] = gruppi.get(n.split("-")[0], 0) + img[n].width * img[n].height
    print("  migliaia di pixel:", ", ".join("%s %d" % (k, v / 1000) for k, v in sorted(gruppi.items(), key=lambda t: -t[1])))
    print("%d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio(out, tele)


def foglio(out, tele):
    W = 2000
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out, key=lambda n: (e_fondo(n), n)):
        s = out[nome]
        if x + max(s["w"], 84) > W:
            x, y, alta = 8, y + alta + 20, 0
        lay.append((nome, s, x, y))
        x += max(s["w"], 84) + 10
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (150, 175, 150, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, x, y in lay:
        fg.alpha_composite(tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"])), (x, y))
        if not e_fondo(nome):
            ax, ay = x + s["ax"], y + s["ay"]
            d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 255, 0, 255), width=2)
            d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 255, 0, 255), width=2)
        d.text((x, y + s["h"] + 4), nome, fill=(0, 0, 0, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
