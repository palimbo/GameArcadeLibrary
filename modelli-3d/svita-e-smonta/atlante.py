# -*- coding: utf-8 -*-
"""
Svita e Smonta - impacchetta gli sprite renderizzati da sprite.py.

Uso (Python normale con Pillow, non serve Blender):
    python3 atlante.py

Legge .prove/svita-sprite/grezzi/ (PNG, meta.json, giocattoli.json) e scrive in
.prove/svita-sprite/pacco/:
  - atlante.webp, atlante-1.webp, …   gli sprite in pagine da al più 2048 x 2048 px (2 px per
                       1 px del canvas; l'ultima pagina ha le cose sfumate, con l'alfa senza perdite);
  - sfondo-v.webp, sfondo-o.webp   il banco da falegname (720x1280 e 1280x720);
  - sprite.json        sprite (nome -> x, y, w, h, ancoraX, ancoraY, punti), animazioni,
                       giocattoli (assi, viti, rotazioni), viti, scatolette, cassetto, sfondi;
e in .prove/svita-sprite/ i fogli di controllo:
  - foglio.png          ogni sprite alla misura del canvas (croce rossa = ancora);
  - ricomposizione.png  per ogni giocattolo e rotazione: a sinistra le assi sovrapposte
                        nell'ordine esportato, con l'ombra e le viti nei punti esportati;
                        al centro il render intero (assi e viti insieme); a destra lo
                        stesso giocattolo con le due assi più in alto già cadute e le
                        viti coperte in grigio, come lo vedrà il giocatore;
  - dettaglio.png       una rotazione di ogni giocattolo ricomposta al doppio, per le viti.

Il cassetto si taglia qui in pezzi da ripetere: «cassetto-sx», «cassetto-scomparto»,
«cassetto-dx» (e le stesse tre per «cassetto-fronte»): le colonne di taglio sono i
centri degli scomparti, che cadono su pixel interi (uno scomparto = 100 px).
"""
import json
import os
import re
from PIL import Image, ImageChops, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
BASE = os.path.join(RADICE, ".prove", "svita-sprite")
GREZZI = os.environ.get("GREZZI", os.path.join(BASE, "grezzi"))
PACCO = os.path.join(BASE, "pacco")
LARGHEZZA = 2048
ALTEZZA = 2048
SPAZIO = 2
Q_ATLANTE = int(os.environ.get("Q_ATLANTE", "80"))
Q_SFONDI = int(os.environ.get("Q_SFONDI", "80"))
Q_ALFA = int(os.environ.get("Q_ALFA", "60"))
OMBRA = float(os.environ.get("OMBRA", "0.75"))
DENSITA = 2
COLORI = {"corallo": "#FF6F59", "sole": "#FFC93C", "salvia": "#7BC67E", "turchese": "#2EC4B6",
          "viola": "#6C4AB6", "rosa": "#FFB5C2"}
IMPRONTE = {"corallo": "croce", "sole": "taglio", "salvia": "stella", "turchese": "esagono",
            "viola": "quadro", "rosa": "cuore"}
PPU_VITI = 70.0
D_ASSI = float(os.environ.get("D_ASSI", "2"))     # densità delle assi dei giocattoli


def densita_di(nome):
    """Le ombre sul banco e il cono di luce sono sfumati: bastano a mezza densità."""
    if nome.endswith("-ombra") or nome == "lampada-cono":
        return 0.5
    if re.match(r".*-r\d-", nome):
        return D_ASSI
    return DENSITA


def pulisci_ombra(img, soglia=14):
    """Pixel d'ombra (quasi neri, dallo shadow catcher): via il velo quasi invisibile,
    le altre un po' più chiare (OMBRA)."""
    r, g, b, a = img.split()
    scuro = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v < 10 else 0)
    k = 255.0 / (255 - soglia)
    a2 = a.point(lambda v: 0 if v <= soglia else round((v - soglia) * k * OMBRA))
    return Image.merge("RGBA", (r, g, b, Image.composite(a2, a, scuro)))


def box_alfa(img, soglia=2):
    return img.getchannel("A").point(lambda v: 255 if v > soglia else 0).getbbox()


