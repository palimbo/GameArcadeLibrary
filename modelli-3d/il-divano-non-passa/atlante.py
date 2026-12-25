# -*- coding: utf-8 -*-
"""
Il Divano non Passa - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow e numpy, non serve Blender):
    python3 atlante.py

Legge .prove/divano-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/divano-sprite/pacco/:
  - atlante.webp, atlante-1.webp, ...   gli sprite in pagine da al più 2048 x 2048 px;
  - luci.webp                           i veli di luce dei mobili (rosso = luce o ombra, verde = dose), più piccoli;
  - sprite.json                         sprite, luci, animazioni;
e in .prove/divano-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura del canvas (64 punti al
metro) e a quella dell'atlante; croce rossa = ancora, cerchietti = punti.
"""
import glob
import json
import math
import os
import re
import numpy as np
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "divano-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "90"))
Q_ALFA = int(os.environ.get("Q_ALFA", "95"))
Q_LUCI = int(os.environ.get("Q_LUCI", "70"))
RID_LUCI = 0.5                     # i veli sono sfumature larghe: basta metà risoluzione
P = 64


def lineare(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def media_e_veli(nome):
    """Dai quattro render col sole da +X, -X, +Y, -Y: la media (senza verso) e i veli «luce da +X» e «luce da +Y»."""
    a = {v: np.asarray(Image.open(os.path.join(GREZZI, "%s@%s.png" % (nome, v))).convert("RGBA")).astype(np.float64) / 255 for v in ("xp", "xm", "yp", "ym")}
    lin = {v: lineare(q[..., :3]) for v, q in a.items()}
    alfa = a["xp"][..., 3]
    m = sum(lin.values()) / 4
    base = Image.fromarray(np.dstack([srgb(m) * 255, alfa * 255]).round().astype(np.uint8), "RGBA")
    pesi = np.array([0.2126, 0.7152, 0.0722])
    veli = {}
    for asse in "xy":
        d = (lin[asse + "p"] - lin[asse + "m"]) / 2
        # luminanza, ma misurata dove il colore è forte: sul rosso il verde e il blu dicono poco
        forte = m / np.maximum(m.sum(-1, keepdims=True), 1e-4)
        b, t = srgb((m * forte).sum(-1)), srgb(((m + d) * forte).sum(-1))
        # alfa = quanto si scurisce o schiarisce rispetto al colore di base; verde = quanto del velo serve se è luce
        # (sui colori scuri il bianco va dosato piano, altrimenti li ingrigisce). Così il gioco può rovesciare il velo.
        k = np.clip(abs(t - b) / np.maximum(b, 0.12), 0, 0.7) * (alfa > 0.5)
        s = (max(1, round(k.shape[1] * RID_LUCI)), max(1, round(k.shape[0] * RID_LUCI)))
        rid = lambda q: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).round().astype(np.uint8)).resize(s, Image.LANCZOS)).astype(int)
        netto = rid(k * (t > b)) - rid(k * (t <= b))
        dose = rid(np.minimum(0.75, 0.6 * b / np.maximum(1 - b, 0.05)))
        rosso = np.where(netto > 0, 255, 0)
        veli[asse] = Image.fromarray(np.dstack([rosso, dose, rosso, abs(netto)]).astype(np.uint8), "RGBA")
    return base, veli


