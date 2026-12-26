# -*- coding: utf-8 -*-
"""
Biscotti col Bungee - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py biscotti tazze        # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py biscotti:wafer        # solo gli sprite del gruppo il cui nome contiene «wafer»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in .prove/biscbungee-sprite/grezzi/
(o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni sprite e un meta-<gruppo>.json: gruppi
diversi si possono lanciare insieme. Poi atlante.py li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: di lato, ortografica, alzata di 7 gradi. Le quote sono corrette per l'alzata, quindi
tutto quello che sta sul piano y = 0 (taglio delle tazze, biscotto, elastico) cade ESATTAMENTE dove lo mette il
motore: z del modello x punti per unità. Quello che sta dietro sale di 0,123 x profondità, quello che sta davanti scende.

LE TAZZE sono in due strati con la stessa ancora (centro della base): «dietro» (piattino, manico, guscio in sezione) e
«davanti» (parete trasparente, riflessi e mezzo orlo). In mezzo il gioco disegna liquido e biscotto.
LE MASCHERE (alfa = solo la pasta del biscotto, senza cintura, faccia, braccia e gambe) servono al gioco per
stendere il colore dell'ammollo e le crepe senza uscire dalla sagoma.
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
from costruisci import Costruttore, T, Rz, Sc, mat, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "biscbungee-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "36"))
ALZATA = 7
SENO = math.tan(math.radians(ALZATA))     # quanto sale sullo schermo un'unità di profondità
U_BIS = 200                               # px dell'immagine per unità: 2,7 per punto del canvas (74 punti per unità)
U_TAZZA = 254                             # 2,4 per punto (106 punti per unità)
META = {}
FILTRO = ""


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100


def luci(tipo="bar"):
    sc = bpy.context.scene
    if tipo == "maschera":
        return C.mondo(sc, "#000000", 0)
    if tipo == "fondale":                                     # penombra: la luce la fanno le lampade del locale
        C.mondo(sc, "#8A6650", 0.75)
        C.luce("sole", 1.25, "#FFCB8A", direzione=(0.35, 0.8, -0.55), ang=25)
        return
    C.mondo(sc, "#F3DEC4", 0.52)
    C.luce("chiave", 2.15, "#FFE6C2", direzione=(0.58, 0.80, -0.62), ang=6)
    C.luce("riempimento", 0.55, "#FFE9D0", direzione=(-0.8, 0.6, -0.1), ang=30)
    C.luce("bordo", 1.1, "#FFB35C", direzione=(-0.75, -0.45, -0.35), ang=12)


def camera(xs, vs, u, margine=0.04, finestra=None):
    """Camera ortografica alzata di ALZATA gradi; il modello è già stirato di 1/cos, quindi v = z + y * SENO."""
    sc = bpy.context.scene
    e = math.radians(ALZATA)
    su, dietro = Vector((0, math.sin(e), math.cos(e))), Vector((0, -math.cos(e), math.sin(e)))
    u0, u1, v0, v1 = finestra or (min(xs) - margine, max(xs) + margine, min(vs) - margine, max(vs) + margine)
    rx, ry = max(8, math.ceil((u1 - u0) * u - 1e-3)), max(8, math.ceil((v1 - v0) * u - 1e-3))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / u
    cd.clip_start, cd.clip_end = 0.01, 200
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((u0 + rx / u / 2, 0, 0)) + su * (v1 - ry / u / 2) + dietro * 60
    cam.rotation_euler = (math.radians(90 - ALZATA), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return u0, v1, rx, ry


def scatta(nome, c, ancora=(0, 0, 0), punti=None, u=U_BIS, luce="bar", finestra=None, extra=None):
    if FILTRO not in nome:
        return
    sc = C.svuota_scena()
    sc.cycles.samples = 12 if luce == "maschera" else CAMPIONI
    sc.render.film_transparent = luce != "fondale"
    luci(luce)
    piatto = lambda p: p[2] + p[1] * SENO
    C.oggetto(c.mesh(nome), Sc(1, 1, 1 / math.cos(math.radians(ALZATA))))
    u0, v1, rx, ry = camera([p[0] for p in c.v], [piatto(p) for p in c.v], u, finestra=finestra)
    voce = {"u": u, "ancora": [round((ancora[0] - u0) * u, 2), round((v1 - piatto(ancora)) * u, 2)]}
    if punti:
        voce["punti"] = {n: [round(p[0] - ancora[0], 3), round(piatto(ancora) - piatto(p), 3)] for n, p in punti.items()}
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# BISCOTTI: quattro pose. Nel tuffo l'ancora è la PUNTA (in basso, la testa), come v.y nel motore; nelle altre la base
# ---------------------------------------------------------------------------
PASTA = {"savoiardo": ("savoiardo", "savoiardo_scuro"), "frollino": ("frollino", "biscotto", "frollino_scuro"),
         "cantuccio": ("cantuccio", "mollica", "mandorla", "buccia"), "wafer": ("wafer_chiaro", "wafer_scuro", "frollino_scuro"),
         "zenzero": ("zenzero",), "occhio-di-bue": ("occhio",)}


def g_biscotti():
    for n in C.BISCOTTI:
        for p in C.POSE_BISCOTTI:
            nome = "%s-%s" % (n, p)
            if FILTRO not in nome:
                continue
            c, s = C._biscotto(n, p)
            alto = max(z for _, z in C._sagoma(n))
            scatta(nome, c, punti={"attacco": s["attacco"], "cintura": s["cintura"]}, extra={"corpo": round(alto, 3)})


def g_maschere():
    for n in C.BISCOTTI:
        for p in C.POSE_BISCOTTI[1:]:
            nome = "%s-%s-pasta" % (n, p)
            if FILTRO not in nome:
                continue
            c = C.biscotto(n, p)
            si, no = materiale("m_si", "#FFFFFF", rough=1, emis=1.0), materiale("m_no", "#000000", rough=1)
            c.mats = [m if m.name == "contorno" else si if m.name in PASTA[n] else no for m in c.mats]
            scatta(nome, c, u=U_BIS / 2, luce="maschera", extra={"maschera": 1})


# ---------------------------------------------------------------------------
# TAZZE
# ---------------------------------------------------------------------------
def parete_davanti(nome):
    """Parete trasparente, due riflessi e la metà davanti dell'orlo: passa davanti al biscotto e lo mette «dentro»."""
    d = C.TAZZE[nome]
    fu, de, vetro = d["fuori"], d["dentro"], d["colore"] == "vetro"
    c = Costruttore()
    pieno, C.vetro = C.vetro, lambda n, a: pieno(n, a * 0.4)     # appena un'ombra: il biscotto si deve vedere bene
    c.unisci(C.tazza(nome, "davanti"))
    C.vetro = pieno
    zt, r0, r1 = fu[-1][1], de[-1][0], fu[-1][0]
    giro = [math.radians(180 + 180 * i / 24) for i in range(25)]
    m = materiale("orlo_vetro", "#DDE6EA", rough=0.1, alfa=0.75) if vetro else materiale("orlo_" + nome, d["colore"], rough=0.35, alfa=0.80)
    rm, s = (r0 + r1) / 2, (r1 - r0) / 2
    c.aggiungi(*C.tubo([(rm * math.cos(a), rm * math.sin(a), zt - 0.018) for a in giro], s * (0.75 if vetro else 0.95), 6, 0.7), m, contorno=False)
    if d["filo"]:
        c.aggiungi(*C.tubo([((r1 + 0.008) * math.cos(a), (r1 + 0.008) * math.sin(a), zt - 0.025) for a in giro], 0.016, 5), materiale("filo_" + nome, d["filo"], rough=0.5, alfa=0.85), contorno=False)
    luce = materiale("riflesso", "#FFF3DC", rough=1, emis=0.8, alfa=0.34)
    zb = de[0][1] + 0.10
    for a, w, k0, k1 in ((-146, 0.040, 0.10, 0.86), (-134, 0.016, 0.24, 0.72), (-34, 0.020, 0.30, 0.80)):
        P = [zb + (zt - 0.10 - zb) * (k0 + (k1 - k0) * i / 8) for i in range(9)]
        v = [((C._r_a(fu, z) + 0.004) * math.cos(math.radians(a) + q), (C._r_a(fu, z) + 0.004) * math.sin(math.radians(a) + q), z) for z in P for q in (-w, w)]
        c.aggiungi(v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(8)], luce, contorno=False)
    return c


