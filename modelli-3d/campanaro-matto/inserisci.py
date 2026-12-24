# -*- coding: utf-8 -*-
"""
Il Campanaro Matto - mette sprite e sfondi nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/campanaro-sprite/pacco/ (atlante.webp, atlante-1.webp, …, sfondo-v.webp,
sfondo-o.webp, sprite.json) e scrive in games/campanaro-matto/index.html un blocco

    <script type="text/plain" id="campanaro-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già.
Il JSON: {densita, atlanti: [{w, h, src}, ...], sprite: {nome: {x, y, w, h, ancoraX, ancoraY, a?, punti?}},
animazioni, campane, corda, sfondi: {"v"|"o": {w, h, canvas, ppu, kTorre, kBallerini, punti, src}}}
(la descrizione completa è nel README.md di questa cartella).
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "campanaro-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "campanaro-matto", "index.html")
ID = "campanaro-sprite"
LIMITE = 1.3 * 1024 * 1024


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
    for chiave in ("animazioni", "campane", "corda"):
        righe.append('"%s":%s,' % (chiave, j(d[chiave])))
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
    blocco = ('<!-- Sprite e sfondi renderizzati in Blender (modelli-3d/campanaro-matto): '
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
        print("ATTENZIONE: oltre 1,3 MB")


if __name__ == "__main__":
    principale()
