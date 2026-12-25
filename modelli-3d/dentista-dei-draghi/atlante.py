# -*- coding: utf-8 -*-
"""
Il Dentista dei Draghi - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/dentdrago-sprite/grezzi/ (PNG + meta-*.json) e scrive in .prove/dentdrago-sprite/pacco/:
  - atlante.webp, atlante-1.webp, ...   gli sprite in pagine da al più 2048 x 2048 px;
  - fondo-v.webp, fondo-o.webp          la caverna dietro al muso;
  - sprite.json                         sprite, animazioni, draghi (i sei pazienti), quadri (i due formati);
e in .prove/dentdrago-sprite/ il foglio di controllo foglio.png: ogni sprite alla misura del canvas
verticale e a quella dell'atlante; croce rossa = ancora, cerchietti = punti.
"""
import glob
import json
import math
import os
import re
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "dentdrago-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LATO = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "82"))
Q_ALFA = int(os.environ.get("Q_ALFA", "88"))
Q_FONDI = int(os.environ.get("Q_FONDI", "72"))

# ---------------------------------------------------------------------------
# DISPOSIZIONE NEI DUE FORMATI. Unità del modello, x dal centro del muso, y IN SU.
# P = punti per unità; cx = x del canvas del centro del muso; base = y del canvas della quota 0.
# su, giu = quota delle gengive a bocca aperta; arcoSu, arcoGiu = quanto calano / salgono agli angoli;
# A = mezza larghezza della bocca. pose: di quanto si spostano cranio e mento (in su) rispetto ad «aperta».
# ---------------------------------------------------------------------------
POSE_V = {"aperta": (0, 0), "sbadiglio": (0.5, -0.75), "trema": (-0.15, 0.55), "socchiusa": (-0.7, 2.6), "chiusa": (-2.0, 5.35), "sorriso": (-1.0, 2.9)}
POSE_O = {"aperta": (0, 0), "sbadiglio": (0.35, -0.55), "trema": (-0.12, 0.45), "socchiusa": (-0.45, 1.7), "chiusa": (-1.1, 4.15), "sorriso": (-0.4, 1.3)}
QUADRI = {
    "v": dict(W=360, H=640, P=36, cx=180, base=626, su=10.45, giu=2.75, arcoSu=1.5, arcoGiu=2.3, A=3.9,
              occhio=[2.35, 14.5], narice=[1.62, 12.6], naso=[0, 13.0], strumento=[0, 70], pose=POSE_V, lingua=[1, 1], riccia=1.0,
              fila=[(-3.05, "molare"), (-1.92, "canino"), (-0.98, "incisivo"), (0, "incisivo"), (0.98, "incisivo"), (1.92, "canino"), (3.05, "molare")],
              fondo=[(-2.3, 2.55), (2.3, 2.55)], giudizio=(0, 2.75)),
    "o": dict(W=640, H=360, P=30, cx=292, base=370, su=8.2, giu=2.75, arcoSu=0.8, arcoGiu=1.2, A=7.6,
              occhio=[4.75, 10.85], narice=[1.75, 10.2], naso=[0, 10.6], strumento=[0, 60], pose=POSE_O, lingua=[1.45, 0.72], riccia=0.85, colonna=[604, 56],
              fila=[(-5.85, "molare"), (-4.35, "molare"), (-3.08, "canino"), (-2.03, "incisivo"), (-1.01, "incisivo"), (0, "incisivo"),
                    (1.01, "incisivo"), (2.03, "incisivo"), (3.08, "canino"), (4.35, "molare"), (5.85, "molare")],
              fondo=[(-3.6, 1.95), (3.6, 1.95)], giudizio=(0, 1.75)),
}