def guscio(nome):
    """Lo strato dietro. Il manico finisce dentro lo spessore della parete (nel modello spunta all'interno) e il filo
    dell'orlo sta solo davanti: sul taglio farebbe dei trattini."""
    d = C.TAZZE[nome]
    manico, d["manico"] = d.get("manico"), None
    c = C.tazza(nome, "dietro")
    d["manico"] = manico
    if d["filo"]:
        via = [i for i, m in enumerate(c.mats) if m.name == d["filo"]]
        tieni = [i for i, fa in enumerate(c.f) if c.m[i] not in via or c.v[fa[0]][2] < 0.3]
        c.f, c.m, c.bordo = [c.f[i] for i in tieni], [c.m[i] for i in tieni], [c.bordo[i] for i in tieni]
    if manico:
        r, z, k = manico
        a, b = z + k * 0.95, z - k * 1.05
        P = C.curva([(C._r_a(d["fuori"], a) - 0.015, a), (r + k * 0.75, z + k * 1.05), (r + k * 1.55, z + k * 0.45), (r + k * 1.25, z - k * 0.55), (C._r_a(d["fuori"], b) - 0.015, b)], 3, chiusa=False)
        m = Costruttore()
        m.aggiungi(*C.tubo([(x, 0.05, q) for x, q in P], [0.05 + 0.012 * abs(i / (len(P) - 1) - 0.5) for i in range(len(P))], 6), C.lucido(d["colore"], 0.35))
        m.contorna(C.SPESS)
        c.unisci(m)
    return c


