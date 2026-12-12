# -*- coding: utf-8 -*-
"""Lignes de références Segond : rend cliquables les suites que lsgparse ne reconnaissait pas.

À relancer après build_all.py (il réécrit data/ref/). Sans effet si déjà fait.
Cas traités (12-12-2026, signalé par Kraidy en Éz. 48:1-7) :
  « Jos 15 à 17 »        -> une seule référence, chapitres 15 à 17
  « Ex 4:28 à 5:4 »      -> une seule référence, jusqu'à 5:4
  « Am 1-7 »             -> chapitres 1 à 7 (livre à plusieurs chapitres)
  « 2 Jn 7-11 », « Jud 14, 15 » -> versets (livre d'un seul chapitre)
  « 2 Co 8 et 9 », « Jé 50, 51 » -> chapitre 9 (51) du même livre
  « No 10:11, etc.; 11:34, 35; 12:16 » -> 11:34, 35 et 12:16 du même livre
Le texte affiché ne change pas : seuls des morceaux de texte deviennent des références.
"""
import json, glob, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONE = {'OBA', 'PHM', '2JN', '3JN', 'JUD'}
LSG = {}

def nv(code):
    if code not in LSG:
        LSG[code] = [len(c) for c in json.load(open(f'{ROOT}/data/lsg/{code}.json', encoding='utf-8'))]
    return LSG[code]

def chap(code, c):
    n = nv(code)
    return [[c, v] for v in range(1, n[c-1]+1)] if 1 <= c <= len(n) else None

def piece(code, s):
    """« 19:24 », « 37 », « 30:3, 8, 9 », « 22:1-14 » -> liste de [c, v] ou None"""
    s = s.replace(' ', '')
    if code in ONE and ':' not in s: s = '1:' + s
    m = re.fullmatch(r'(\d+)(?::(.+))?', s)
    if not m: return None
    c = int(m.group(1))
    if m.group(2) is None: return chap(code, c)
    n = nv(code)
    if not 1 <= c <= len(n): return None
    out = []
    for p in m.group(2).split(','):
        mm = re.fullmatch(r'(\d+)(?:[-–](\d+))?', p)
        if not mm: return None
        a, z = int(mm.group(1)), int(mm.group(2) or mm.group(1))
        if not 1 <= a <= z <= n[c-1]: return None
        out += [[c, v] for v in range(a, z+1)]
    return out

def upto(code, last, c2, v2=None):
    """du verset après `last` jusqu'à c2(:v2) inclus"""
    n = nv(code); c, v = last
    if not (1 <= c2 <= len(n)): return None
    v2 = n[c2-1] if v2 is None else v2
    if c2 < c or (c2 == c and v2 <= v) or v2 > n[c2-1]: return None
    out = []
    while (c, v) != (c2, v2):
        v += 1
        if v > n[c-1]: c, v = c+1, 1
        out.append([c, v])
    return out

ITEM = r'\d+(?::\d+(?:\s*[-–]\s*\d+)?(?:,\s*\d+(?:\s*[-–]\s*\d+)?)*)?'

def fix(segs):
    out, ch = [], False
    for g in segs:
        prev = out[-1] if out else None
        if len(g) == 1 and prev and len(prev) > 1:
            t, code, lab0 = g[0], prev[2], prev[1]
            bk = re.match(r'^(.*?)\s*\d', lab0).group(1)  # « Jos », « 2 Jn »
            last, chonly = prev[3][-1], not re.search(r':', prev[0]) and code not in ONE
            # 1) « à 17 », « à 5:4 », « -7 » (chapitres), « -11 » / « , 15 » (livre d'un chapitre) : on prolonge la référence précédente
            m = re.match(r'^(\s+à\s+)(\d+)(?::(\d+))?', t) or (re.match(r'^(\s*[-–]\s*)(\d+)()', t) if (chonly or code in ONE) else None)
            if m:
                c2, v2 = int(m.group(2)), (int(m.group(3)) if m.group(3) else None)
                if code in ONE and v2 is None: c2, v2 = 1, c2
                add = upto(code, last, c2, v2) if (chonly or v2 is not None or code in ONE) else None
                if add:
                    s = m.group(0)
                    out[-1] = [prev[0] + s, prev[1] + s, code, prev[3] + add]
                    t = t[len(s):]; ch = True
                    if not t: continue
                    g = [t]
            # 2) « , etc.; 19:24 », « et 9 », « , 51 », « ; 37:5 » : nouvelles références du même livre
            def ok(sep):
                k = sep.strip()
                return k.startswith('etc') or k.startswith(',') and 'etc' in k or k == ';' or (k in (',', 'et') and (chonly or code in ONE))
            pre = re.match(r'^(,\s*etc\.\s*;\s*|\s+et\s+|,\s*(?=\d)|;\s*)', t)
            while pre and ok(pre.group(0)):
                rest = t[len(pre.group(0)):]
                mi = re.match(ITEM, rest)
                vv = piece(code, mi.group(0)) if mi else None
                if not vv: break
                txt = mi.group(0)
                out.append([pre.group(0)])
                out.append([txt, f'{bk} {txt}', code, vv]); ch = True
                t = rest[len(txt):]
                chonly = ':' not in txt and code not in ONE
                pre = re.match(r'^(;\s*|,\s*etc\.\s*;\s*)', t)
            if t: out.append([t])
            continue
        out.append(g)
    return out, ch

def main():
    n = 0
    for f in sorted(glob.glob(f'{ROOT}/data/ref/*.json')):
        R = json.load(open(f, encoding='utf-8')); chg = False
        for m in R['m']:
            if m[0] != 'r': continue
            before = sum(len(x) > 1 for x in m[1])
            m[1], c = fix(m[1])
            if c: chg = True; n += sum(len(x) > 1 for x in m[1]) - before
        if chg:
            json.dump(R, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # paquet hors connexion et sa taille
    import collections
    allr = {}
    for f in sorted(glob.glob(f'{ROOT}/data/ref/*.json')):
        allr[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))
    order = [b['c'] for b in json.load(open(f'{ROOT}/data/books.json', encoding='utf-8'))['books']]
    txt = json.dumps({c: allr[c] for c in order if c in allr}, ensure_ascii=False, separators=(',', ':'))
    open(f'{ROOT}/data/all-ref.json', 'w', encoding='utf-8').write(txt)
    B = json.load(open(f'{ROOT}/data/books.json', encoding='utf-8'))
    B.setdefault('bundles', {})['ref'] = len(txt.encode())
    json.dump(B, open(f'{ROOT}/data/books.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(n, 'références ajoutées ou prolongées')

if __name__ == '__main__':
    main()
