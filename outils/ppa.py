"""PPA (preuves péricopes avancées) : essai sur une péricope.
Part des références au-dessus de la péricope, remonte toutes les références de proche en proche
(vers celles qui sont au-dessus de la péricope contenant chacune) et retient les textes de 1 à 5 versets.
Classement : le nombre de remontées, un passage long traversé comptant double ; à égalité, la branche
qui part d'un texte court. Un texte déjà contenu dans un passage dont il descend (ou dans la péricope) est écarté.
Lancer depuis la racine : python outils/ppa.py EZK 47 13"""
import json, sys
from bisect import bisect_right
lire = lambda p: json.load(open(p, encoding='utf8'))
BK = lire('data/books.json'); LIV = [x['c'] for x in BK['books']]; NOM = {x['c']: x['a'] for x in BK['books']}
I = {c: i for i, c in enumerate(LIV)}
NIVEAUX, COURT, PAR_CASE = 4, 5, 2
PERIODES = ['Histoire', 'Loi', 'Prophétie', 'Poésie']

def case(b):
    i = I[b]; n = lambda a, z: I[a] <= i <= I[z]
    if n('JOS', 'EST'): return 0, 'AT'
    if n('ACT', 'ACT'): return 0, 'NT'
    if n('GEN', 'DEU'): return 1, 'AT'
    if n('MAT', 'JHN'): return 1, 'NT'
    if n('ISA', 'MAL'): return 2, 'AT'
    if n('REV', 'REV'): return 2, 'NT'
    if n('JOB', 'SNG'): return 3, 'AT'
    return 3, 'NT'

def l2d(b, c, v):  # numéros Segond → Darby
    x = BK['maps'].get(b, {}).get('l2d', {}).get(f'{c}:{v}')
    return tuple(map(int, x.split(':'))) if x else (c, v)

# unités : début (Darby) → références de la ligne ; un titre sans ligne ferme l'unité précédente
U = {}
for b in LIV:
    d = {}
    for m in lire(f'data/ref/{b}.json')['m']:
        k = (m[2], m[3]); d.setdefault(k, [])
        if m[0] == 'r':
            d[k] += [(p[2], tuple(map(tuple, p[3]))) for p in m[1] if len(p) > 1 and p[3]]
    U[b] = (sorted(d), d)

def unite(b, c, v):
    ks = U[b][0]; i = bisect_right(ks, (c, v)) - 1
    return (b, ks[i]) if i >= 0 else None

def nom(b, vs):
    out = []; 
    for c in dict.fromkeys(x[0] for x in vs):
        n = [x[1] for x in vs if x[0] == c]; s = []; a = n[0]; z = a
        for x in n[1:] + [None]:
            if x is not None and x == z + 1: z = x; continue
            s.append(f'{a}-{z}' if z > a else f'{a}'); a = z = x
        out.append(f'{c}:' + ','.join(s))
    return NOM[b] + ' ' + '; '.join(out)

def arbre(b, c, v):
    dep = unite(b, c, v); vus = {dep}; niv = [(dep, [], [])]; courts = []; pris = {}
    for n in range(1, NIVEAUX + 1):
        suite = []
        for u, ch, anc in niv:
            for rb, vs in U[u[0]][1][u[1]]:
                us = list(dict.fromkeys(unite(rb, *l2d(rb, *x)) for x in vs)); t = ch + [nom(rb, vs)]; a2 = anc + [(rb, set(vs))]
                if len(vs) <= COURT and dep not in us and not any(b2 == rb and s2 & set(vs) for b2, s2 in anc) and not (set(vs) & pris.get(rb, set())):
                    pris.setdefault(rb, set()).update(vs); courts.append((n, rb, vs, t, [len(s2) > COURT for _, s2 in anc]))
                for x in us:
                    if x and x not in vus: vus.add(x); suite.append((x, t, a2))
        niv = suite
        yield n, courts, len(suite)

def choix(b, c, v):  # {(période, testament): textes classés, les meilleurs d'abord}
    *_, (_, courts, _) = arbre(b, c, v); out = {}
    for x in sorted(courts, key=lambda x: (x[0] + sum(x[4]), x[4][:1] == [True], x[0])):
        out.setdefault(case(x[1]), []).append(x)
    bib = lambda x: (I[x[1]], x[2])  # la priorité choisit les textes affichés ; l'affichage suit l'ordre biblique
    return {k: sorted(L[:PAR_CASE], key=bib) + sorted(L[PAR_CASE:], key=bib) for k, L in out.items()}

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    b, c, v = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    R = choix(b, c, v)
    for p, pn in enumerate(PERIODES):
        for t in 'AT', 'NT':
            L = R.get((p, t), [])
            print(f'\n{pn} {t} ({len(L)})')
            for i, x in enumerate(L): print('  *' if i < PAR_CASE else '   ', x[0], ' < '.join(reversed(x[3])))
