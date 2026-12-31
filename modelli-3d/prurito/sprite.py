# -*- coding: utf-8 -*-
"""
Prurito! - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py corpi teste           # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py teste:contessa        # solo gli sprite del gruppo il cui nome contiene «contessa»

Riusa costruisci.py (stessi modelli) e scrive in .prove/prurito-sprite/grezzi/ (o in USCITA=<cartella>) un PNG per
sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina.

LA VISTA è di fronte: +X a destra, +Z in alto, un invitato ogni 1,30 unità. «q» = pixel per unità del modello; sullo
schermo un'unità è 92 punti in verticale e 78 in orizzontale.

LE MARIONETTE. Ogni pezzo ha l'ancora nella sua giuntura e il canvas lo ruota. Perché non si vedano né scalini né
contorni doppi:
  - il collo sta con il busto (costruisci.py lo mette nella testa): la testa ruota appoggiata sopra;
  - la gonna di contessa, soprano e sposa è renderizzata con il busto come buco (is_holdout) e gli va disegnata sopra;
  - il braccio esiste in tre versioni: intero (dietro al busto), «davanti» (senza contorno attorno alla spalla) e
    «polpa» (senza nessun contorno, da mettere per ultima: copre il contorno dell'avambraccio dentro al gomito);
  - la mano nuda non ha contorno al polso e va sopra l'avambraccio; con un polsino va sotto.
La luce sui corpi è simmetrica (viene da davanti e dall'alto) e sulle braccia viene solo da davanti: pezzi specchiati e
ruotati restano credibili.

LE FACCE. La testa intera è quella impettita; le altre tre facce, gli sguardi e il battito di ciglia sono toppe più
piccole con la stessa ancora: atlante.py ritaglia da sé la parte che cambia.
"""
import json
import math
import os
import sys
import bpy

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import E, I4, Sc, T, To, Tu, Costruttore, curva, dato, decal, ellisse, mat, rad, tratto  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "prurito-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "36"))
FILI = int(os.environ.get("FILI", "0"))
META, FILTRO = {}, ""

Q = 190                                                  # pixel per unità: circa 2 per punto in verticale
SPESS = .0135                                            # contorno, un filo più spesso che nei modelli
GONNE = ("contessa", "soprano", "sposa")                 # la gonna va sopra il busto
NUDE = ("contessa", "soprano", "sposa")                  # avambraccio nudo: la mano va sopra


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


def luci(tipo):
    sc = bpy.context.scene
    if tipo == "arto":                                   # ruota di tutto il giro: luce solo da davanti
        C.mondo(sc, "#F3EFF4", .60)
        C.luce("davanti", 1.72, "#FFF6EA", direzione=(0, 1, -.04), ang=12)
    elif tipo == "sala":
        C.mondo(sc, "#F3EFF4", .62)
        C.luce("sole", 1.75, "#FFF4E4", direzione=(.42, 1.0, -.80), ang=6)
        C.luce("riempimento", .45, "#E8E4F6", direzione=(-.7, .8, -.1), ang=30)
    else:                                                # corpi, teste, oggetti: simmetrica, da davanti e dall'alto
        C.mondo(sc, "#F3EFF4", .60)
        C.luce("sole", 1.95, "#FFF5E8", direzione=(0, 1, -.62), ang=10)


