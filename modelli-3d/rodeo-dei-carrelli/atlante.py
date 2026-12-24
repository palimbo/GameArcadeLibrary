# -*- coding: utf-8 -*-
"""
Rodeo dei Carrelli - impacchetta gli sprite e le strisce della via renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/rodeo-sprite/grezzi/ (PNG + meta.json) e scrive in .prove/rodeo-sprite/pacco/:
  - atlante.webp, atlante-1.webp, …   gli sprite in pagine da al più 2048 x 2048 px
                                      (2 px dell'immagine per 1 px del canvas);
  - via-<nome>.webp                   le strisce della via, senza il bordo di servizio del
                                      render, a densità DENSITA_VIA (1,5: 1,5 px per px del canvas);
  - sprite.json                       sprite (nome -> x, y, w, h, ancoraX, ancoraY, a?, punti?),
                                      animazioni, strisce (misure, passo, linea mediana, punti),
                                      proiezione e scale;
e in .prove/rodeo-sprite/ i fogli di controllo:
  - foglio.png      ogni sprite alla misura del canvas su un pezzo di lastricato (croce rossa =
                    ancora, cerchietti azzurri = punti), e accanto alla misura dell'atlante;
  - giunte.png      ogni striscia ripetuta due volte, e tutte in fila come le vede il gioco;
  - prova-v.png, prova-o.png   una schermata di gioco ricomposta a densità 2 (come la vede un
                    telefono), in verticale 360 x 640 e in orizzontale 640 x 360.

Le ombre a terra (shadow catcher) sono pixel neri semitrasparenti: qui si tolgono quelli
quasi invisibili (il «velo» di luce ambiente), si schiariscono le altre (OMBRA, 0,6) e si
tingono del blu scuro delle ombre della via.
"""
import json
import math
import os
import re
from PIL import Image, ImageChops, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "rodeo-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LARGHEZZA = ALTEZZA = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "88"))
Q_ALFA = int(os.environ.get("Q_ALFA", "90"))
Q_VIA = int(os.environ.get("Q_VIA", "78"))
DENSITA_VIA = float(os.environ.get("DENSITA_VIA", "1.5"))
OMBRA = float(os.environ.get("OMBRA", "0.6"))
TINTA = (38, 40, 70)
DENSITA = 2
SE, CE = math.sin(math.radians(55)), math.cos(math.radians(55))
PPU_VIA = 944.0 / (32.0 * SE)
KO = 0.8                # scala di tutto sul canvas orizzontale
SCALE = {"carrello": 1.25, "prodotti": 1.5, "vigile": 1.15, "piccione": 2.2, "ostacoli": 1.0,
         "bancarelle": 1.0, "via": 1.0}


