# -*- coding: utf-8 -*-
"""
Sottile, per Favore! - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py macchina salumi     # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py clienti:nonna       # solo gli sprite del gruppo il cui nome contiene «nonna»

Riusa costruisci.py (stessi modelli) e scrive in .prove/fetta-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li
impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: ortografica, di fronte, 4 gradi sopra l'orizzonte.

LE MISURE, in punti del canvas per unità di modello, uguali in verticale e in orizzontale:
  KM = 92,8    macchina, lama, volani, mano, salumi, spago, fette: un'unità di spessore = 4,64 punti
  KC = 97,6    clienti
  KP = 80      posti, banco, ventilatore, serranda

IL SALUME non è uno sprite che finisce: è un tratto di PERIODO unità la cui grana si ripete, senza giunte. Il canvas ne
fa una striscia lunga, la fa scorrere e la taglia dove vuole; anche la fetta che cade è un pezzo della stessa striscia.
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, D, Rx, Rz, Sc, T, Tu, mat, rad  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "fetta-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
KM, KC, KP = 92.8, 97.6, 80.0
META, FILTRO = {}, ""
TILT = 4.0
PERIODO = 2.2                      # unità di salume dopo le quali la grana si ripete
STRETTA = {"mortadella": .90}      # la mortadella un filo più stretta: ai lati si deve vedere la fascia
K_LAMA = .90                       # così la lama a riposo (a +-1,48) non copre mai il salume
X_RIGHELLO = -1.0                  # sulla cornice, non sul pannello
K_VOLANO, X_VOLANO = .82, 1.47     # più piccolo e più a destra che nella scena: non deve coprire la fascia
C.VOLANO = (X_VOLANO, C.VOLANO[1], .90)


# ---------------------------------------------------------------------------
# scena, camera, scatto
# ---------------------------------------------------------------------------
def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    if FILI:
        sc.render.threads_mode, sc.render.threads = "FIXED", FILI


def luci(tipo="scena"):
    sc = bpy.context.scene
    if tipo == "fronte":           # per ciò che gira nel canvas (volani, manica, fette): nessun lato sempre in ombra
        C.mondo(sc, "#F6F2EA", 0.80)
        C.luce("sole", 1.7, "#FFF6E8", direzione=(0.10, 1.0, -0.22), ang=25)
        return
    if tipo == "macchina":         # quasi frontale: la tramoggia non deve scurire il pannello crema dietro la fascia
        C.mondo(sc, "#F6F2EA", 0.74)
        C.luce("sole", 1.75, "#FFF6E8", direzione=(0.34, 1.0, -0.34), ang=8)
        C.luce("riempimento", 0.45, "#E6EEF2", direzione=(-0.7, 0.8, -0.1), ang=30)
        return
    C.mondo(sc, "#F4F1EA", 0.68)
    C.luce("sole", 1.75, "#FFF6E8", direzione=(0.40, 1.0, -0.85) if tipo == "scena" else (0.30, 1.0, -0.55), ang=6)
    C.luce("riempimento", 0.55, "#E6EEF2", direzione=(-0.7, 0.8, -0.1), ang=30)


def alto(p):
    return p[1] * math.sin(rad(TILT)) + p[2] * math.cos(rad(TILT))


def camera(x0, x1, v0, v1, u, rx=None, ry=None):
    sc = bpy.context.scene
    si, co = math.sin(rad(TILT)), math.cos(rad(TILT))
    rx, ry = rx or max(8, math.ceil((x1 - x0) * u - 1e-6)), ry or max(8, math.ceil((v1 - v0) * u - 1e-6))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + Vector((0, si, co)) * (v1 - ry / u / 2) + Vector((0, -co, si)) * 60
    cam.rotation_euler = (rad(90 - TILT), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scatta(nome, c, k=KM, px=2.0, ancora=(0, 0, 0), punti=None, luce="scena", spess=C.SPESS, taglia=None, quote=None, buca=None, copie=(), **extra):
    """k = punti per unità; px = pixel per punto; taglia, quote = bordi esatti in x e in altezza; buca = modello che copre
    e fa ombra ma non si disegna; copie = altri modelli già contornati da mettere accanto [(Costruttore, matrice)]."""
    if FILTRO not in nome:
        return
    C.pronto(c, spess)
    C.svuota_scena()
    luci(luce)
    C.oggetto(c.mesh(nome))
    for q, M in copie:
        C.oggetto(q.mesh("copia"), M)
    if buca:
        ob = C.oggetto(buca.mesh("buca"))
        ob.is_holdout = True
    vv = [c.v[i] for i in {i for f in c.f for i in f}]
    m = 0.03
    x0, x1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m)
    v0, v1 = quote or (min(alto(p) for p in vv) - m, max(alto(p) for p in vv) + m)
    u = px * k
    rx, ry = camera(x0, x1, v0, v1, u)
    a = Vector(ancora)
    META[nome] = {"u": round(px, 4), "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)], **extra}
    if punti:
        META[nome]["punti"] = {n: [round((p[0] - a.x) * k, 1), round((alto(a) - alto(p)) * k, 1)] for n, p in punti.items()}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-28s %4dx%-4d" % (nome, rx, ry), flush=True)


def togli(c, colore, davanti=99):
    """Lo stesso modello senza le facce di un colore (solo quelle più avanti di «davanti», se dato)."""
    q = Costruttore()
    q.mats, q.v = list(c.mats), list(c.v)
    for f, m, b in zip(c.f, c.m, c.bordo):
        if c.mats[m].name != colore or min(c.v[i][1] for i in f) > davanti:
            q.f.append(f), q.m.append(m), q.bordo.append(b)
    return q


# ---------------------------------------------------------------------------
# MACCHINA
# ---------------------------------------------------------------------------
def g_macchina():
    c = C.macchina()
    C.B(c, 1.24, -.10, .60, .62, .46, .24, "smalto", .06)      # la mensola che porta il volano, spostato in fuori
    zg = C.TAGLIO + .07
    for s in (-1, 1):                      # la guida arriva fin dove si ferma il carrello
        Tu(c, [(s * 1.29, .56, zg), (s * 1.66, .56, zg)], .054, "acciaio", 10)
        Tu(c, [(s * 1.65, .56, zg), (s * 1.74, .56, zg)], .084, "ottone", 10)
    c.unisci(C.righello(), T((X_RIGHELLO, C.Y_PANNELLO - .08, C.TAGLIO - 28 * C.U_SPESSORE)))
    # quote del pannello, della sua cornice e della lama: servono al canvas per fascia e taglio
    fronte = C.ASSE_Y - C.profondo("salame")
    scatta("macchina", c, KM, 3.0, luce="macchina", punti={
        "taglio": (0, fronte, C.TAGLIO), "volano": C.VOLANO, "lama": (0, C.Y_LAMA, C.TAGLIO),
        "pannelloA": (X_RIGHELLO + .075, C.Y_PANNELLO, C.TAGLIO), "pannelloB": (.96, C.Y_PANNELLO, .59), "sponda": (1.12, -.5, 3.05)})
    for k in range(4):
        scatta("lama-%d" % k, C.lama(k).trasforma(C.M_LAMA @ Sc(K_LAMA, K_LAMA, 1)), KM, 2.5, luce="fronte")
    scatta("carrello", C.carrello(), KM, 2.5, luce="macchina")
    for n, f in C.VOLANI.items():
        scatta("volano-" + n, f().trasforma(Sc(K_VOLANO, 1, K_VOLANO)), KM, 2.7, luce="fronte", punti={"manopola": (C.P_MANOPOLA[0] * K_VOLANO, C.P_MANOPOLA[1], C.P_MANOPOLA[2] * K_VOLANO)})
    for posa in C.POSE_MANO:
        d = Vector((.80, .02, -.60) if posa == "spinta" else (.62, .02, -.78)).normalized()
        p = Vector((.12, -.09, -.19) if posa == "spinta" else (.15, -.09, -.17)) + d * .14
        scatta("mano-" + posa, togli(C.mano(posa), "azzurro"), KM, 2.5, luce="macchina", punti={"polso": p})
    c = Costruttore()
    Tu(c, [(0, 0, 0), (.30, 0, 0), (.7, 0, 0), (2.5, 0, 0)], [.112, .140, .150, .185], "azzurro", 10)
    scatta("manica", c, KM, 1.8, luce="fronte", taglia=(-.03, 2.44))


# ---------------------------------------------------------------------------
# SALUMI: il tratto che si ripete, lo spago, lo scarto e le fette
# ---------------------------------------------------------------------------
def tratto_salume(tipo, macchie=True):
    """Tre periodi di salume; quello di mezzo è l'immagine, gli altri due gli danno i vicini giusti."""
    vere, C._macchie = C._macchie, lambda *a: None
    try:
        c = C._pezzo(tipo, 3 * PERIODO, 11)
    finally:
        C._macchie = vere
    r, ry = C.DATI[tipo][0], C.profondo(tipo)
    if macchie and tipo != "speck":
        for g in range(3):
            C._macchie(c, tipo, g * PERIODO, (g + 1) * PERIODO, 11, ("cil", 0, 0, r, ry), r * (.86 if tipo == "coppa" else 1))
    elif macchie:                          # la venatura dello speck ondeggia a frequenze intere sul periodo
        H, w, n, W = ("piano", -ry * .985), r * .74, 96, 2 * math.pi / PERIODO

        def nastro(xa, xb, col, h, onda=0.0):
            v = []
            for i in range(n + 1):
                z = 3 * PERIODO * i / n
                o = onda * math.sin(z * W * 2 + 1.0) + onda * .5 * math.sin(z * W * 4)
                v += [C.sup(H, xa + o, z, h), C.sup(H, xb + o * .6, z, h)]
            c.aggiungi(v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], mat(col), contorno=False)
        nastro(-w, w, "speck", .006)
        nastro(-w * .62, -w * .22, "grasso", .013, .028)
        nastro(w * .42, w * .56, "grasso", .013, .02)
    return c.trasforma(T((0, 0, -PERIODO)) @ Sc(STRETTA.get(tipo, 1), 1, 1))


