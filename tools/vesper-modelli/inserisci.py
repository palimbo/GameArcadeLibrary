# Puts the packed models and the animations into the game page, each in its own
# <script type="text/plain"> block (replaced each time).
#   models:     .prove/vesper-modelli/modelli.json     (from impacchetta.mjs)
#   animations: .prove/vesper-modelli/animazioni.json  (from animazioni.py), if it is there
import json, re, os
QUI = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(QUI, '..', '..', 'games', 'approdo-su-vesper', 'index.html')
PROVE = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli')
s = open(G).read()

def put(s, comment, bid, body):
    block = '<!-- %s -->\n<script type="text/plain" id="%s">\n%s\n</script>\n' % (comment, bid, body)
    pat = re.compile(r'<!-- [^\n]*-->\n<script type="text/plain" id="%s">.*?</script>\n' % bid, re.S)
    if pat.search(s): return pat.sub(lambda m: block, s)
    i = s.index('<script>\n'); return s[:i] + block + s[i:]

data = json.load(open(os.path.join(PROVE, 'modelli.json')))
body = "{\n" + ",\n".join('"%s": "%s"' % (k, v) for k, v in data.items()) + "\n}"
s = put(s, 'I personaggi, modellati in Blender: dati compressi letti da loadRigs()', 'vesper-modelli', body)

ap = os.path.join(PROVE, 'animazioni.json')
if os.path.exists(ap):
    an = json.load(open(ap))
    def num(v):
        t = ('%.3f' % v).rstrip('0').rstrip('.')
        return '0' if t == '-0' else t
    out = []
    for ch, c in an.items():
        clips = []
        for name, cl in c['clips'].items():
            flat = ','.join(num(v) for r in cl['rows'] for v in r)
            clips.append('  "%s": [%d, %d, [%s]]' % (name, cl['fps'], 1 if cl['loop'] else 0, flat))
        out.append('"%s": {"ch": %s, "c": {\n%s\n}}' % (ch, json.dumps(c['ch']), ',\n'.join(clips)))
    body = '{\n' + ',\n'.join(out) + '\n}'
    json.loads(body)
    s = put(s, 'Le animazioni, fatte in Blender: canali per fotogramma letti da loadAnims()', 'vesper-animazioni', body)

open(G, 'w').write(s)
print('ok', len(s))