def pulisci_ombra(img, soglia=10):
    """Pixel d'ombra (quasi neri): alfa' = (alfa - soglia) * OMBRA, colore TINTA; gli altri restano."""
    r, g, b, a = img.split()
    scuro = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v < 12 else 0)
    k = 255.0 / (255 - soglia)
    a2 = a.point(lambda v: 0 if v <= soglia else round((v - soglia) * k * OMBRA))
    tinta = Image.new("RGB", img.size, TINTA)
    rgb = Image.composite(tinta, img.convert("RGB"), scuro)
    out = rgb.convert("RGBA")
    out.putalpha(Image.composite(a2, a, scuro))
    return out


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
    """Scaffali in pagine di al più LARGHEZZA x ALTEZZA px (come Il Campanaro Matto)."""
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
    sprite, info, strisce, avvisi = {}, {}, {}, []
    for nome in sorted(meta):
        m = meta[nome]
        img = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("striscia"):
            b = m["bordo"]
            img = img.crop((b, b, img.width - b, img.height - b))
            assert img.size == (m["w"], m["h"]), (nome, img.size)
            # il bordo alto del lastricato viene semitrasparente (il filtro del render lo mescola
            # col vuoto oltre il blocco) e in basso, sotto il marciapiede rialzato che finisce col
            # blocco, si vede una riga scura di fondo: in tutte e due il piano c'è sempre, quindi ci
            # copio la riga piena più vicina (in alto solo dove l'alfa non è pieno)
            cima = m["h"] - m["passo"]
            for r, sorgente in [(cima + i, cima + 3) for i in range(3)] + [(m["h"] - i, m["h"] - 8) for i in range(1, 8)]:
                riga = img.crop((0, r, m["w"], r + 1))
                piena = img.crop((0, sorgente, m["w"], sorgente + 1))
                buco = riga.getchannel("A").point(lambda v: 255 if v < 255 or r > cima + 3 else 0)
                img.paste(Image.composite(piena, riga, buco), (0, r))
            wc, hc = m["w"] / DENSITA, m["h"] / DENSITA
            w2, h2 = round(wc * DENSITA_VIA), round(hc * DENSITA_VIA)
            if (w2, h2) != img.size:
                img = img.resize((w2, h2), Image.LANCZOS)
            img.save(os.path.join(PACCO, nome + ".webp"), "WEBP", quality=Q_VIA, alpha_quality=80, method=6)
            v = {"w": w2, "h": h2, "densita": DENSITA_VIA, "canvas": [wc, hc], "passo": m["passo"] / DENSITA,
                 "x0": m["x0"], "dx": m["dx"], "centro": m["centro"]}
            for k in ("gradoni", "punti", "sprite"):
                if m.get(k):
                    v[k] = m[k]
            strisce[nome[len("via-"):]] = v
            continue
        if tocca_bordo(img):
            avvisi.append(nome)
        img = pulisci_ombra(img)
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
    dati = {"densita": DENSITA,
            "proiezione": {"ppu": round(PPU_VIA, 4), "ky": round(SE, 5), "kz": round(CE, 5), "ko": KO},
            "scale": SCALE, "atlanti": atlanti, "sprite": out, "animazioni": anim, "strisce": strisce}
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO))}
    for f, b in pesi.items():
        print("  %-26s %7.1f kB" % (f, b / 1024))
    tot = sum(b for f, b in pesi.items() if f.endswith(".webp"))
    print("atlanti %s, %d sprite, %d strisce, immagini %.1f kB (base64 ~%.1f kB)" % (
        " + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), len(strisce), tot / 1024, tot * 4 / 3 / 1024))
    if avvisi:
        print("ATTENZIONE, sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    atl = [Image.open(os.path.join(PACCO, "atlante.webp" if a == 0 else "atlante-%d.webp" % a)).convert("RGBA")
           for a in range(len(atlanti))]
    foglio(atl, out, anim)
    giunte(strisce)
    prova(atl, dati, "v")
    prova(atl, dati, "o")


# ---------------------------------------------------------------------------
def pezzo(atl, s):
    return atl[s.get("a", 0)].crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))


def foglio(atl, out, anim):
    singoli = [n for n in sorted(out) if not re.search(r"-\d+$", n)]
    righe = list(anim.items()) + [(n, [n]) for n in singoli]
    larg = 1900
    lay, y = [], 10
    for nome, fot in righe:
        hh = max(out[f]["h"] for f in fot) // DENSITA
        lay.append((nome, fot, y, hh))
        y += max(hh * 2, 24) + 14
    fg = Image.new("RGBA", (larg, y + 10), (40, 38, 48, 255))
    d = ImageDraw.Draw(fg)
    for k, (nome, fot, y0, hh) in enumerate(lay):
        col = (201, 184, 160, 255) if k % 2 == 0 else (110, 104, 120, 255)    # lastricato / in ombra
        d.rectangle([170, y0 - 5, larg, y0 + max(hh * 2, 24) + 5], fill=col)
        d.text((4, y0), nome, fill=(255, 244, 224, 255))
        x = 180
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
            if x > larg - 100:
                break
        x += 14
        for f in fot:
            s = out[f]
            if x + s["w"] > larg:
                break
            fg.alpha_composite(pezzo(atl, s), (x, y0))
            x += s["w"] + 6
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