def denti(q):
    """Ancora (radice), inclinazione in gradi orari e specchio di ogni dente, a bocca aperta. Quelli di sopra
    si muovono col cranio, gli altri col mento: aggiungendo lo spostamento della posa restano piantati."""
    fuori = []
    for fila, z0, arco in (("sopra", q["su"], -q["arcoSu"]), ("sotto", q["giu"], q["arcoGiu"])):
        for i, (x, tipo) in enumerate(q["fila"]):
            pend = math.degrees(math.atan(2 * arco * x / q["A"] ** 2)) * 0.55
            y = z0 + arco * (x / q["A"]) ** 2 + (0.12 if fila == "sopra" else -0.12)
            fuori.append({"fila": fila, "i": i, "tipo": tipo, "x": x, "y": round(y, 3), "ang": round(-pend, 1), "flip": (x > 0) != (fila == "sopra"), "k": 1})
    for i, (x, dy) in enumerate(q["fondo"]):
        fuori.append({"fila": "fondo", "i": i, "tipo": "molare", "x": x, "y": round(q["giu"] + dy, 3), "ang": 0, "flip": x > 0, "k": 0.78})
    fuori.append({"fila": "giudizio", "i": 0, "tipo": "giudizio", "x": q["giudizio"][0], "y": round(q["giu"] + q["giudizio"][1], 3), "ang": 0, "flip": False, "k": 0.9})
    return fuori


# I sei pazienti: tre draghi veri e tre ricolorati nel canvas, senza peso in più. colori: tratti di tinta (gradi,
# oltre 360 si ricomincia da 0); fra i due capi tinta nuova, saturazione e luce (moltiplicate) cambiano in modo
# graduale, così fra pelle, ombre e ventre non nascono macchie.
PAZIENTI = {
    "verdone": {"nome": "Verdone", "base": "verdone"},
    "violetta": {"nome": "Violetta", "base": "violetta"},
    "tizzone": {"nome": "Nonno Tizzone", "base": "tizzone"},
    "glauco": {"nome": "Glauco", "base": "verdone", "colori": [[60, 46, 1.0, 1.05], [112, 48, 0.9, 1.05], [142, 187, 1.2, 1.0], [205, 190, 1.2, 1.0]]},
    "brina": {"nome": "Brina", "base": "violetta", "colori": [[200, 212, 0.9, 1.3], [272, 212, 0.9, 1.32], [304, 200, 0.5, 1.4], [345, 198, 0.5, 1.4]]},
    "basalto": {"nome": "Zio Basalto", "base": "tizzone", "colori": [[70, 45, 1.9, 1.05], [175, 45, 1.9, 1.05], [176, 225, 0.3, 0.95], [392, 228, 0.28, 0.98]]},
}
OCCHIO = {"verdone": 1.02, "violetta": 1.36, "tizzone": 0.95}


def ritaglia(img, ancora, box=None):
    box = box or img.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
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


