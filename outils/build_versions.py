"""Versions de comparaison : Ostervald et Martin 1744 (domaine public).
Écrit data/ost/{CODE}.json et data/mar/{CODE}.json = [[texte du verset | null]] par chapitre,
rangé sur la numérotation Darby (voir to_darby), et les paquets data/all-ost.json, data/all-mar.json.

Sources (téléchargées automatiquement au premier lancement dans outils/sources/) :
- Ostervald : eBible.org fra_fob (USFM, domaine public)
- Martin 1744 : module SWORD FreBDM1744 de CrossWire (domaine public) ; lecture avec pysword
Usage : pip install pysword ; python outils/build_versions.py
À relancer après build_all.py (qui réécrit books.json)."""
import os, re, json, glob, sys
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(H), 'data')
sys.path.insert(0, H)
from vmap import CODES  # ordre canonique des 66 livres (codes USFM)

def clean(s):
    s = re.sub(r"\s*[<'‘]br\b[^>'’]*[>'’]", '', s)  # balise de saut de ligne restée dans l'USFM (2 R.)
    s = re.sub(r'\\f .*?\\f\*', '', s)
    s = re.sub(r'\\x .*?\\x\*', '', s)
    s = re.sub(r'\\w ([^|\\]*)\|[^\\]*\\w\*', r'\1', s)
    s = re.sub(r'\\\+?[a-z0-9]+\*?', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.replace("'", '’')
    s = re.sub(r'\s+([,.;:!?»)])', lambda m: m.group(1) if m.group(1) in ',.)' else ' ' + m.group(1), s)
    return s

def sources():
    import urllib.request, zipfile
    od = os.path.join(H, 'sources', 'ostervald_usfm')
    if not glob.glob(os.path.join(od, '*.usfm')):
        os.makedirs(od, exist_ok=True); z = os.path.join(od, 'fra_fob_usfm.zip')
        print('téléchargement : Ostervald (eBible.org fra_fob)')
        urllib.request.urlretrieve('https://ebible.org/Scriptures/fra_fob_usfm.zip', z)
        zipfile.ZipFile(z).extractall(od); os.remove(z)
    mz = os.path.join(H, 'sources', 'martin', 'FreBDM1744.zip')
    if not os.path.exists(mz):
        os.makedirs(os.path.dirname(mz), exist_ok=True)
        print('téléchargement : Martin 1744 (CrossWire FreBDM1744)')
        urllib.request.urlretrieve('https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/FreBDM1744.zip', mz)

def ostervald():
    D = os.path.join(H, 'sources', 'ostervald_usfm')
    res = {}
    for f in glob.glob(os.path.join(D, '*.usfm')):
        txt = open(f, encoding='utf-8-sig').read()
        code = re.search(r'\\id (\w+)', txt).group(1)
        if code not in CODES: continue
        chs = []
        parts = re.split(r'\\c (\d+)\s', txt)
        for i in range(1, len(parts), 2):
            c = int(parts[i]); body = parts[i + 1]
            vs = {}
            for vm in re.finditer(r'\\v (\d+)(?:-\d+)?\s(.*?)(?=\\v \d|\Z)', body, re.S):
                vs[int(vm.group(1))] = clean(vm.group(2))
            n = max(vs) if vs else 0
            while len(chs) < c: chs.append([])
            chs[c - 1] = [vs.get(k) for k in range(1, n + 1)]
        res[code] = chs
    return res

OSIS = ['gen','exod','lev','num','deut','josh','judg','ruth','1sam','2sam','1kgs','2kgs','1chr','2chr','ezra','neh','esth','job','ps','prov','eccl','song','isa','jer','lam','ezek','dan','hos','joel','amos','obad','jonah','mic','nah','hab','zeph','hag','zech','mal',
        'matt','mark','luke','john','acts','rom','1cor','2cor','gal','eph','phil','col','1thess','2thess','1tim','2tim','titus','phlm','heb','jas','1pet','2pet','1john','2john','3john','jude','rev']

def martin():
    from pysword.modules import SwordModules
    m = SwordModules(os.path.join(H, 'sources', 'martin', 'FreBDM1744.zip'))
    m.parse_modules()
    b = m.get_bible_from_module('FreBDM1744')
    st = b.get_structure()
    books = {bk.osis_name.lower(): bk for t in st.get_books().values() for bk in t}
    res = {}
    for code, osis in zip(CODES, OSIS):
        bk = books[osis]
        chs = []
        for c in range(1, bk.num_chapters + 1):
            n = bk.chapter_lengths[c - 1]
            raw = b.get(books=[osis], chapters=[c], verses=list(range(1, n + 1)), join='\u0001', clean=True)
            vs = [re.sub(r'\s*=+\s*$', '', clean(v)) or None for v in raw.split('\u0001')]
            chs.append(vs)
        res[code] = chs
    return res

import unicodedata
def _norm(t):
    t = unicodedata.normalize('NFD', (t or '').lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return set(w for w in re.findall(r'[a-z]+', t) if len(w) > 3)

def to_darby(code, chs):
    """Range la version sur la numérotation Darby (celle du texte principal de l'application).
    Chaque case : texte (même numéro), [texte, "c:v"] (numéro différent dans la version), ou null."""
    D = json.load(open(os.path.join(OUT, 'darby', code + '.json')))['t']
    if [len(c) for c in D] == [len(c) for c in chs]:
        return chs
    Dv = [(ci + 1, vi + 1, _norm(t)) for ci, ch in enumerate(D) for vi, t in enumerate(ch)]
    X = [(ci + 1, vi + 1, _norm(t)) for ci, ch in enumerate(chs) for vi, t in enumerate(ch)]
    n, m = len(Dv), len(X); band = 80; S = {(0, 0): 0}; P = {}
    for i in range(n + 1):
        mid = int(i * m / n) if n else 0
        for j in range(max(0, mid - band), min(m, mid + band) + 1):
            if (i, j) == (0, 0): continue
            best = None
            if i and j and (i - 1, j - 1) in S:
                a, b = Dv[i - 1][2], X[j - 1][2]
                sc = S[(i - 1, j - 1)] + (len(a & b) / len(a | b) if a and b else 0)
                best = (sc, 'm')
            if i and (i - 1, j) in S:
                sc = S[(i - 1, j)] - 0.05
                if not best or sc > best[0]: best = (sc, 'd')
            if j and (i, j - 1) in S:
                sc = S[(i, j - 1)] - 0.05
                if not best or sc > best[0]: best = (sc, 'x')
            if best: S[(i, j)], P[(i, j)] = best
    i, j = n, m; got = {}
    pend = []
    while i > 0 or j > 0:
        a = P[(i, j)]
        if a == 'm':
            got[i - 1] = [j - 1] + pend; pend = []; i -= 1; j -= 1
        elif a == 'd': i -= 1
        else: pend.insert(0, j - 1); j -= 1
    if pend and got: got[min(got)] = pend + got[min(got)]
    out = [[None] * len(ch) for ch in D]
    for di, js in got.items():
        c, v, _ = Dv[di]
        js = sorted(js); txt = ' '.join(chs[X[k][0] - 1][X[k][1] - 1] or '' for k in js).strip()
        refs = [(X[k][0], X[k][1]) for k in js]
        if refs == [(c, v)]: out[c - 1][v - 1] = txt
        else:
            r = f"{refs[0][0]}:{refs[0][1]}" + (f"-{refs[-1][1]}" if len(refs) > 1 and refs[-1][0] == refs[0][0] else (f"-{refs[-1][0]}:{refs[-1][1]}" if len(refs) > 1 else ''))
            out[c - 1][v - 1] = [txt, r]
    return out

def write(name, data):
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    data = {code: to_darby(code, chs) for code, chs in data.items()}
    for code, chs in data.items():
        json.dump(chs, open(os.path.join(d, code + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump({c: data[c] for c in CODES if c in data}, open(os.path.join(OUT, 'all-' + name + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    tot = sum(len(v) for chs in data.values() for v in chs); vide = sum(x is None for chs in data.values() for v in chs for x in v)
    print(name, len(data), 'livres', tot, 'cases Darby', vide, 'vides')

if __name__ == '__main__':
    sources()
    write('ost', ostervald())
    write('mar', martin())
    bj = os.path.join(OUT, 'books.json'); B = json.load(open(bj))
    for k in ('ost', 'mar'): B.setdefault('bundles', {})[k] = os.path.getsize(os.path.join(OUT, f'all-{k}.json'))
    json.dump(B, open(bj, 'w'), ensure_ascii=False, separators=(',', ':'))
