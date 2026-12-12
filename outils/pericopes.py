"""Fabrique data/pericopes.json : la liste des péricopes pour le plan de lecture.
Titres et débuts : ceux du Segond 1910 déjà dans data/ref/ (aucun titre inventé). Une péricope va jusqu'à la suivante.
Les livres sans titres (Psaumes, Proverbes, Ecclésiaste, Cantique, Nahum) sont découpés par chapitre, titre vide.
Chaque ligne de références « V. 3-14 » du Segond ouvre aussi une péricope (12-12-2026, demande du Dr Arkad) : elle garde
le titre de sa section et porte 1 en 6e case (suite de la section).
Lancer depuis la racine : python outils/pericopes.py   — format : {livre: [[ch, v, ch fin, v fin, titre, suite?], …]}"""
import json
lire = lambda p: json.load(open(p, encoding='utf8'))
out = {}
for b in lire('data/books.json')['books']:
    code = b['c']
    t = lire(f'data/darby/{code}.json')['t']
    m = lire(f'data/ref/{code}.json')['m']
    s = sorted((x[2], x[3], x[1]) for x in m if x[0] == 's')
    if not s:
        s = [(c, 1, '') for c in range(1, len(t) + 1)]
    s[0] = (1, 1, s[0][2])  # l'en-tête du livre appartient à la première péricope
    starts = {(c, v) for c, v, _ in s}
    sec = []  # (ch, v, titre, suite)
    for c, v, titre in s:
        sec.append((c, v, titre, 0))
    titres = sorted(s)
    for x in m:
        if x[0] == 'r' and (x[2], x[3]) not in starts and (x[2], x[3]) > (1, 1):
            starts.add((x[2], x[3]))
            tt = [y for y in titres if (y[0], y[1]) <= (x[2], x[3])]
            sec.append((x[2], x[3], tt[-1][2] if tt else '', 1))
    s = sorted(sec)
    P = []
    for i, (c, v, titre, suite) in enumerate(s):
        if i + 1 < len(s):
            nc, nv, _, _ = s[i + 1]
            ec, ev = (nc, nv - 1) if nv > 1 else (nc - 1, len(t[nc - 2]))
        else:
            ec, ev = len(t), len(t[-1])
        P.append([c, v, ec, ev, titre] + ([1] if suite else []))
    out[code] = P
json.dump(out, open('data/pericopes.json', 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print(sum(map(len, out.values())), 'péricopes')