def g_salumi():
    co = math.cos(rad(TILT))
    for t in C.SALUMI:
        s, r = STRETTA.get(t, 1), C.DATI[t][0]
        rx = r * s
        px = round(PERIODO * KM * 3) / (PERIODO * co * KM)      # un numero intero di pixel per periodo
        giu = -C.profondo(t) * math.sin(rad(TILT))
        scatta("salume-" + t, tratto_salume(t), KM, px, luce="macchina", taglia=(-rx - .035, rx + .035), quote=(giu, giu + PERIODO * co), periodo=round(PERIODO * KM, 2), mezzo=round(rx * KM, 1))
        scatta("spago-" + t, C.spago(t).trasforma(Sc(s, 1, 1)), KM, 3.0, (0, -C.profondo(t), 0), luce="macchina", buca=C.pronto(tratto_salume(t, False)))


def g_fette():
    for t in C.SALUMI:
        for posa in C.POSE_FETTA:
            scatta("fetta-%s-%s" % (t, posa), C.fetta_alto(t, posa), KM, 2.1, luce="fronte", raggio=round(C.DATI[t][0] * KM, 1))
        for p in (0, 1):
            scatta("fetta-%s-volo-%d" % (t, p), C.fetta_volo(t, p), KM, 1.9, luce="fronte")
        scatta("scarto-" + t, C.scarto(t), KM, 2.0, (0, 0, .21), luce="macchina")