def ritaglia(img, ancora, punti, box=None):
    box = box or box_alfa(img)
    if box is None:
        raise SystemExit("sprite vuoto")
    x0, y0 = max(0, box[0] - 1), max(0, box[1] - 1)
    x1, y1 = min(img.width, box[2] + 1), min(img.height, box[3] + 1)
    sp = lambda p: [round(p[0] - x0, 1), round(p[1] - y0, 1)]
    return img.crop((x0, y0, x1, y1)), sp(ancora), {k: sp(p) for k, p in (punti or {}).items()}


def impila(voci):
    """Impacchetta a scaffali in pagine di al più LARGHEZZA x ALTEZZA px (molte GPU di telefonino
    non accettano texture più grandi di 4096 px, e pagine piccole si disegnano più in fretta).
    Ogni scaffale è alto quanto il suo primo sprite; ogni sprite va nel primo scaffale dove sta.
    Restituisce {nome: (pagina, x, y)} e la lista delle misure [w, h] delle pagine."""
    ordine = sorted(voci, key=lambda n: (-voci[n].height, -voci[n].width, n))
    scaffali, pagine, pos = [], [], {}             # scaffale: [pagina, y, alto, x]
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


def tocca_bordo(img):
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return a and (a[0] == 0 or a[1] == 0 or a[2] == img.width or a[3] == img.height)


def pezzi_cassetto(meta, sprite, info, avvisi):
    """Taglia vassoio e sponda davanti nei tre pezzi da ripetere."""
    v = meta["cassetto-vassoio"]
    cx = [round(v["punti"]["centro-%d" % i][0]) for i in range(3)]
    imgs = {}
    for nome in ("cassetto-vassoio", "cassetto-fronte"):
        im = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if meta[nome].get("ombra"):
            im = pulisci_ombra(im)
        if tocca_bordo(im):
            avvisi.append(nome)
        imgs[nome] = im
    box = box_alfa(imgs["cassetto-vassoio"])
    y0, y1 = max(0, box[1] - 1), min(imgs["cassetto-vassoio"].height, box[3] + 1)
    ay = v["ancora"][1] - y0
    for nome, im in imgs.items():
        b = box_alfa(im)
        base = "cassetto" if nome == "cassetto-vassoio" else "cassetto-fronte"
        tagli = {"-sx": (max(0, b[0] - 1), cx[0], cx[0]), "-scomparto": (cx[0], cx[1], cx[0]),
                 "-dx": (cx[2], min(im.width, b[2] + 1), cx[2])}
        for suff, (xa, xb, xc) in tagli.items():
            sprite[base + suff] = im.crop((xa, y0, xb, y1))
            info[base + suff] = ([xc - xa, round(ay, 1)], {})
    for nome in ("cassetto-maniglia", "cassetto-luce"):
        m = meta[nome]
        im = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        punti = {"fronte": m["fronte"]} if "fronte" in m else {}
        im, anc, pt = ritaglia(im, m["ancora"], punti)
        sprite[nome] = im
        info[nome] = (anc, pt)
    fondo = round((v["punti"]["centro-1"][1] - v["ancora"][1]) / DENSITA, 1)
    return cx[1] - cx[0], fondo


