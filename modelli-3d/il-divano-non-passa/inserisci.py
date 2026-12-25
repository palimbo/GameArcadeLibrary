# -*- coding: utf-8 -*-
"""
Il Divano non Passa - mette gli sprite nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/divano-sprite/pacco/ (atlante*.webp, luci.webp, sprite.json) e scrive in
games/il-divano-non-passa/index.html un blocco

    <script type="text/plain" id="divano-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già. La descrizione completa
del JSON è nel README.md di questa cartella.
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "divano-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "il-divano-non-passa", "index.html")
ID = "divano-sprite"
LIMITE = 1.3 * 1024 * 1024


def data_url(nome):
    b = open(os.path.join(PACCO, nome), "rb").read()
    return "data:image/webp;base64,%s" % base64.b64encode(b).decode("ascii")


def corpo():
    d = json.load(open(os.path.join(PACCO, "sprite.json")))
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    righe = ['{"animazioni":%s,' % j(d["animazioni"])]
    righe.append('"atlanti":[%s],' % ",\n".join('{"w":%d,"h":%d,"src":"%s"}' % (v["w"], v["h"], data_url("atlante.webp" if a == 0 else "atlante-%d.webp" % a))
                                               for a, v in enumerate(d["atlanti"])))
    righe.append('"paginaLuci":{"w":%d,"h":%d,"src":"%s"},' % (d["paginaLuci"]["w"], d["paginaLuci"]["h"], data_url("luci.webp")))
    for k in ("sprite", "luci"):
        righe.append('"%s":{' % k)
        righe.append(",\n".join("%s:%s" % (j(n), j(v)) for n, v in sorted(d[k].items())))
        righe.append("}," if k == "sprite" else "}}")
    testo = "\n".join(righe)
    json.loads(testo)       # deve restare JSON valido
    return testo


def principale():
    s = open(PAGINA, encoding="utf-8").read()
    testo = corpo()
    blocco = ('<!-- Sprite renderizzati in Blender (modelli-3d/il-divano-non-passa): '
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