# ---------------------------------------------------------------------------
# CLIENTI: il corpo, e le facce disegnate già «bucate» da cappelli, occhiali e capelli
# ---------------------------------------------------------------------------
def faccia_pulita(nome, espr):
    """La faccia offesa senza la fetta: la fetta sul naso la mette il canvas, del salume giusto."""
    vera = C.decal

    def senza(c, H, poli, x, z, col, h=0.012, **k):
        if h < .039:
            vera(c, H, poli, x, z, col, h=h, **k)
    C.decal = senza
    try:
        if espr != "broncio":
            return C.faccia(nome, espr)
        c = Costruttore()                  # offeso, ma con tutti e due gli occhi: per quando la fetta in faccia non c'è
        for x in (-C.X_GEMELLE, C.X_GEMELLE) if nome == "gemelle" else (0,):
            C._lineamenti(c, nome, "offeso", T((x, 0, 0)), "salame", 0)
        return c
    finally:
        C.decal = vera


def g_clienti():
    for n in C.CLIENTI:
        v = C.VOLTI[n]
        H = v["H"]
        lato = 1 if n == "muratore" else -1
        r = max(.150, H[4] * .58)
        P = {"testa": (0, H[2] - H[5], H[3])}
        if n == "gemelle":
            P.update({"fetta%s" % ("" if s < 0 else "2"): Vector(C.sup(H, s * v["ex"] * 1.02, v["ez"] + .012)) + Vector((s * C.X_GEMELLE, 0, 0)) for s in (-1, 1)})
        else:
            P["fetta"] = C.sup(H, lato * v["ex"] * 1.02, v["ez"] + .012)
        scatta("cliente-" + n, C.corpo(n), KC, 2.6, punti=P, luce="cliente", raggioFetta=round(r * KC, 1))
        for e in C.ESPRESSIONI + ["broncio"]:
            if FILTRO in "faccia-%s-%s" % (n, e):
                scatta("faccia-%s-%s" % (n, e), faccia_pulita(n, e), KC, 2.6, luce="cliente", buca=C.pronto(C.corpo(n)))