def g_tazze():
    for n, d in C.TAZZE.items():
        misure = {"livello": d["livello"], "dentro": d["dentro"], "fuori": d["fuori"]}
        scatta(n + "-dietro", guscio(n), u=U_TAZZA, extra={"misure": misure})
        scatta(n + "-davanti", parete_davanti(n), u=U_TAZZA)


# ---------------------------------------------------------------------------
# PERICOLI ED EFFETTI
# ---------------------------------------------------------------------------
def meta_schizzo(fase, davanti):
    """Lo schizzo in due metà, dietro e davanti al biscotto. In latte: il gioco lo tinge del liquido."""
    s = C.schizzo(fase)
    tieni = [i for i, fa in enumerate(s.f) if (sum(s.v[j][1] for j in fa) / len(fa) < 0) == davanti]
    s.f, s.m, s.bordo = [s.f[i] for i in tieni], [s.m[i] for i in tieni], [s.bordo[i] for i in tieni]
    usati = sorted({j for fa in s.f for j in fa})
    ri = {j: k for k, j in enumerate(usati)}
    s.v, s.f = [s.v[j] for j in usati], [[ri[j] for j in fa] for fa in s.f]
    s.mats = [C.lucido("latte", 0.3)] * len(s.mats)
    return s


def carrello():
    """Il carrellino allungato al centro (le ruote restano tonde): il piattino da 0,98 ci sta sopra."""
    c = C.carrellino()
    c.v = [(x + (0.36 if x > 0.5 else -0.36 if x < -0.5 else x * 0.72), y, z) for x, y, z in c.v]
    return c


def g_effetti():
    for i in range(4):
        scatta("schizzo-dietro-%d" % i, meta_schizzo(i + 1, False), u=190)
        scatta("schizzo-davanti-%d" % i, meta_schizzo(i + 1, True), u=190)
    for h in ("bassa", "media", "alta"):
        scatta("panna-" + h, C.panna(h), u=150, extra={"alto": C.ALTEZZE_PANNA[h]})
    s = C.schiuma()                                           # senza contorno: la cima dei fiocchi farebbe una riga spezzata dietro il biscotto
    tieni = [i for i in range(len(s.f)) if s.mats[s.m[i]].name != "contorno"]
    s.f, s.m, s.bordo = [s.f[i] for i in tieni], [s.m[i] for i in tieni], [s.bordo[i] for i in tieni]
    scatta("schiuma", s, ancora=(0, 0, 0.12), u=230, extra={"raggio": 0.70})
    scatta("cucchiaino", C.cucchiaino(), u=230)
    scatta("vapore", C.vapore(), u=150)
    scatta("lapide", C.lapide(), u=200)
    scatta("carrellino", carrello(), u=190, punti={"piano": (0, 0, 0.336)})
    scatta("zuccheriera", C.zuccheriera(), u=170, punti={"dentro": (0, 0, 0.62)})