def principale():
    meta = {}
    for f in sorted(glob.glob(os.path.join(GREZZI, "meta-*.json"))):
        meta.update(json.load(open(f)))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    grezzi = {n: Image.open(os.path.join(GREZZI, n + ".png")).convert("RGBA") for n in sorted(meta)}
    # lucido, tartaro e oro dello stesso dente: un ritaglio solo, grande quanto l'unione dei tre
    riquadri = {}
    for n, m in meta.items():
        if m.get("gruppo"):
            b = grezzi[n].getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
            r = riquadri.get(m["gruppo"])
            riquadri[m["gruppo"]] = b if r is None else (min(r[0], b[0]), min(r[1], b[1]), max(r[2], b[2]), max(r[3], b[3]))
    img, info, fondi, avvisi = {}, {}, {}, []
    for nome, g in grezzi.items():
        m = meta[nome]
        if m.get("fondo"):
            g.convert("RGB").save(os.path.join(PACCO, nome + ".webp"), "WEBP", quality=Q_FONDI, method=6)
            fondi[nome[6:]] = {"w": g.width, "h": g.height}
            continue
        if tocca_bordo(g):
            avvisi.append(nome)
        g, anc = ritaglia(g, m["ancora"], riquadri.get(m.get("gruppo")))
        v = {"ancoraX": anc[0], "ancoraY": anc[1], "u": m["u"]}
        for k in ("punti", "alto", "raggio", "lavora", "posti", "seduta"):
            if m.get(k) is not None:
                v[k] = m[k]
        img[nome], info[nome] = g, v
    pos, pagine = impila(img)
    tele = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for w, h in pagine]
    out = {}
    for n in sorted(img):
        pg, x, y = pos[n]
        tele[pg].paste(img[n], (x, y))
        v = {"x": x, "y": y, "w": img[n].width, "h": img[n].height}
        if pg:
            v["a"] = pg
        v.update(info[n])
        out[n] = v
    atlanti = []
    for pg, t in enumerate(tele):
        f = "atlante.webp" if pg == 0 else "atlante-%d.webp" % pg
        t.save(os.path.join(PACCO, f), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
        atlanti.append({"w": t.width, "h": t.height})
    anim = {}
    for n in sorted(out, key=lambda n: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", n)]):
        q = re.match(r"(.*\D)-(\d+)$", n)
        if q:
            anim.setdefault(q.group(1), []).append(n)
    quadri = {}
    for f, q in QUADRI.items():
        q = dict(q, denti=denti(q), pose={n: {"cranio": a, "mento": b} for n, (a, b) in q["pose"].items()})
        for k in ("fila", "fondo", "giudizio"):
            del q[k]
        quadri[f] = q
    draghi = {n: dict(p, occhio=OCCHIO[p["base"]], **({"oro": ["sopra", "canino", -1]} if p["base"] == "tizzone" else {})) for n, p in PAZIENTI.items()}
    dati = {"quadri": quadri, "draghi": draghi, "oggetti": [n[4:] for n in sorted(out) if n.startswith("ogg-")],
            "atlanti": atlanti, "fondi": fondi, "sprite": out, "animazioni": anim}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO)) if f.endswith(".webp")}
    for f, b in pesi.items():
        print("  %-40s %7.1f kB" % (f, b / 1024))
    tot = sum(pesi.values())
    print("atlanti %s, %d sprite, immagini %.1f kB (base64 ~%.1f kB)" % (
        " + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("sprite che toccano il bordo del render (tagliati, o tagliati apposta):", ", ".join(avvisi))
    foglio(out, len(atlanti))


def foglio(out, n):
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA") for a in range(n)]
    W = 2000
    lay, x, y, alta = [], 8, 8, 0
    for nome in sorted(out):
        s = out[nome]
        k = QUADRI["v"]["P"] / s["u"]
        g = 0.5 if s["w"] > 600 else 1
        w = max(s["w"] * k + s["w"] * g + 6, 100)
        if x + w > W:
            x, y, alta = 8, y + alta + 22, 0
        lay.append((nome, s, k, g, x, y))
        x += int(w) + 14
        alta = max(alta, int(s["h"] * g), int(s["h"] * k))
    fg = Image.new("RGBA", (W, y + alta + 24), (92, 82, 122, 255))
    d = ImageDraw.Draw(fg)
    for nome, s, k, g, x, y in lay:
        im = atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        pic = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        fg.alpha_composite(pic, (x, y))
        x2 = x + pic.width + 6
        im = im.resize((int(im.width * g), int(im.height * g)))
        fg.alpha_composite(im, (x2, y))
        ax, ay, u = x2 + s["ancoraX"] * g, y + s["ancoraY"] * g, s["u"] * g
        d.line([(ax - 6, ay), (ax + 6, ay)], fill=(255, 0, 80, 255), width=2)
        d.line([(ax, ay - 6), (ax, ay + 6)], fill=(255, 0, 80, 255), width=2)
        for q, p in s.get("punti", {}).items():
            px, py = ax + p[0] * u, ay + p[1] * u
            d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(255, 255, 0, 255), width=2)
        d.text((x, y + max(im.height, pic.height) + 4), nome, fill=(255, 255, 255, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
