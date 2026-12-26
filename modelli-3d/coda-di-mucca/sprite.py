# -*- coding: utf-8 -*-
"""
Coda di Mucca - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py mucca fondali         # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py insetti:mosca         # solo gli sprite del gruppo il cui nome contiene «mosca»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in .prove/codamucca-sprite/grezzi/
(o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni sprite e un meta-<gruppo>.json: gruppi
diversi si possono lanciare insieme. Poi atlante.py li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: dal dietro della mucca, alzata di 9 gradi, 96 punti per unità come nel motore
(origine nell'attaccatura della coda). Gli sprite sono ortografici; i quattro posti sono in prospettiva, resi in
un'immagine sola con cielo, terreno, paglia e ombra della mucca (nessuna giunta) che copre i due orientamenti.
Punti: unità del modello dall'ancora, x a destra, y IN GIÙ (come il canvas).
"""
import json
import math
import os
import random
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Ry, Rz, Sc, T, mat, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "codamucca-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
ALZATA = math.radians(9)
SU, GIU = math.cos(ALZATA), math.sin(ALZATA)
PT = 96                                   # punti del motore per unità
# px dell'immagine per unità: circa 3 per punto, nitidi sui telefoni a tripla densità
U_CORPO, U_TESTA, U_CODA, U_INSETTI, U_GENTE, U_ROBA = 272, 300, 384, 372, 330, 260
META = {}
FILTRO = ""

# le due macchie alte salgono un po': stanno proprio sotto i posti dove si posano le mosche (Stalle.SITI)
C.MACCHIE = [(-0.68, 1.86, 0.36, 0.22, 24), C.MACCHIE[1], (0.68, 1.90, 0.30, 0.17, -26)] + C.MACCHIE[3:]
# espressioni più marcate: a misura di telefono la calma e il fastidio si devono distinguere a colpo d'occhio
C.ESPRESSIONI["rumina"].update(pal=0.46, incl=-14, curva=0.046, guance=True)
C.ESPRESSIONI["infastidita"].update(pal=0.40, incl=22, curva=-0.036, storta=-0.024)
C.ESPRESSIONI["furiosa"].update(pal=0.26, incl=32, curva=-0.052, sg=(0.0, -0.1), guance=True)


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100


def luci(gira=0.0, notte=False):
    """Il primo pomeriggio di scena.png: sole quasi a piombo e rimbalzo dalla paglia. gira: gradi nel piano dello schermo."""
    sc = bpy.context.scene
    d = lambda v: tuple(Ry(-gira) @ Vector(v))
    if notte:
        C.mondo(sc, "#7E9BE6", 0.72)
        C.luce("luna", 1.5, "#C9D8FF", direzione=d((0.34, 0.30, -1.0)), ang=4)
        C.luce("cielo", 0.45, "#8FA8F0", direzione=d((-0.2, 1.0, -0.2)), ang=40)
        return
    C.mondo(sc, "#BFD9F5", 0.66)
    C.luce("sole", 2.55, "#FFEFC8", direzione=d((0.22, 0.52, -1.0)), ang=3)
    C.luce("rimbalzo", 0.85, "#FFE3B0", direzione=d((-0.25, 1.0, 0.10)), ang=40)