def principale():
    meta = json.load(open(os.path.join(GREZZI, "meta.json")))
    gioc = json.load(open(os.path.join(GREZZI, "giocattoli.json")))
    os.makedirs(PACCO, exist_ok=True)
    for f in os.listdir(PACCO):
        os.remove(os.path.join(PACCO, f))
    sprite, info, sfondi, controllo = {}, {}, {}, {}
    avvisi = []
    for nome in sorted(meta):
        m = meta[nome]
        if m.get("pezzi"):
            continue
        img = Image.open(os.path.join(GREZZI, nome + ".png")).convert("RGBA")
        if m.get("sfondo"):
            sfondi[nome[len("sfondo-"):]] = (img, m)
            continue
        if m.get("ombra"):
            img = pulisci_ombra(img)
        if tocca_bordo(img):
            avvisi.append(nome)
        img, anc, punti = ritaglia(img, m["ancora"], m.get("punti"))
        if m.get("controllo"):
            controllo[nome] = (img, anc)
            continue
        d = densita_di(nome)
        if d != DENSITA:
            f = d / DENSITA
            img = img.resize((max(1, round(img.width * f)), max(1, round(img.height * f))), Image.LANCZOS)
            anc = [round(anc[0] * f, 1), round(anc[1] * f, 1)]
            punti = {k: [round(p[0] * f, 1), round(p[1] * f, 1)] for k, p in punti.items()}
        sprite[nome] = img
        info[nome] = (anc, punti)
    passo_cassetto, fondo_cassetto = pezzi_cassetto(meta, sprite, info, avvisi)
    # due gruppi di atlanti: prima tutto il resto (alfa compresso), poi le cose sfumate (ombre dei
    # giocattoli, cono della lampada) con l'alfa senza perdite, se no le sfumature fanno a scalini;
    # ogni gruppo in pagine da al più 2048 x 2048 px
    gruppi = [{n: im for n, im in sprite.items() if not morbido(n)},
              {n: im for n, im in sprite.items() if morbido(n)}]
    out, atlanti = {}, []
    for gruppo, voci in enumerate(gruppi):
        pos, pagine = impila(voci)
        base = len(atlanti)
        tele = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for w, h in pagine]
        for n, im in voci.items():
            pg, x, y = pos[n]
            a = base + pg
            tele[pg].paste(im, (x, y))
            anc, punti = info[n]
            voce = {"x": x, "y": y, "w": im.width, "h": im.height, "ancoraX": anc[0], "ancoraY": anc[1]}
            if a:
                voce["a"] = a
            if punti:
                voce["punti"] = punti
            if densita_di(n) != DENSITA:
                voce["d"] = densita_di(n)
            out[n] = voce
        for pg, atl in enumerate(tele):
            a = base + pg
            nome = "atlante.webp" if a == 0 else "atlante-%d.webp" % a
            atl.save(os.path.join(PACCO, nome), "WEBP", quality=Q_ATLANTE,
                     alpha_quality=Q_ALFA if gruppo == 0 else 100, method=6)
            atlanti.append({"w": atl.width, "h": atl.height})
    anim = {}
    for n in sorted(out, key=chiave_fot):
        if n.startswith("coperchio-"):
            anim.setdefault(chiave_fot(n)[0], []).append(n)
    anim["truciolo"] = sorted(n for n in out if n.startswith("truciolo-"))
    sf = {}
    for v, (img, m) in sfondi.items():
        img.convert("RGB").save(os.path.join(PACCO, "sfondo-%s.webp" % v), "WEBP", quality=Q_SFONDI, method=6)
        sf[v] = {"w": img.width, "h": img.height, "canvas": [img.width / DENSITA, img.height / DENSITA],
                 "ppu": round(m["ppu"], 3),
                 "punti": {k: [round(p[0] / DENSITA, 1), round(p[1] / DENSITA, 1)] for k, p in m["punti"].items()}}
    orient = sorted({re.match(r"vite-[a-z]+-([a-z-]+?)(-ruggine|-grigia)?$", n).group(1)
                     for n in out if n.startswith("vite-") and "mezza" not in n and "volo" not in n
                     and "coricata" not in n})
    dati = {
        "densita": DENSITA, "atlanti": atlanti, "sprite": out, "animazioni": anim,
        "giocattoli": gioc,
        "viti": {"ppu": PPU_VITI, "testa": round(0.4 * PPU_VITI, 1), "orientamenti": orient,
                 "colori": {c: {"hex": h, "impronta": IMPRONTE[c]} for c, h in COLORI.items()}},
        "scatolette": {"ppu": 80.0, "angoli": [-165, -80, 0, -14], "chiusura": [0, 1, 2, 3, 2]},
        "cassetto": {"ppu": round(50.0 / 0.784, 3), "passo": passo_cassetto / DENSITA, "fondo": [0, fondo_cassetto]},
        "sfondi": sf,
    }
    json.dump(dati, open(os.path.join(PACCO, "sprite.json"), "w"), indent=1, ensure_ascii=False)
    pesi = {f: os.path.getsize(os.path.join(PACCO, f)) for f in sorted(os.listdir(PACCO))}
    for f, b in pesi.items():
        print("  %-26s %7.1f kB" % (f, b / 1024))
    print("atlanti %s, %d sprite, totale %.1f kB (base64 ~%.1f kB)" % (
        " + ".join("%dx%d" % (a["w"], a["h"]) for a in atlanti), len(out), sum(pesi.values()) / 1024,
        sum(pesi.values()) * 4 / 3 / 1024))
    if avvisi:
        print("ATTENZIONE, sprite che toccano il bordo del render (tagliati?):", ", ".join(avvisi))
    atl = [Image.open(os.path.join(PACCO, n)).convert("RGBA")              # come li vedrà il gioco
           for n in ["atlante.webp"] + ["atlante-%d.webp" % a for a in range(1, len(atlanti))]]
    foglio(atl, out, anim)
    ricomposizione(atl, out, gioc, controllo)
    for v in sf:
        banco(atl, out, dati, v)