# ---------------------------------------------------------------------------
# GENTE: i clienti guardano verso la tazza (a sinistra), Medardo verso destra
# ---------------------------------------------------------------------------
GIRO_CLIENTI, GIRO_MEDARDO = -26, 16


def g_gente():
    for n, f in C.CLIENTI.items():
        for p in C.POSE_CLIENTI:
            scatta("%s-%s" % (n, {"bocca_chiusa": "chiusa", "bocca_aperta": "aperta"}.get(p, p)), f(p).trasforma(Rz(GIRO_CLIENTI)), u=205,
                   punti={"bocca": Rz(GIRO_CLIENTI) @ C.bocca(n)})
    for p in C.POSE_MEDARDO:
        scatta("medardo-" + p, C.medardo(p).trasforma(Rz(GIRO_MEDARDO)), u=200)


# ---------------------------------------------------------------------------
# BAR
# ---------------------------------------------------------------------------
def pezzo_banco(lato):
    """Un pannello del bancone, da ripetere: largo 1,4, più profondo del modello perché ci stiano i piattini."""
    c = C.bancone(7.0)
    c.v = [(x, y * 1.75, z) for x, y, z in c.v]
    via = [i for i, m in enumerate(c.mats) if m.name == "marmo_scuro"]
    tieni = [i for i in range(len(c.f)) if c.m[i] not in via]
    c.f, c.m, c.bordo = [c.f[i] for i in tieni], [c.m[i] for i in tieni], [c.bordo[i] for i in tieni]
    return c


def g_bar():
    m = C.mensola()
    posti = {"p%d" % i: ((i - 2.5) * C.PASSO_POSTI, 0, 0.62) for i in range(6)}
    scatta("mensola", m, ancora=(0, 0, 0.62), u=165, punti=posti, extra={"passo": C.PASSO_POSTI})
    scatta("asta", C.asta_snodata(), ancora=(0, 0, 0), u=165, punti={"punta": (C.PUNTA_ASTA.x, 0.52 * 0, C.PUNTA_ASTA.z + C.PUNTA_ASTA.y * SENO)})
    scatta("vetrina", C.vetrina(), u=140)
    u = 180
    w, v0, v1 = 252 / u, 0.10, C.H_BANCO + 1.4875 * SENO
    h = math.floor((v1 - v0) * u) / u
    scatta("banco", pezzo_banco(0), ancora=(0, 0, C.H_BANCO), u=u, finestra=(0, w, v1 - h, v1), extra={"pieno": "x", "misura": [w, round(h, 5)], "sopra": round(v1 - C.H_BANCO, 4)})


# ---------------------------------------------------------------------------
# FONDALI: parete più alta del modello, perché in verticale la telecamera sale. Ai lati si continuano specchiati
# ---------------------------------------------------------------------------
Z_FONDO = (0.9, 9.5)


def g_fondali():
    C.HF = 9.7
    C.acceso = lambda nome, forza=2.5: materiale(nome + "_acceso", nome, emis=forza * 0.36)      # oltre, l'ambra diventa verdina
    for n, f in C.FONDALI.items():
        c = f()
        if n == "fondale-rifugio":
            for i in range(16, 21):
                c.aggiungi(*C.tubo([(-C.LF / 2, 0.05, 0.24 + 0.475 * i), (C.LF / 2, 0.05, 0.24 + 0.475 * i)], 0.262, 10), mat("tronco" if i % 2 else "tronco_2"), contorno=False)
        scatta(n, c, u=100, luce="fondale", finestra=(-C.LF / 2, C.LF / 2, *Z_FONDO), extra={"fondale": 1, "misura": [C.LF, round(Z_FONDO[1] - Z_FONDO[0], 3)]})


GRUPPI = {"biscotti": g_biscotti, "maschere": g_maschere, "tazze": g_tazze, "effetti": g_effetti, "gente": g_gente, "bar": g_bar, "fondali": g_fondali}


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
