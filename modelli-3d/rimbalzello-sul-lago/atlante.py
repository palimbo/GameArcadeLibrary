# -*- coding: utf-8 -*-
"""
Rimbalzello sul Lago - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/rimbalzello-sprite/grezzi/ (PNG + meta.json) e scrive in
.prove/rimbalzello-sprite/pacco/:
  - atlante.webp     tutti gli sprite in una sola immagine (al doppio: 2 px dell'atlante
                     per 1 px del canvas);
  - sfondo-<lago>-<v|o>.webp   gli sfondi senza acqua (trasparenti sotto la riva);
  - sprite.json      nome -> {x, y, w, h, ancoraX, ancoraY}, fotogrammi e sfondi;
e in .prove/rimbalzello-sprite/foglio.png il foglio di controllo.
"""
import json
import os
import re
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "rimbalzello-sprite")
GREZZI = os.path.join(BASE, "grezzi")
PACCO = os.path.join(BASE, "pacco")
LARGHEZZA = 1024          # larghezza massima dell'atlante
SPAZIO = 2                # pixel trasparenti fra uno sprite e l'altro
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "92"))
Q_SFONDI = int(os.environ.get("Q_SFONDI", "88"))
DENSITA = 2


def ritaglia(img, ancora, punti):
    a = img.getchannel("A").point(lambda v: 255 if v > 3 else 0)
    box = a.getbbox()
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    tagliato = box[0] == 0 or box[1] == 0 or box[2] == img.width or box[3] == img.height
    sp = lambda p: [round(p[0] - x0, 1), round(p[1] - y0, 1)]
    return img.crop((x0, y0, x1, y1)), sp(ancora), {k: sp(p) for k, p in (punti or {}).items()}, tagliato


