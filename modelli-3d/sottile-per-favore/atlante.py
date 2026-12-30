# -*- coding: utf-8 -*-
"""
Sottile, per Favore! - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/fetta-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/fetta-sprite/pacco/:
  - atlante.webp, atlante-1.webp ...    macchina, salumi, fette, clienti, Etto e Orsolina, in pagine di al più 2048 x 2048;
  - l'ultima pagina                     posti, banco e campagna, più compressi;
  - sprite.json                         la descrizione;
e in .prove/fetta-sprite/ il foglio di controllo foglio.png (croce gialla = ancora, cerchietti = punti).

Misura anche i contrasti: i posti devono restare più tranquilli della macchina, e il salume deve staccare dal pannello.
"""
import glob
import json
import os
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "fetta-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO, SPAZIO = 2048, 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "84"))
Q_ALFA = int(os.environ.get("Q_ALFA", "78"))
Q_FONDI = int(os.environ.get("Q_FONDI", "74"))
SFONDI = ("muro-", "alzata-", "banco", "campagna")
INTERI = SFONDI + ("salume-", "serranda", "manica")      # arrivano al bordo apposta: si affiancano o si stirano, non si ritagliano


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
    img, info, avvisi = {}, {}, []
    apri = lambda n: Image.open(os.path.join(GREZZI, n + ".png")).convert("RGBA")
    for nome, m in sorted(meta.items()):
        info[nome] = {k: v for k, v in m.items() if k != "ancora"}
        g, anc = apri(nome), [round(v, 1) for v in m["ancora"]]
        if not nome.startswith(INTERI):
            if tocca_bordo(g):
                avvisi.append(nome)
            g, anc = ritaglia(g, m["ancora"])
        img[nome] = g
        info[nome].update(ancoraX=anc[0], ancoraY=anc[1])
    fondi = [n for n in img if n.startswith(SFONDI)]
    pos, pagine = impila({n: g for n, g in img.items() if n not in fondi})
    np = len(pagine)
    pos2, pag2 = impila({n: img[n] for n in fondi})
    pos.update({n: (p[0] + np, p[1], p[2]) for n, p in pos2.items()})
    pagine += pag2
    tele = [Image.new("RGBA", tuple(d)) for d in pagine]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    for p, t in enumerate(tele):
        f = os.path.join(PACCO, "atlante.webp" if p == 0 else "atlante-%d.webp" % p)
        t.save(f, "WEBP", quality=Q_ATLANTE if p < np else Q_FONDI, alpha_quality=Q_ALFA, method=6)
    json.dump({"atlanti": [{"w": t.width, "h": t.height} for t in tele], "sprite": out}, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % t.size for t in tele), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    contrasto(img)
    foglio({n: s for n, s in out.items() if n not in fondi}, tele)


def luminanza(p):
    f = lambda v: (v / 255) / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4
    return .2126 * f(p[0]) + .7152 * f(p[1]) + .0722 * f(p[2])


def contrasto(img):
    """Quanto è mossa la luminanza locale (scarto tipico fra vicini a 4 punti) e l'escursione 5°-95° percentile, per posti, macchina e clienti."""
    def misura(g, u):
        w, h = max(2, round(g.width / u / 2)), max(2, round(g.height / u / 2))
        q = g.resize((w, h), Image.BOX)
        L = [luminanza(p) if p[3] > 200 else None for p in q.get_flattened_data()]
        s = [abs(L[i] - L[i + 2]) for i in range(len(L) - 2) if i % w < w - 2 and L[i] is not None and L[i + 2] is not None]
        P = sorted(v for v in L if v is not None)
        return sum(s) / len(s), (P[len(P) * 19 // 20] + .05) / (P[len(P) // 20] + .05), P[len(P) // 2]
    for n in sorted(img):
        if n.startswith(("muro-", "alzata-", "macchina", "salume-", "cliente-")):
            print("  %-24s mossa %.3f   escursione %4.1f:1   mediana %.2f" % ((n,) + misura(img[n], info_u(n))))


def info_u(n):
    return 1.9 if n.startswith(SFONDI) else 3 if n.startswith(("macchina", "salume")) else 2.6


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
    fg = Image.new("RGBA", (W, y + alta + 24), (120, 150, 140, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        if x2 + im.width < W:
            fg.alpha_composite(im, (x2, y))
        ax, ay = x2 + s["ancoraX"], y + s["ancoraY"]
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 230, 0, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 230, 0, 255), width=2)
        for p in list(s.get("punti", {}).values()):
            px, py = ax + p[0] * s["u"], ay + p[1] * s["u"]
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(30, 120, 220, 255), width=2)
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(255, 255, 255, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
