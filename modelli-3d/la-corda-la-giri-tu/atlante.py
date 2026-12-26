# -*- coding: utf-8 -*-
"""
La Corda la Giri Tu - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/saltacorda-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/saltacorda-sprite/pacco/:
  - atlante.webp                        personaggi, segnali e oggetti (con la trasparenza);
  - atlante-1.webp                      i quattro cortili, due per due, opachi;
  - sprite.json                         sprite e animazioni;
e in .prove/saltacorda-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura vera sul canvas e a
quella dell'atlante; croce rossa = ancora, cerchietti blu = punti.

I cortili si sfocano appena e perdono contrasto (vedi CORTILI), così animali e corda restano davanti a tutto.
"""
import glob
import json
import os
import re
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "saltacorda-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "92"))
Q_ALFA = int(os.environ.get("Q_ALFA", "96"))
Q_CORTILI = int(os.environ.get("Q_CORTILI", "88"))
SFOCA = 1.3                        # px, a 1,54 px per punto
# quanto resta del contrasto, il colore verso cui si stempera il muro e quanto, luce
CORTILI = {"casa": (0.80, "#E9C3DC", 0.10, 1.00), "scuola": (0.80, "#C9D3F0", 0.10, 0.98), "spiaggia": (0.80, "#E8DDE6", 0.10, 0.97), "tetto": (0.90, "#6E68B0", 0.12, 1.00)}


def cortile(n, g):
    """Meno contrasto attorno ai toni larghi dell'immagine (non attorno al grigio): i colori restano, i dettagli si calmano."""
    k, tinta, q, luce = CORTILI[n]
    g = g.convert("RGB")
    largo = g.filter(ImageFilter.GaussianBlur(60))
    g = Image.blend(largo, g.filter(ImageFilter.GaussianBlur(SFOCA)), k)
    g = Image.blend(g, Image.new("RGB", g.size, tinta), q)
    return ImageEnhance.Brightness(g).enhance(luce)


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
    img, info, avvisi, fondi = {}, {}, [], []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        info[nome] = {"ancoraX": m["ancora"][0], "ancoraY": m["ancora"][1], "u": m["u"]}
        if m.get("cortile"):
            img[nome] = cortile(nome[8:], g)
            fondi.append(nome)
            continue
        g = g.convert("RGBA")
        if tocca_bordo(g):
            avvisi.append(nome)
        if nome.startswith("ombra"):                 # il bordo si ammorbidisce, l'oro resta netto
            g = ombra_morbida(g, nome.endswith("oro"))
        g, anc = ritaglia(g, m["ancora"])
        img[nome] = g
        info[nome].update(ancoraX=anc[0], ancoraY=anc[1])
        if m.get("punti"):
            info[nome]["punti"] = m["punti"]
    pos, pagine = impila({n: g for n, g in img.items() if n not in fondi})
    if len(pagine) != 1:
        raise SystemExit("i personaggi non stanno in una pagina sola")
    lato = img[fondi[0]].width + SPAZIO
    for i, n in enumerate(fondi):
        pos[n] = (1, i % 2 * lato, i // 2 * lato)
    pagine.append([2 * lato - SPAZIO] * 2)
    tele = [Image.new("RGBA" if p == 0 else "RGB", tuple(d)) for p, d in enumerate(pagine)]
    out, atlanti = {}, []
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    tele[0].save(os.path.join(PACCO, "atlante.webp"), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
    tele[1].save(os.path.join(PACCO, "atlante-1.webp"), "WEBP", quality=Q_CORTILI, method=6)
    atlanti = [{"w": t.width, "h": t.height} for t in tele]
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
    foglio({n: s for n, s in out.items() if n not in fondi})


def ombra_morbida(g, oro):
    if oro:
        return g
    a = g.getchannel("A").filter(ImageFilter.GaussianBlur(3))
    return Image.merge("RGBA", (*Image.new("RGB", g.size, "#2B2D5B").split(), a))


PUNTI = {"mamma": 48, "campana": 56, "disegni": 56, "testa": 60}


def foglio(out):
    atl = Image.open(os.path.join(PACCO, "atlante.webp")).convert("RGBA")
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = PUNTI.get(nome.split("-")[0], 68) / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (150, 142, 190, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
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
