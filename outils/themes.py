"""Thèmes des versets -> data/themes.json, à partir de outils/themes/catalogue.txt et outils/themes/<LIVRE>.txt.
Refuse tout thème absent du catalogue, tout doublon, plus de 3 thèmes, et tout chapitre incomplet."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent; D = R.parent / 'data'
lire = lambda p: [l.strip() for l in p.read_text(encoding='utf8').splitlines() if l.strip() and l[0] != '#']
cat = [t for l in lire(R / 'themes/catalogue.txt') if not re.match(r'\d+\. ', l) for t in l.split(' · ')]
assert len(cat) == len(set(cat)), 'thème en double dans le catalogue'
out = {}
for f in sorted((R / 'themes').glob('???.txt')):
    T = json.loads((D / f'darby/{f.stem}.json').read_text(encoding='utf8'))['t']; L = out[f.stem] = {}
    for l in lire(f):
        m = re.fullmatch(r'(\d+):(\d+)(?:-(\d+))? = (.+)', l); assert m, (f.name, l)
        c, a, z = int(m[1]), int(m[2]), int(m[3] or m[2]); ts = m[4].split(' · ')
        assert 1 <= len(ts) <= 3 and len(set(ts)) == len(ts), (f.name, l)
        for t in ts: assert t in cat, (f.name, l, t)
        ch = L.setdefault(str(c), [''] * len(T[c - 1]))
        for v in range(a, z + 1):
            assert not ch[v - 1], (f.name, l, 'verset en double'); ch[v - 1] = ' '.join(str(cat.index(t)) for t in ts)
    for c, ch in L.items(): assert all(ch), (f.name, c, 'verset sans thème')
(D / 'themes.json').write_text(json.dumps({'cat': cat, 'v': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
print(len(cat), 'thèmes ;', sum(len(c) for L in out.values() for c in L.values()), 'versets')