def impila(voci):
    """Scaffali: sprite ordinati per altezza, riempiti da sinistra a destra."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, n))
    x = y = alto = 0
    pos = {}
    larg = min(LARGHEZZA, max(i.width for i in voci.values()) + SPAZIO)
    for n in ordine:
        im = voci[n]
        if x + im.width > LARGHEZZA:
            x, y, alto = 0, y + alto + SPAZIO, 0
        pos[n] = (x, y)
        x += im.width + SPAZIO
        alto = max(alto, im.height)
        larg = max(larg, x)
    return pos, min(LARGHEZZA, larg), y + alto


def principale():
    meta = json.load(open(os.path.join(GREZZI, "meta.json")))
    os.makedirs(PACCO, exist_ok=True)
    sprite, info, sfondi = {}, {}, {}
    avvisi = []
    for nome in sorted(meta):
        m = meta[nome]
        img = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        r = m.get("riduci", 1)
        anc = m["ancora"]
        punti = m.get("punti", {})
        if nome.startswith("sfondo-"):
            # niente ritaglio ai lati: si taglia solo sotto, dove finisce la riva
            box = img.getchannel("A").getbbox()
            img = img.crop((0, 0, img.width, box[3]))
            sfondi[nome] = (img, anc)
            continue
        a = img.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
        if (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height) and nome != "pontile":
            avvisi.append(nome)
        if r > 1:
            img = img.resize((round(img.width / r), round(img.height / r)), Image.LANCZOS)
            anc = [anc[0] / r, anc[1] / r]
            punti = {k: [p[0] / r, p[1] / r] for k, p in punti.items()}
        img, anc, punti, tagliato = ritaglia(img, anc, punti)
        sprite[nome] = img
        info[nome] = (anc, punti, m.get("schermo"))
    pos, W, H = impila(sprite)
    atl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out = {}
    for n, im in sprite.items():
        atl.paste(im, pos[n])
        anc, punti, schermo = info[n]
        voce = {"x": pos[n][0], "y": pos[n][1], "w": im.width, "h": im.height,
                "ancoraX": anc[0], "ancoraY": anc[1]}
        if punti:
            voce["punti"] = punti
        if schermo:   # posizione dell'ancora sul canvas verticale (pixel del canvas)
            voce["schermo"] = [round(schermo[0] / DENSITA, 1), round(schermo[1] / DENSITA, 1)]
        out[n] = voce
    # fotogrammi: «sasso-liscio-3» -> animazione «sasso-liscio»
    anim = {}
    for n in sorted(out, key=lambda s: (re.sub(r"-\d+$", "", s), int(re.findall(r"\d+$", s)[0]) if re.search(r"-\d+$", s) else 0)):
        mm = re.match(r"(.*)-(\d+)$", n)
        if mm:
            anim.setdefault(mm.group(1), []).append(n)
    p_atl = os.path.join(PACCO, "atlante.webp")
    atl.save(p_atl, "WEBP", quality=Q_ATLANTE, alpha_quality=100, method=6)
    atl.save(os.path.join(BASE, "atlante.png"))
    sf = {}
    for n, (img, anc) in sorted(sfondi.items()):
        p = os.path.join(PACCO, n + ".webp")
        img.save(p, "WEBP", quality=Q_SFONDI, alpha_quality=90, method=6)
        lago, verso = n.split("-")[1:]
        sf[n[len("sfondo-"):]] = {"lago": lago, "verso": "verticale" if verso == "v" else "orizzontale",
                                  "w": img.width, "h": img.height,
                                  "orizzonte": round(anc[1], 1),
                                  "canvas": [img.width // DENSITA, (1280 if verso == "v" else 720) // DENSITA]}
    dati = {"densita": DENSITA, "atlante": {"w": W, "h": H}, "sprite": out,
            "animazioni": anim, "sfondi": sf}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO))}
    for f, b in pesi.items():
        print("  %-24s %7.1f kB" % (f, b / 1024))
    print("atlante %dx%d, %d sprite, %d sfondi, totale %.1f kB (base64 ~%.1f kB)" % (
        W, H, len(out), len(sf), sum(pesi.values()) / 1024, sum(pesi.values()) * 4 / 3 / 1024))
    if avvisi:
        print("ATTENZIONE, sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio(atl, out, anim, sfondi)


def foglio(atl, out, anim, sfondi):
    """Foglio di controllo: ogni sprite alla misura del canvas (metà dell'atlante) su
    un fondo d'acqua, con l'ancora (croce rossa); accanto il pontile e gli sfondi."""
    righe = []
    for nome, fot in anim.items():
        righe.append((nome, fot))
    for n in sorted(out):
        if not re.search(r"-\d+$", n):
            righe.append((n, [n]))
    larg, y = 980, 10
    lay = []
    for nome, fot in righe:
        if nome == "pontile":
            continue
        hh = max(out[f]["h"] for f in fot) // DENSITA
        lay.append((nome, fot, y, hh))
        y += max(hh * 2, 30) + 16
    sf_h = sum(img.height // DENSITA + 8 for n, (img, _) in sfondi.items() if n.endswith("-o")) + 10
    H = max(y, out["pontile"]["h"] // DENSITA + 40) + sf_h + 20
    W = larg + out["pontile"]["w"] // DENSITA + 30
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(fg)
    for yy in range(H):        # acqua: turchese vicino, blu notte al largo
        t = yy / H
        c = tuple(round(a + (b - a) * t) for a, b in zip((0x2E, 0xC4, 0xB6), (0x1F, 0x3A, 0x5F)))
        d.line([(0, yy), (W, yy)], fill=c + (255,))
    for nome, fot, y0, hh in lay:
        d.text((6, y0), nome, fill=(255, 244, 224, 255))
        x = 150
        for f in fot:      # misura del canvas
            s = out[f]
            im = atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
            small = im.resize((max(1, s["w"] // DENSITA), max(1, s["h"] // DENSITA)), Image.LANCZOS)
            fg.alpha_composite(small, (x, y0))
            ax, ay = x + s["ancoraX"] / DENSITA, y0 + s["ancoraY"] / DENSITA
            d.line([(ax - 3, ay), (ax + 3, ay)], fill=(255, 0, 0, 255))
            d.line([(ax, ay - 3), (ax, ay + 3)], fill=(255, 0, 0, 255))
            x += small.width + 6
        x += 12
        for f in fot:      # misura dell'atlante (schermi nitidi)
            s = out[f]
            im = atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
            if x + im.width > larg:
                break
            fg.alpha_composite(im, (x, y0))
            x += im.width + 6
    s = out["pontile"]
    im = atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
    im = im.resize((s["w"] // DENSITA, s["h"] // DENSITA), Image.LANCZOS)
    px, py = larg + 10, 20
    fg.alpha_composite(im, (px, py))
    for k, p in s.get("punti", {}).items():
        d.ellipse([px + p[0] / 2 - 3, py + p[1] / 2 - 3, px + p[0] / 2 + 3, py + p[1] / 2 + 3], outline=(255, 0, 0, 255))
    yy = max(y, im.height + 40)
    for n, (img, anc) in sorted(sfondi.items()):
        small = img.resize((img.width // DENSITA, img.height // DENSITA), Image.LANCZOS)
        if n.endswith("-o"):
            fg.alpha_composite(small, (10, yy))
            d.line([(10, yy + anc[1] / 2), (10 + small.width, yy + anc[1] / 2)], fill=(255, 0, 0, 255))
            yy += small.height + 8
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))
    # sfondi verticali a parte, affiancati
    vert = [(n, img, anc) for n, (img, anc) in sorted(sfondi.items()) if n.endswith("-v")]
    if vert:
        w = sum(img.width // 2 + 10 for _, img, _ in vert)
        h = max(img.height // 2 for _, img, _ in vert) + 10
        sv = Image.new("RGBA", (w, h), (0x1F, 0x3A, 0x5F, 255))
        x = 0
        for n, img, anc in vert:
            small = img.resize((img.width // 2, img.height // 2), Image.LANCZOS)
            sv.alpha_composite(small, (x, 0))
            ImageDraw.Draw(sv).line([(x, anc[1] / 2), (x + small.width, anc[1] / 2)], fill=(255, 0, 0, 255))
            x += small.width + 10
        sv.convert("RGB").save(os.path.join(BASE, "sfondi-verticali.png"))


if __name__ == "__main__":
    principale()
