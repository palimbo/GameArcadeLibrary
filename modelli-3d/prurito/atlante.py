# -*- coding: utf-8 -*-
"""
Prurito! - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow e numpy, non serve Blender):
    python3 atlante.py

Legge .prove/prurito-sprite/grezzi/ (PNG, meta-*.json, misure.json) e scrive in .prove/prurito-sprite/pacco/ le pagine
atlante*.webp (al più 2048 x 2048) e sprite.json; in .prove/prurito-sprite/ il foglio di controllo foglio.png (croce
gialla = ancora). Prima di impacchettare:
  - facce e sguardi diventano toppe: resta solo la parte diversa dalla testa impettita, con il bordo sfumato;
  - «davanti-» è il braccio senza contorno attorno alla spalla, «polpa-» quello senza contorno del tutto (con le
    linee interne della manica), e le mani perdono il contorno al polso: così le giunture non hanno linee doppie;
  - il prurito prende un alone chiaro: si vede su ogni vestito.
"""
import glob
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "prurito-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO, SPAZIO = 2048, 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "84"))
Q_ALFA = int(os.environ.get("Q_ALFA", "80"))
ALONE = (0xFF, 0xF8, 0xEC)
INTERI = ("parete", "pavimento", "cornice", "pedana")        # arrivano al bordo apposta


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


# --- lavorazioni --------------------------------------------------------------
def pre(img):
    a = np.asarray(img, dtype=np.float32) / 255
    return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])


def da_pre(p):
    a = np.clip(p[..., 3:], 0, 1)
    rgb = np.where(a > 1e-3, p[..., :3] / np.maximum(a, 1e-3), 0)
    return Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


def toppa(img, base):
    """Solo quello che cambia rispetto alla testa impettita."""
    a, b = pre(img), pre(base)
    d = np.abs(a - b).max(axis=2)
    m = Image.fromarray(((d > .055) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.4))
    return da_pre(a * (np.asarray(m, dtype=np.float32) / 255)[..., None])


def polpa_con_linee(polpa, intero):
    """Dentro la sagoma le linee della manica, sul bordo nessun contorno."""
    m = polpa.getchannel("A").filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.0))
    m = (np.asarray(m, dtype=np.float32) / 255)[..., None]
    return da_pre(pre(polpa) * (1 - m) + pre(intero) * m)


def senza_giuntura(intero, polpa, ay, q, da, a):
    """Contorno che sparisce verso la giuntura: niente sopra z = da, tutto sotto z = a (unità del modello)."""
    z = (ay - np.arange(intero.height)) / q
    s = np.clip((z - da) / (a - da), 0, 1)
    s = (s * s * (3 - 2 * s))[:, None, None].astype(np.float32)
    return da_pre(pre(polpa) * (1 - s) + pre(intero) * s)


def alone(img, ancora, r):
    """Un orlo chiaro tutto attorno."""
    g = Image.new("RGBA", (img.width + 2 * r + 2, img.height + 2 * r + 2))
    g.paste(img, (r + 1, r + 1))
    a = g.getchannel("A").filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(1.1))
    f = Image.new("RGBA", g.size, ALONE + (0,))
    f.putalpha(a)
    f.alpha_composite(g)
    return f, [ancora[0] + r + 1, ancora[1] + r + 1]


# --- impacchettare --------------------------------------------------------------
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
    apri = lambda n: Image.open(os.path.join(GREZZI, n + ".png")).convert("RGBA")
    img, info, avvisi = {}, {}, []

    def metti(nome, g, m):
        g, anc = ritaglia(g, m["ancora"])
        img[nome] = g
        info[nome] = {"q": m["q"], "ax": anc[0], "ay": anc[1], **{k: v for k, v in m.items() if k not in ("q", "ancora", "base", "aiuto")}}
    for nome, m in sorted(meta.items()):
        if m.get("aiuto"):
            continue
        g = apri(nome)
        if not nome.startswith(INTERI) and tocca_bordo(g):
            avvisi.append(nome)
        ay, q = m["ancora"][1], m["q"]
        if m.get("base"):
            g = toppa(g, apri(m["base"]))
        elif nome.startswith("braccio-"):
            r = json.load(open(os.path.join(GREZZI, "misure.json")))["invitati"][nome[8:]]
            k = 1.75 if nome == "braccio-sposa" else 1.55 if nome == "braccio-paggetto" else 1.16
            metti("davanti-" + nome[8:], senza_giuntura(g, polpa_con_linee(apri("polpa-" + nome[8:]), g), ay, q, -r["rb"] * k * .35, -r["rb"] * k * 1.25), m)
        elif nome.startswith("polpa-"):
            g = polpa_con_linee(g, apri("braccio-" + nome[6:]))
        elif nome.startswith("mano-"):
            g = senza_giuntura(g, apri("polpa" + nome), ay, q, .0, -.045)
        elif nome.startswith("prurito-"):
            g, m = (lambda t: (t[0], {**m, "ancora": t[1]}))(alone(g, m["ancora"], 3))
        metti(nome, g, m)
    pos, pagine = impila(img)
    tele = [Image.new("RGBA", tuple(d)) for d in pagine]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    for p, t in enumerate(tele):
        t.save(os.path.join(PACCO, "atlante.webp" if p == 0 else "atlante-%d.webp" % p), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
    json.dump({"atlanti": [{"w": t.width, "h": t.height} for t in tele], "misure": json.load(open(os.path.join(GREZZI, "misure.json"))), "sprite": out},
              open(os.path.join(PACCO, "sprite.json"), "w"), ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    gruppi = {}
    for n in img:
        gruppi[n.split("-")[0]] = gruppi.get(n.split("-")[0], 0) + img[n].width * img[n].height
    print("  migliaia di pixel:", ", ".join("%s %d" % (k, v / 1000) for k, v in sorted(gruppi.items(), key=lambda t: -t[1])))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % t.size for t in tele), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    rossi(img)
    foglio(out, tele)


def rossi(img):
    """Il rosso del prurito non deve comparire in nient'altro."""
    for n, g in img.items():
        if n.startswith("prurito"):
            continue
        p = np.asarray(g, dtype=np.int16)
        q = ((p[..., 0] > 195) & (p[..., 1] < 75) & (p[..., 2] < 80) & (p[..., 3] > 128)).sum()
        if q > 3:
            print("  ATTENZIONE: rosso in", n, q)


def foglio(out, tele):
    W = 2000
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        if x + max(s["w"], 80) > W:
            x, y, alta = 8, y + alta + 20, 0
        lay.append((nome, s, x, y))
        x += max(s["w"], 80) + 10
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (150, 175, 150, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, x, y in lay:
        fg.alpha_composite(tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"])), (x, y))
        ax, ay = x + s["ax"], y + s["ay"]
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 255, 0, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 255, 0, 255), width=2)
        d.text((x, y + s["h"] + 4), nome, fill=(0, 0, 0, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
