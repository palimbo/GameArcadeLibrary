# -*- coding: utf-8 -*-
"""
La Corda la Giri Tu - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py saltatori cortili     # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py saltatori:papera      # solo gli sprite del gruppo il cui nome contiene «papera»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in .prove/saltacorda-sprite/grezzi/
(o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni sprite e un meta-<gruppo>.json: gruppi
diversi si possono lanciare insieme. Poi atlante.py li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png, la stessa su cui sono tarate le misure del motore: di fronte, alzata di 23,9 gradi,
68 punti per unità sulla linea della fila. Gli sprite sono ortografici; i quattro cortili sono in prospettiva, resi
in un'immagine sola (terreno e fondale insieme, quindi nessuna giunta) che copre i due orientamenti: vedi FINESTRA.
Punti: unità del modello dall'ancora, x a destra, y IN GIÙ (come il canvas).
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Ry, Rz, Sc, T, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "saltacorda-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
OCCHIO, MIRA = Vector((0, -12.2, 5.9)), Vector((0, 0, 0.5))       # la camera di scena.png
ALZATA = math.atan2(OCCHIO.z - MIRA.z, -OCCHIO.y)
SU, GIU = math.cos(ALZATA), math.sin(ALZATA)
PT = 68                                   # punti del canvas per unità, sulla linea della fila
U_ANIMALI = 256                           # px dell'immagine per unità: 3,8 per punto, nitidi anche sui telefoni a tripla densità
U_GENTE = 230
ESPOSIZIONE = -0.15                       # un filo sotto: papera e capra sono bianche e si devono vedere le facce del modello
META = {}
FILTRO = ""


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100


def luci(sera=False):
    """Il sole basso dopo il temporale, come in scena.png. Sul tetto è sera: più fresco, coi colori ancora vivi."""
    sc = bpy.context.scene
    if sera:
        C.mondo(sc, "#AFA8EE", 0.80)
        C.luce("sole", 1.5, "#FFD9C0", direzione=(0.30, 0.62, -1.0), ang=12)
        C.luce("riempimento", 0.6, "#D9CCFF", direzione=(-0.35, 1.0, -0.25), ang=30)
        return
    C.mondo(sc, "#CDD5FA", 0.85)
    C.luce("sole", 2.9, "#FFF1DC", direzione=(0.30, 0.62, -1.0), ang=6)
    C.luce("riempimento", 1.0, "#FFF0F2", direzione=(-0.35, 1.0, -0.25), ang=30)


def camera(xs, vs, u, margine=0.04):
    """Camera ortografica alzata di ALZATA: sullo schermo un punto sta a (x, z * SU + y * GIU)."""
    sc = bpy.context.scene
    su, dietro = Vector((0, GIU, SU)), Vector((0, -SU, GIU))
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
    cam.rotation_euler = (math.pi / 2 - ALZATA, 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return u0, v1, rx, ry


piatto = lambda p: p[2] * SU + p[1] * GIU


def scatta(nome, c, ancora=(0, 0, 0), punti=None, u=U_ANIMALI, extra=None):
    if FILTRO not in nome:
        return
    C.svuota_scena().view_settings.exposure = ESPOSIZIONE
    luci()
    C.oggetto(c.mesh(nome))
    u0, v1, rx, ry = camera([p[0] for p in c.v], [piatto(p) for p in c.v], u)
    voce = {"u": u, "ancora": [round((ancora[0] - u0) * u, 2), round((v1 - piatto(ancora)) * u, 2)]}
    if punti:
        voce["punti"] = {n: [round(p[0] - ancora[0], 3), round(piatto(ancora) - piatto(p), 3)] for n, p in punti.items()}
    voce.update(extra or {})
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# SALTATORI: ancora a terra sotto il corpo. «testa» = in mezzo agli occhi, «cima» = il punto più alto
# ---------------------------------------------------------------------------
GIRO = {"rana": 16, "papera": 28, "coniglio": 14, "capra": 40, "ippopotamo": 12, "tartaruga": 30}
_occhi = []
_occhio = C.occhio


def _spia(c, *a, **k):
    """Segna quali vertici sono occhi: dopo pose, capriole e giri di tutto il modello si ritrova dov'è la testa."""
    n = len(c.v)
    _occhio(c, *a, **k)
    _occhi.append((n, len(c.v)))


C.occhio = _spia