def apri_via(nome):
    return Image.open(os.path.join(PACCO, "via-%s.webp" % nome)).convert("RGBA")


def giunte(strisce):
    """Ogni striscia due volte di seguito (la giunta con sé stessa), poi tutte in fila
    (rettilineo, curve, gomiti, scalinata, molo, arrivo) a densità 1."""
    pezzi = []
    for n in strisce:
        st = strisce[n]
        im = apri_via(n).resize((round(st["canvas"][0]), round(st["canvas"][1])), Image.LANCZOS)
        h = round(st["passo"]) * 2 + im.height - round(st["passo"])
        w = im.width + abs(round(st["dx"]))
        t = Image.new("RGBA", (w, h), (255, 0, 255, 255))
        xb = -min(0, round(st["dx"]))
        for i in (1, 0):        # prima quella lontana, poi quella vicina (le sue case la coprono)
            yb = h - i * round(st["passo"])
            x = xb + i * round(st["dx"])
            t.alpha_composite(im, (x, yb - im.height))
        pezzi.append(t)
    W = sum(p.width for p in pezzi) + 10 * len(pezzi)
    H = max(p.height for p in pezzi)
    fg = Image.new("RGB", (W, H), (40, 38, 48))
    x = 0
    for p in pezzi:
        fg.paste(p.convert("RGB"), (x, H - p.height))
        x += p.width + 10
    fg.save(os.path.join(BASE, "giunte.png"))


class Tela:
    """Ricompone una schermata a densità 2 (come la vede un telefono); k = scala del canvas."""
    def __init__(self, w, h, atl, out, k=1.0):
        self.im = Image.new("RGBA", (w * DENSITA, h * DENSITA), (191, 174, 150, 255))
        self.atl, self.out, self.k = atl, out, k

    def spr(self, nome, x, y, k=1.0, flip=False, alfa=1.0):
        s = self.out[nome]
        im = pezzo(self.atl, s)
        k *= self.k
        if k != 1.0:
            im = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
        ax = s["ancoraX"] * k
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
            ax = im.width - ax
        if alfa < 1:
            im.putalpha(im.getchannel("A").point(lambda v: round(v * alfa)))
        lay = Image.new("RGBA", self.im.size)
        lay.paste(im, (round(x * DENSITA - ax), round(y * DENSITA - s["ancoraY"] * k)))
        self.im.alpha_composite(lay)

    def striscia(self, nome, st, xb, yb):
        """La striscia con il bordo basso a yb e la linea mediana (in basso) a xb, px del canvas."""
        im = apri_via(nome)
        w, h = round(st["canvas"][0] * DENSITA * self.k), round(st["canvas"][1] * DENSITA * self.k)
        im = im.resize((w, h), Image.LANCZOS)
        lay = Image.new("RGBA", self.im.size)
        lay.paste(im, (round((xb - st["x0"] * self.k) * DENSITA), round(yb * DENSITA - h)))
        self.im.alpha_composite(lay)

    def ellisse(self, x, y, rx, ry, alfa=0.35):
        lay = Image.new("RGBA", self.im.size)
        d = ImageDraw.Draw(lay)
        D = DENSITA
        d.ellipse([(x - rx) * D, (y - ry) * D, (x + rx) * D, (y + ry) * D], fill=TINTA + (round(255 * alfa),))
        self.im.alpha_composite(lay)


