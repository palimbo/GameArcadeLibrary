# -*- coding: utf-8 -*-
"""
La Palla di Zia Berta - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py gru palle           # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py blocchi:vetro       # solo gli sprite del gruppo il cui nome contiene «vetro»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/zberta-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni
fotogramma e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina del gioco.

Punto di vista: di lato, ortografico, alzato di 10 gradi. Le misure sono in BLOCCHI GIÀ SULLO SCHERMO:
i modelli si allungano in altezza di 1/cos(10°), così una riga dell'edificio è alta esattamente 1.
Quello che gira nel canvas (palle, cocci, catena, freccia) non si allunga (tondo=True).
Punti: blocchi dall'ancora, x a destra, y IN GIÙ. L'ingrandimento k è già dentro lo sprite.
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
from costruisci import Costruttore, T, Sc, Ry, Rz, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "zberta-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
KY, KZ = math.sin(math.radians(C.ELEVAZIONE)), math.cos(math.radians(C.ELEVAZIONE))
U = 90                             # px dell'immagine per blocco: 3 per punto in verticale, 3,5 in orizzontale
U_FONDO = 45                       # fondali: sagome piatte, basta la metà
ORLO = 0.02                        # quanto i pezzi che si accostano entrano l'uno nell'altro (blocchi)
META = {}
FILTRO = ""

# ingrandimento rispetto alle misure di costruisci.py
K = {"gru": 0.90, "berta": 1.12, "salva": {"cuccia": 0.78, "pianoforte": 0.74, "nano": 0.88, "statua": 0.76},
     "bassotto": 0.95, "serbatoio": 0.93, "silo": 1.0, "insegna": 0.87, "piccione": 1.35, "condominio": 0.80,
     "signora": 1.10, "camioncino": 0.90, "cartello": 1.05, "cono": 0.80, "erbaccia": 0.9, "coccio": 1.3, "polvere": 1.0}


# ---------------------------------------------------------------------------
# scena, luce, camera
# ---------------------------------------------------------------------------
def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    return sc


def uv(p, z=1.0):
    """Punto del modello -> (u, v) sullo schermo, v verso l'alto; z = allungamento in altezza."""
    return p[0], p[1] * KY + p[2] * z * KZ