def camera(xs, vs, u, margine=0.04, alzata=ALZATA):
    """Camera ortografica: sullo schermo un punto sta a (x, z * SU + y * GIU)."""
    sc = bpy.context.scene
    s, g = math.cos(alzata), math.sin(alzata)
    su, dietro = Vector((0, g, s)), Vector((0, -s, g))
    u0, u1, v0, v1 = min(xs) - margine, max(xs) + margine, min(vs) - margine, max(vs) + margine
    rx, ry = max(8, math.ceil((u1 - u0) * u)), max(8, math.ceil((v1 - v0) * u))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / u
    cd.clip_start, cd.clip_end = 0.01, 200
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((u0 + rx / u / 2, 0, 0)) + su * (v1 - ry / u / 2) + dietro * 60
    cam.rotation_euler = (math.pi / 2 - alzata, 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return u0, v1, rx, ry


piatto = lambda p: p[2] * SU + p[1] * GIU


def scatta(nome, c, ancora=(0, 0, 0), punti=None, u=U_ROBA, extra=None, buca=None, espo=0.0, gira=0.0):
    """buca: un altro modello che copre (non si vede, ma taglia questo dove gli sta davanti e gli fa ombra)."""
    if FILTRO not in nome:
        return
    C.svuota_scena().view_settings.exposure = espo
    luci(gira)
    C.oggetto(c.mesh(nome))
    if buca:
        C.oggetto(buca.mesh("buca")).is_holdout = True
    u0, v1, rx, ry = camera([p[0] for p in c.v], [piatto(p) for p in c.v], u)
    voce = {"u": u, "ancora": [round((ancora[0] - u0) * u, 2), round((v1 - piatto(ancora)) * u, 2)]}
    if punti:
        voce["punti"] = {n: [round(p[0] - ancora[0], 3), round(piatto(ancora) - piatto(p), 3)] for n, p in punti.items()}
    voce.update(extra or {})
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-26s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# MARCHESA. Corpo: ancora nell'attaccatura della coda; zampe: nell'anca; testa: alla base del collo; orecchie e
# campanaccio: nel loro perno
# ---------------------------------------------------------------------------
def corpo():
    """Il corpo con una radice della coda bassa e tonda al posto del moncone in piedi: la coda ne esce bene da ogni parte."""
    vero = C.tubo

    def tubo(p, r, *a, **k):
        if tuple(p[0]) == (0, -0.40, 2.08):
            p, r = [(0, -0.60, 1.95), (0, -0.88, 1.945), (0, -0.955, 1.94), (0, -0.975, 1.94)], [0.19, 0.165, 0.125, 0.05]
        return vero(p, r, *a, **k)
    C.tubo = tubo
    try:
        return C.corpo()
    finally:
        C.tubo = vero


def g_mucca():
    A = {n: Vector(p) for n, p in C.ATTACCHI.items()}
    anca = {s: A[n] + Vector((0, 0, C.ALTEZZA_ANCA)) for s, n in ((-1, "zampa_sx"), (1, "zampa_dx"))}
    co = corpo()
    scatta("corpo", co, ancora=A["coda"], u=U_CORPO, punti={"testa": A["testa"], "anca-sx": anca[-1], "anca-dx": anca[1], "terra": (0, -0.69, 0), "mammella": (0, -0.80, 0.42)})
    for s, n, m in ((-1, "zampa_sx", "sx"), (1, "zampa_dx", "dx")):
        for p in C.POSE_ZAMPA:
            z = C.zampa(p, s).trasforma(T(A[n]))
            scatta("zampa-%s-%s" % (m, "terra" if p == "a_terra" else "calcio"), z, ancora=anca[s], u=U_CORPO, buca=co,
                   punti={"zoccolo": A[n] + (Vector((s * 0.56, -0.95, 0.90)) if p == "scalcia" else Vector((0, -0.07, 0.05)))})
    k = C.SCALA_TESTA
    for e in C.ESPRESSIONI:
        q = {("orecchio-sx" if s < 0 else "orecchio-dx"): C.attacco_orecchio(e, s) @ Vector((0, 0, 0)) for s in (-1, 1)}
        q["campana"] = Vector((0.02, -0.345, 0.02 + 0.262 * 1.05)) * k
        q["muso"] = Sc(k, k, k) @ C._telaio_testa(e) @ Vector((0, 0.45, -0.19))
        q["fronte"] = Sc(k, k, k) @ C._telaio_testa(e) @ Vector((0, 0, 0.45))
        scatta("testa-" + e, C.testa(e, None), u=U_TESTA, punti=q)
    for s, m in ((-1, "sx"), (1, "dx")):
        scatta("orecchio-" + m, C.orecchio("dritto", s).trasforma(Sc(k, k, k)), u=U_TESTA)
    for i in range(4):
        scatta("campanaccio-%d" % (i + 1), C.campanaccio(i).trasforma(Sc(k * 1.05, k * 1.05, k * 1.05)), ancora=(0, 0, 0.262 * k * 1.05), u=U_TESTA)


# ---------------------------------------------------------------------------
# CODA. «coda-<gradi>» è un pezzo di coda dritto e senza punte, sempre in verticale ma con la luce di quando pende di
# tanti gradi: il canvas lo taglia a fettine e lo stende lungo la curva. L'ancora è a metà della base.
# ---------------------------------------------------------------------------
GRADI = list(range(-120, 121, 20))
TRATTO = 0.20


def g_coda():
    r = 0.068
    for g in GRADI:
        c = Costruttore()
        v, f = C.tornio([(-0.4, 0), (-0.4, r), (0.6, r), (0.6, 0)], 8)
        c.aggiungi(v, f, mat("ruggine"))
        c.contorna(0.018)
        nome = "coda-%d" % g
        if FILTRO not in nome:
            continue
        C.svuota_scena().view_settings.exposure = 0.15
        luci(g)
        C.oggetto(c.mesh(nome))
        l = 0.088
        u0, v1, rx, ry = camera([-l, l], [0, TRATTO], U_CODA, 0, alzata=0)
        bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
        bpy.ops.render.render(write_still=True)
        META[nome] = {"u": U_CODA, "ancora": [round(-u0 * U_CODA, 2), round(v1 * U_CODA, 2)], "tratto": 1}
    for p in C.POSE_CIUFFO:
        scatta("ciuffo-" + p, C.ciuffo(p), u=U_CODA, espo=0.25)
    for i in range(4):
        scatta("fiocco-%d" % (i + 1), C.fiocco(i), ancora=(0, 0, 0.17), u=340)


# ---------------------------------------------------------------------------
# INSETTI: ancora al centro del corpo (testa e addome, senza ali né zampe), per farli girare quando volano via.
# «raggio» = metà della misura media del corpo, in unità
# ---------------------------------------------------------------------------
def _storditi():
    """Occhi a spirale anche per zanzara e farfalla: si sostituisce l'occhio mentre si costruisce il modello."""
    def spirale(c, M, r, *a, **k):
        c.aggiungi(*C.sfera(10, 7, r * 1.25), mat("bianco"), M=M @ Sc(1, 0.8, 1.05))
        C._spirale(c, M @ T((0, r * 1.05, 0)), r * 1.0)
    vero = C.occhio

    def con(f):
        def g():
            C.occhio = spirale
            try:
                return f("giu")
            finally:
                C.occhio = vero
        return g
    return {"mosca": lambda: C.mosca("su", True), "tafano": lambda: C.tafano("su", True), "oro": lambda: C.mosca("su", True, True),
            "zanzara": con(C.zanzara), "farfalla": con(C.farfalla), "lucciola": lambda: C.lucciola("giu", True)}


GIRO_INSETTI = {"mosca": 14, "tafano": 16, "zanzara": 22, "oro": 14, "farfalla": 8, "lucciola": 14}


def g_insetti():
    modelli = {"mosca": C.mosca, "tafano": C.tafano, "zanzara": C.zanzara, "oro": lambda a: C.mosca(a, oro=True), "farfalla": C.farfalla, "lucciola": C.lucciola}
    storditi = _storditi()
    fuori = ("ala", "nervatura", "nero", "contorno", "azzurro")

    def corpo(c, tipo):
        via = fuori + (("bianco",) if tipo == "farfalla" else ())
        q = [c.v[i] for fa, m in zip(c.f, c.m) if c.mats[m].name not in via for i in fa]
        return [p[0] for p in q], [piatto(p) for p in q]
    for tipo, f in modelli.items():
        cambia("bianco", "#C9E2FA" if tipo == "farfalla" else "bianco")      # celeste chiaro: sul contorno bianco le ali si leggono
        xs, vs = corpo(f("su").trasforma(Rz(GIRO_INSETTI[tipo])), tipo)
        if tipo == "zanzara":                       # le zampe sono dello stesso colore: si contano solo corpo e testa
            vs = [v for v in vs if v > 0.12]
            xs = [x for x in xs if abs(x) < 0.08]
        cx, cv = (min(xs) + max(xs)) / 2, (min(vs) + max(vs)) / 2
        raggio = round((max(xs) - min(xs) + max(vs) - min(vs)) / 4, 3)
        cambia("bianco", "#C9E2FA" if tipo == "farfalla" else "bianco")
        for ala in ("su", "giu", "stordito"):
            c = (storditi[tipo]() if ala == "stordito" else f(ala)).trasforma(Rz(GIRO_INSETTI[tipo]))
            scatta("%s-%s" % (tipo, ala), c, ancora=(cx, 0, cv / SU), u=U_INSETTI, espo=0.1, extra={"raggio": raggio})


# ---------------------------------------------------------------------------
# FIRMINO (senza cappello né sgabello: sono separati), secchio, gatto, giurati, appoggi
# ---------------------------------------------------------------------------
GIRO_FIRMINO = {"munge_1": 50, "munge_2": 50, "si_ripara": 26, "colpito": 18, "zuppo": 14, "pollice_su": 16, "in_piedi": 26, "cammina_1": 62, "cammina_2": 62}


def g_firmino():
    for p in C.POSE_FIRMINO:
        G = Rz(GIRO_FIRMINO[p])
        su = p == "si_ripara"                       # qui il cappello è fra le mani: resta attaccato
        M = G @ C.attacco_cappello(p)
        a, b = M @ Vector((0, 0, 0)), M @ Vector((0, 0, 0.1))
        extra = {} if su else {"cappello": round(math.atan2(b.x - a.x, piatto(b) - piatto(a)), 3)}
        scatta("firmino-" + p, C.firmino(p, su, False).trasforma(G), u=U_GENTE, extra=extra, punti={"cappello": a})
    scatta("cappello", C.cappello(), u=U_GENTE)
    scatta("sgabello", C.sgabello(), u=U_GENTE, punti={"seduta": (0, 0, 0.30)})


def g_roba():
    for l in C.LIVELLI:
        scatta("secchio-" + l, C.secchio(l), u=300, punti={"bocca": (0, 0, 0.40)})
    scatta("secchio-rovesciato", C.secchio_rovesciato(), u=250)
    for i, n in enumerate(("azzurro", "rosso", "panna")):
        scatta("coccarda-" + n, C.coccarda(n), u=260, ancora=(0, 0, 0.34))


def g_gatto():
    for p, g in (("seduto", -24), ("seduto_bocca", -24), ("scappa_1", 66), ("scappa_2", 66)):
        scatta("gatto-" + p, C.gatto(p).trasforma(Rz(g)), u=300)


ALTO_APPOGGIO = 1.17                               # dove si alzano gatto e giurati: la cima arriva dove dice Stalle.VICINI


def balle():
    """Due balle di fieno una sull'altra: il gatto ci salta sopra."""
    c = Costruttore()
    c.unisci(C.balla(1.0), M=Rz(6) @ Sc(1.0, 1, 1.19))
    c.unisci(C.balla(0.96), M=T((-0.02, 0, 0.585)) @ Rz(-7) @ Sc(0.96, 1, 1.22))
    return c


def podio():
    """Il banco della giuria: il giurato spunta da dietro."""
    c = Costruttore()
    L, H = 0.94, ALTO_APPOGGIO
    c.aggiungi(*C.blocco(L, 0.30, H - 0.04, 0.02), mat("panna"), M=T((0, 0, (H - 0.04) / 2)))
    c.aggiungi(*C.blocco(L + 0.10, 0.42, 0.08, 0.02), mat("legno"), M=T((0, 0, H - 0.04)))
    c.contorna(0.016)
    for i in range(5):
        c.aggiungi(*C.prisma([(-0.094, 0), (0.094, 0), (0, -0.17)], 0.02), mat("rosso"), M=T((-0.376 + 0.188 * i, -0.17, H - 0.08)), contorno=False)
    c.unisci(C.coccarda("azzurro"), M=T((0, -0.20, 0.27)) @ Sc(1.05, 1.05, 1.05))
    return c


def g_giuria():
    for n in C.GIURATI:
        for p in C.POSE_GIURATO:
            scatta("giurato-%s-%s" % (n, p), C.giurato(n, p).trasforma(Rz(-14)), u=300)
    scatta("podio", podio(), u=230, punti={"piano": (0, 0, ALTO_APPOGGIO)})
    scatta("balle", balle().trasforma(Rz(-8)), u=230, punti={"piano": (0, 0, ALTO_APPOGGIO)})


# ---------------------------------------------------------------------------
# POSTI: cielo, terreno, paglia e ombra della mucca insieme, con la camera di scena.png
# ---------------------------------------------------------------------------
FINESTRA = (-412, 412, -355, 305)          # punti attorno all'attaccatura: contiene 360x640 (scala 1) e 640x360 (scala 0,8) più la scorta
PX_POSTO = 1264
ESPONI = {"stalla": 0.0, "prato": -0.10, "fiera": -0.10, "notte": 0.15}
# colori schiariti perché coda (ruggine) e mosche (blu notte) si stacchino da pareti e cielo
TINTE = {"stalla": {"legno": "#D7A468", "asse_b": "#CB955A", "legno_scuro": "#A8713F", "lama": "#FFF1C4", "lama_asse": "#EBC78E", "legno_chiaro": "#DDB27A"},
         "notte": {"grano": "#F0CB62", "grano_b": "#E6BE55", "grano_c": "#F6D578", "paglia": "#EBBE48", "grano_scuro": "#C0983C", "filo_chiaro": "#FFE9A6"}}


def cambia(nome, colore):
    m = C._MAT.get(nome)
    if not m:
        return
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Emission Color" if nome == "lama" else "Base Color"].default_value = C.lineare(colore)


def g_fondali():
    occhio = lambda b: b + Vector((0, -SU, GIU)) * 20
    for n in C.FONDALI:
        if FILTRO not in n:
            continue
        nuova_scena()
        sc = C.svuota_scena()
        sc.render.film_transparent = False
        sc.view_settings.exposure = ESPONI[n]
        luci(notte=n == "notte")
        C.oggetto(C.fondale(n).mesh(n))
        pa = C.paglia()
        for d in (-6.7, 0, 6.7):                   # la lettiera continua ai lati (in orizzontale si vede)
            C.oggetto(pa.mesh("paglia"), T((d, 0.05 if d else 0, -0.006 if d else 0)))
        for nome, colore in TINTE.get(n, {}).items():
            cambia(nome, colore)
        if n == "notte":                            # il cielo di notte è un blu medio: mosche e coda ci si leggono sopra
            for i in range(14):
                m = C._MAT["cielo_notte_%d" % i]
                m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = C.lineare(C.sfuma("#86A6EC", "#3F5BB4", i / 13))
            for r, col in ((95, "#5470C6"), (72, "#6E89DA")):
                C._MAT["alone_%d" % r].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = C.lineare(col)
        o = C.oggetto(C.marchesa().mesh("mucca"))   # si vede solo la sua ombra
        o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        x0, x1, y0, y1 = FINESTRA
        mira, att = Vector((0, -0.6, 2.23)), Vector(C.ATTACCHI["coda"])
        pos = occhio(mira)
        cam = C.camera(sc, pos, mira)
        asse, alto = (mira - pos).normalized(), Vector((0, GIU, SU))
        q = att - pos
        fuoco = PT * q.dot(asse)                    # 96 punti per unità alla distanza dell'attaccatura
        y_att = -fuoco * q.dot(alto) / q.dot(asse)
        lato = x1 - x0
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.angle_x = 2 * math.atan(lato / 2 / fuoco)
        cam.data.shift_x = (x0 + x1) / 2 / lato
        cam.data.shift_y = -((y0 + y1) / 2 + y_att) / lato
        u = PX_POSTO / lato
        sc.render.resolution_x, sc.render.resolution_y = PX_POSTO, round((y1 - y0) * u)
        sc.render.filepath = os.path.join(USCITA, "posto-%s.png" % n)
        bpy.ops.render.render(write_still=True)
        META["posto-" + n] = {"u": round(u, 5), "ancora": [round(-x0 * u, 2), round(-y0 * u, 2)], "posto": 1}
        print("  posto-" + n, flush=True)


PERIODO = 4.2


def g_paglia():
    """Il bordo di paglia in primo piano (in orizzontale, davanti alla groppa): si ripete ogni PERIODO unità senza giunte."""
    rnd = random.Random(5)
    c = Costruttore()
    fili = [mat("paglia"), mat("grano_scuro"), materiale("filo_chiaro", "#FFE9A6"), mat("grano"), materiale("grano_c", "#F7D77A")]
    onda = lambda x: 0.20 + 0.035 * math.sin(2 * math.pi * x / PERIODO) + 0.03 * math.sin(6 * math.pi * x / PERIODO + 1)
    n = 24
    for i in range(-6, n + 6):
        a, b = PERIODO * i / n, PERIODO * (i + 1) / n
        c.aggiungi([(a, 0, -0.35), (b, 0, -0.35), (b, 0.12, onda(b)), (a, 0.12, onda(a))], [[0, 1, 2, 3]], fili[3], contorno=False)
    for k in range(520):
        x, q = rnd.uniform(0, PERIODO), rnd.random()
        z = -0.30 + (onda(x) + 0.32) * q
        l, w, a = rnd.uniform(0.18, 0.42), rnd.uniform(0.010, 0.018), rnd.gauss(0, 32) + (90 if k % 9 == 0 else 0)
        y = -0.03 - 0.25 * (1 - q) - rnd.uniform(0, 0.06)
        for d in (-PERIODO, 0, PERIODO):
            c.aggiungi([(-l / 2, 0, -w), (l / 2, 0, -w * 0.6), (l / 2, 0, w * 0.6), (-l / 2, 0, w)], [[0, 1, 2, 3]], fili[k % 5], M=T((x + d, y, z)) @ Rz(k * 37 % 50 - 25) @ Ry(-a), contorno=False)
    C.svuota_scena().view_settings.exposure = -0.1
    luci()
    C.oggetto(c.mesh("bordo-paglia"))
    u = 200
    cima = 0.46
    u0, v1, rx, ry = camera([0, PERIODO], [-0.22, cima], u, 0)
    bpy.context.scene.render.filepath = os.path.join(USCITA, "bordo-paglia.png")
    bpy.ops.render.render(write_still=True)
    META["bordo-paglia"] = {"u": u, "ancora": [0, round(v1 * u, 2)], "tratto": 1, "periodo": PERIODO}
    print("  bordo-paglia %dx%d" % (rx, ry), flush=True)


GRUPPI = {"mucca": g_mucca, "coda": g_coda, "insetti": g_insetti, "firmino": g_firmino, "roba": g_roba, "gatto": g_gatto, "giuria": g_giuria, "paglia": g_paglia, "fondali": g_fondali}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        if g not in GRUPPI:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s)" % (g, ", ".join(GRUPPI)))
        print("==", a, flush=True)
        META.clear()
        mp = os.path.join(USCITA, "meta-%s.json" % g)
        if FILTRO and os.path.exists(mp):
            META.update(json.load(open(mp)))
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(mp, "w"))


if __name__ == "__main__":
    principale()
