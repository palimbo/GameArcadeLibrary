# -*- coding: utf-8 -*-
"""
Polpo Ventosa - mette sprite e pareti nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/polpo-sprite/pacco/ (atlante.webp, tessera-*.webp, fascia-*.webp,
cielo-*.webp, sprite.json) e scrive in games/polpo-ventosa/index.html un blocco

    <script type="text/plain" id="polpoventosa-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già.
Il JSON: {densita, atlante: {w, h, src}, sprite: {nome: {x, y, w, h, ancoraX, ancoraY, punti?}},
animazioni: {nome: [fotogrammi]}, tessere: {nome: {w, h, canvas, unita, src}},
fasce: {nome: {w, h, canvas, unita, giunta, src}}, cielo: {"v"|"o": {w, h, canvas, unita, orizzonte, src}}}.
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "polpo-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "polpo-ventosa", "index.html")
ID = "polpoventosa-sprite"
LIMITE = 1.2 * 1024 * 1024


def data_url(nome):
    b = open(os.path.join(PACCO, nome), "rb").read()
    return "data:image/webp;base64,%s" % base64.b64encode(b).decode("ascii")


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
    gruppi = [("tessere", "tessera-"), ("fasce", "fascia-"), ("cielo", "cielo-")]
    for g, (chiave, pref) in enumerate(gruppi):
        righe.append('"%s":{' % chiave)
        nomi = sorted(d[chiave])
        for k, n in enumerate(nomi):
            v = dict(d[chiave][n])
            v["src"] = data_url(pref + n + ".webp")
            righe.append('%s:%s%s' % (j(n), j(v), "," if k < len(nomi) - 1 else ""))
        righe.append('}' + ("," if g < len(gruppi) - 1 else "}"))
    testo = "\n".join(righe)
    json.loads(testo)       # deve restare JSON valido
    return testo


def principale():
    s = open(PAGINA, encoding="utf-8").read()
    testo = corpo()
    blocco = ('<!-- Sprite e pareti renderizzati in Blender (modelli-3d/polpo-ventosa): '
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