# ---------------------------------------------------------------------------
# CARTA, ETTO, ORSOLINA, VENTILATORE, SERRANDA
# ---------------------------------------------------------------------------
def g_scena():
    piano = Rx(-(90 - C.PENDENZA))
    for p in ("aperta", "sfondata"):
        scatta("carta-" + p, C.carta(p).trasforma(piano), 105, 2.1, luce="fronte")
    scatta("pacchetto", C.carta("pacchetto"), KP, 2.2, luce="cliente")
    bocca = {"spera": (-.03, -.30, .67), "salta": (-.22, -.28, .93), "mastica": (.02, -.30, .62), "pancia": (-.55, -.30, .30)}
    for p in C.POSE_ETTO:
        scatta("etto-" + p, C.etto(p), 84, 2.6, luce="cliente", punti={"bocca": bocca[p]})
    for p in C.POSE_ORSOLINA:
        scatta("orsolina-" + p.replace("_", "-"), togli(C.orsolina(p), "smalto", -.58), 100, 2.2, luce="cliente", punti={"gancio": (.70, -.32, 1.72)})
    for k in range(6):                     # quattro pale: dopo 90 gradi il disegno torna uguale
        scatta("ventilatore-%d" % k, C.ventilatore().trasforma(Rz(15 * k)), KP, 2.0, luce="cliente")
    # la serranda è uguale per tutta la larghezza: ne basta una fettina da stirare; insegna e maniglia a parte
    c = C.saracinesca()
    scatta("serranda", c, KP, 2.0, luce="cliente", taglia=(1.35, 1.55), quote=(-.02, 5.38))
    c = Costruttore()
    D(c, 0, -.06, 0, .62, .04, "crema", 26)
    D(c, 0, -.10, 0, .50, .04, "salame_scuro", 24, cont=False)
    D(c, 0, -.125, 0, .45, .04, "salame", 24, cont=False)
    H = ("piano", -.165)
    for x, z, r in ((-.27, .15, .05), (.05, .32, .045), (.29, .10, .055), (-.20, -.24, .045), (.22, -.26, .05), (0, .12, .04), (-.34, -.06, .035), (.36, -.12, .03), (-.12, .29, .03)):
        C.decal(c, H, C.ellisse(r, r * .85, 8), x, z, "grasso", h=.004, anelli=(1.0,))
    for s in (-1, 1):
        C.tratto(c, H, C.arco(s * .13, -.02, .055, .05, 165, 15, 7), .016, h=.012)
    C.tratto(c, H, C.arco(0, -.08, .13, .10, 200, 340, 8), .016, h=.012)
    scatta("insegna", c, KP, 1.8, luce="fronte")


