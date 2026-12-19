# Puts the packed models and the animations into the sources of the game page, src/approdo-su-vesper/modelli.json
# and animazioni.json (the page has them in two <script type="text/plain"> blocks), then rebuilds the page
# with tools/vesper-unisci.mjs.
# With `aggiungi` the packed models and the animations are added to the ones already in the page (or replace
# those with the same name), so a new model or character does not need all the others to be rebuilt.
#   models:     .prove/vesper-modelli/modelli.json     (from impacchetta.mjs)
#   animations: .prove/vesper-modelli/animazioni.json  (from animazioni.py), if it is there
import json, os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
import subprocess
ROOT = os.path.join(QUI, '..', '..')
SRC = os.path.join(ROOT, 'src', 'approdo-su-vesper')
PROVE = os.path.join(ROOT, '.prove', 'vesper-modelli')
def get(name): return open(os.path.join(SRC, name)).read().rstrip('\n')
def put(name, body): open(os.path.join(SRC, name), 'w').write(body + '\n')

data = json.load(open(os.path.join(PROVE, 'modelli.json')))
if 'aggiungi' in sys.argv[1:]:
    old = json.loads(get('modelli.json')); old.update(data); data = old
body = "{\n" + ",\n".join('"%s": "%s"' % (k, v) for k, v in data.items()) + "\n}"
put('modelli.json', body)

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
        for ch, c in json.loads(get('animazioni.json')).items(): chars[ch] = again(c)
    for ch, c in an.items(): chars[ch] = block(c)
    body = '{\n' + ',\n'.join('"%s": %s' % (ch, b) for ch, b in chars.items()) + '\n}'
    json.loads(body)
    put('animazioni.json', body)

subprocess.run(['node', os.path.join(ROOT, 'tools', 'vesper-unisci.mjs')], check=True)
