# -*- coding: utf-8 -*-
"""
Polpo Ventosa - impacchetta gli sprite e le pareti renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/polpo-sprite/grezzi/ (PNG + meta.json) e scrive in .prove/polpo-sprite/pacco/:
  - atlante.webp          tutti gli sprite in una sola immagine (2 px per 1 px del canvas);
  - tessera-<nome>.webp   le tessere delle pareti, senza il bordo di servizio del render;
  - fascia-<nome>.webp    i passaggi fra una zona e l'altra (sfondo trasparente);
  - cielo-<v|o>.webp      il cielo della cima (verticale e orizzontale);
  - sprite.json           nome -> {x, y, w, h, ancoraX, ancoraY, punti}, animazioni, pareti;
e in .prove/polpo-sprite/ il foglio di controllo (foglio.png) e la prova delle giunte
(giunte.png: ogni tessera ripetuta tre volte in verticale e due in orizzontale).

Le ombre sul muro (shadow catcher) sono pixel neri semitrasparenti: qui si tolgono
quelli quasi invisibili (il «velo» di luce ambiente che farebbe sprite enormi) e si
schiariscono un po' le altre (OMBRA, 0,8).
"""
import json
import os
import re
from PIL import Image, ImageChops, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "polpo-sprite")
GREZZI = os.path.join(BASE, "grezzi")
PACCO = os.path.join(BASE, "pacco")
LARGHEZZA = 1024          # larghezza massima dell'atlante
SPAZIO = 2                # pixel trasparenti fra uno sprite e l'altro
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "88"))
Q_TESSERE = int(os.environ.get("Q_TESSERE", "82"))
Q_CIELO = int(os.environ.get("Q_CIELO", "80"))
OMBRA = float(os.environ.get("OMBRA", "0.8"))
DENSITA = 2


def pulisci_ombra(img, soglia=14):
    """Pixel d'ombra (quasi neri): alfa' = (alfa - soglia) * OMBRA; gli altri restano."""
    r, g, b, a = img.split()
    scuro = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v < 10 else 0)
    k = 255.0 / (255 - soglia)
    a2 = a.point(lambda v: 0 if v <= soglia else round((v - soglia) * k * OMBRA))
    return Image.merge("RGBA", (r, g, b, Image.composite(a2, a, scuro)))


def ritaglia(img, ancora, punti):
    box = img.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    sp = lambda p: [round(p[0] - x0, 1), round(p[1] - y0, 1)]
    return img.crop((x0, y0, x1, y1)), sp(ancora), {k: sp(p) for k, p in (punti or {}).items()}


