# -*- coding: utf-8 -*-
"""
Lecca Prima che Coli - mette gli sprite nella pagina del gioco.

Uso (Python normale, dopo atlante.py):
    python3 inserisci.py

Prende .prove/leccacono-sprite/pacco/ (atlante*.webp, sprite.json) e scrive in
games/lecca-prima-che-coli/index.html un blocco

    <script type="text/plain" id="leccacono-sprite"> {JSON} </script>

con le immagini in base64 (data URL), sostituendo il blocco se c'è già. La descrizione completa
del JSON è nel README.md di questa cartella.
"""
import base64
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
PACCO = os.path.join(RADICE, ".prove", "leccacono-sprite", "pacco")
PAGINA = os.path.join(RADICE, "games", "lecca-prima-che-coli", "index.html")
ID = "leccacono-sprite"
LIMITE = 1.3 * 1024 * 1024


def data_url(nome):
    b = open(os.path.join(PACCO, nome), "rb").read()
    return "data:image/webp;base64,%s" % base64.b64encode(b).decode("ascii")


def corpo():
    d = json.load(open(os.path.join(PACCO, "sprite.json"), encoding="utf-8"))
    j = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    righe = ['{"pezzi":%d,"rampe":%s,"lingua":%s,' % (d["pezzi"], j(d["rampe"]), j(d["lingua"]))]
    righe.append('"atlanti":[%s],' % ",\n".join('{"w":%d,"h":%d,"src":"%s"}' % (v["w"], v["h"], data_url("atlante.webp" if a == 0 else "atlante-%d.webp" % a))
                                               for a, v in enumerate(d["atlanti"])))
    righe.append('"sprite":{')
    righe.append(",\n".join("%s:%s" % (j(n), j(v)) for n, v in sorted(d["sprite"].items())))
    righe.append("}}")
    testo = "\n".join(righe)
    json.loads(testo)       # deve restare JSON valido
    return testo


def principale():
    s = open(PAGINA, encoding="utf-8").read()
    testo = corpo()
    blocco = ('<!-- Sprite renderizzati in Blender (modelli-3d/lecca-prima-che-coli): '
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
