# -*- coding: utf-8 -*-
"""
Rimbalzello sul Lago - mette gli sprite nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/rimbalzello-sprite/pacco/ (atlante.webp, sfondo-*.webp, sprite.json)
e scrive in games/rimbalzello-sul-lago/index.html un blocco

    <script type="text/plain" id="rimbalzello-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già.
Il JSON: {densita, atlante: {w, h, src}, sprite: {nome: {x, y, w, h, ancoraX, ancoraY, ...}},
animazioni: {nome: [fotogrammi]}, sfondi: {"<lago>-<v|o>": {lago, verso, w, h, orizzonte, canvas, src}}}.
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "rimbalzello-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "rimbalzello-sul-lago", "index.html")
ID = "rimbalzello-sprite"
LIMITE = 1.2 * 1024 * 1024


def data_url(nome):
    b = open(os.path.join(PACCO, nome), "rb").read()
    tipo = "image/webp" if nome.endswith(".webp") else "image/png" if nome.endswith(".png") else "image/jpeg"
    return "data:%s;base64,%s" % (tipo, base64.b64encode(b).decode("ascii"))


def corpo():
    d = json.load(open(os.path.join(PACCO, "sprite.json")))
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    righe = ['{"densita":%d,' % d["densita"]]
    righe.append('"atlante":{"w":%d,"h":%d,"src":"%s"},' % (d["atlante"]["w"], d["atlante"]["h"], data_url("atlante.webp")))
    righe.append('"sprite":{')
    nomi = sorted(d["sprite"])
    righe += ['%s:%s%s' % (j(n), j(d["sprite"][n]), "," if k < len(nomi) - 1 else "") for k, n in enumerate(nomi)]
    righe.append('},')
    righe.append('"animazioni":%s,' % j(d["animazioni"]))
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
    blocco = ('<!-- Sprite e sfondi renderizzati in Blender (modelli-3d/rimbalzello-sul-lago): '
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
        print("ATTENZIONE: oltre 1,2 MB")


if __name__ == "__main__":
    principale()
