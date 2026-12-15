# Puts the packed models and the animations into the game page, each in its own
# <script type="text/plain"> block (replaced each time).
# With `aggiungi` the packed models and the animations are added to the ones already in the page (or replace
# those with the same name), so a new model or character does not need all the others to be rebuilt.
#   models:     .prove/vesper-modelli/modelli.json     (from impacchetta.mjs)
#   animations: .prove/vesper-modelli/animazioni.json  (from animazioni.py), if it is there
import json, re, os, sys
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
if 'aggiungi' in sys.argv[1:]:
    m = re.search(r'<script type="text/plain" id="vesper-modelli">\n(.*?)\n</script>', s, re.S)
    old = json.loads(m.group(1)); old.update(data); data = old
body = "{\n" + ",\n".join('"%s": "%s"' % (k, v) for k, v in data.items()) + "\n}"
s = put(s, 'I personaggi, modellati in Blender: dati compressi letti da loadRigs()', 'vesper-modelli', body)

ap = os.path.join(PROVE, 'animazioni.json')
if os.path.exists(ap):
    an = json.load(open(ap))
    def num(v):
        t = ('%.3f' % v).rstrip('0').rstrip('.')
        return '0' if t == '-0' else t
    def block(c):
        clips = []
        for name, cl in c['clips'].items():
            flat = ','.join(num(v) for r in cl['rows'] for v in r)
            clips.append('  "%s": [%d, %d, [%s]]' % (name, cl['fps'], 1 if cl['loop'] else 0, flat))
        return '{"ch": %s, "c": {\n%s\n}}' % (json.dumps(c['ch']), ',\n'.join(clips))
    def again(c):   # a character already in the page, written back as it is
        return '{"ch": %s, "c": {\n%s\n}}' % (json.dumps(c['ch']), ',\n'.join('  "%s": [%d, %d, [%s]]' % (n, v[0], v[1], ','.join(num(x) for x in v[2])) for n, v in c['c'].items()))
    chars = {}
    if 'aggiungi' in sys.argv[1:]:
        m = re.search(r'<script type="text/plain" id="vesper-animazioni">\n(.*?)\n</script>', s, re.S)
        if m:
            for ch, c in json.loads(m.group(1)).items(): chars[ch] = again(c)
    for ch, c in an.items(): chars[ch] = block(c)
    body = '{\n' + ',\n'.join('"%s": %s' % (ch, b) for ch, b in chars.items()) + '\n}'
    json.loads(body)
    s = put(s, 'Le animazioni, fatte in Blender: canali per fotogramma letti da loadAnims()', 'vesper-animazioni', body)

open(G, 'w').write(s)
print('ok', len(s))
