# -*- coding: utf-8 -*-
"""
Coda di Mucca - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/codamucca-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/codamucca-sprite/pacco/:
  - atlante.webp, atlante-1.webp …      pezzi, personaggi e insetti (con la trasparenza);
  - poi una pagina opaca per ciascuno dei quattro posti (così il gioco decodifica solo quella che serve);
  - sprite.json                         sprite e animazioni;
e in .prove/codamucca-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura vera sul canvas e a
quella dell'atlante; croce rossa = ancora, cerchietti blu = punti.

Qui nascono anche le sagome bianche «alone-<sprite>» (il contorno di ciò che non va colpito: si disegnano sotto lo
sprite) e l'ombra. I posti si sfocano appena e perdono contrasto (vedi POSTI), così insetti e coda restano davanti.
"""
import glob
import json
import os
import re
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "codamucca-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "90"))
Q_ALFA = int(os.environ.get("Q_ALFA", "92"))
Q_POSTI = int(os.environ.get("Q_POSTI", "86"))
SFOCA = 1.2                        # px, a 1,53 px per punto
# quanto resta del contrasto, il colore verso cui si stempera e quanto, luce
POSTI = {"stalla": (0.62, "#F2CF9C", 0.16, 1.02), "prato": (0.84, "#CFE0F2", 0.05, 1.0), "fiera": (0.66, "#D8E2EE", 0.12, 1.0), "notte": (0.86, "#7C97E0", 0.08, 1.0)}
QUOTA_PAGLIA = 175                 # punti sotto l'attaccatura: da qui in giù la paglia tiene il suo contrasto
# chi non va colpito: sagoma bianca larga tanti punti; punti per unità a cui si disegna (vedi MISURE in disegno.js)
ALONI = {"cappello": 118, "firmino-in_piedi": 118, "gatto-seduto": 126, "farfalla-su": 100, "farfalla-giu": 100, "lucciola-su": 100, "lucciola-giu": 100,
         "giurato-signora-tranquillo": 112, "giurato-professore-tranquillo": 112, "giurato-sindaco-tranquillo": 112}
LARGO_ALONE = 2.8


def posto(n, g, u):
    """Meno contrasto attorno ai toni larghi dell'immagine (non attorno al grigio): i colori restano, i dettagli si calmano."""
    k, tinta, q, luce = POSTI[n]
    g = g.convert("RGB")
    netto = g
    largo = g.filter(ImageFilter.GaussianBlur(60))
    g = Image.blend(largo, g.filter(ImageFilter.GaussianBlur(SFOCA)), k)
    g = Image.blend(g, Image.new("RGB", g.size, tinta), q)
    g = ImageEnhance.Brightness(g).enhance(luce)
    vicino = Image.blend(largo, netto, 0.80)                 # la paglia vicina è nitida; il passaggio è sfumato, senza righe
    m = Image.new("L", (1, g.height))
    y0 = (355 + QUOTA_PAGLIA) * u
    for y in range(g.height):
        m.putpixel((0, y), max(0, min(255, int((y - y0) / (70 * u) * 255))))
    return Image.composite(vicino, g, m.resize(g.size))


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


def alone(g, ancora, u, k):
    """La sagoma allargata di LARGO_ALONE punti, a 2 px per punto."""
    f = 2.0 * k / u
    w = int(round(LARGO_ALONE * 2))
    a = g.getchannel("A").resize((max(1, round(g.width * f)), max(1, round(g.height * f))), Image.LANCZOS)
    t = Image.new("L", (a.width + 4 * w, a.height + 4 * w))
    t.paste(a, (2 * w, 2 * w))
    s = t.filter(ImageFilter.GaussianBlur(0.6))
    for dx in range(-w, w + 1):                                   # allargamento tondo, non quadrato
        for dy in range(-w, w + 1):
            if (w - 1.2) ** 2 < dx * dx + dy * dy <= (w + 0.3) ** 2:
                s = ImageChops.lighter(s, ImageChops.offset(t, dx, dy))
    s = s.filter(ImageFilter.GaussianBlur(0.7))
    b = Image.merge("RGBA", (*Image.new("RGB", s.size, "#FFFFFF").split(), s))
    return b, [ancora[0] * f + 2 * w, ancora[1] * f + 2 * w], round(u * f, 2)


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
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json"))):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, avvisi, fondi = {}, {}, [], []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png"))
        info[nome] = {"ancoraX": m["ancora"][0], "ancoraY": m["ancora"][1], "u": m["u"]}
        if m.get("posto"):
            img[nome] = posto(nome[6:], g, m["u"])
            fondi.append(nome)
            continue
        g = g.convert("RGBA")
        for k in ("punti", "raggio", "cappello", "periodo"):
            if k in m:
                info[nome][k] = m[k]
        if m.get("tratto"):                        # pezzi da ripetere: niente ritaglio, i bordi devono restare quelli
            img[nome] = g
            continue
        if tocca_bordo(g):
            avvisi.append(nome)
        if nome in ALONI:
            s, anc = g, list(m["ancora"])
            if nome == "firmino-in_piedi":         # insieme al suo cappello
                h = Image.open(os.path.join(GREZZI, "cappello.png")).convert("RGBA")
                mh = meta["cappello"]
                b = 200
                s = Image.new("RGBA", (g.width + 2 * b, g.height + 2 * b))
                s.paste(g, (b, b))
                anc = [anc[0] + b, anc[1] + b]
                px, py = (anc[i] + m["punti"]["cappello"][i] * m["u"] for i in (0, 1))
                hh = Image.new("RGBA", s.size)
                hh.paste(h, (round(px - mh["ancora"][0]), round(py - mh["ancora"][1])))
                s = Image.alpha_composite(s, hh.rotate(-m["cappello"] * 57.2958, center=(px, py), resample=Image.BICUBIC))
            a, anc, u = alone(s, anc, m["u"], ALONI[nome])
            a, anc = ritaglia(a, anc)
            img["alone-" + nome], info["alone-" + nome] = a, {"ancoraX": anc[0], "ancoraY": anc[1], "u": u}
        g, anc = ritaglia(g, m["ancora"])
        img[nome] = g
        info[nome].update(ancoraX=anc[0], ancoraY=anc[1])
    o = Image.new("L", (160, 56))                  # ombra: ellisse larga 1 unità e alta 0,28
    ImageDraw.Draw(o).ellipse([16, 14, 143, 41], fill=110)
    o = o.filter(ImageFilter.GaussianBlur(5))
    img["ombra"], info["ombra"] = Image.merge("RGBA", (*Image.new("RGB", o.size, "#4A2A18").split(), o)), {"ancoraX": 80, "ancoraY": 28, "u": 128}
    pos, pagine = impila({n: g for n, g in img.items() if n not in fondi})
    np = len(pagine)
    for n in fondi:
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
    anim = {}
    for n in sorted(out):
        q = re.match(r"(.*\D)-(\d+)$", n)
        if q and not n.startswith("coda-"):
            anim.setdefault(q.group(1), []).append(n)
    json.dump({"atlanti": atlanti, "sprite": out, "animazioni": anim}, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-40s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (" + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio({n: s for n, s in out.items() if n not in fondi}, tele)


PUNTI = {"testa": 96, "corpo": 96, "firmino": 118, "cappello": 118, "sgabello": 118, "secchio": 110, "gatto": 126, "giurato": 112}


def foglio(out, tele):
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = PUNTI.get(nome.split("-")[0], 96) / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (104, 146, 205, 255))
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
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(255, 255, 255, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
