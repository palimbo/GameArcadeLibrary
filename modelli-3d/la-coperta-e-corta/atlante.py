# -*- coding: utf-8 -*-
"""
La Coperta è Corta - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/coperta-sprite/grezzi/ (PNG, meta-*.json, pose.json) e scrive in .prove/coperta-sprite/pacco/:
  - atlante.webp                        dormienti, coperte, segnali, oggetti (al più 2048 x 2048 a pagina);
  - le ultime due pagine                le otto stanze, quattro per pagina, più compresse e senza trasparenza;
  - sprite.json                         la descrizione, con le ancore delle pose e i contorni;
e in .prove/coperta-sprite/ il foglio di controllo foglio.png (croce gialla = ancora, linea = contorno).

I CONTORNI li ricava qui dalle sagome: di ogni figura intera (la sagoma tratteggiata della posa futura) e di spalle
e piedi (il bordino di quello che è scoperto). Sono poligoni in punti del canvas, con l'origine nell'ancora.
"""
import glob
import json
import math
import os
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "coperta-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO, SPAZIO = 2048, 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "86"))
Q_ALFA = int(os.environ.get("Q_ALFA", "85"))
Q_FONDI = int(os.environ.get("Q_FONDI", "80"))
INTERI = ("fondo-", "coperta-")                           # arrivano al bordo apposta: non si ritagliano
POSTI = ("baita", "tenda", "nave", "castello")
POSE = ("disteso", "rannicchiato", "traverso")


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


# ---------------------------------------------------------------------------
# contorni
# ---------------------------------------------------------------------------
def segui(m):
    """Bordo esterno della macchia più grande di una maschera (giro di Moore), in pixel."""
    w, h = m.size
    px = m.load()
    pieno = lambda x, y: 0 <= x < w and 0 <= y < h and px[x, y] > 127
    inizio = next((x, y) for y in range(h) for x in range(w) if pieno(x, y))
    giri = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)]
    p, d, out = inizio, 0, [inizio]
    for _ in range(20000):
        for k in range(8):
            q = giri[(d + 1 + k) % 8]
            if pieno(p[0] + q[0], p[1] + q[1]):
                p, d = (p[0] + q[0], p[1] + q[1]), (d + 1 + k + 4) % 8
                break
        if p == inizio:
            break
        out.append(p)
    return out


def sfronda(pt, eps):
    """Douglas-Peucker su un giro chiuso."""
    def dp(a):
        if len(a) < 3:
            return a
        (x0, y0), (x1, y1) = a[0], a[-1]
        L = math.hypot(x1 - x0, y1 - y0) or 1e-9
        d = [abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / L if L > 1e-6 else math.hypot(x - x0, y - y0) for x, y in a]
        i = max(range(len(a)), key=d.__getitem__)
        return [a[0], a[-1]] if d[i] <= eps else dp(a[:i + 1])[:-1] + dp(a[i:])
    k = max(range(len(pt)), key=lambda i: math.hypot(pt[i][0] - pt[0][0], pt[i][1] - pt[0][1]))
    return dp(pt[:k + 1])[:-1] + dp(pt[k:] + [pt[0]])[:-1]


def contorno(alfa, ancora, u, largo, eps):
    """alfa: maschera; ancora in px; largo: di quanti punti sta fuori dalla sagoma."""
    k = 100 / u                                                          # un pixel per punto
    m = alfa.resize((max(1, round(alfa.width * k)), max(1, round(alfa.height * k))), Image.BOX)
    b = 12
    t = Image.new("L", (m.width + 2 * b, m.height + 2 * b))
    t.paste(m, (b, b))
    t = t.filter(ImageFilter.MaxFilter(2 * largo + 5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))     # chiude le fessure
    ax, ay = ancora[0] * k + b - .5, ancora[1] * k + b - .5
    return [[round(x - ax), round(y - ay)] for x, y in sfronda(segui(t), eps)]