def morbido(nome):
    return nome.endswith("-ombra") or nome == "lampada-cono"


def pezzo(atl, s):
    atl = atl[s.get("a", 0)]
    return atl.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))


def disegna(tela, atl, out, nome, x, y, k=1.0):
    """Come spr() nel gioco: lo sprite con l'ancora in (x, y) (px della tela), scala k."""
    s = out[nome]
    im = pezzo(atl, s)
    k = k * DENSITA / s.get("d", DENSITA)
    if abs(k - 1) > 1e-3:
        im = im.resize((max(1, round(s["w"] * k)), max(1, round(s["h"] * k))), Image.LANCZOS)
    tela.alpha_composite(im, (round(x - s["ancoraX"] * k), round(y - s["ancoraY"] * k)))


def nome_vite(v, info_r, stato=""):
    suff = "-ruggine" if v["arrugginita"] else ""
    if stato == "grigia":
        suff = "-grigia"
    return "vite-%s-%s%s" % (v["colore"], info_r["orient"], suff)


def componi(atl, out, g, r, tolte=(), grigie=False, scala=DENSITA):
    """Ricompone un giocattolo alla rotazione r su una tela (px = 1/scala di canvas)."""
    rot = g["rotazioni"][r]
    x0, y0, x1, y1 = rot["box"]
    so = out[rot["ombra"]]
    fo = 1.0 / so.get("d", DENSITA)
    x1 = max(x1, (so["w"] - so["ancoraX"]) * fo)
    y1 = max(y1, (so["h"] - so["ancoraY"]) * fo)
    m = 12
    Wt, Ht = round((x1 - x0 + 2 * m) * scala), round((y1 - y0 + 2 * m) * scala)
    ax, ay = (-x0 + m) * scala, (-y0 + m) * scala
    tela = Image.new("RGBA", (Wt, Ht), (0, 0, 0, 0))
    k = scala / DENSITA
    disegna(tela, atl, out, rot["ombra"], ax, ay, k)
    kv = g["ppu"] / PPU_VITI * k
    presenti = [a for a in rot["ordine"] if a not in tolte]
    for a in presenti:
        disegna(tela, atl, out, rot["assi"][a]["sprite"], ax, ay, k)
        for v, vr in zip(g["viti"], rot["viti"]):
            if v["asse"] != a or not vr["vista"]:
                continue
            bloccata = grigie and ((v["coperta_da"] in presenti) or any(c in presenti for c in vr["copre"]))
            nv = nome_vite(v, vr, "grigia" if bloccata else "")
            disegna(tela, atl, out, nv, ax + vr["p"][0] * scala, ay + vr["p"][1] * scala, kv)
    return tela, (ax, ay)


def sfondo_tela(w, h):
    t = Image.new("RGBA", (w, h), (176, 122, 74, 255))
    d = ImageDraw.Draw(t)
    for y in range(0, h, 24):
        d.line([(0, y), (w, y)], fill=(150, 100, 58, 255))
    return t