def camera(x0, x1, z0, z1, u):
    sc = bpy.context.scene
    rx, rz = max(6, math.ceil((x1 - x0) * u - 1e-4)), max(6, math.ceil((z1 - z0) * u - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, rz
    cx, cz = x0 + rx / u / 2, z1 - rz / u / 2
    C.camera(sc, (cx, -60, cz), (cx, 0, cz), orto=max(rx, rz) / u, nome="CamSprite")
    return rx, rz


def riquadro(*cc, m=.05):
    """(x0, x1, z0, z1) attorno ai modelli dati, con un margine: serve quando più sprite devono combaciare al pixel."""
    vv = [p for c in cc for p in c.v]
    return (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m, min(p[2] for p in vv) - m, max(p[2] for p in vv) + m)


def scatta(nome, cc, q=Q, luce="corpo", buchi=(), taglia=None, spess=SPESS, **extra):
    """cc = un Costruttore o più d'uno; l'ancora è l'origine. buchi: Costruttori che bucano lo sprite.
    taglia = (x0, x1, z0, z1) per i bordi esatti. aiuto=1: immagine che serve solo ad atlante.py."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(luce)
    cc = list(cc) if isinstance(cc, (list, tuple)) else [cc]
    vv = []
    for c in cc:
        if spess and not getattr(c, "contornato", False):
            C.pronto(c, spess)
        C.oggetto(c.mesh(nome))
        vv += [c.v[i] for i in {i for f in c.f for i in f}]
    for c in buchi:
        C.oggetto(c.mesh("buco")).is_holdout = True
    m = 2.5 / q
    x0, x1, z0, z1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m, min(p[2] for p in vv) - m, max(p[2] for p in vv) + m)
    rx, rz = camera(x0, x1, z0, z1, q)
    META[nome] = {"q": q, "ancora": [round(-x0 * q, 2), round(z1 * q, 2)], **extra}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-34s %4dx%-4d" % (nome, rx, rz), flush=True)


# ---------------------------------------------------------------------------
# smontare quello che costruisci.py fa in un pezzo solo
# ---------------------------------------------------------------------------
class Registro(Costruttore):
    """Un Costruttore che si ricorda ogni pezzo aggiunto, per poterlo separare."""
    def __init__(self):
        super().__init__()
        self.pezzi = []

    def aggiungi(self, verts, facce, m, M=None, contorno=True):
        v0, f0 = len(self.v), len(self.f)
        o = super().aggiungi(verts, facce, m, M, contorno)
        self.pezzi.append((v0, len(self.v), f0, len(self.f), m.name))
        return o


def smonta(funzione, scelta, *a):
    """Chiama funzione(*a) e la divide in due: (il resto, i pezzi per cui scelta(nome del colore, xmin, xmax, zmin, zmax) è vera).
    Le misure sono quelle prima dell'eventuale rotazione finale."""
    vero, fine, foto = C.Costruttore, C.Costruttore.trasforma, []

    def trasforma(self, M):
        if isinstance(self, Registro) and not foto:
            foto.append(list(self.v))
        return fine(self, M)
    C.Costruttore = Registro
    Registro.trasforma = trasforma
    try:
        c = funzione(*a)
    finally:
        C.Costruttore = vero
        del Registro.trasforma
    prima = foto[0] if foto else c.v
    resto, parte = Costruttore(), Costruttore()
    for v0, v1, f0, f1, nome in c.pezzi:
        xs, zs = [p[0] for p in prima[v0:v1]], [p[2] for p in prima[v0:v1]]
        d = parte if scelta(nome, min(xs), max(xs), min(zs), max(zs)) else resto
        o = len(d.v)
        d.v += c.v[v0:v1]
        for i in range(f0, f1):
            m = c.mats[c.m[i]]
            if m not in d.mats:
                d.mats.append(m)
            d.f.append([k - v0 + o for k in c.f[i]])
            d.m.append(d.mats.index(m))
            d.bordo.append(c.bordo[i])
    return resto, parte


def sposta(c, x, z):
    c.trasforma(T((-x, 0, -z)))
    return c


# ---------------------------------------------------------------------------
# I CORPI: gambe, busto (con il collo), e quello che ciondola
# ---------------------------------------------------------------------------
MEDAGLIE = (.29, .60)                                    # il perno, in coordinate del busto
BORSA = (-.27, .92)                                      # il perno della borsa della zia, da terra


def _collo(c, nome):
    k = dato(nome, "kt")
    Tu(c, [(0, .02, dato(nome, "collo") - .07 * k), (0, .01, dato(nome, "collo") + .20 * k)], [.115 * k, .105 * k], dato(nome, "pelle"), 10)


def busto(nome):
    """Il busto con il collo, e a parte le medaglie del generale."""
    med = (lambda n, x0, x1, z0, z1: x0 > .145 and x1 < .45 and z0 > .37 and z1 < .62 and x1 - x0 < .10) if nome == "generale" else (lambda *a: False)
    c, m = smonta(C.busto, med, nome)
    _collo(c, nome)
    return c, m


def gambe(nome):
    vero = C._cagnolino
    C._cagnolino = lambda c, M: None
    try:
        return C.gambe(nome)
    finally:
        C._cagnolino = vero


def g_corpi():
    for n in C.INVITATI:
        b, med = busto(n)
        scatta("busto-" + n, b)
        g = gambe(n)
        buchi = []
        if n in GONNE:                                   # il busto davanti alla gonna la buca, senza contorno
            h, _ = busto(n)
            h.trasforma(T((0, 0, dato(n, "anca"))))
            buchi = [h]
        scatta("gambe-" + n, g, buchi=buchi)
        if med.f:
            scatta("medaglie", sposta(med, *MEDAGLIE))
    c = Costruttore()
    C._cagnolino(c, T((-.27, -.40, .52)))
    scatta("borsa", sposta(c, *BORSA))
    for n in ("generale", "guardia"):                    # la spallina torna sopra il braccio
        sx, _ = dato(n, "spalla")
        w = .125
        c, sp = smonta(C.busto, lambda q, x0, x1, z0, z1: x0 > sx - .26 and x1 > sx + w and z0 > .70 and q in ("oro", "oro_2", "polvere"), n)
        scatta("spallina-" + n, sposta(sp, *dato(n, "spalla")))
    scatta("impermeabile", C.impermeabile("base"))


# ---------------------------------------------------------------------------
# LE TESTE
# ---------------------------------------------------------------------------
TORRE = .30                                              # quota del perno della parrucca, sopra il centro della testa
SGUARDI = {"avanti": (.42, -.02), "dietro": (-.46, -.04), "giu": (.10, -.42), "naso": None}   # spostamento della pupilla in raggi dell'occhio


def _occhio_che_guarda(verso):
    """Come l'occhio impettito di costruisci.py, con la pupilla altrove e la palpebra un filo più su. «chiusi» = battito di ciglia."""
    vero = C._occhio

    def occhio(c, v, s, faccia):
        H, er, x, ez, e = v["H"], v["er"], s * v["ex"], v["ez"], "inchiostro"
        top, sp, cg = ez + er * 1.75, v["spesso"], v["ciglio"]
        if verso == "chiusi":
            decal(c, H, ellisse(er * 1.18, er * 1.10, 14), x, ez, v["pelle"], h=.012)
            tratto(c, H, [(x - er * 1.12, ez - er * .10), (x, ez - er * .34), (x + er * 1.12, ez - er * .10)], .013, e, h=.022)
        else:
            dx, dz = SGUARDI[verso] or (-s * .52, -.34)   # sul naso: gli occhi si incrociano
            decal(c, H, ellisse(er * 1.18, er * 1.18, 14), x, ez, e, h=.009)
            decal(c, H, ellisse(er * 1.00, er * 1.00, 14), x, ez, "bianco", h=.014)
            decal(c, H, ellisse(er * .46, er * .50, 10), x + er * dx, ez + er * dz, e, h=.021, anelli=(1.0,))
            decal(c, H, ellisse(er * .15, er * .15, 6), x + er * (dx + .16), ez + er * (dz + .18), "bianco", h=.027, anelli=(1.0,))
            decal(c, H, [(a, b + er * .30) for a, b in ellisse(er * 1.20, er * .92, 10, 0, 180)], x, ez, v["pelle"], h=.029)
            tratto(c, H, [(x - er * 1.12, ez + er * .30), (x, ez + er * .36), (x + er * 1.12, ez + er * .30)], .011, e, h=.030)
        su = .034 if s > 0 else .010
        tratto(c, H, [(x - er, top - .012 + su), (x, top + .016 + su), (x + er, top - .004 + su)], sp, cg, h=.018)
        if v["ciglia"]:
            for a in (18, 42):
                q = rad(180 - a if s < 0 else a)
                zz = ez - (er * .55 if verso == "chiusi" else 0)
                tratto(c, H, [(x + er * 1.12 * math.cos(q), zz + er * 1.12 * math.sin(q)), (x + (er * 1.12 + .04) * math.cos(q), zz + (er * 1.12 + .042) * math.sin(q))], .008, e, h=.020, lati=4)
    return vero, occhio


def testa(nome, faccia="impettito", sguardo=None):
    """La testa senza collo. Restituisce (testa, quello che ciondola: velo o torre della parrucca)."""
    v = C._volto(nome)
    zc = v["zc"]

    def scelta(q, x0, x1, z0, z1):
        if nome == "sposa":
            return (q == "avorio_4" and z1 - z0 > .60) or (q == "avorio_3" and z1 - z0 > .60)
        if nome == "contessa":
            return z0 > zc + .10 and (z0 + z1) / 2 > zc + .28
        return False
    vero_tu, vero_occhio = C.Tu, C._occhio

    def tu(c, pti, *a, **k):                              # il collo è già nel busto
        if len(pti) == 2 and tuple(pti[0]) == (0, .02, -.07):
            return
        vero_tu(c, pti, *a, **k)
    C.Tu = tu
    if sguardo:
        C._occhio = _occhio_che_guarda(sguardo)[1]
    try:
        return smonta(C.testa, scelta, nome, faccia)
    finally:
        C.Tu, C._occhio = vero_tu, vero_occhio


def g_teste(quali=None):
    for n in quali or C.INVITATI:
        c, coda = testa(n)
        q = riquadro(c)                                   # stessa inquadratura per tutte: atlante.py tiene solo la differenza
        scatta("testa-" + n, c, taglia=q)
        if coda.f:
            z = C._volto(n)["zc"] + (TORRE if n == "contessa" else .30)
            scatta("coda-" + n, sposta(coda, 0, z), perno=round(z, 4))
        for f in C.FACCE[1:]:
            scatta("faccia-%s-%s" % (n, f), testa(n, f)[0], taglia=q, base="testa-" + n)
        for s in list(SGUARDI) + ["chiusi"]:
            scatta("occhi-%s-%s" % (n, s), testa(n, "impettito", s)[0], taglia=q, base="testa-" + n)


# ---------------------------------------------------------------------------
# LE BRACCIA E LE MANI
# ---------------------------------------------------------------------------
def g_braccia():
    for n in C.INVITATI:
        c = C.braccio(n)
        q = riquadro(c)
        scatta("polpa-" + n, c, luce="arto", spess=0, taglia=q)
        scatta("braccio-" + n, C.braccio(n), luce="arto", taglia=q)      # atlante.py ne ricava anche «davanti»
        scatta("avambraccio-" + n, C.avambraccio(n), luce="arto")
        scatta("guanto-" + n, C.avambraccio(n, True), luce="arto")
    for tinta in sorted({C.pelle_mano(n) for n in C.INVITATI}):
        for p, sp in (("regge", .012), ("gratta", .009)):
            q = riquadro(C.mano(p, tinta))
            scatta("mano-%s-%s" % (p, tinta), C.mano(p, tinta), luce="arto", spess=sp, taglia=q)
            scatta("polpamano-%s-%s" % (p, tinta), C.mano(p, tinta), luce="arto", spess=0, taglia=q, aiuto=1)


# ---------------------------------------------------------------------------
# PRURITO, OGGETTI, SCHIZZI
# ---------------------------------------------------------------------------
def g_prurito():
    for f in C.FACCE_PRURITO:
        for m, d in C.MISURE.items():                     # tutti alla stessa grandezza di sprite: sullo schermo la decide il canvas
            c = C.prurito(f, m)
            c.trasforma(Sc(1 / d, 1 / d, 1 / d))
            scatta("prurito-%s-%d" % (f, m), c, q=78 - 5 * m, luce="arto", spess=.035)


def g_oggetti():
    for n in C.OGGETTI:
        c = C.oggetto_mano(n, False)
        zz = [p[2] for p in c.v]
        xx = [p[0] for p in c.v]
        mezzo = [round((min(xx) + max(xx)) / 2, 3), round((min(zz) + max(zz)) / 2, 3)]
        scatta("oggetto-" + n, c, centro=mezzo, presa=[C.PRESA[n][0], C.PRESA[n][1]])
        k = .86 / max(max(xx) - min(xx), max(zz) - min(zz))      # per la striscia: tutti grandi uguale, contorno grosso
        c = C.oggetto_mano(n, False).trasforma(Sc(k, k, k) @ T((-mezzo[0], 0, -mezzo[1])))
        scatta("mini-" + n, c, q=76, spess=.032)
    for f in C.FAMIGLIE:
        scatta("schizzo-" + f, C.schizzo(f), q=165)
    scatta("corona", C.corona())
    scatta("paletta", C.paletta(), q=130)


# ---------------------------------------------------------------------------
# VALLETTO E GIRAFFA
# ---------------------------------------------------------------------------
def g_valletto():
    for p in C.POSE_VALLETTO:
        x, _, z = C.VASSOIO_VALLETTO[p]
        scatta("valletto-" + p, C.valletto(p), q=118, vassoio=[x, round(z + .07, 3)])


def g_giraffa():
    scatta("giraffa-corpo", C.giraffa_corpo(), q=165)
    scatta("giraffa-collo", C.giraffa_collo(), q=165)
    base = C.giraffa_testa("impettito")
    q = riquadro(base)
    scatta("testa-giraffa", base, q=165, taglia=q)
    for f in C.FACCE[1:]:
        scatta("faccia-giraffa-" + f, C.giraffa_testa(f), q=165, taglia=q, base="testa-giraffa")


# ---------------------------------------------------------------------------
# LA SALA: due moduli che si ripetono, e i pezzi delle cerimonie
# ---------------------------------------------------------------------------
Q_SALA = 130


def tris(c, M=I4):
    """Lo stesso modulo tre volte di fila: ombre e bordi continuano oltre il taglio, e le giunte non si vedono."""
    d = Costruttore()
    for i in (-1, 0, 1):
        d.unisci(c, T((C.MODULO * i, 0, 0)) @ M)
    return d


def applique():
    """Un braccio di stucco e oro con due candele, da appendere alle lesene. Origine alla placca."""
    c = Costruttore()
    E(c, 0, 0, 0, .085, .05, .15, "oro_2", seg=10, an=7)
    E(c, 0, -.05, .02, .040, .03, .050, "avorio_4", seg=8, an=5, cont=False)
    for s in (-1, 1):
        Tu(c, curva([(0, -.05, -.06), (s * .10, -.10, -.22), (s * .30, -.10, -.16), (s * .24, -.10, .04)], 7), .022, "oro", 6)
        To(c, [(0, .035), (.03, .085), (.05, .085)], "oro_2", 10, M=T((s * .24, -.10, .03)))
        Tu(c, [(s * .24, -.10, .07), (s * .24, -.10, .30)], .036, "avorio_4", 8)
        E(c, s * .24, -.10, .375, .034, .03, .070, "squillo_2", seg=8, an=6)
    return c




def g_sala():
    m = C.MODULO / 2
    z = C.suolo(C.Y_PARETE)
    sotto = tris(C.pavimento())
    muro = tris(C.parete(), T((0, C.Y_PARETE, z)))
    muro.aggiungi(*C.scatola(9, .15, .2), mat("zoccolo_3"), M=T((0, C.Y_PARETE - .02, z - .06)), contorno=False)     # fin sotto il pavimento
    scatta("parete", [muro, sotto], q=Q_SALA, luce="sala", spess=0, taglia=(-m, m, z - .02, z + 6.0), alto=round(z, 4))
    scatta("pavimento", [muro, sotto], q=Q_SALA, luce="sala", spess=0, taglia=(-m, m, -2.3, z + .02))
    scatta("applique", applique(), q=150, luce="sala")


LARGA = 7.9                                              # la cornice abbraccia tutta la fila


def g_cerimonie():
    c = C.cornice(LARGA, 3.0)
    h = max(p[2] for p in c.v)
    # metà cornice: simmetrica, l'altra metà la specchia il canvas
    scatta("cornice", c, q=110, luce="corpo", taglia=(min(p[0] for p in c.v) - .03, 0, -.03, h + .03), meta=1)
    scatta("macchina-foto", C.macchina_foto().trasforma(C.Rz(28)), q=150)
    # il banco del banditore: senza cartellino, il pezzo esposto lo mette il canvas
    b, _ = smonta(C.banco_asta, lambda q, x0, x1, z0, z1: x1 < -.13 and z0 > 1.33)
    scatta("banco", b, q=120, piano=1.34, espone=-.30)
    scatta("arco", C.arco_bandierine(2.60, 3.72), q=120)
    scatta("trono", C.trono(), q=130)
    p = C.pedana(False, 7.6)
    scatta("pedana", p, q=110, taglia=(-3.86, 0, -.06, max(q[2] for q in p.v) + .04), meta=1)
    scatta("leggio", C.leggio(), q=140)


# ---------------------------------------------------------------------------
# IL GIORNALE: testata e cornice della foto; la carta e le scritte le fa il canvas
# ---------------------------------------------------------------------------
def g_giornale():
    def pezzo(z0, z1):
        return smonta(C.giornale, lambda q, x0, x1, a, b: a >= z0 and b <= z1 and x1 - x0 < 2.1)[1]
    t = pezzo(2.40, 2.95)
    scatta("giornale-testata", sposta(t, 0, 2.67), q=170, spess=0)
    x, z, w, h = C.FOTO_GIORNALE
    f = pezzo(.68, 1.98)
    scatta("giornale-foto", sposta(f, x, z), q=170, spess=0, foto=[w, h])


GRUPPI = {"corpi": g_corpi, "teste": g_teste, "teste1": lambda: g_teste(C.INVITATI[:5]), "teste2": lambda: g_teste(C.INVITATI[5:]), "braccia": g_braccia, "prurito": g_prurito, "oggetti": g_oggetti,
          "valletto": g_valletto, "giraffa": g_giraffa, "sala": g_sala, "cerimonie": g_cerimonie, "giornale": g_giornale}


def misure():
    """Le giunture di ogni invitato, prese da costruisci.py: finiscono nel JSON, così il gioco ha gli stessi numeri."""
    out = {}
    for n in C.INVITATI:
        nx, nz = C.punta_naso(n)
        v = C._volto(n)
        out[n] = {"anca": dato(n, "anca"), "collo": dato(n, "collo"), "sx": dato(n, "spalla")[0], "sz": dato(n, "spalla")[1], "kb": dato(n, "kb"), "kt": dato(n, "kt"), "w": dato(n, "w"), "rb": dato(n, "rb"),
                  "naso": [round(nx, 3), round(nz, 3)], "fianco": [round(q, 3) for q in C.fianco(n, 1)], "mano": C.pelle_mano(n), "nuda": int(n in NUDE), "gonna": int(n in GONNE),
                  "cima": round(v["zc"] * dato(n, "kt"), 3)}
    return {"invitati": out, "L1": C.L1, "L2": C.L2, "medaglie": MEDAGLIE, "borsa": BORSA, "giraffa": {"collo": [C.GIRAFFA_COLLO[0], C.GIRAFFA_COLLO[2]], "testa": C.GIRAFFA_TESTA}}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    json.dump(misure(), open(os.path.join(USCITA, "misure.json"), "w"), indent=1)
    for voce in sys.argv[1:] or [g for g in GRUPPI if g not in ("teste1", "teste2")]:
        nome, _, FILTRO = voce.partition(":")
        META.clear()
        nuova_scena()
        print(voce, flush=True)
        GRUPPI[nome]()
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (nome, "-" + FILTRO if FILTRO else "")), "w"), indent=1)


if __name__ == "__main__":
    principale()
