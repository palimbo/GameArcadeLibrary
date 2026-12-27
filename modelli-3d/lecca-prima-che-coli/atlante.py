# -*- coding: utf-8 -*-
"""
Lecca Prima che Coli - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/leccacono-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/leccacono-sprite/pacco/:
  - atlante.webp, atlante-1.webp ...    i pezzi con la trasparenza, in pagine di al più 2048 x 2048;
  - atlante-N.webp                      una pagina opaca per ogni posto e orientamento (il gioco decodifica solo quella che serve);
  - sprite.json                         la descrizione, con le rampe dei gusti e la fascia della lingua;
e in .prove/leccacono-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura vera sul canvas e a quella
dell'atlante; croce rossa = ancora, cerchietti blu = punti.

Qui si fanno anche: i neutri in grigio (corpi, schizzi, cappello), la rampa luce -> colore di ogni gusto, la fascia di
colori con cui il canvas continua la lingua, la sfumatura all'attacco della punta e il contrasto dei fondali
(luminosità L fra il 2 e il 98 per cento dei pixel entro CONTRASTO punti su 100).
"""
import glob
import json
import os
import re
from PIL import Image, ImageCms, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "leccacono-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "88"))
Q_ALFA = int(os.environ.get("Q_ALFA", "88"))
Q_POSTI = int(os.environ.get("Q_POSTI", "88"))
CONTRASTO = 27.0
GUSTI = ("limone", "crema", "pistacchio", "stracciatella", "fragola", "menta")
NEUTRI = re.compile(r"^(liscia|ruvida)-\d+$|^cappello-|^spiaccicata$|^schizzo-")
SALTA = re.compile(r"^cono-intero$")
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


def grigio(g):
    l = g.convert("RGB").convert("L")
    return Image.merge("RGBA", (l, l, l, g.getchannel("A")))


def rampe():
    """Per ogni gusto, che colore dà la luce L (0-255) del corpo neutro: 17 tinte, media dei pixel dove i due render coincidono."""
    out = {}
    for g in GUSTI:
        n = Image.open(os.path.join(GREZZI, ("ruvida" if g == "menta" else "liscia") + "-00.png")).convert("RGBA")
        c = Image.open(os.path.join(GREZZI, "tinta-%s.png" % g)).convert("RGBA")
        assert n.size == c.size, g
        som = [[0, 0, 0, 0] for _ in range(256)]
        for (r, gg, b, a), (r2, g2, b2, a2) in zip(grigio(n).getdata(), c.getdata()):
            if a > 250 and a2 > 250:
                q = som[r]
                q[0] += r2; q[1] += g2; q[2] += b2; q[3] += 1
        tinte, ultima = [], None
        for i in range(17):
            m = i * 255 / 16
            s = [0, 0, 0, 0]
            for l in range(max(0, int(m - 7)), min(256, int(m + 8))):
                for k in range(4):
                    s[k] += som[l][k]
            tinte.append([round(s[k] / s[3]) for k in range(3)] if s[3] > 150 else None)
        buoni = [i for i, t in enumerate(tinte) if t]
        for i in range(17):
            if tinte[i] is None:                               # fuori dalle luci viste: si scurisce o si resta sull'ultima
                k = min(buoni, key=lambda b: abs(b - i))
                f = min(1.0, (i / k)) if i < k else 1.0
                tinte[i] = [round(v * f) for v in tinte[k]]
        out[g] = ["#%02X%02X%02X" % tuple(t) for t in tinte]
    return out


def fascia(g, u, anc):
    """I colori della lingua da un bordo all'altro, un poco sopra l'attacco: il canvas ci continua il nastro."""
    y = int(anc[1] - 0.09 * 100 * u)
    riga = [g.getpixel((x, y)) for x in range(g.width)]
    dentro = [x for x, p in enumerate(riga) if p[3] > 200]
    x0, x1 = dentro[0], dentro[-1]
    cols = []
    for i in range(12):
        p = riga[round(x0 + (x1 - x0) * (i + 0.5) / 12)]
        cols.append("#%02X%02X%02X" % p[:3])
    return {"mezza": round((x1 - x0 + 1) / 2 / u, 1), "colori": cols}


def sfuma_attacco(g, u, anc, quanto=9):
    a = g.getchannel("A")
    px = a.load()
    y1 = anc[1]
    n = quanto * u
    for y in range(g.height):
        d = (y1 - y) / n
        if d < 1:
            for x in range(g.width):
                px[x, y] = round(px[x, y] * max(0, d))
    g.putalpha(a)
    return g


def contrasto(img):
    """Avvicina alla media la sola luminosità finché il campo 2-98 per cento sta in CONTRASTO. Ritorna immagine, prima, dopo."""
    lab = ImageCms.applyTransform(img, IN_LAB)
    l, a, b = lab.split()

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
    lo, hi, med = campo(l)
    prima = hi - lo
    k = min(1.0, CONTRASTO / prima)
    l2 = l.point(lambda v: round(max(0, min(255, med * 2.55 + (v - med * 2.55) * k))))
    lo, hi, _ = campo(l2)
    return ImageCms.applyTransform(Image.merge("LAB", (l2, a, b)), DA_LAB), prima, hi - lo


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json")), key=os.path.getmtime):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, avvisi, posti, lingua = {}, {}, [], [], None
    for nome, m in sorted(meta.items()):
        if nome.startswith("tinta-") or SALTA.match(nome):
            continue
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        info[nome] = {"u": m["u"]}
        if m.get("posto"):
            q, prima, dopo = contrasto(g.convert("RGB"))
            print("  %-20s contrasto L %.1f -> %.1f" % (nome, prima, dopo))
            img[nome] = q
            info[nome].update(ancoraX=m["ancora"][0], ancoraY=m["ancora"][1])
            posti.append(nome)
            continue
        g = g.convert("RGBA")
        if "punti" in m:
            info[nome]["punti"] = m["punti"]
        if not re.match(r"cono-\d+$|mano", nome) and tocca_bordo(g):
            avvisi.append(nome)
        if NEUTRI.match(nome):
            g = grigio(g)
        if nome == "lingua-dritta":
            lingua = fascia(g, m["u"], m["ancora"])
        if nome.startswith("lingua-"):
            g = sfuma_attacco(g, m["u"], m["ancora"])
        g, anc = ritaglia(g, m["ancora"])
        img[nome] = g
        info[nome].update(ancoraX=anc[0], ancoraY=anc[1])
    pos, pagine = impila({n: g for n, g in img.items() if n not in posti})
    np = len(pagine)
    for n in posti:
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
            t.save(f, "WEBP", quality=Q_POSTI, method=6)
    atlanti = [{"w": t.width, "h": t.height} for t in tele]
    json.dump({"atlanti": atlanti, "pezzi": np, "rampe": rampe(), "lingua": lingua, "sprite": out}, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio({n: s for n, s in out.items() if n not in posti}, tele)


def foglio(out, tele):
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        if re.match(r"(cono|liscia|ruvida)-(0[1-35-9]|1\d)$", nome):         # dei giri basta qualcuno
            continue
        s = out[nome]
        k = 1 / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (120, 190, 190, 255))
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
