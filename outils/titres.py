"""Fabrique data/titres.json : titres ajoutés aux péricopes sans titre propre dans le Segond (ligne « V. 15-23 » d'une section).
Source : outils/titres/{LIVRE}.txt, une ligne « ch:v | titre ». Les titres du Segond ne sont jamais touchés ;
l'application affiche ces titres-ci en italique pour les distinguer. Lancer depuis la racine : python outils/titres.py"""
import json, os, re
D = os.path.join(os.path.dirname(__file__), 'titres')
per = json.load(open('data/pericopes.json', encoding='utf8'))
out = {}
for f in sorted(os.listdir(D)):
    if not f.endswith('.txt'):
        continue
    b = f[:-4]
    ok = {f'{x[0]}:{x[1]}' for x in per[b] if len(x) > 5}  # seulement les suites de section, sans titre propre
    T = {}
    for ln in open(os.path.join(D, f), encoding='utf8'):
        ln = ln.strip()
        if not ln or ln.startswith('#'):
            continue
        k, t = [x.strip() for x in ln.split('|', 1)]
        if k not in ok:
            raise SystemExit(f'{b} {k} : pas une péricope sans titre')
        T[k] = t
    out[b] = T
json.dump(out, open('data/titres.json', 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print(sum(map(len, out.values())), 'titres ajoutés')
