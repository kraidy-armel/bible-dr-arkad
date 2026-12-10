"""Fabrique data/pericopes.json : la liste des péricopes pour le plan de lecture.
Titres et débuts : ceux du Segond 1910 déjà dans data/ref/ (aucun titre inventé). Une péricope va jusqu'à la suivante.
Les livres sans titres (Psaumes, Proverbes, Ecclésiaste, Cantique, Nahum) sont découpés par chapitre, titre vide.
Lancer depuis la racine : python outils/pericopes.py   — format : {livre: [[ch, v, ch fin, v fin, titre], …]}"""
import json
lire = lambda p: json.load(open(p, encoding='utf8'))
out = {}
for b in lire('data/books.json')['books']:
    code = b['c']
    t = lire(f'data/darby/{code}.json')['t']
    s = sorted((x[2], x[3], x[1]) for x in lire(f'data/ref/{code}.json')['m'] if x[0] == 's')
    if not s:
        s = [(c, 1, '') for c in range(1, len(t) + 1)]
    s[0] = (1, 1, s[0][2])  # l'en-tête du livre appartient à la première péricope
    P = []
    for i, (c, v, titre) in enumerate(s):
        if i + 1 < len(s):
            nc, nv, _ = s[i + 1]
            ec, ev = (nc, nv - 1) if nv > 1 else (nc - 1, len(t[nc - 2]))
        else:
            ec, ev = len(t), len(t[-1])
        P.append([c, v, ec, ev, titre])
    out[code] = P
json.dump(out, open('data/pericopes.json', 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print(sum(map(len, out.values())), 'péricopes')
