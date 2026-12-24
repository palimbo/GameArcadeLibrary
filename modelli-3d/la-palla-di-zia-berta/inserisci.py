# -*- coding: utf-8 -*-
"""
La Palla di Zia Berta - mette sprite e fondali nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/zberta-sprite/pacco/ (atlante*.webp, fondo-*.webp, sprite.json) e scrive in
games/la-palla-di-zia-berta/index.html un blocco

    <script type="text/plain" id="zberta-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già. La descrizione completa
del JSON è nel README.md di questa cartella.
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "zberta-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "la-palla-di-zia-berta", "index.html")
ID = "zberta-sprite"
LIMITE = 1.3 * 1024 * 1024


def data_url(nome):
    b = open(os.path.join(PACCO, nome), "rb").read()
    return "data:image/webp;base64,%s" % base64.b64encode(b).decode("ascii")


def corpo():
    d = json.load(open(os.path.join(PACCO, "sprite.json")))
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    righe = ["{" + ",".join("%s:%s" % (j(k), j(d[k])) for k in ("quadri", "cielo", "sottosuolo", "animazioni")) + ","]
    atl = ['{"w":%d,"h":%d,"src":"%s"}' % (v["w"], v["h"], data_url("atlante.webp" if a == 0 else "atlante-%d.webp" % a))
           for a, v in enumerate(d["atlanti"])]
    righe.append('"atlanti":[%s],' % ",\n".join(atl))
    righe.append('"fondi":{%s},' % ",\n".join(
        '%s:{"w":%d,"h":%d,"u":%d,"src":"%s"}' % (j(n), q["w"], q["h"], q["u"], data_url("fondo-%s.webp" % n))
        for n, q in sorted(d["fondi"].items())))
    righe.append('"sprite":{')
    righe.append(",\n".join("%s:%s" % (j(n), j(v)) for n, v in sorted(d["sprite"].items())))
    righe.append("}}")
    testo = "\n".join(righe)
    json.loads(testo)       # deve restare JSON valido
    return testo


def principale():
    s = open(PAGINA, encoding="utf-8").read()
    testo = corpo()
    blocco = ('<!-- Sprite e fondali renderizzati in Blender (modelli-3d/la-palla-di-zia-berta): '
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