def prova(atl, dati, verso):
    """Una schermata ricomposta: la via che scorre (rettilineo, curva, gomito, arrivo in fondo),
    il carrello su due ruote nel terzo basso che prende l'anguria, prodotti in volo con l'ombra,
    bancarelle, vigile, piccioni, ostacoli. Coordinate del mondo: x in metri dalla linea
    mediana del primo blocco, "su" in px del canvas dal bordo basso del primo blocco."""
    out, ST = dati["sprite"], dati["strisce"]
    W, H = (360, 640) if verso == "v" else (640, 360)
    k = 1.0 if verso == "v" else KO
    P = PPU_VIA
    tela = Tela(W, H, atl, out, k)
    giu = 40                                     # il primo blocco comincia 40 px sotto il bordo
    cx = W / 2
    seq = ["rettilineo", "curva-dx", "rettilineo", "gomito-sx", "rettilineo", "arrivo"]
    # posizioni dei blocchi (bordo basso e centro in basso), in px del canvas a scala 1
    blocchi, su, x = [], 0.0, 0.0
    for n in seq:
        blocchi.append((n, su, x))
        su += ST[n]["passo"]
        x += ST[n]["dx"]
    camx = 0.0
    def scr(xm, s, z=0.0):
        """Mondo -> schermo: xm in px dal centro del primo blocco, s in px dal suo bordo basso."""
        return cx + (xm - camx) * k, H + giu * k - (s + z * P * CE) * k
    for n, s0, x0 in reversed(blocchi):          # dalla lontana alla vicina
        xb, yb = scr(x0, s0)
        if yb - ST[n]["canvas"][1] * k > H or yb < -10:
            continue
        tela.striscia(n, ST[n], xb, yb)
    # oggetti (x in metri dalla linea mediana del primo blocco, s in px)
    m = lambda xm: xm * P
    # bancarelle sui marciapiedi
    banchi = [("corallo-sx", 2, -3.55, 250), ("turchese-dx", 1, 3.55, 380)]
    if verso == "o":       # più bancarelle ai lati
        banchi.append(("turchese-sx", 0, -3.55, 520))
    for nome, posa, xm, s in banchi:
        tela.spr("bancarella-" + nome, *scr(m(xm), s, 0.14))
        tela.spr("braccio-%s-%d" % (nome, posa), *scr(m(xm), s, 0.14))
    tela.spr("tombino", *scr(m(-1.4), 150))
    tela.spr("cassetta", *scr(m(2.0), 300))
    tela.spr("uova-terra", *scr(m(-1.9), 345))
    tela.spr("vigile-alt", *scr(m(-0.5), 470))
    tela.spr("piccione-terra-0", *scr(m(0.9), 560))
    tela.spr("piccione-terra-1", *scr(m(1.6), 585), flip=True)
    tela.spr("piccione-volo-0", *scr(m(0.4), 600, 1.2))
    tela.spr("piccione-volo-1", *scr(m(1.4), 630, 1.6), flip=True)
    # prodotti in volo: ombra a terra e prodotto più su
    for nome, xm, s, z in (("anguria-volo-2", 0.95, 135, 1.1), ("baguette-volo-1", -1.6, 255, 1.9),
                           ("formaggio-volo-3", 1.5, 400, 1.6)):
        sx, sy = scr(m(xm), s)
        tela.ellisse(sx, sy, 0.3 * P * k, 0.3 * P * k * SE, 0.3)
        tela.spr(nome, *scr(m(xm), s, z))
    # il carrello nel terzo basso
    tela.spr("carrello-dueruote-dx", *scr(m(-0.3), 90))
    tela.spr("sciarpa-dueruote-dx-1", *scr(m(-0.3), 90))
    tela.spr("ananas-terra", *scr(m(1.8), 520))
    # festoni sopra tutto
    for n, s0, x0 in blocchi:
        st = ST[n]
        for parte, nome in st.get("sprite", {}).items():
            px, pv = st["punti"][parte]
            tela.spr(nome, *scr(x0 + px - st["x0"], s0 + pv))
    # dove finisce il canvas (cornice) e il pulsante di pausa
    tela.im.convert("RGB").save(os.path.join(BASE, "prova-%s.png" % verso))


if __name__ == "__main__":
    principale()
