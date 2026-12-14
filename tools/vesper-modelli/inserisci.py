# Puts the packed models into the game page, in a <script type="text/plain"> block (replaced each time).
import json, re, os
QUI = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(QUI, '..', '..', 'games', 'approdo-su-vesper', 'index.html')
data = json.load(open(os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli', 'modelli.json')))
s = open(G).read()
body = "{\n" + ",\n".join('"%s": "%s"' % (k, v) for k, v in data.items()) + "\n}"
block = ('<!-- I personaggi, modellati in Blender: dati compressi letti da loadRigs() -->\n'
         '<script type="text/plain" id="vesper-modelli">\n' + body + '\n</script>\n')
pat = re.compile(r'<!-- I personaggi, modellati in Blender[^\n]*\n<script type="text/plain" id="vesper-modelli">.*?</script>\n', re.S)
if pat.search(s): s = pat.sub(lambda m: block, s)
else:
    i = s.index('<script>\n'); s = s[:i] + block + s[i:]
open(G, 'w').write(s)
print('ok', len(s))