def ricomposizione(atl, out, gioc, controllo):
    righe = []
    for nome, g in gioc.items():
        for r in range(len(g["rotazioni"])):
            ricomp, (ax, ay) = componi(atl, out, g, r, scala=1)
            ordine = g["rotazioni"][r]["ordine"]
            # le due assi più in alto (le ultime disegnate, con viti) cadute
            con_viti = [a for a in reversed(ordine) if g["vitiPerAsse"][a] > 0][:2]
            parz, _ = componi(atl, out, g, r, tolte=con_viti, grigie=True, scala=1)
            ref_img, ref_anc = controllo["%s-r%d-intero" % (nome, r)]
            ref = ref_img.resize((round(ref_img.width / DENSITA), round(ref_img.height / DENSITA)), Image.LANCZOS)
            righe.append((nome, r, ricomp, (ax, ay), ref, (ref_anc[0] / DENSITA, ref_anc[1] / DENSITA), parz))
    larg = max(c.width * 3 + 60 for _, _, c, _, _, _, _ in righe)
    alto = sum(c.height + 20 for _, _, c, _, _, _, _ in righe)
    fg = Image.new("RGBA", (larg, alto), (43, 45, 66, 255))
    d = ImageDraw.Draw(fg)
    y = 0
    for nome, r, c, (ax, ay), ref, (rax, ray), parz in righe:
        fg.alpha_composite(sfondo_tela(c.width * 3 + 40, c.height), (0, y))
        fg.alpha_composite(c, (0, y))
        # render intero con l'ancora nello stesso punto
        xr = c.width + 20
        tmp = Image.new("RGBA", c.size)
        tmp.alpha_composite(ref, (round(ax - rax), round(ay - ray)))
        fg.alpha_composite(tmp, (xr, y))
        fg.alpha_composite(parz, (2 * c.width + 40, y))
        d.text((6, y + 4), "%s r%d: assi + viti" % (nome, r), fill=(255, 244, 224, 255))
        d.text((xr + 6, y + 4), "render intero", fill=(255, 244, 224, 255))
        d.text((2 * c.width + 46, y + 4), "due assi cadute", fill=(255, 244, 224, 255))
        y += c.height + 20
    fg.convert("RGB").save(os.path.join(BASE, "ricomposizione.png"))
    # dettaglio al doppio (la densità dell'atlante): rotazione 0 di ogni giocattolo
    pezzi = []
    for nome, g in gioc.items():
        c, _ = componi(atl, out, g, 0, scala=2)
        pezzi.append(c)
    W = sum(p.width for p in pezzi)
    H = max(p.height for p in pezzi)
    fg = sfondo_tela(W, H)
    x = 0
    for p in pezzi:
        fg.alpha_composite(p, (x, 0))
        x += p.width
    fg.convert("RGB").save(os.path.join(BASE, "dettaglio.png"))


def punto(out, nome, p, x, y, k=1.0):
    """Un punto dello sprite (s.punti[p]) in px del canvas, con l'ancora in (x, y)."""
    s = out[nome]
    q = s["punti"][p]
    f = k / s.get("d", DENSITA)
    return x + (q[0] - s["ancoraX"]) * f, y + (q[1] - s["ancoraY"]) * f