def camera_orto(u0, u1, v0, v1, k):
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((u1 - u0) * k - 1e-4)), max(8, math.ceil((v1 - v0) * k - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cd.clip_start, cd.clip_end = 0.01, 400
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    uc, vc = u0 + rx / k / 2, v1 - ry / k / 2
    cam.location = Vector((uc, 0, 0)) + Vector((0, KY, KZ)) * vc - Vector((0, KZ, -KY)) * 60
    cam.rotation_euler = (math.radians(90 - C.ELEVAZIONE), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scatta(nome, c, ancora=(0, -0.5, 0), punti=None, k=1.0, u=U, extra=None, margine=0.03, finestra=None, copie=(),
           tondo=False, luce=1.0, lume=None, maschera=None, gruppo=None):
    """Un modello (Costruttore) -> uno sprite. ancora e punti in coordinate del modello.
    finestra = (u0, u1, v0, v1) in unità del modello dall'ancora, v in su: taglio esatto.
    copie = spostamenti (x, y, z) a cui ripetere il modello, per i pezzi che si accostano.
    maschera = Costruttore che nasconde senza vedersi (la cabina davanti a Berta)."""
    if FILTRO not in nome:
        return
    sc = C.svuota_scena()
    C.luci_cantiere(forza=3.7 * luce)
    z = 1.0 if tondo else 1 / KZ
    S = Sc(k, k, k * z)
    me = c.mesh(nome)
    for d in [(0, 0, 0)] + list(copie):
        C.oggetto(me, S @ T(d))
    if maschera:
        C.oggetto(maschera.mesh("maschera"), S).is_holdout = True
    if lume:
        ld = bpy.data.lights.new("lume", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 30, C.lineare("#FFF1D6")[:3], 0.25
        ob = bpy.data.objects.new("lume", ld)
        sc.collection.objects.link(ob)
        ob.location = S @ Vector(lume)
    a0, b0 = uv(ancora, z)
    if finestra:
        u0, u1, v0, v1 = (a0 + finestra[0]) * k, (a0 + finestra[1]) * k, (b0 + finestra[2]) * k, (b0 + finestra[3]) * k
    else:
        q = [uv(p, z) for p in c.v]
        u0, u1 = min(p[0] for p in q) * k - margine, max(p[0] for p in q) * k + margine
        v0, v1 = min(p[1] for p in q) * k - margine, max(p[1] for p in q) * k + margine
    rx, ry = camera_orto(u0, u1, v0, v1, u)

    def giu(p):
        a, b = uv(p, z)
        return [round((a - a0) * k, 3), round((b0 - b) * k, 3)]
    voce = {"u": u, "ancora": [round((a0 * k - u0) * u, 2), round((v1 - b0 * k) * u, 2)]}
    if punti:
        voce["punti"] = {n: giu(p) for n, p in punti.items()}
    if finestra:
        voce["fisso"] = True
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-30s %4dx%-4d" % (nome, rx, ry), flush=True)


def senza(c, via):
    """Copia del modello senza le facce per cui via(materiale, contornata, punti) è vero."""
    d = Costruttore()
    for fa, mi, b in zip(c.f, c.m, c.bordo):
        p = [c.v[i] for i in fa]
        if not via(c.mats[mi].name, b, p):
            d.aggiungi(p, [list(range(len(p)))], c.mats[mi], contorno=b)
    return d


def alla_base(c):
    return c.appoggia(C.zmin_visibile(c))


# ---------------------------------------------------------------------------
# LA GRU (tutta con k = 0,9): torre e braccio sono pezzi che si ripetono
# ---------------------------------------------------------------------------
def berta_seduta(posa, vestaglia="corallo"):
    k = K["berta"]
    c = Costruttore()
    # più in basso che nei .glb: casco e pugni alzati devono stare sotto la tendina (i piedi li copre il pannello)
    c.unisci(C.berta(posa, vestaglia), T(C.BERTA_IN_CABINA + Vector((0, 0, -0.24))) @ Rz(24) @ Sc(k, k, k))
    return c


LUME = (0.5, -1.75, 1.25)


def g_gru():
    k, o = K["gru"], ORLO
    # base: ancora dove i cingoli davanti toccano terra
    scatta("gru-base", alla_base(C.gru_base()), ancora=(0, -1.1, 0), k=k,
           punti={"cabina": C.GRU_CABINA, "torre": C.GRU_TORRE})
    # torre: una sezione alta 1, ancora in basso al centro
    c = C.gru_torre()
    scatta("gru-torre", c, ancora=(0, 0, 0), k=k, copie=[(0, 0, i) for i in (-2, -1, 1, 2)], finestra=(-0.45, 0.45, -o, 1 + o),
           extra={"passo": k})
    # braccio: testa (sull'asse della torre), tratto lungo 1 che si ripete, punta
    c = senza(C.gru_braccio(), lambda m, b, p: m == "asfalto" and not b)          # i tiranti li tira il gioco
    scatta("gru-braccio-testa", c, ancora=(0, 0, 0), k=k, finestra=(-1.2, 1 + o, -0.62, 1.86), punti={"cima": (0, 0, 1.55), "coda": (-0.9, 0, 0.55)})
    scatta("gru-braccio-tratto", c, ancora=(3, 0, 0), k=k, finestra=(-o, 1 + o, -0.12, 0.70), extra={"passo": k})
    scatta("gru-braccio-punta", c, ancora=(7, 0, 0), k=k, finestra=(-o, 1.12, -0.12, 0.70))
    scatta("gru-carrello", C.gru_carrello(), ancora=(0, 0, 0), k=k, extra={"alto": round(C.CARRELLO_ALTO * k, 3)}, punti={"rotaia": (0, 0, C.CARRELLO_ALTO)})


def g_cabina():
    k = K["gru"]
    cab = C.gru_cabina()
    scatta("cabina", cab, ancora=(0, 0, 0), k=k, lume=LUME, punti={"berta": (0.12, -0.4, 1.25), "lampeggiante": (0.55, -0.45, 2.2)})
    for i in range(1, 8):                                    # giravolta: 45 gradi per volta, con Berta aggrappata al casco
        c = Costruttore()
        c.unisci(cab, Rz(45 * i))
        c.unisci(berta_seduta("si_aggrappa"), Rz(45 * i))
        scatta("cabina-giro-%d" % i, c, ancora=(0, 0, 0), k=k, lume=LUME if i in (1, 6, 7) else None)      # di spalle il lume macchierebbe la lamiera


def g_berta():
    k = K["gru"]
    # guscio della cabina senza contorno: copre Berta e non si vede
    guscio = senza(C.gru_cabina(), lambda m, b, p: m.startswith("contorno_"))
    for v in C.VESTAGLIE:
        for posa in C.POSE_BERTA:
            n = "berta-%s%s" % (posa.replace("_", "-"), "" if v == "corallo" else "-" + v)
            scatta(n, berta_seduta(posa, v), ancora=(0, 0, 0), k=k, maschera=guscio, lume=LUME, u=110)
    for posa in ("esulta", "mani_in_faccia"):                # figura intera per menu e fine partita
        c = Costruttore()
        c.unisci(C.berta(posa), Rz(8))
        scatta("berta-intera-" + posa.replace("_", "-"), c, ancora=(0, -0.1, 0), k=2.0, u=110)


# ---------------------------------------------------------------------------
# PALLE E CATENA (non si allungano: girano nel canvas)
# ---------------------------------------------------------------------------
def g_palle():
    for t in C.PALLE[:-1]:                                   # la riserva è la stessa palla a 2/3
        p = C.palla(t)
        for i in range(12):                                  # 30 gradi per volta, in senso orario
            c = Costruttore()
            c.unisci(p, Ry(30 * i))
            a = math.radians(30 * i)
            scatta("palla-%s-%d" % (t, i), c, ancora=(0, 0, 0), tondo=True, extra={"raggio": C.R_PALLA},
                   punti={"occhiello": (C.PALLA_OCCHIELLO * math.sin(a), 0, C.PALLA_OCCHIELLO * math.cos(a))})
    for n, g in (("maglia-a", 25), ("maglia-b", 115)):
        c = Costruttore()
        c.unisci(C.catena_maglia(), Rz(g))
        scatta(n, c, ancora=(0, 0, 0), tondo=True, extra={"passo": C.PASSO_CATENA})


# ---------------------------------------------------------------------------
# BLOCCHI: interi e crepati si accostano senza fughe; spezzati sono sagome libere
# ---------------------------------------------------------------------------
def mattone_continuo():
    """Come C._mattone, ma la fila sfalsata continua nel blocco accanto: niente riga sul confine."""
    c = Costruttore()
    c.box(materiale("fuga", "fuga", rough=0.9), (0, 0, 0.5), (1.0, 0.97, 1.0))
    tre = [materiale("mattone", "mattone", rough=0.85), materiale("mattone_chiaro", "#C66A50", rough=0.85),
           materiale("mattone_scuro", "#A04531", rough=0.85)]
    for j, riga in enumerate((((-0.5, 0, 0), (0, 0.5, 1)), ((-0.5, -0.25, 0), (-0.25, 0.25, 2), (0.25, 0.5, 0)),
                              ((-0.5, 0, 1), (0, 0.5, 0)), ((-0.5, -0.25, 0), (-0.25, 0.25, 0), (0.25, 0.5, 0)))):
        for a, b, m in riga:
            a1 = a if j % 2 and a == -0.5 else a + 0.018
            b1 = b if j % 2 and b == 0.5 else b - 0.018
            c.box(tre[m], ((a1 + b1) / 2, 0, 0.25 * (j + 0.5)), (b1 - a1, 1.0, 0.25 - 0.036), contorno=False)
    return c


def g_blocchi():
    o = ORLO
    lato, crepe, mattone = C.L_, C.CREPE, C._mattone
    for t in C.MATERIALI:
        larga = 3 if t == "trave" else 1
        C.L_, C._mattone = 1.0, mattone_continuo
        C.CREPE = [[(p, w * 1.35) for p, w in d] for d in crepe]          # crepe larghe: si vedono a 26 punti
        for s in ("intero", "crepato"):
            c = C.blocco(t, s)
            if t == "trave":
                c.trasforma(Sc(3 / 2.97, 1, 1))
            if t == "legno":                                             # fondo pieno fra una cassa e l'altra
                c.box(materiale("legno_scuro", "#8F6239", rough=0.85), (0, 0.015, 0.4775), (1.0, 0.96, 1.015), contorno=False)
            if (t, s) == ("mattone", "crepato"):                         # via il quadrato nero nell'angolo
                c = senza(c, lambda n, b, p: n == "crepa" and min(q[0] for q in p) > 0.28 and min(q[2] for q in p) > 0.70)
            if (t, s) == ("trave", "crepato"):                           # crepe scure su ferro scuro: orlo chiaro sotto
                chiaro, nero, bvh = materiale("orlo_crepa", "riflesso", rough=0.6), materiale("crepa", "crepa", rough=1.0), C.albero(c)
                for x, v in ((0.02, 1), (-0.85, -1), (0.98, 1)):
                    pt = [(x, 1.04), (x + 0.09 * v, 0.84), (x - 0.07 * v, 0.64), (x + 0.12 * v, 0.40), (x + 0.02 * v, 0.14)]
                    C.crepa(c, pt, 0.24, chiaro, bvh=bvh, sporge=0.02)
                    C.crepa(c, pt, 0.13, nero, bvh=bvh, sporge=0.04)
            m = larga / 2
            # via il contorno sui lati che toccano altri blocchi: farebbe una riga a ogni giunta
            c = senza(c, lambda n, b, p: n.startswith("contorno_") and (max(q[2] for q in p) < 0.001 or min(abs(q[0]) for q in p) > m - 0.001))
            scatta("blocco-%s-%s" % (t, s), c, copie=[(-larga, 0, 0), (larga, 0, 0)] + [(i * larga, 0, -1) for i in (-1, 0, 1)], finestra=(-m - o, m + o, -o, 1.30 if t == "trave" else 1.22),
                   extra={"celle": [larga, 1]})
        C.L_, C._mattone, C.CREPE = lato, mattone, crepe
        scatta("blocco-%s-spezzato" % t, C.blocco(t, "spezzato"), extra={"celle": [larga, 1]})


# ---------------------------------------------------------------------------
# PEZZI SPECIALI
# ---------------------------------------------------------------------------
def g_speciali():
    k = K["serbatoio"]
    for s in ("intero", "bucato", "spezzato"):
        scatta("serbatoio-" + s, alla_base(C.serbatoio(s)), k=k, extra={"celle": [1, 2]}, punti={"buco": C.BUCO_SERBATOIO} if s == "bucato" else None)
    for s in C.STATI_CIMINIERA:
        scatta("ciminiera-" + s, alla_base(C.ciminiera(s)), extra={"celle": [1, 1]}, punti={"fumo": (0, 0, 1)} if s == "cima" else None)
    for s in C.STATI:
        scatta("silo-" + s, alla_base(C.silo(s)), extra={"celle": [2, 3]})
    # insegna a pezzi: la freccia gira attorno al bullone che resta
    k = K["insegna"]
    acc, asf = materiale("acciaio", "acciaio", rough=0.4, metal=0.35), materiale("asfalto", "asfalto", rough=0.7)
    b1, b2 = (-0.28, 0, 0.36), (0.85, 0, 0.36)
    fr = C._freccia()
    for x in (b1[0], b2[0]):
        fr.box(acc, (x, 0, 0.3), (0.12, 0.08, 0.22))
    scatta("insegna-freccia", fr.contorna(0.02), ancora=b2, k=k, tondo=True, punti={"bullone1": b1, "bullone2": b2, "punta": (-1.15, 0, 0)}, extra={"celle": [2, 1]})
    m = Costruttore()
    m.box(asf, (0.28, 0, 0.38), (1.7, 0.16, 0.12))
    scatta("insegna-mensola", m.contorna(0.02), ancora=b2, k=k, tondo=True, punti={"bullone1": b1, "bullone2": b2})
    b = Costruttore()
    b.cil(materiale("bulloni", "riflesso", rough=0.35, metal=0.3), (0, 0, 0), 0.095, 0.1, R=C.Rx(90), seg=6)
    scatta("insegna-bullone", b.contorna(0.02), ancora=(0, 0, 0), k=k, tondo=True)
    scatta("insegna-spezzata", alla_base(C.insegna("spezzata")), k=k, ancora=(0, -0.1, 0), extra={"celle": [2, 1]})


# ---------------------------------------------------------------------------
# DA SALVARE: qui hanno il contorno scuro; il bordo turchese tutto attorno lo aggiunge atlante.py («alone»)
# ---------------------------------------------------------------------------
def g_salva():
    contorna = Costruttore.contorna
    Costruttore.contorna = lambda c, spess, colore="crepa": contorna(c, 0.024 if colore == "salva" else spess, "crepa")
    ks = K["salva"]
    rotto = {"celle": [1, 1]}
    cella = {"celle": [1, 1], "alone": "salva"}
    for s, n in (("col_bassotto", "cuccia-cane"), ("vuota", "cuccia-vuota"), ("schiacciata", "cuccia-schiacciata")):
        scatta(n, alla_base(C.cuccia(s)), k=ks["cuccia"], extra=rotto if s == "schiacciata" else cella, punti=None if s == "schiacciata" else {"porta": (0, -0.5, 0.05)})
    for n, f in (("pianoforte", C.pianoforte), ("nano", C.nano), ("statua", C.statua)):
        a = (0.06, -0.5, 0) if n == "nano" else (0, -0.5, 0)
        scatta(n, alla_base(f()), k=ks[n], extra=cella, ancora=a)
        scatta(n + "-" + ("schiacciata" if n == "statua" else "schiacciato"), alla_base(f(True)), k=ks[n], extra=rotto)
    z0 = C.zmin_visibile(C.bassotto("seduto"))
    for p in C.POSE_BASSOTTO:
        c = C.bassotto(p)
        c.appoggia(z0)
        n = "bassotto-seduto" if p == "seduto" else "bassotto-corsa-%d" % (int(p[-1]) - 1)
        scatta(n, c, k=K["bassotto"], ancora=(0, -0.1, 0), extra={"alone": "salva"})
    Costruttore.contorna = contorna


# ---------------------------------------------------------------------------
# CANTIERE E ABITANTI
# ---------------------------------------------------------------------------
def suolo():
    """Terreno lungo 4 con due file di lastre e il sottosuolo fin sotto la fascia di comando."""
    c = Costruttore()
    t = C.terreno()
    c.unisci(t, T((0, 1.5, 0)))
    c.unisci(t, T((0, -1.5, 0)))
    c.box(materiale("sottosuolo", "#8C6A40", rough=1.0), (0, -1.5, -3.5), (4.0, 3.0, 5.0), contorno=False)
    r = random.Random(9)
    for i in range(11):
        v, f = C.ico(1, 1.0)
        c.aggiungi(v, f, (materiale("sasso_a", "#A07C4E", rough=1.0), materiale("sasso_b", "#7A5B36", rough=1.0))[i % 2],
                   M=T((-1.7 + 0.34 * i, -3.0, r.uniform(-3.2, -1.2))) @ Sc(r.uniform(0.07, 0.17), 0.05, r.uniform(0.05, 0.11)), contorno=False)
    return c


def g_cantiere():
    o = ORLO
    scatta("terreno", suolo(), copie=[(-4, 0, 0), (4, 0, 0)], finestra=(-2 - o, 2 + o, -3.6, 0.66), u=72, extra={"passo": 4})
    scatta("recinzione", C.recinzione(), ancora=(0, 0, 0), copie=[(-4, 0, 0), (4, 0, 0)], finestra=(-2 - o, 2 + o, -0.05, 1.68), u=72, extra={"passo": 4})
    scatta("cartello", alla_base(C.cartello()), ancora=(0, -0.05, 0), k=K["cartello"], u=100,
           punti={"campo0": (-0.75, -0.095, 1.665), "campo1": (0.75, -0.095, 0.815)})
    scatta("cono", alla_base(C.cono()), ancora=(0, -0.2, 0), k=K["cono"])
    scatta("erbaccia", C.erbaccia(), ancora=(0, 0, 0), k=K["erbaccia"])
    scatta("camioncino", alla_base(C.camioncino()), ancora=(0, -0.6, 0), k=K["camioncino"])


def g_abitanti():
    k = K["condominio"]
    c = Costruttore()                                        # specchiato: la finestra della signora sta dalla parte dell'edificio
    c.unisci(C.condominio(), Sc(-1, 1, 1))
    f = C.FINESTRA_SIGNORA
    scatta("condominio", alla_base(c), ancora=(0, -0.65, 0), k=k, u=80, punti={"finestra": (-f.x, f.y, f.z), "spigolo": (-1.6, -0.65, 0)})
    for p in C.POSE_SIGNORA:
        c = Costruttore()
        c.unisci(senza(C.signora(p), lambda m, b, q: max(v[2] for v in q) < -0.03), Sc(-1, 1, 1))     # il mattarello nascosto
        scatta("signora-" + p, c, ancora=(0, 0, 0), k=K["signora"], u=110)
    z0 = C.zmin_visibile(C.piccione("fermo"))
    for p in C.POSE_PICCIONE:
        c = C.piccione(p)
        n = "piccione-fermo" if p == "fermo" else "piccione-volo-%d" % (int(p[-1]) - 1)
        scatta(n, c, ancora=(0, 0, z0) if p == "fermo" else (0, 0, 0.2), k=K["piccione"], u=100)


# ---------------------------------------------------------------------------
# DETRITI, POLVERE, ACQUA, SCINTILLE
# ---------------------------------------------------------------------------
def g_effetti():
    for t in C.MATERIALI:
        for i in range(6):
            scatta("coccio-%s-%d" % (t, i), C.coccio(t, i), ancora=(0, 0, 0), k=K["coccio"], tondo=True, extra={"alone": "vetro"} if t == "vetro" else None)
    c = Costruttore()
    c.aggiungi(*C.lastra([(-0.10, -0.28), (0.09, -0.12), (0.03, 0.42), (-0.05, 0.12)], 0, 0.03), materiale("vetro_riflesso", "#D8EEF0", rough=0.12))
    scatta("scheggia", c, ancora=(0, 0, 0), tondo=True, extra={"alone": "vetro"})
    for t in range(3):
        scatta("scintilla-%d" % t, C.scintilla(t), ancora=(0, 0, 0), k=1.4, tondo=True)
        scatta("getto-%d" % t, C.getto(t + 1), ancora=(0, 0, 0), k=K["serbatoio"], tondo=True)


def g_polvere():
    for i, n in enumerate(("tonda", "bassa", "alta")):
        for t in range(6):
            scatta("polvere-%s-%d" % (n, t), C.polvere(i, t + 1), ancora=(0, 0, 0), k=K["polvere"], u=66, luce=0.8)


# ---------------------------------------------------------------------------
# FONDALI: sagome piatte larghe 24, due strati per zona
# ---------------------------------------------------------------------------
def g_fondali():
    for z in C.FONDALI:
        for s in ("lontano", "vicino"):
            c = C.fondale(z, s)
            alto = max(p[2] for p in c.v) + 0.1
            scatta("fondo-%s-%s" % (z, s), c, ancora=(0, 0, 0), finestra=(-12, 12, 0, alto), u=U_FONDO, extra={"fondo": True})


GRUPPI = {"gru": g_gru, "cabina": g_cabina, "berta": g_berta, "palle": g_palle, "blocchi": g_blocchi, "speciali": g_speciali,
          "salva": g_salva, "cantiere": g_cantiere, "abitanti": g_abitanti, "effetti": g_effetti, "polvere": g_polvere, "fondali": g_fondali}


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
