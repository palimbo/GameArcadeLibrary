# -*- coding: utf-8 -*-
"""
Il Campanaro Matto - impacchetta gli sprite e gli sfondi renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/campanaro-sprite/grezzi/ (PNG + meta.json) e scrive in
.prove/campanaro-sprite/pacco/:
  - atlante.webp, atlante-1.webp, …   gli sprite in pagine da al più 2048 x 2048 px
                                      (2 px dell'immagine per 1 px del canvas);
  - sfondo-v.webp, sfondo-o.webp      il campanile con la piazza (720x1280 e 1280x720);
  - sprite.json                       sprite (nome -> x, y, w, h, ancoraX, ancoraY, a?, punti?),
                                      animazioni, campane, sfondi (con i punti in px del canvas);
e in .prove/campanaro-sprite/ i fogli di controllo:
  - foglio.png      ogni sprite alla misura del canvas su un pezzo di muro (croce rossa = ancora,
                    cerchietti azzurri = punti), e accanto alla misura dell'atlante;
  - prova-v.png, prova-o.png   una schermata di gioco ricomposta (a densità 2, come sul
                    telefono): sfondo, campane appese ai perni, corde, maniglie, Fra' Tobia
                    appeso, piccioni, note, ballerini, festoni, persiane.
"""
import json
import math
import os
import re
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "campanaro-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LARGHEZZA = ALTEZZA = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "90"))
Q_ALFA = int(os.environ.get("Q_ALFA", "90"))
Q_SFONDI = int(os.environ.get("Q_SFONDI", "90"))
DENSITA = 2
CAMPANE = [  # nome, altezza (unità), fascia, colore, ritardo (battiti) dalla scheda
    ("campanella", 0.6, "corallo", "#FF6F59", 0.25), ("mezzana", 0.9, "sole", "#FFC93C", 0.5),
    ("campana-grande", 1.2, "turchese", "#2EC4B6", 0.75), ("campanone", 1.6, "viola", "#6C4AB6", 1.0),
]
ANGOLI = [-35, -21, -7, 7, 21, 35]


def box_alfa(img, soglia=2):
    return img.getchannel("A").point(lambda v: 255 if v > soglia else 0).getbbox()


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def ritaglia(img, ancora, punti):
    box = box_alfa(img)
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    sp = lambda p: [round(p[0] - x0, 1), round(p[1] - y0, 1)]
    return img.crop((x0, y0, x1, y1)), sp(ancora), {k: sp(p) for k, p in (punti or {}).items()}