def figura(img, info, pose, chi, posa):
    """Maschera della figura intera, con l'ancora nel posto del dormiente."""
    W = 700
    t = Image.new("L", (W, W))

    def metti(n, x, y, g):
        s = Image.new("L", (W, W))
        s.paste(img[n].getchannel("A"), (round(W / 2 - info[n]["ancoraX"]), round(150 - info[n]["ancoraY"])))
        s = s.rotate(-g, Image.BICUBIC, center=(W / 2, 150), translate=(x * 2, y * 2))
        t.paste(255, (0, 0), s)
    metti("tronco-%s-%s" % (chi, posa), 0, 0, 0)
    if chi != "cane":
        metti("braccia-%s-%s-0" % (chi, posa), 0, 0, 0)
    for q, n in (("piedi", "piedi-%s-0" % chi), ("spalle", "spalle-%s-0" % chi), ("testa", "testa-%s-dorme" % chi)):
        metti(n, *pose[chi][posa][q])
    return t


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json")), key=os.path.getmtime):
        meta.update(json.load(open(f)))
    pose = json.load(open(os.path.join(GREZZI, "pose.json")))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, avvisi = {}, {}, []
    for nome, m in sorted(meta.items()):
        g = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        anc = [round(v, 1) for v in m["ancora"]]
        if not nome.startswith(INTERI):
            if tocca_bordo(g):
                avvisi.append(nome)
            g, anc = ritaglia(g, m["ancora"])
        img[nome], info[nome] = g, {"u": m["u"], "ancoraX": anc[0], "ancoraY": anc[1]}
    contorni = {}
    for chi in pose:
        for posa in POSE:
            contorni["figura-%s-%s" % (chi, posa)] = contorno(figura(img, info, pose, chi, posa), (350, 150), 200, 1, 1.1)
        for q in ("spalle", "piedi"):
            n = "%s-%s-0" % (q, chi)
            contorni["%s-%s" % (q, chi)] = contorno(img[n].getchannel("A"), (info[n]["ancoraX"], info[n]["ancoraY"]), 200, 2, .7)
    stanze = [n for n in img if n.startswith("fondo-")]
    pos, pagine = impila({n: g for n, g in img.items() if n not in stanze})
    np = len(pagine)
    if len(stanze) == 8:                                     # a girandola: due in piedi e due stese stanno in un quadrato solo
        (a, b) = img["fondo-baita-v"].size
        for i in (0, 1):
            p, q = POSTI[2 * i], POSTI[2 * i + 1]
            pos.update({"fondo-%s-v" % p: (np + i, 0, 0), "fondo-%s-o" % p: (np + i, a, 0), "fondo-%s-v" % q: (np + i, b, a), "fondo-%s-o" % q: (np + i, 0, b)})
            pagine.append([a + b, a + b])
    tele = [Image.new("RGBA" if p < np else "RGB", tuple(d)) for p, d in enumerate(pagine)]
    out = {}
    for n in sorted(img):
        if n not in pos:
            continue
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
    for p, t in enumerate(tele):
        f = os.path.join(PACCO, "atlante.webp" if p == 0 else "atlante-%d.webp" % p)
        t.save(f, "WEBP", quality=Q_ATLANTE if p < np else Q_FONDI, alpha_quality=Q_ALFA, method=6)
    json.dump({"atlanti": [{"w": t.width, "h": t.height} for t in tele], "sprite": out, "pose": pose, "contorni": contorni}, open(os.path.join(PACCO, "sprite.json"), "w"), ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-20s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB), punti dei contorni %d" % (" + ".join("%dx%d" % t.size for t in tele), len(out), tot / 1024, tot * 4 / 3 / 1024, sum(map(len, contorni.values()))))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    freddo(img)
    foglio(out, tele, contorni)


def freddo(img):
    """Quanto si distinguono i tre stati del freddo senza colori: differenza media in grigio (0-255) dentro la sagoma."""
    riga = []
    for n in sorted(k[:-2] for k in img if k.endswith("-0") and k.startswith(("spalle-", "piedi-"))):
        g = [img["%s-%d" % (n, i)].convert("L").resize((60, 40), Image.BOX) for i in range(3)]
        a = img[n + "-0"].getchannel("A").resize((60, 40), Image.BOX)
        dentro = [i for i, v in enumerate(a.get_flattened_data()) if v > 200]
        d = [sum(abs(g[i].get_flattened_data()[k] - g[j].get_flattened_data()[k]) for k in dentro) / len(dentro) for i, j in ((0, 1), (1, 2), (0, 2))]
        riga.append("%s %.0f/%.0f/%.0f" % (n, *d))
    print("  freddo in grigio (0-1/1-2/0-2): " + ", ".join(riga))


def foglio(out, tele, contorni):
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        if nome.startswith("fondo-"):
            continue
        s = out[nome]
        if x + max(s["w"], 90) > W:
            x, y, alta = 8, y + alta + 20, 0
        lay.append((nome, s, x, y))
        x += max(s["w"], 90) + 12
        alta = max(alta, s["h"])
    fg = Image.new("RGBA", (W, y + alta + 24), (60, 90, 148, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, x, y in lay:
        fg.alpha_composite(tele[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"])), (x, y))
        ax, ay = x + s["ancoraX"], y + s["ancoraY"]
        c = contorni.get(nome[:-2]) if nome.endswith("-0") else None
        if c:
            d.line([(ax + p[0] * 2, ay + p[1] * 2) for p in c + c[:1]], fill=(255, 255, 255, 255), width=2)
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 230, 0, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 230, 0, 255), width=2)
        d.text((x, y + s["h"] + 4), nome, fill=(255, 255, 255, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
