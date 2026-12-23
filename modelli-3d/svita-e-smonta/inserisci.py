# -*- coding: utf-8 -*-
"""
Svita e Smonta - mette sprite, sfondi e dati dei giocattoli nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/svita-sprite/pacco/ (atlante.webp, atlante-1.webp, …, sfondo-v.webp, sfondo-o.webp,
sprite.json) e scrive in games/svita-e-smonta/index.html un blocco

    <script type="text/plain" id="svita-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già.
Il JSON: {densita, atlanti: [{w, h, src}, ...], sprite: {nome: {x, y, w, h, ancoraX, ancoraY, a?, d?, punti?}},
animazioni, giocattoli, viti, scatolette, cassetto, sfondi: {"v"|"o": {w, h, canvas, ppu, punti, src}}}
(la descrizione completa è nel README.md di questa cartella).
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "svita-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "svita-e-smonta", "index.html")
ID = "svita-sprite"
LIMITE = 1.5 * 1024 * 1024


def data_url(nome):
    b = open(os.path.join(PACCO, nome), "rb").read()
    return "data:image/webp;base64,%s" % base64.b64encode(b).decode("ascii")


def corpo():
    d = json.load(open(os.path.join(PACCO, "sprite.json")))
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    righe = ['{"densita":%d,' % d["densita"]]
    atl = []
    for a, v in enumerate(d["atlanti"]):
        f = "atlante.webp" if a == 0 else "atlante-%d.webp" % a
        atl.append('{"w":%d,"h":%d,"src":"%s"}' % (v["w"], v["h"], data_url(f)))
    righe.append('"atlanti":[%s],' % ",\n".join(atl))
    righe.append('"sprite":{')
    nomi = sorted(d["sprite"])
    righe += ['%s:%s%s' % (j(n), j(d["sprite"][n]), "," if k < len(nomi) - 1 else "") for k, n in enumerate(nomi)]
    righe.append('},')
    for chiave in ("animazioni", "viti", "scatolette", "cassetto"):
        righe.append('"%s":%s,' % (chiave, j(d[chiave])))
    righe.append('"giocattoli":{')
    nomi = list(d["giocattoli"])
    righe += ['%s:%s%s' % (j(n), j(d["giocattoli"][n]), "," if k < len(nomi) - 1 else "")
              for k, n in enumerate(nomi)]
    righe.append('},')
    righe.append('"sfondi":{')
    nomi = sorted(d["sfondi"])
    for k, n in enumerate(nomi):
        v = dict(d["sfondi"][n])
        v["src"] = data_url("sfondo-%s.webp" % n)
        righe.append('%s:%s%s' % (j(n), j(v), "," if k < len(nomi) - 1 else ""))
    righe.append('}}')
    testo = "\n".join(righe)
    json.loads(testo)       # deve restare JSON valido
    return testo


def principale():
    s = open(PAGINA, encoding="utf-8").read()
    testo = corpo()
    blocco = ('<!-- Sprite, sfondi e dati dei giocattoli renderizzati in Blender (modelli-3d/svita-e-smonta): '
              'li rifà inserisci.py -->\n<script type="text/plain" id="%s">\n%s\n</script>\n' % (ID, testo))
    pat = re.compile(r'(<!-- [^\n]*-->\n)?<script type="text/plain" id="%s">.*?</script>\n' % ID, re.S)
    if pat.search(s):
        s = pat.sub(lambda m: blocco, s, count=1)
    else:
        i = s.index("<script>\n")
        s = s[:i] + blocco + s[i:]
    open(PAGINA, "w", encoding="utf-8").write(s)
    peso = len(blocco.encode("utf-8"))
    print("blocco #%s: %.1f kB incorporati, pagina %.1f kB" % (ID, peso / 1024, len(s.encode("utf-8")) / 1024))
    if peso > LIMITE:
        print("ATTENZIONE: oltre 1,5 MB")


if __name__ == "__main__":
    principale()