def testa(c):
    """Il centro degli occhi che si vedono (quelli nascosti sono ridotti a un punto)."""
    q = []
    for a, b in _occhi:
        p = [Vector(v) for v in c.v[a:b]]
        if max((x - p[0]).length for x in p) > 0.02:
            q += p
    return sum(q, Vector((0, 0, 0))) / len(q)


def g_saltatori():
    for n, f in C.ANIMALI.items():
        centro = None
        for p in C.POSE_ANIMALI[n]:
            _occhi.clear()
            c = f(p).trasforma(Rz(GIRO[n] * (0.5 if p == "gambe_aria" else 1)))
            xs = [v[0] for v in c.v]
            mezzo = (min(xs) + max(xs)) / 2
            if p == "fermo":
                centro = mezzo
            # l'ancora è a metà del corpo in piedi, la stessa per tutte le pose; chi è caduto si appoggia sulla testa
            anc = (mezzo if p == "gambe_aria" else centro, 0, 0)
            cima = max(c.v, key=piatto)
            scatta("%s-%s" % (n, p), c, ancora=anc, punti={"testa": testa(c), "cima": (testa(c)[0], cima[1], cima[2])})


# ---------------------------------------------------------------------------
# BETTOLINA, IL SUO BRACCIO E IL PALETTO
# ---------------------------------------------------------------------------
GIRO_BETTOLINA = {"attenta": 48, "esulta": 30, "bocca_coperta": 34, "annodata": 12}
GIRO_PALETTO = -14


def g_bettolina():
    for p in C.POSE_BETTOLINA:
        g = Rz(GIRO_BETTOLINA[p])
        _occhi.clear()
        c = C.bettolina(p)
        dz = -min(v[2] for v in c.v)          # già appoggiata: la spalla segue la posa
        su = {"esulta": 0.03, "bocca_coperta": -0.035, "annodata": -0.02}.get(p, 0)
        mb = T((0, 0, su)) @ Ry(-3 if p == "esulta" else (5 if p == "annodata" else 0)) @ Rx(-3 if p == "esulta" else (5 if p == "bocca_coperta" else 2))
        c.trasforma(g)
        scatta("bettolina-" + p, c, u=U_GENTE, punti={"spalla": g @ mb @ C.SPALLA + Vector((0, 0, dz - C.SPESS)), "testa": testa(c)})
    # il braccio steso verso destra, nel piano dello schermo: il canvas lo ruota attorno alla spalla e lo allunga fino al pugno
    b = C.braccio()
    b.trasforma(Ry(-90)).trasforma(Rx(-math.degrees(ALZATA)))
    scatta("braccio", b, u=U_GENTE, punti={"pugno": (C.LUNGO_BRACCIO, 0, 0)})


def g_paletto():
    for p in ("dritto", "storto"):
        m = T((0, 0, 0.07)) @ Ry(13 if p == "storto" else 0) @ T((0, 0, -0.07))
        an = Rz(GIRO_PALETTO) @ m @ Vector((-0.118 - 0.040 - 0.03, 0, C.ALTO_GANCIO - 0.08))
        scatta("paletto-" + p, C.paletto(p).trasforma(Rz(GIRO_PALETTO)), u=U_GENTE, punti={"anello": an, "testa": Rz(GIRO_PALETTO) @ m @ Vector((0, -0.12, 0.80))})


# ---------------------------------------------------------------------------
# OMBRE, EFFETTI, ROBA DEL CORTILE
# ---------------------------------------------------------------------------
def g_effetti():
    scatta("ombra", C.ombra(), u=120)
    scatta("ombra-oro", C.ombra(True), u=150)
    for i in range(3):
        scatta("spruzzo-%d" % i, C.spruzzo(i + 1), u=170)
    scatta("polvere", C.polvere(), u=150)
    scatta("stelline", C.stelline(), u=170)


_tratto, _strato = C.tratto, [0]


def _tratto_a_strati(punti, largo, z=0.0, chiuso=False):
    """I segni di gesso che si incrociano stanno a quote appena diverse: sullo stesso piano farebbero macchie nere."""
    _strato[0] = (_strato[0] + 1) % 40
    return _tratto(punti, largo, z + 0.0004 * _strato[0], chiuso)


C.tratto = _tratto_a_strati


def g_roba():
    scatta("pane-marmellata", C.pane_marmellata().trasforma(Rz(14)), u=190)
    scatta("borraccia", C.borraccia(), u=190)
    for k in C.COLORI_CARTELLA:
        scatta("cartella-" + k, C.cartella(k).trasforma(Rz(14)), u=170)
    scatta("gessi", C.gessi(), u=190)
    scatta("campana", C.campana(0.33).trasforma(Rz(-3)), u=130)
    scatta("disegni", C.disegni(), u=130)
    for t in C.TESTE:                      # la testa di ogni corda, per il menu e per la mano di Bettolina
        scatta("testa-" + t, C.testa_corda(t), u=150)