def impila(voci):
    """Scaffali in pagine di al più LARGHEZZA x ALTEZZA px (come Svita e Smonta)."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, -voci[n].width, n))
    scaffali, pagine, pos = [], [], {}
    for n in ordine:
        im = voci[n]
        sc = next((s for s in scaffali if s[3] + im.width <= LARGHEZZA and im.height <= s[2]), None)
        if sc is None:
            if not pagine or pagine[-1][1] + SPAZIO + im.height > ALTEZZA:
                pagine.append([0, -SPAZIO])
            pg = len(pagine) - 1
            sc = [pg, pagine[pg][1] + SPAZIO, im.height, 0]
            pagine[pg][1] = sc[1] + im.height
            scaffali.append(sc)
        pos[n] = (sc[0], sc[3], sc[1])
        sc[3] += im.width + SPAZIO
        pagine[sc[0]][0] = max(pagine[sc[0]][0], min(LARGHEZZA, sc[3]))
    return pos, pagine


def chiave_fot(s):
    m = re.match(r"(.*)-(\d+)$", s)
    return (m.group(1), int(m.group(2))) if m else (s, 0)


def principale():
    meta = json.load(open(os.path.join(GREZZI, "meta.json")))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    sprite, info, sfondi, avvisi = {}, {}, {}, []
    for nome in sorted(meta):
        m = meta[nome]
        img = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("sfondo"):
            sfondi[nome[len("sfondo-"):]] = (img, m)
            continue
        if m.get("tessera"):
            b = m["bordo"]
            img = img.crop((0, b, img.width, img.height - b))
            bx = box_alfa(img)
            img = img.crop((bx[0] - 1, 0, bx[2] + 1, img.height))
            sprite[nome] = img
            info[nome] = ([img.width / 2, 0.0], {})
            continue
        if not m.get("strato") and tocca_bordo(img):
            avvisi.append(nome)
        img, anc, punti = ritaglia(img, m["ancora"], m.get("punti"))
        sprite[nome] = img
        info[nome] = (anc, punti)
    pos, pagine = impila(sprite)
    tele = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for w, h in pagine]
    out = {}
    for n, im in sprite.items():
        pg, x, y = pos[n]
        tele[pg].paste(im, (x, y))
        anc, punti = info[n]
        voce = {"x": x, "y": y, "w": im.width, "h": im.height, "ancoraX": anc[0], "ancoraY": anc[1]}
        if pg:
            voce["a"] = pg
        if punti:
            voce["punti"] = punti
        out[n] = voce
    atlanti = []
    for pg, atl in enumerate(tele):
        nome = "atlante.webp" if pg == 0 else "atlante-%d.webp" % pg
        atl.save(os.path.join(PACCO, nome), "WEBP", quality=Q_ATLANTE, alpha_quality=Q_ALFA, method=6)
        atlanti.append({"w": atl.width, "h": atl.height})
    anim = {}
    for n in sorted(out, key=chiave_fot):
        if re.search(r"-\d+$", n):
            anim.setdefault(chiave_fot(n)[0], []).append(n)
    sf = {}
    for v, (img, m) in sorted(sfondi.items()):
        img.convert("RGB").save(os.path.join(PACCO, "sfondo-%s.webp" % v), "WEBP", quality=Q_SFONDI, method=6)
        sf[v] = {"w": img.width, "h": img.height, "canvas": [img.width // DENSITA, img.height // DENSITA],
                 "ppu": m["ppu"], "kTorre": m["kTorre"], "kBallerini": m["kBallerini"],
                 "punti": {k: [round(p[0] / DENSITA, 1), round(p[1] / DENSITA, 1)] for k, p in sorted(m["punti"].items())}}
    campane = {n: {"altezza": h, "fascia": f, "colore": c, "ritardo": r, "angoli": ANGOLI,
                   "oscilla": ["%s-%d" % (n, i) for i in range(6)], "ferma": n + "-ferma", "stonata": n + "-stonata",
                   "maniglia": "maniglia-" + f} for n, h, f, c, r in CAMPANE}
    dati = {"densita": DENSITA, "atlanti": atlanti, "sprite": out, "animazioni": anim, "campane": campane,
            "corda": {"passo": round(sprite["corda"].height / DENSITA, 2)}, "sfondi": sf}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO))}
    for f, b in pesi.items():
        print("  %-26s %7.1f kB" % (f, b / 1024))
    print("atlanti %s, %d sprite, totale %.1f kB (base64 ~%.1f kB)" % (
        " + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), sum(pesi.values()) / 1024,
        sum(pesi.values()) * 4 / 3 / 1024))
    if avvisi:
        print("ATTENZIONE, sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA")
           for a in range(len(atlanti))]
    foglio(atl, out, anim)
    for v in sf:
        prova(atl, dati, v)


# ---------------------------------------------------------------------------
def pezzo(atl, s):
    return atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))


def foglio(atl, out, anim):
    singoli = [n for n in sorted(out) if not re.search(r"-\d+$", n)]
    righe = list(anim.items()) + [(n, [n]) for n in singoli if not n.endswith(("-v", "-o"))]
    righe = [(a, b) for a, b in righe]
    larg = 1800
    lay, y = [], 10
    for nome, fot in righe:
        hh = max(out[f]["h"] for f in fot) // DENSITA
        lay.append((nome, fot, y, hh))
        y += max(hh * 2, 24) + 14
    fg = Image.new("RGBA", (larg, y + 10), (40, 38, 48, 255))
    d = ImageDraw.Draw(fg)
    for k, (nome, fot, y0, hh) in enumerate(lay):
        col = (216, 200, 176, 255) if k % 2 == 0 else (150, 140, 128, 255)    # muro chiaro / in ombra
        d.rectangle([150, y0 - 5, larg, y0 + max(hh * 2, 24) + 5], fill=col)
        d.text((4, y0), nome, fill=(255, 244, 224, 255))
        x = 160
        for f in fot:
            s = out[f]
            im = pezzo(atl, s)
            small = im.resize((max(1, round(s["w"] / DENSITA)), max(1, round(s["h"] / DENSITA))), Image.LANCZOS)
            fg.alpha_composite(small, (x, y0))
            ax, ay = x + s["ancoraX"] / DENSITA, y0 + s["ancoraY"] / DENSITA
            d.line([(ax - 3, ay), (ax + 3, ay)], fill=(255, 0, 0, 255))
            d.line([(ax, ay - 3), (ax, ay + 3)], fill=(255, 0, 0, 255))
            for p in s.get("punti", {}).values():
                px, py = x + p[0] / DENSITA, y0 + p[1] / DENSITA
                d.ellipse([px - 2, py - 2, px + 2, py + 2], outline=(0, 160, 255, 255))
            x += small.width + 6
        x += 14
        for f in fot:
            s = out[f]
            im = pezzo(atl, s)
            if x + im.width > larg:
                break
            fg.alpha_composite(im, (x, y0))
            x += im.width + 6
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


class Tela:
    """Ricompone una schermata a densità 2 (come la vede un telefono)."""
    def __init__(self, sfondo, atl, out):
        self.im = sfondo.convert("RGBA").copy()
        self.atl, self.out = atl, out
        self.d = ImageDraw.Draw(self.im)

    def spr(self, nome, x, y, k=1.0, flip=False, alfa=1.0):
        s = self.out[nome]
        im = pezzo(self.atl, s)
        if k != 1.0:
            im = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        ax = s["ancoraX"] * k
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
            ax = im.width - ax
        if alfa < 1:
            a = im.getchannel("A").point(lambda v: round(v * alfa))
            im.putalpha(a)
        lay = Image.new("RGBA", self.im.size)
        lay.paste(im, (round(x * DENSITA - ax), round(y * DENSITA - s["ancoraY"] * k)))
        self.im.alpha_composite(lay)

    def punto(self, nome, p, x, y, k=1.0):
        s = self.out[nome]
        q = s["punti"][p]
        return x + (q[0] - s["ancoraX"]) / DENSITA * k, y + (q[1] - s["ancoraY"]) / DENSITA * k

    def corda(self, a, b, k=1.0):
        """Corda dal punto a al punto b (px del canvas): il pezzo «corda» ripetuto e ruotato."""
        s = self.out["corda"]
        t = pezzo(self.atl, s)
        if k != 1.0:
            t = t.resize((max(1, round(t.width * k)), max(1, round(t.height * k))), Image.LANCZOS)
        L = math.hypot(b[0] - a[0], b[1] - a[1]) * DENSITA
        striscia = Image.new("RGBA", (t.width, max(1, round(L))))
        for yy in range(0, striscia.height, t.height):
            striscia.paste(t, (0, yy))
        ang = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
        r = striscia.rotate(ang, resample=Image.BICUBIC, expand=True)
        cx, cy = (a[0] + b[0]) / 2 * DENSITA, (a[1] + b[1]) / 2 * DENSITA
        lay = Image.new("RGBA", self.im.size)
        lay.paste(r, (round(cx - r.width / 2), round(cy - r.height / 2)))
        self.im.alpha_composite(lay)


def prova(atl, dati, verso):
    out, sf = dati["sprite"], dati["sfondi"][verso]
    P = sf["punti"]
    tela = Tela(Image.open(os.path.join(PACCO, "sfondo-%s.webp" % verso)), atl, out)
    kt, kb = sf["kTorre"], sf["kBallerini"]
    # strati della piazza: festoni accesi e persiane aperte
    for st in ("festoni", "luci", "oste-aperte"):
        tela.spr("%s-%s" % (st, verso), 0, 0)
    # ballerini
    cols = ["corallo", "sole", "turchese", "viola", "salvia", "rosa", "notte"]
    for i in range(len([p for p in P if p.startswith("ballo-")])):
        x, y = P["ballo-%d" % i]
        f = i % 3
        dy = -6 * kb if f == 1 else 0
        tela.spr("ballerino-%s-%d" % (cols[i % 7], f), x, y + dy, kb)
    # campane: campanella in oscillazione, mezzana ferma, grande al massimo, campanone stonato
    scelta = {"campanella": "campanella-4", "mezzana": "mezzana-ferma", "campana-grande": "campana-grande-0",
              "campanone": "campanone-stonata"}
    tirata = 2                                   # Fra' Tobia tira la corda turchese
    for i, (n, sp) in enumerate(scelta.items()):
        px, py = P["perno-" + n]
        lx, ly = tela.punto(sp, "leva", px, py, kt)
        man = dati["campane"][n]["maniglia"]
        mx, my = P["maniglia-%d" % i]
        if i == tirata:
            my += 26 * kt                       # corda tirata giù
        tela.corda((lx, ly), (mx, my), kt)
        tela.spr(sp, px, py, kt)
        tela.spr(man, mx, my, kt)
        if n == "campanone":
            qx, qy = tela.punto(sp, "posatoio", px, py, kt)
            tela.spr("piccione-tuba-1", qx, qy, kt)
        if n == "campanella":
            qx, qy = tela.punto(sp, "posatoio", px, py, kt)
            tela.spr("piccione-atterraggio", qx - 2 * kt, qy - 10 * kt, kt, flip=True)
        if n == "campana-grande":
            ox, oy = tela.punto(sp, "fianco", px, py, kt)
            tela.spr("onde", ox - 4 * kt, oy, kt, flip=True)
    # note che scendono sulle corde, sopra la linea del tiro
    lin = P["linea"][1]
    for i, dy, acc in ((0, 50, False), (1, 20, True), (3, 85, False), (2, 130, False)):
        x = P["maniglia-%d" % i][0]
        tela.spr("nota-accento" if acc else "nota", x, lin - dy * kt, 0.8 * kt, alfa=0.7)
    tela.d.line([(P["torre-sx"][0] * DENSITA, lin * DENSITA), (P["torre-dx"][0] * DENSITA, lin * DENSITA)],
                fill=(255, 244, 224, 200), width=2)
    # Fra' Tobia appeso alla maniglia tirata
    mx, my = P["maniglia-%d" % tirata]
    my += 26 * kt
    hx, hy = tela.punto(dati["campane"]["campana-grande"]["maniglia"], "presa", mx, my, kt)
    s = out["tobia-tira-1"]
    q = s["punti"]["mani"]
    tela.spr("tobia-tira-1", hx - (q[0] - s["ancoraX"]) / DENSITA * kt, hy - (q[1] - s["ancoraY"]) / DENSITA * kt, kt)
    # piccione offeso sul pavimento, una piuma, coriandoli
    fx, fy = P["pavimento"]
    tela.spr("piccione-offeso", P["torre-sx"][0] + 50 * kt, fy, kt)
    tela.spr("piuma", P["torre-sx"][0] + 80 * kt, fy - 40 * kt, kt)
    for j in range(14):
        c = cols[j % 5]
        tela.spr("coriandolo-%s-%d" % (c, j % 3), 20 + (j * 47) % (sf["canvas"][0] - 40), P["oste"][1] - 60 - (j * 23) % 90)
    tela.im.convert("RGB").save(os.path.join(BASE, "prova-%s.png" % verso))


if __name__ == "__main__":
    principale()