def bordo_netto(img, m):
    """Taglia lo sprite sul poligono di collisione (più 1,8 cm) e ripassa il contorno scuro proprio lì: fra
    disegno e collisione non resta che lo spessore del filo, anche agli spigoli che la sagoma smussa."""
    q, u = 4, m["u"]
    f = Image.new("L", (img.width * q, img.height * q), 0)
    poli = [(x * u * q + m["ancora"][0] * q, m["ancora"][1] * q - y * u * q) for x, y in m["sagoma"]]
    d = ImageDraw.Draw(f)
    largo = 2 * 0.018 * u * q
    d.polygon(poli, fill=255)
    linea = Image.new("L", f.size, 0)
    dl = ImageDraw.Draw(linea)
    for i, a in enumerate(poli):
        b = poli[(i + 1) % len(poli)]
        for dd in (d, dl):
            dd.line([a, b], fill=255, width=round(largo))
            dd.ellipse([a[0] - largo / 2, a[1] - largo / 2, a[0] + largo / 2, a[1] + largo / 2], fill=255)
    linea = np.asarray(linea).copy()
    dentro = Image.new("L", f.size, 0)
    ImageDraw.Draw(dentro).polygon(poli, fill=255)
    linea[np.asarray(dentro) > 0] = 0                        # il filo sta tutto fuori dalla collisione
    linea = np.asarray(Image.fromarray(linea).resize(img.size, Image.BOX)).astype(float) / 255
    taglio = np.asarray(f.resize(img.size, Image.BOX)).astype(float) / 255
    a = np.asarray(img).astype(float)
    a[..., :3] = a[..., :3] * (1 - linea[..., None]) + np.array([42, 35, 32]) * linea[..., None]
    a[..., 3] = np.maximum(a[..., 3] * taglio, linea * 255)
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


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
    """Scaffali in pagine di al più LATO x LATO px."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, -voci[n].width, n))
    scaffali, pagine, pos = [], [], {}
    for n in ordine:
        im = voci[n]
        sc = next((s for s in scaffali if s[3] + im.width <= LATO and im.height <= s[2]), None)
        if sc is None:
            pg = next((k for k, p in enumerate(pagine) if p[1] + SPAZIO + im.height <= LATO), None)
            if pg is None:
                pagine.append([0, -SPAZIO])
                pg = len(pagine) - 1
            sc = [pg, pagine[pg][1] + SPAZIO, im.height, 0]
            pagine[pg][1] = sc[1] + im.height
            scaffali.append(sc)
        pos[n] = (sc[0], sc[3], sc[1])
        sc[3] += im.width + SPAZIO
        pagine[sc[0]][0] = max(pagine[sc[0]][0], min(LATO, sc[3]))
    return pos, pagine


def tele(img, pos, pagine):
    out = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for w, h in pagine]
    for n, im in img.items():
        pg, x, y = pos[n]
        out[pg].paste(im, (x, y))
    return out


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json"))):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    img, info, veli, luci, avvisi = {}, {}, {}, {}, []
    for nome, m in sorted(meta.items()):
        if m.get("luci"):
            g, vv = media_e_veli(nome)
            if m.get("sagoma"):
                g = bordo_netto(g, m)
            for asse, v in vv.items():
                box = v.getchannel("A").point(lambda q: 255 if q > 2 else 0).getbbox() or (0, 0, 2, 2)
                veli[nome + "/" + asse] = v.crop(box)
                luci[nome + "/" + asse] = {"ancoraX": round(m["ancora"][0] * v.width / g.width - box[0], 1), "ancoraY": round(m["ancora"][1] * v.height / g.height - box[1], 1), "u": round(m["u"] * v.width / g.width, 2)}
        else:
            g = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("pieno"):
            # un orlo di 4 px che continua dal lato opposto: né il WebP né il ridimensionamento sporcano la giunta
            anc = [0, 0]
            t = Image.new("RGBA", (g.width + 8, g.height + 8))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    t.paste(g, (4 + dx * g.width, 4 + dy * g.height))
            g = t
        else:
            if tocca_bordo(g):
                avvisi.append(nome)
            g, anc = ritaglia(g, m["ancora"])
        v = {"ancoraX": anc[0], "ancoraY": anc[1], "u": round(m["u"], 3)}
        for k in ("punti", "misura"):
            if m.get(k) is not None:
                v[k] = m[k]
        img[nome], info[nome] = g, v
    pos, pagine = impila(img)
    out, atlanti = {}, []
    for n in sorted(img):
        pg, x, y = pos[n]
        out[n] = {"x": x, "y": y, "w": img[n].width, "h": img[n].height, **({"a": pg} if pg else {}), **info[n]}
        if "misura" in info[n]:
            out[n].update(x=x + 4, y=y + 4, w=img[n].width - 8, h=img[n].height - 8)
    for pg, t in enumerate(tele(img, pos, pagine)):
        t.save(os.path.join(PACCO, "atlante.webp" if pg == 0 else "atlante-%d.webp" % pg), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
        atlanti.append({"w": t.width, "h": t.height})
    pos, pagine = impila(veli)
    if len(pagine) > 1:
        raise SystemExit("i veli di luce non stanno in una pagina")
    for n in luci:
        luci[n] = {"x": pos[n][1], "y": pos[n][2], "w": veli[n].width, "h": veli[n].height, **luci[n]}
    t = tele(veli, pos, pagine)[0]
    t.save(os.path.join(PACCO, "luci.webp"), "WEBP", quality=Q_LUCI, alpha_quality=Q_LUCI, method=6)
    anim = {}
    for n in sorted(out, key=lambda n: [int(q) if q.isdigit() else q for q in re.split(r"(\d+)", n)]):
        q = re.match(r"(.*\D)-(\d+)$", n)
        if q:
            anim.setdefault(q.group(1), []).append(n)
    json.dump({"atlanti": atlanti, "paginaLuci": {"w": t.width, "h": t.height}, "sprite": out, "luci": luci, "animazioni": anim},
              open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-40s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, luci %dx%d, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (
        " + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), t.width, t.height, len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    foglio(out, len(atlanti))


def foglio(out, n):
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA") for a in range(n)]
    W = 1900
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = P / s["u"]
        w = max(s["w"] * k + s["w"] + 6, 90)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, x, y))
        x += int(w) + 14
        alta = max(alta, s["h"], int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (239, 230, 210, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, x, y in lay:
        im = atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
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
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(40, 30, 30, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