def banco(atl, out, dati, verso):
    """Prova di una schermata di gioco (alla misura del canvas, scala 1): sfondo, mensola,
    giocattolo, lampada, orologio, tre scatolette con le viti, la coda e il cassetto da 5."""
    sf = dati["sfondi"][verso]
    W, H = [round(x) for x in sf["canvas"]]
    tela = Image.open(os.path.join(PACCO, "sfondo-%s.webp" % verso)).convert("RGBA").resize((W, H), Image.LANCZOS)
    P = sf["punti"]
    d1 = lambda n, x, y, k=1.0: disegna(tela, atl, out, n, x, y, k / DENSITA)
    mx, my = P["mensola"]
    d1("mensola", W / 2, my)
    lx, ly = P["lampada"]
    d1("lampada", lx, ly)
    nomi = list(dati["giocattoli"])
    gx, gy = P["giocattolo"]
    kg = 1.0 if verso == "v" else 0.82
    for i, n in enumerate(nomi[:2]):         # due giocattoli finiti sulla mensola, piccoli
        g = dati["giocattoli"][n]
        c, (ax, ay) = componi(atl, out, g, 0, scala=1)
        c = c.resize((round(c.width * 0.3), round(c.height * 0.3)), Image.LANCZOS)
        px, py = punto(out, "mensola", "sx" if i == 0 else "dx", W / 2, my)
        px += (70 if i == 0 else -70)
        tela.alpha_composite(c, (round(px - ax * 0.3), round(py - ay * 0.3)))
    g = dati["giocattoli"][nomi[2] if len(nomi) > 2 else nomi[0]]
    c, (ax, ay) = componi(atl, out, g, 0, grigie=True, scala=1)
    if kg != 1:
        c = c.resize((round(c.width * kg), round(c.height * kg)), Image.LANCZOS)
        ax, ay = ax * kg, ay * kg
    tela.alpha_composite(c, (round(gx - ax), round(gy - ay)))
    d1("lampada-cono", lx, ly)
    ox, oy = P["orologio"]
    ko = 0.55
    bx, by = punto(out, "orologio", "base", 0, 0, ko)
    d1("orologio", ox - bx, oy - by, ko)
    d1("lancetta-minuti", ox - bx, oy - by, ko)
    # scatolette: tre aperte in fila, con 2, 1, 0 viti; la coda a destra
    sx, sy = P["scatolette"]
    ppu_s, ppu_v = dati["scatolette"]["ppu"], dati["viti"]["ppu"]
    passo_s = 92 if verso == "v" else 80
    for i, (col, piene) in enumerate((("corallo", 2), ("salvia", 1), ("viola", 0))):
        x = sx + (i - 1) * passo_s - (20 if verso == "v" else 0)
        d1("scatoletta-" + col, x, sy)
        for k in range(piene):
            px, py = punto(out, "scatoletta-" + col, "posto-%d" % (k + 1), x, sy)
            d1("vite-%s-su" % col, px, py, ppu_s / ppu_v)
        d1("coperchio-%s-0" % col, x, sy)
    for j, col in enumerate(("turchese", "sole")):
        x, y = sx + passo_s * 1.5 + 8, sy - 26 + 34 * j
        d1("scatoletta-" + col, x, y, 0.45)
        d1("coperchio-%s-2" % col, x, y, 0.45)
    # cassetto da 5: sinistra, 4 scomparti, destra; luci accese sui pieni
    cx, cy = P["cassetto"]
    pc = dati["cassetto"]["passo"]
    N = 5
    x0 = cx - (N - 1) / 2 * pc
    d1("cassetto-sx", x0, cy)
    for i in range(N - 1):
        d1("cassetto-scomparto", x0 + i * pc, cy)
    d1("cassetto-dx", x0 + (N - 1) * pc, cy)
    kc = dati["cassetto"]["ppu"] / ppu_v
    for i, col in enumerate(("rosa", "sole", "turchese", "rosa")):
        d1("cassetto-luce", x0 + i * pc, cy)
        d1("vite-%s-coricata" % col, x0 + i * pc, cy + dati["cassetto"]["fondo"][1], kc)
    d1("cassetto-fronte-sx", x0, cy)
    for i in range(N - 1):
        d1("cassetto-fronte-scomparto", x0 + i * pc, cy)
    d1("cassetto-fronte-dx", x0 + (N - 1) * pc, cy)
    d1("cassetto-maniglia", cx, cy)
    tela.convert("RGB").save(os.path.join(BASE, "banco-%s.png" % verso))


def foglio(atl, out, anim):
    """Ogni sprite che non è un'asse alla misura del canvas, e le assi della rotazione 0."""
    nomi = [n for n in sorted(out) if not re.match(r".*-r[123]-", n)]
    larg = 1400
    x, y, alto = 10, 10, 0
    lay = []
    for n in nomi:
        s = out[n]
        f = 1.0 / s.get("d", DENSITA)
        w, h = max(1, round(s["w"] * f)), max(1, round(s["h"] * f))
        if x + w > larg - 10:
            x, y, alto = 10, y + alto + 22, 0
        lay.append((n, x, y, w, h))
        x += max(w, 60) + 10
        alto = max(alto, h)
    H = y + alto + 30
    fg = Image.new("RGBA", (larg, H), (120, 96, 110, 255))
    d = ImageDraw.Draw(fg)
    for n, x, y, w, h in lay:
        s = out[n]
        im = pezzo(atl, s).resize((w, h), Image.LANCZOS)
        fg.alpha_composite(im, (x, y))
        ax, ay = x + s["ancoraX"] * f, y + s["ancoraY"] * f
        d.line([(ax - 3, ay), (ax + 3, ay)], fill=(255, 0, 0, 255))
        d.line([(ax, ay - 3), (ax, ay + 3)], fill=(255, 0, 0, 255))
        for p in s.get("punti", {}).values():
            px, py = x + p[0] * f, y + p[1] * f
            d.ellipse([px - 2, py - 2, px + 2, py + 2], outline=(0, 255, 255, 255))
        d.text((x, y + h + 2), n[-24:], fill=(255, 244, 224, 255))
    fg.convert("RGB").save(os.path.join(BASE, "foglio.png"))


if __name__ == "__main__":
    principale()