def g_mamma():
    for i, p in enumerate(("chiama", "mestolo")):
        scatta("mamma-" + p, C.finestra(p), u=170)


# ---------------------------------------------------------------------------
# CORTILI: terreno e fondale insieme, con la camera di scena.png. L'origine è a terra a metà della corda.
# ---------------------------------------------------------------------------
FINESTRA = (-240, 424, -362, 302)          # x0, x1, y0, y1 in punti attorno all'origine: contiene 360x640 e 640x360 più 12 punti di scorta
PX_CORTILE = 1022                          # due per due fanno una pagina
ESPONI = {"casa": -0.10, "scuola": -0.50, "spiaggia": -0.55, "tetto": 0.0}         # sabbia e muro celeste sarebbero bruciati
SCALA_FONDO = {"casa": 0.88, "scuola": 0.80, "spiaggia": 0.92, "tetto": 0.80}      # il palazzo un po' più piccolo: si vede anche il piano di sopra


def cortile(n):
    """Terreno (senza l'arco giallo: quello lo disegna il canvas) e fondale, ripetuti ai lati finché riempiono la finestra."""
    vero, C.fetta_di_terra = C.fetta_di_terra, Costruttore
    t = C.TERRENI[n]()
    C.fetta_di_terra = vero
    # ogni scatola del palazzo ha uno spessore appena diverso: due facce sullo stesso piano farebbero quadratini neri
    scatola, conta = C.scatola, [0]

    def unica(sx, sy, sz):
        conta[0] = (conta[0] + 1) % 23
        return scatola(sx, sy + 0.0011 * conta[0], sz)
    C.scatola = unica
    f, k = C.FONDALI[n](), SCALA_FONDO[n]
    C.scatola = scatola
    luna = {i for fa, m in zip(f.f, f.m) if f.mats[m].name == "luna" for i in fa}       # più bassa, se no resta fuori
    f.v = [(x, y, z - 1.15) if i in luna else (x, y, z) for i, (x, y, z) in enumerate(f.v)]
    tutto = Costruttore()
    for d in (-14, 0, 14):
        tutto.unisci(t, T((d, 0, -0.002 if d else 0)))
    for d in (-12, 0, 12):
        tutto.unisci(f, T((d * k, C.DIETRO + (0.08 if d else 0), 0)) @ Sc(k))      # un pelo più indietro: due facce sullo stesso piano farebbero macchie
    return tutto


def g_cortili():
    for n in C.FONDALI:
        if FILTRO not in n:
            continue
        sc = C.svuota_scena()
        sc.render.film_transparent = False
        sc.view_settings.exposure = ESPONI[n]
        luci(n == "tetto")
        C.oggetto(cortile(n).mesh(n))
        x0, x1, y0, y1 = FINESTRA
        cam = C.camera(sc, OCCHIO, MIRA, gradi_y=39)
        # punti per unità alla distanza dell'origine e dove cade l'origine rispetto al centro dell'immagine
        fuoco = 320 / math.tan(math.radians(19.5))
        asse, alto = (MIRA - OCCHIO).normalized(), Vector((0, GIU, SU))
        o = -OCCHIO
        y_origine = -fuoco * o.dot(alto) / o.dot(asse)                # in giù dal centro
        lato = x1 - x0
        cam.data.angle_y = 2 * math.atan(lato / 2 / fuoco)
        cam.data.shift_x = (x0 + x1) / 2 / lato
        cam.data.shift_y = -((y0 + y1) / 2 + y_origine) / lato
        sc.render.resolution_x = sc.render.resolution_y = PX_CORTILE
        sc.render.filepath = os.path.join(USCITA, "cortile-%s.png" % n)
        bpy.ops.render.render(write_still=True)
        u = PX_CORTILE / lato
        META["cortile-" + n] = {"u": round(u, 5), "ancora": [round(-x0 * u, 2), round(-y0 * u, 2)], "cortile": 1}
        print("  cortile-%s  (scala alla fila %.2f punti per unità)" % (n, fuoco / o.dot(asse)), flush=True)


GRUPPI = {"saltatori": g_saltatori, "bettolina": g_bettolina, "paletto": g_paletto, "effetti": g_effetti, "roba": g_roba, "mamma": g_mamma, "cortili": g_cortili}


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