# ---------------------------------------------------------------------------
# POSTI: un periodo largo LARGO (392 punti) che si affianca a se stesso senza giunte
# ---------------------------------------------------------------------------
def pezzo_posto(nome, quale, centro):
    """I pezzi lunghi quanto il posto (mensole, bastoni) hanno gli spigoli smussati: si fanno lunghi tre volte nel posto di
    mezzo e si saltano nelle due copie accanto, così dove i posti si toccano non resta un'intaccatura."""
    B0, Tu0, w = C.B, C.Tu, C.LARGO / 2

    def B1(c, x, y, z, sx, *a, **k):
        if sx < C.LARGO - .01:
            B0(c, x, y, z, sx, *a, **k)
        elif centro:
            B0(c, x, y, z, 3 * C.LARGO, *a, **k)

    def Tu1(c, pti, *a, **k):
        if abs(pti[0][0]) >= w - .01 and abs(pti[-1][0]) >= w - .01 and len(pti) == 2:
            if not centro:
                return
            pti = [(3 * p[0], *p[1:]) for p in pti]
        Tu0(c, pti, *a, **k)
    Q0, giri = C._quadro, [0]

    def Q1(c, x0, x1, z0, z1, y, col):     # mai due rettangoli sullo stesso piano: dove si incrociano Cycles li fa neri
        giri[0] = (giri[0] + 1) % 97
        Q0(c, x0, x1, z0, z1, y - giri[0] * 2e-5 - (0 if centro else 3e-3), col)
    C.B, C.Tu, C._quadro = B1, Tu1, Q1
    try:
        return C.fondale(nome)[quale]
    finally:
        C.B, C.Tu, C._quadro = B0, Tu0, Q0


def g_posti():
    w = C.LARGO / 2
    orlo = (0, C.Y_RIPIANO, C.Z_RIPIANO)
    for n in C.POSTI:
        for q in ("muro", "alzata"):
            nome = "%s-%s" % (q, n)
            if FILTRO not in nome:
                continue
            lati = C.pronto(pezzo_posto(n, q, False))
            v = (alto((0, C.Y_MURO, 5.12)), alto((0, C.Y_MURO, 8.14))) if q == "muro" else (alto((0, C.Y_ALZATA, C.Z_BANCO + .02)), alto(orlo) + .06)
            scatta(nome, pezzo_posto(n, q, True), KP, 1.9, orlo, luce="posto", taglia=(-w, w), quote=v, copie=[(lati, T((s * C.LARGO, 0, 0))) for s in (-1, 1)])
    c = C.campagna().trasforma(T((0, C.Y_MURO + .1, 0)))
    scatta("campagna", c, KP, 1.9, orlo, luce="posto", taglia=(-w, w), quote=(alto((0, 2.4, 5.70)), alto((0, 2.4, 7.50))))
    spigolo = (0, C.Y_BANCO, C.Z_BANCO)
    scatta("banco", C.banco(), KP, 1.9, spigolo, luce="posto", taglia=(-w, w), quote=(alto(spigolo) - 2.85, alto((0, C.Y_ALZATA, C.Z_BANCO))))


GRUPPI = {"macchina": g_macchina, "salumi": g_salumi, "fette": g_fette, "clienti": g_clienti, "scena": g_scena, "posti": g_posti}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for voce in sys.argv[1:] or list(GRUPPI):
        nome, _, FILTRO = voce.partition(":")
        META.clear()
        nuova_scena()
        print(voce, flush=True)
        GRUPPI[nome]()
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (nome, "-" + FILTRO if FILTRO else "")), "w"), indent=1)


if __name__ == "__main__":
    principale()
