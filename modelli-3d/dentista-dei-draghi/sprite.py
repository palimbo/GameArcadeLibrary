# -*- coding: utf-8 -*-
"""
Il Dentista dei Draghi - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py denti facce         # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py cranio:violetta     # solo gli sprite del gruppo il cui nome contiene «violetta»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/dentdrago-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni
fotogramma e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina del gioco.

Punto di vista: di fronte, ortografico, senza alzata: x del modello = x dello schermo, z = altezza.
Le misure sono in UNITÀ del modello (un canino è alto 1,8, un muso è largo 10); l'ingrandimento k di
dottoressa, strumenti e oggetti è già dentro lo sprite.

LA BOCCA SI MUOVE A PEZZI RIGIDI. Il mento è uno sprite solo, che sale e scende: per questo l'arco della
gengiva (ARCHI) è lo stesso in tutte le pose e i denti di sotto restano sempre piantati. La pelle delle
guance e la gola sono sprite che il gioco stira in altezza fra cranio e mento.
Punti: unità dall'ancora, x a destra, y IN GIÙ.
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, T, Sc, Rx, Ry, Rz, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "dentdrago-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
U = 108                            # px dell'immagine per unità: 3 per punto in verticale
U_MUSO = 84                        # cranio, mento, guance: facce grandi e lisce
U_GOLA = 42                        # il buio della gola
META = {}
FILTRO = ""

K_DOTT = 1.62                      # dottoressa e strumenti rispetto a costruisci.py (alta 1,62: quasi un canino)
K_OGG = 1.35                       # oggetti incastrati
# archi delle gengive (quanto scendono sopra e salgono sotto agli angoli della bocca) e quota della gengiva di
# sotto a bocca aperta, HZ compreso: gli stessi numeri stanno in QUADRI di atlante.py
ARCHI = {"v": (1.5, 2.3), "o": (0.8, 1.2)}
SOTTO = 2.3
DRAGHI = tuple(C.DRAGHI)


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


def luci(forza=1.0):
    """Lampada calda da davanti e dall'alto, riempimento freddo, un filo di acquamarina dai cristalli alle spalle."""
    C.mondo(bpy.context.scene, "#A79CD8", 0.62 * forza)
    C.luce("lampada", 2.5 * forza, "#FFF0D2", direzione=(-0.32, 0.86, -0.46), ang=8)
    C.luce("riempimento", 0.75 * forza, "#D5DEFF", direzione=(0.75, 0.65, 0.05), ang=30)
    C.luce("cristalli", 1.5 * forza, "acqua", direzione=(0.7, -0.45, -0.4), ang=15)
    C.luce("cristalli_b", 1.0 * forza, "#8FD8FF", direzione=(-0.85, -0.4, -0.1), ang=15)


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
    cam.location = (u0 + rx / k / 2, -60, v1 - ry / k / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scatta(nome, c, ancora=(0, 0), punti=None, k=1.0, u=U, extra=None, margine=0.05, finestra=None, ombre=(), buco=None, forza=1.0, pieno=False):
    """Un modello (Costruttore) -> uno sprite. ancora e punti = (x, z) del modello.
    finestra = (x0, x1, z0, z1) nel modello; None su un lato = quanto serve.
    buco = Costruttore che nasconde senza vedersi (il globo dietro le palpebre).
    ombre = Costruttori che fanno ombra senza vedersi (le labbra sopra la gola)."""
    if FILTRO not in nome:
        return
    sc = C.svuota_scena()
    sc.render.film_transparent = not pieno
    luci(forza)
    M = Sc(k, k, k)
    C.oggetto(c.mesh(nome), M)
    for q in ombre:
        C.oggetto(q.mesh("ombra"), M).visible_camera = False
    if buco:
        C.oggetto(buco.mesh("buco"), M).is_holdout = True
    xs, zs = [p[0] for p in c.v], [p[2] for p in c.v]
    m = margine / k
    lim = [min(xs) - m, max(xs) + m, min(zs) - m, max(zs) + m]
    if finestra:
        lim = [a if b is None else (max(a, b) if i % 2 == 0 else min(a, b)) if not pieno else b for i, (a, b) in enumerate(zip(lim, finestra))]
    u0, u1, v0, v1 = [q * k for q in lim]
    rx, ry = camera_orto(u0, u1, v0, v1, u)
    voce = {"u": u, "ancora": [round((ancora[0] * k - u0) * u, 2), round((v1 - ancora[1] * k) * u, 2)]}
    if punti:
        voce["punti"] = {n: [round((p[0] - ancora[0]) * k, 3), round((ancora[1] - p[1]) * k, 3)] for n, p in punti.items()}
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


def su(c):
    """Alza di HZ come fa C.drago: le quote sono quelle di C.posti_denti."""
    return c.trasforma(T((0, 0, C.HZ)))


# ---------------------------------------------------------------------------
# IL MUSO: un pezzo per drago e per formato (v = verticale, o = orizzontale)
# ---------------------------------------------------------------------------
def mezza_pelle(nome, D, f):
    a_su, a_giu = ARCHI[f]
    return C._mandibola(nome, D, SOTTO, a_giu, a_su, mento=False, guance=(1,))


def g_cranio():
    """Cranio senza le guance: sta davanti ai denti di sopra e ne copre le radici. Ancora: gengiva al centro."""
    for f in ("v", "o"):
        C.formato(f)
        for n, D in C.DRAGHI.items():
            c = su(C._cranio(n, D, ARCHI[f][0], guance=False))
            lar = 5.5 if f == "v" else 10.4
            scatta("cranio-%s-%s" % (n, f), c, ancora=(0, C.ZU + C.HZ), u=U_MUSO, finestra=(-lar, lar, None, None))


def g_mento():
    """Mento senza guance: davanti ai denti di sotto. Ancora: gengiva di sotto al centro."""
    for f in ("v", "o"):
        C.formato(f)
        for n, D in C.DRAGHI.items():
            a_su, a_giu = ARCHI[f]
            c = su(C._mandibola(n, D, SOTTO, a_giu, a_su, guance=()))
            scatta("mento-%s-%s" % (n, f), c, ancora=(0, SOTTO + C.HZ), u=U_MUSO)


def collo(n, D, f):
    """Gola squamata sotto il mento: si vede solo quando la bocca si chiude e il mento sale."""
    c = Costruttore()
    pelle, scuro, ventre = C._toni(n, D)
    lar = 3.7 if f == "v" else 6.9
    for i in range(6):
        z = 5.4 - 1.15 * i
        c.aggiungi(*C.tornio([(0, 0.0), (0.05, lar * 0.8), (0.55, lar), (1.3, lar * 0.96), (1.35, 0.0)], 18), pelle, M=T((0, 3.0, z)) @ Sc(1, 0.5, 1))
        c.aggiungi(*C.tornio([(0, 0.0), (0.05, lar * 0.55), (0.55, lar * 0.68), (1.3, lar * 0.64), (1.35, 0.0)], 14), ventre, M=T((0, 2.8 - 0.16 * lar, z)) @ Sc(1, 0.5, 1))
    return c


def g_retro():
    """Quello che sta dietro ai denti: gola, guance, collo."""
    for f in ("v", "o"):
        C.formato(f)
        a_su, a_giu = ARCHI[f]
        z_su, z_giu = C.ZU + C.HZ, SOTTO + C.HZ
        D = C.DRAGHI["verdone"]
        ombre = [su(C._cranio("verdone", D, a_su, guance=False))]
        # ancora in alto; «alto» = distanza fra le due gengive: il gioco la stira su quella del momento
        scatta("gola-" + f, su(C._gola(SOTTO, a_giu, a_su)), ancora=(0, z_su), u=U_GOLA, ombre=ombre, forza=1.25, extra={"alto": round(z_su - z_giu, 3)})
        for n, D in C.DRAGHI.items():
            scatta("guancia-%s-%s" % (n, f), su(mezza_pelle(n, D, f)), ancora=(0, z_su), u=U_MUSO, extra={"alto": round(z_su - z_giu, 3)})
            scatta("gota-%s-%s" % (n, f), su(C._guancia_forte(n, D, 1)), ancora=(0, z_su), u=U_MUSO)
            scatta("collo-%s-%s" % (n, f), collo(n, D, f), ancora=(0, SOTTO + C.HZ), u=U_GOLA, finestra=(None, None, -0.4, None), forza=0.62)
    C.formato("v")


# ---------------------------------------------------------------------------
# LA FACCIA: pezzi piccoli uguali nei due formati. Si disegna quello di destra; a sinistra è specchiato
# ---------------------------------------------------------------------------
PALPEBRE = {"aperte": (-22, -70), "mezze": (16, -60), "chiuse": (36, -34), "felici": (-26, -10), "irritate": (-2, -42),
            "tremano-0": (8, -24), "tremano-1": (24, -36)}


def tratti(segni, mat, r=0.1):
    c = Costruttore()
    for p in segni:
        c.aggiungi(*C.tubo([(x, 0, z) for x, z in p], r, 6), mat)
    return c.contorna(0.045)


def g_facce():
    C.formato("v")
    unita = dict(C.DRAGHI["verdone"], occhio=1.0)           # occhio di raggio 1: il gioco lo scala con draghi[..].occhio
    x, _, z = C._posto_occhio(unita, 1)
    tutto = C._occhi(unita, (0.0, 0.0))
    def solo(mats):
        d = Costruttore()
        for fa, mi in zip(tutto.f, tutto.m):
            if tutto.mats[mi].name in mats and tutto.v[fa[0]][0] > 0:
                d.aggiungi([tutto.v[i] for i in fa], [list(range(len(fa)))], tutto.mats[mi])
        return d
    scatta("occhio", solo(("iride",)), ancora=(x, z), extra={"raggio": 1})
    pup = Costruttore()
    n = materiale("nero_morbido", "ombra", rough=0.7)
    pup.aggiungi(*C.sfera(12, 8, 1.0), n, M=T((0, 0, 0)) @ Sc(0.3, 0.1, 0.56))
    scatta("pupilla", pup)
    rif = Costruttore()
    b = materiale("riflesso", "#FFFFFF", rough=0.1, emis=0.5)
    rif.aggiungi(*C.ico(1, 0.23), b, M=T((-0.24, -0.5, 0.34)))
    rif.aggiungi(*C.ico(1, 0.13), b, M=T((0.18, -0.5, -0.2)))
    scatta("riflesso", rif)
    for n, D in C.DRAGHI.items():
        p = C._posto_occhio(D, 1)
        globo = Costruttore()
        globo.aggiungi(*C.sfera(20, 14, D["occhio"] * 1.03), materiale("iride", "giallo"), M=T(p))
        for s, (sopra, sotto) in PALPEBRE.items():
            t = C._palpebre(n, D, sopra, sotto)
            d = Costruttore()
            for fa, mi in zip(t.f, t.m):                     # solo l'occhio di destra
                if t.v[fa[0]][0] > 0:
                    d.aggiungi([t.v[i] for i in fa], [list(range(len(fa)))], t.mats[mi])
            scatta("palpebre-%s-%s" % (n, s), d, ancora=(p.x, p.z), u=U_MUSO, buco=globo)
        t = C._sopracciglia(n, D, 0)
        d = Costruttore()
        for fa, mi in zip(t.f, t.m):
            if t.v[fa[0]][0] > 0:
                d.aggiungi([t.v[i] for i in fa], [list(range(len(fa)))], t.mats[mi])
        r = D["occhio"]
        scatta("ciglio-" + n, d, ancora=(p.x, p.z + 1.18 * r + 0.1), u=U_MUSO)   # gira attorno al suo centro
        for s in ("normali", "accese"):
            t = C._narici(n, D, s)
            d = Costruttore()
            for fa, mi in zip(t.f, t.m):
                if t.v[fa[0]][0] > 0:
                    d.aggiungi([t.v[i] for i in fa], [list(range(len(fa)))], t.mats[mi])
            q = C.posto_narice(D, 1).translation
            scatta("narice-%s-%s" % (n, "accesa" if s == "accese" else "spenta"), d, ancora=(q.x, q.z))
    # segni da fumetto attorno all'occhio che trema: la palpebra si legge anche a colpo d'occhio
    chiaro = materiale("segno", "#FFF3D6", rough=0.5, emis=0.6)
    for i, dr in enumerate((0.0, 0.14)):
        segni = []
        for a in (30, 58, 86):
            g = math.radians(a)
            r0, r1 = 1.42 + dr, 1.95 + dr
            segni.append([(r0 * math.sin(g), r0 * math.cos(g)), (r1 * math.sin(g), r1 * math.cos(g))])
        scatta("tremito-%d" % i, tratti(segni, chiaro))


def lingua_riccia(giro):
    """Solletico: di fronte il ricciolo di C._lingua non si legge, qui la lingua si alza e si arrotola di lato
    come una girandola. giro = fin dove arriva la chiocciola, in gradi."""
    c = Costruttore()
    lingua, solco = materiale("lingua", "lingua", rough=0.45), materiale("lingua_solco", "#CC4A74", rough=0.5)
    per, raggi = [(-0.15, -1.2), (-0.35, 0.0), (-0.6, 1.0), (-0.72, 1.9)], [1.45, 1.35, 1.12, 0.92]
    n = max(2, round(giro / 30))
    for i in range(1, n + 1):                                # chiocciola in senso orario attorno a (0,55; 2,2)
        a, t = math.radians(172 - giro * i / n), giro * i / n / 460
        r = 1.27 * (1 - 0.72 * t)
        per.append((0.55 + r * math.cos(a), 2.2 + r * math.sin(a)))
        raggi.append(0.86 - 0.5 * t)
    punti = [Vector((x, -0.09 * i, z)) for i, (x, z) in enumerate(per)]
    c.aggiungi(*C.tubo(punti, raggi, 8), lingua)
    d = Costruttore()                                        # il solco corre sul davanti
    d.aggiungi(*C.tubo([p + Vector((0, -r * 0.93, 0)) for p, r in zip(punti, raggi)], [0.07] * (len(punti) - 1) + [0.03], 4), solco)
    c.contorna(0.035)
    c.unisci(d)
    return c


def g_lingua():
    C.formato("v")
    for n, g in (("mezza", 110), ("arricciata", 460)):
        scatta("lingua-" + n, lingua_riccia(g), ancora=(0, 0), u=U_MUSO, finestra=(None, None, -0.9, None))
    for n in ("piatta", "spinge"):
        scatta("lingua-" + n, su(C._lingua(n, SOTTO)), ancora=(0, SOTTO + C.HZ), u=U_MUSO)


# ---------------------------------------------------------------------------
# DENTI: lucido, tartaro e oro nello stesso riquadro, dritti (sotto) e rovesciati (sopra)
# ---------------------------------------------------------------------------
def g_denti():
    for tipo in C.SEZIONI:
        vers = {v: C.dente(tipo, v) for v in ("lucido", "tartaro", "oro")}
        for fila, R in (("sotto", Matrix.Identity(4)), ("sopra", Ry(180))):
            cc = {v: Costruttore() for v in vers}
            for v in vers:
                cc[v].unisci(vers[v], R)
            q = [p for c in cc.values() for p in c.v]
            fin = (min(p[0] for p in q) - 0.03, max(p[0] for p in q) + 0.03, min(p[2] for p in q) - 0.03, max(p[2] for p in q) + 0.03)
            for v, c in cc.items():
                # pieno=False taglia sul modello: si allarga il margine e si dà la stessa finestra a tutti
                scatta("%s-%s-%s" % (tipo, fila, v), c, finestra=fin, margine=1.0, extra={"gruppo": "%s-%s" % (tipo, fila), "alto": C.ALTEZZA[tipo]})
    cc = {v: C.dente_giudizio(v, con_gufo=False) for v in ("lucido", "tartaro")}
    q = [p for c in cc.values() for p in c.v]
    fin = (min(p[0] for p in q) - 0.03, max(p[0] for p in q) + 0.03, min(p[2] for p in q) - 0.03, max(p[2] for p in q) + 0.03)
    for v, c in cc.items():
        scatta("giudizio-" + v, c, finestra=fin, margine=1.0, extra={"gruppo": "giudizio", "alto": 1.4}, punti={"gufo": (0, 1.2)})
    scatta("gufo", C.gufo(), k=1.25)
    g = Costruttore()                                        # gobba di gengiva sotto i denti in fondo: scende dietro lingua e denti davanti
    toni = C.sfumature("gobba", "#9A3A60", 0.07, rough=0.55, seme=4)
    g.aggiungi(*C.tornio([(-2.7, 0.0), (-2.7, 1.55), (-1.5, 1.4), (-0.6, 1.12), (0.05, 0.78), (0.22, 0.0)], 14), toni, M=Sc(1, 0.6, 1))
    scatta("gengiva-fondo", g, u=U_MUSO)


# ---------------------------------------------------------------------------
# DOTTORESSA E STRUMENTI: gli strumenti sono dritti e girano nel canvas attorno alla punta
# ---------------------------------------------------------------------------
def g_strumenti():
    punta = {"spazzolone": 2.78, "spazzolone-doppio": 2.78, "scopino": 2.46, "pinza": 2.86, "guanto": 2.5}
    for s in C.STRUMENTI:
        for n, ap in ((s, 1.0),) if s != "pinza" else (("pinza-aperta", 1.0), ("pinza-chiusa", 0.0)):
            x = -0.36 if s == "pinza" else -0.3
            scatta(n, C.strumento(s, ap), ancora=(0, punta[s]), k=K_DOTT, u=100,
                   punti={"dottoressa": (x, 0.62), "fondo": (0, 0.1)}, extra={"lavora": {"spazzolone": 0.95, "spazzolone-doppio": 1.9, "scopino": 1.05}.get(s, 0.5) * K_DOTT})
    for p in C.POSE_DOTTORESSA:
        scatta("dottoressa-" + p.replace("_", "-"), C.dottoressa(p), k=K_DOTT, u=110)
    for i, (seme, n, l) in enumerate(((4, 20, 0.6), (6, 13, 0.42), (11, 8, 0.3))):
        scatta("schiuma-%d" % i, C.schiuma(seme, n, l))
    b = Costruttore()
    b.aggiungi(*C.ico(1, 0.14), materiale("schiuma", "schiuma", rough=0.25))
    scatta("bolla", b)


def g_oggetti():
    for n, f in C.OGGETTI.items():
        c = f()
        scatta("ogg-" + n, c, k=K_OGG, u=92, extra={"alto": round((max(p[2] for p in c.v) - min(p[2] for p in c.v)) * K_OGG, 2)})


# ---------------------------------------------------------------------------
# EFFETTI
# ---------------------------------------------------------------------------
def g_effetti():
    for i in range(6):
        scatta("fumo-%d" % i, C.fumo(i), u=72, forza=0.8)
    for i in range(8):
        scatta("fiammata-%d" % i, C.fiammata(i), u=42, forza=0.5)
    scatta("vapore", C.vapore(), u=60)
    scatta("luccichio", C.stella_luccichio(), ancora=(0, 0.75), u=90, forza=0.6)
    scatta("lampo", C.lampo_sorriso(), ancora=(0, 2.0), u=60, forza=0.6)


# ---------------------------------------------------------------------------
# STUDIO, SALA D'ATTESA, RITRATTI
# ---------------------------------------------------------------------------
def g_studio():
    scatta("cristalli-acqua", C.cristalli("acqua"), u=70)
    scatta("cristalli-ametista", C.cristalli("ametista", 5), u=70)
    scatta("lampada", C.lampada(), u=60, punti={"luce": (-2.75, 0.0)})
    scatta("mensola", C.mensola(), u=70, punti={"piano": (0, 0.6), "sinistra": (-2.4, 0.6), "destra": (2.4, 0.6)})
    scatta("catino", C.catino(), u=44)
    scatta("diplomi", C.diplomi(), u=52)
    scatta("poltrona", C.poltrona(), u=48)
    scatta("scala", C.scala(), u=44)
    scatta("panca", C.panca(), u=60, extra={"posti": [C.ATTESA_X[n] for n in DRAGHI], "seduta": 1.0})
    for n in DRAGHI:
        scatta("seduto-" + n, C.drago_seduto(n), u=80)


RICOLORATI = {
    "glauco": ("verdone", dict(pelle="#3FA0B0", scuro="#2B7C8C", ventre="#E8DCB4", palpebra="#338C9C"), {}),
    "brina": ("violetta", dict(pelle="#88AEDD", scuro="#5F8AC4", ventre="#DDEAF0", palpebra="#BFD8DE"), {"magenta": "#BFD8DE"}),
    "basalto": ("tizzone", dict(pelle="#666B80", scuro="#4C5064", ventre="#9A9CA8", palpebra="#5A5E73"), {"muschio": "#C9B878"}),
}


def g_ritratti():
    """Il sorriso di fine visita, per tutti e sei i pazienti. Gli altri ritratti li compone il gioco coi pezzi."""
    C.formato("v")
    for n in DRAGHI:
        scatta("sorriso-" + n, C.tutto_il_drago(n, "sorriso"), u=27)
    for n, (base, cambi, sost) in RICOLORATI.items():       # i tre pazienti ricolorati: qui coi colori veri nei materiali
        D = C.DRAGHI[base]
        C.DRAGHI[base] = dict(D, **cambi)
        nuova_scena()                                       # materiali da rifare
        vecchi = {k: C.COL[k] for k in sost}
        C.COL.update(sost)
        scatta("sorriso-" + n, C.tutto_il_drago(base, "sorriso"), u=27)
        C.COL.update(vecchi)
        C.DRAGHI[base] = D


def g_fondi():
    """Lo studio-caverna dietro al muso, opaco: sta scuro e si vede solo ai lati."""
    for f, (w, h, u) in {"v": (10.0, 17.8, 48), "o": (21.34, 12.0, 40)}.items():
        c = Costruttore()
        c.unisci(C.cornice_roccia(w * 0.44, h * 0.42, w * 1.1, h * 1.0), T((0, 1.0, -h / 2)))
        c.aggiungi(*C.scatola(60, 0.2, 60), materiale("roccia_a", "roccia", rough=0.95), M=T((0, 6, 0)))
        scatta("fondo-" + f, c, u=u, finestra=(-w / 2, w / 2, 0, h), pieno=True, forza=0.95, extra={"fondo": True})


GRUPPI = {"cranio": g_cranio, "mento": g_mento, "retro": g_retro, "facce": g_facce, "lingua": g_lingua, "denti": g_denti,
          "strumenti": g_strumenti, "oggetti": g_oggetti, "effetti": g_effetti, "studio": g_studio, "ritratti": g_ritratti, "fondi": g_fondi}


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