def impila(voci):
    """Scaffali: sprite ordinati per altezza, riempiti da sinistra a destra."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, n))
    x = y = alto = 0
    pos = {}
    larg = 0
    for n in ordine:
        im = voci[n]
        if x + im.width > LARGHEZZA:
            x, y, alto = 0, y + alto + SPAZIO, 0
        pos[n] = (x, y)
        x += im.width + SPAZIO
        alto = max(alto, im.height)
        larg = max(larg, x)
    return pos, min(LARGHEZZA, larg), y + alto


def chiave_fot(s):
    m = re.match(r"(.*)-(\d+)$", s)
    return (m.group(1), int(m.group(2))) if m else (s, 0)


def principale():
    meta = json.load(open(os.path.join(GREZZI, "meta.json")))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    sprite, info, pareti = {}, {}, {}
    avvisi = []
    for nome in sorted(meta):
        m = meta[nome]
        img = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("tessera") or m.get("cielo"):
            b = m.get("bordo", 0)
            if b:
                img = img.crop((b, b, img.width - b, img.height - b))
            if m.get("fascia") or nome == "tessera-montante":
                img = pulisci_ombra(img)
            pareti[nome] = (img, m)
            continue
        a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        if a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height:
            avvisi.append(nome)
        img = pulisci_ombra(img)
        img, anc, punti = ritaglia(img, m["ancora"], m.get("punti"))
        sprite[nome] = img
        info[nome] = (anc, punti)
    pos, W, H = impila(sprite)
    atl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out = {}
    for n, im in sprite.items():
        atl.paste(im, pos[n])
        anc, punti = info[n]
        voce = {"x": pos[n][0], "y": pos[n][1], "w": im.width, "h": im.height,
                "ancoraX": anc[0], "ancoraY": anc[1]}
        if punti:
            voce["punti"] = punti
        out[n] = voce
    # fotogrammi: «gabbiano-volo-1» -> animazione «gabbiano-volo»
    anim = {}
    for n in sorted(out, key=chiave_fot):
        if re.search(r"-\d+$", n):
            anim.setdefault(chiave_fot(n)[0], []).append(n)
    atl.save(os.path.join(PACCO, "atlante.webp"), "WEBP", quality=Q_ATLANTE, alpha_quality=100, method=6)
    atl.save(os.path.join(BASE, "atlante.png"))
    tess, fasce, cieli = {}, {}, {}
    for n, (img, m) in sorted(pareti.items()):
        trasparente = m.get("fascia") or n == "tessera-montante"
        q = Q_CIELO if m.get("cielo") else Q_TESSERE
        if trasparente:
            img.save(os.path.join(PACCO, n + ".webp"), "WEBP", quality=q, alpha_quality=90, method=6)
        else:
            img.convert("RGB").save(os.path.join(PACCO, n + ".webp"), "WEBP", quality=q, method=6)
        v = {"w": img.width, "h": img.height, "canvas": [img.width / DENSITA, img.height / DENSITA],
             "unita": m["unita"]}
        if m.get("fascia"):
            # giunta: dove finisce la zona di sotto e comincia quella di sopra (px del canvas dall'alto)
            v["giunta"] = round((m["unita"][1] + m["z0"]) * img.height / m["unita"][1] / DENSITA, 1)
            fasce[n[len("fascia-"):]] = v
        elif m.get("cielo"):
            v["orizzonte"] = round(m["ancora"][1] / DENSITA, 1)
            cieli[n[len("cielo-"):]] = v
        else:
            tess[n[len("tessera-"):]] = v
    dati = {"densita": DENSITA, "atlante": {"w": W, "h": H}, "sprite": out, "animazioni": anim,
            "tessere": tess, "fasce": fasce, "cielo": cieli}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO))}
    for f, b in pesi.items():
        print("  %-26s %7.1f kB" % (f, b / 1024))
    print("atlante %dx%d, %d sprite, %d tessere, %d fasce, %d cieli, totale %.1f kB (base64 ~%.1f kB)" % (
        W, H, len(out), len(tess), len(fasce), len(cieli), sum(pesi.values()) / 1024,
        sum(pesi.values()) * 4 / 3 / 1024))
    if avvisi:
        print("ATTENZIONE, sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio(atl, out, anim)
    giunte()


def apri(nome):
    return Image.open(os.path.join(PACCO, nome + ".webp")).convert("RGBA")


def parete(nome, w, h):
    """Un pezzo di parete w x h (px del canvas) fatto ripetendo la tessera ridotta."""
    t = apri("tessera-" + nome)
    t = t.resize((t.width // DENSITA, t.height // DENSITA), Image.LANCZOS)
    out = Image.new("RGBA", (w, h))
    for y in range(0, h, t.height):
        for x in range(0, w, t.width):
            out.paste(t, (x, y))
    return out


def foglio(atl, out, anim):
    """Ogni sprite alla misura del canvas (metà dell'atlante) sopra una parete, con
    l'ancora (croce rossa) e i punti (cerchietti); accanto la misura dell'atlante."""
    righe = list(anim.items()) + [(n, [n]) for n in sorted(out) if not re.search(r"-\d+$", n)]
    larg = 1500
    lay, y = [], 10
    for nome, fot in righe:
        # le righe lunghe (12 fotogrammi) si spezzano per stare nel foglio
        hh = max(out[f]["h"] for f in fot) // DENSITA
        lay.append((nome, fot, y, hh))
        y += max(hh * 2, 30) + 14
    H = y + 10
    fondi = ["mattoni", "piastrelle", "vetro", "tegole"]
    fg = Image.new("RGBA", (larg, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(fg)
    for k, (nome, fot, y0, hh) in enumerate(lay):
        sfondo = parete(fondi[k % len(fondi)], larg - 130, max(hh * 2, 30) + 10)
        fg.alpha_composite(sfondo, (130, y0 - 5))
        d.text((4, y0), nome, fill=(255, 244, 224, 255))
        x = 140
        for f in fot:      # misura del canvas
            s = out[f]
            im = atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
            small = im.resize((max(1, round(s["w"] / DENSITA)), max(1, round(s["h"] / DENSITA))), Image.LANCZOS)
            fg.alpha_composite(small, (x, y0))
            ax, ay = x + s["ancoraX"] / DENSITA, y0 + s["ancoraY"] / DENSITA
            d.line([(ax - 3, ay), (ax + 3, ay)], fill=(255, 0, 0, 255))
            d.line([(ax, ay - 3), (ax, ay + 3)], fill=(255, 0, 0, 255))
            for p in s.get("punti", {}).values():
                px, py = x + p[0] / DENSITA, y0 + p[1] / DENSITA
                d.ellipse([px - 2, py - 2, px + 2, py + 2], outline=(0, 255, 255, 255))
            x += small.width + 6
        x += 12
        for f in fot:      # misura dell'atlante
            s = out[f]
            im = atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
            if x + im.width > larg:
                break
            fg.alpha_composite(im, (x, y0))
            x += im.width + 6
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


def giunte():
    """Prova delle giunte, alla misura del canvas: ogni tessera 2 x 3 volte, il montante
    4 volte, e una colonna verticale del gioco intero (vetro, piastrelle, mattoni, tegole,
    cielo) con le fasce sui passaggi."""
    nomi = ["vetro", "piastrelle", "mattoni", "tegole"]
    cols = []
    for n in nomi:
        t = apri("tessera-" + n)
        t = t.resize((t.width // DENSITA, t.height // DENSITA), Image.LANCZOS)
        col = Image.new("RGBA", (t.width * 2, t.height * 3))
        for j in range(3):
            for i in range(2):
                col.paste(t, (i * t.width, j * t.height))
        cols.append(col)
    m = apri("tessera-montante")
    m = m.resize((m.width // DENSITA, m.height // DENSITA), Image.LANCZOS)
    # colonna del gioco: dal basso, 1 tessera per zona e la fascia sul passaggio
    zone = [("vetro", "acquario"), ("piastrelle", "cornicione"), ("mattoni", "grondaia"), ("tegole", "colmo")]
    pezzi = []
    for z, f in zone:
        pezzi.append(("t", z))
        pezzi.append(("f", f))
    cv = apri("cielo-v")
    cv = cv.resize((cv.width // DENSITA, cv.height // DENSITA), Image.LANCZOS)
    alt = 0
    imgs = []
    for tipo, n in pezzi:
        im = apri(("tessera-" if tipo == "t" else "fascia-") + n)
        im = im.resize((im.width // DENSITA, im.height // DENSITA), Image.LANCZOS)
        imgs.append((tipo, n, im))
        if tipo == "t":
            alt += im.height
    alt += cv.height // 2
    colonna = Image.new("RGBA", (360, alt), (0, 0, 0, 255))
    y = alt
    giunte_y = []
    for tipo, n, im in imgs:
        if tipo == "t":
            y -= im.height
            colonna.alpha_composite(im, (0, y))
        else:
            giunte_y.append((y, n, im))
    # cielo sopra l'ultima tessera (sotto il colmo), poi le fasce sopra tutto
    colonna.alpha_composite(cv.crop((0, 0, 360, cv.height // 2)), (0, 0))
    for yg, n, im in giunte_y:
        info = json.load(open(os.path.join(PACCO, "sprite.json")))["fasce"][n]
        colonna.alpha_composite(im, (0, round(yg - info["giunta"])))
    for yy in range(alt - 640, alt, 160):        # montanti ai lati del vetro
        colonna.alpha_composite(m, (0 - m.width // 2 + 8, yy))
        colonna.alpha_composite(m.transpose(Image.FLIP_LEFT_RIGHT), (360 - m.width // 2 - 8, yy))
    W = sum(c.width + 16 for c in cols) + m.width + 30 + 360 + 10
    H = max(max(c.height for c in cols), colonna.height // 2)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    x = 0
    for c in cols:
        fg.alpha_composite(c, (x, 0))
        x += c.width + 16
    for j in range(4):
        fg.alpha_composite(m, (x, j * m.height))
    x += m.width + 30
    fg.alpha_composite(colonna.resize((180, colonna.height // 2), Image.LANCZOS), (x, 0))
    fg.convert("RGB").save(os.path.join(BASE, "giunte.png"))


if __name__ == "__main__":
    principale()
