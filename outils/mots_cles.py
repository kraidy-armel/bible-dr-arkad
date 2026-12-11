"""Mots clés de chaque verset de Darby -> data/mots.json (proposés dans la note quand on surligne un verset).

On cherche les mots qui font comprendre le verset : qui (noms propres, sujet), quoi (action), sur quoi (objet).
- la nature du mot (nom, verbe, nom propre...) vient du lien avec l'hébreu et le grec (data/strong, data/lex) ;
- le poids vient de la rareté dans la Bible, de la répétition dans le chapitre et d'une liste de grands mots bibliques.
Écrit, pour chaque verset, des numéros de mots (découpage WTOK de index.html) : « 8 11-13 ». À relancer après strong.py.
"""
import json, re, math, unicodedata, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent / 'data'
W = re.compile(r'[A-Za-zÀ-ÖØ-öø-ÿŒœ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*')
load = lambda p: json.loads((R / p).read_text(encoding='utf8'))
def plain(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower().replace('œ', 'oe')) if not unicodedata.combining(c))
def norm(s):
    s = re.sub(r'-(t-)?(je|tu|il|elle|on|nous|vous|ils|elles|le|la|les|lui|leur|moi|toi|y|en|ce|ci|meme|memes)$', '', plain(s))
    s = re.sub(r'-(le|la|les|moi|toi|lui)$', '', s)
    return s
def racine(s):
    s = norm(s)
    return s[:-1] if len(s) > 4 and s[-1] in 'sx' else s

VIDES = set(plain('''
le la les l un une des du de d au aux a à et ou où mais donc or ni car que qu qui quoi dont lequel laquelle lesquels lesquelles duquel desquels auquel auxquels
ce cet cette ces c ceci cela ça celui celle ceux celles ci là mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs mien tien sien
je j tu t il elle on nous vous ils elles me m te se s lui moi toi soi eux y en ne n pas point plus moins rien jamais aucun aucune nul nulle personne guère
si comme quand lorsque lorsqu puisque puisqu quoique tandis afin ainsi alors aussi aussitôt aujourd hui hier demain maintenant encore déjà toujours souvent puis ensuite enfin
dans sur sous par pour avec sans vers chez entre parmi contre devant derrière avant après pendant depuis jusque jusqu jusques auprès hors près loin selon outre malgré envers dès voici voilà
très trop tout toute tous toutes quelque quelques quelqu chaque chacun chacune autre autres autrui même mêmes tel telle tels telles plusieurs certain certains certaine certaines beaucoup peu assez tant autant combien comment pourquoi
ici dedans dehors dessus dessous ensemble oh ah ô oui non certes voire vis cause côté lieu milieu sorte sortes manière façon égard sujet part fois chose choses quant autour selon bien mal fort
moyen travers dehors devers parce lors tandis plutôt presque seulement surtout vite loin ailleurs partout nullement ensuite quiconque quelconque
un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize vingt trente quarante cinquante soixante cent cents mille premier première second seconde deuxième troisième quatrième cinquième sixième septième huitième
suis es est sommes êtes sont étais était étions étiez étaient fus fut fûmes fûtes furent serai seras sera serons serez seront serais serait serions seraient sois soit soyons soyez soient fusse fût fussent étant été être
ai as avons avez ont avais avait avions aviez avaient eus eut eûmes eurent aurai auras aura aurons aurez auront aurais aurait auraient aie aies ait ayons ayez aient eût eussent eusse ayant eu eue avoir
fais fait faisons faites font faisait faisaient faisais fit firent ferai feras fera ferons ferez feront ferait fasse fassent faire faisant fis fîtes
peux peut pouvons pouvez peuvent pouvait pouvaient put purent pourra pourrai pourras pourrez pourront pourrait pourraient puisse puissent pouvoir
dois doit devons devez doivent devait devaient faut fallait
dit dis disent disant disait disaient dirent dire dirai diras dira direz diront dites dise disais disions
va vas vais vont allons allez allait allaient alla allèrent aller iras ira irai iront irez allant ville-ci
vient viens viennent vint vinrent venait venaient venir venu venue venus viendra viendront viendrai venant
mets met mit mirent mettra mettrai mettras mettre mis mise
arriva arrive arrivera arrivé voulait quelle quel quels quelles toutefois cependant néanmoins c’est-à-dire savoir amen eh hélas etc selah
jour jours temps
''').split())
# mots légers : repris seulement si le verset n'offre rien de mieux
LEGERS = set('dit dis disent dirent fait faire font vint vinrent venir alla va arriva jour jours temps bien mal deux trois sept douze mille un premier lieu'.split())
def nature(p):
    p = p.lower()
    if 'propre' in p: return 'P'
    if 'verbe' in p and 'adverbe' not in p: return 'V'
    if 'nom' in p and 'pronom' not in p: return 'N'
    if 'adjectif' in p: return 'A'
    return 'X' if p else ''

books = load('books.json')['books']
LEX = {'H': load('lex/h.json'), 'G': load('lex/g.json')}
T, S = {}, {}
for b in books:
    T[b['c']] = load(f"darby/{b['c']}.json")['t']; S[b['c']] = load(f"strong/{b['c']}.json")
formes = defaultdict(Counter); df = Counter(); N = 0; minus = Counter(); majus = Counter(); chap = {}
for c, t in T.items():
    for i, ch in enumerate(t):
        cnt = Counter()
        for j, x in enumerate(ch):
            if not x: continue
            N += 1; ms = list(W.finditer(x)); rs = [racine(m[0]) for m in ms]
            for r in set(rs): df[r] += 1; cnt[r] += 1
            for m, r in zip(ms, rs):
                if m[0][0].isupper():
                    av = x[:m.start()].rstrip(' [«“"(')
                    if av and av[-1] not in '.!?:': majus[r] += 1
                else: minus[r] += 1
            try: lien = S[c][i][j]
            except (IndexError, KeyError): lien = ''
            for w in (lien or '').split('|'):
                p = w.split(',')
                if len(p) > 2 and p[-1].isdigit() and int(p[-1]) < len(rs):
                    L = LEX[p[-2][0]].get(p[-2][1:]); n = nature(L[2]) if L else ''
                    if n: formes[rs[int(p[-1])]][n] += 1
        chap[c, i] = cnt

# grands mots de la Bible, trop fréquents pour que la rareté les fasse ressortir
GRANDS = {racine(w) for w in '''foi grâce péché péchés salut sauvé sauvés sauver sauvera vie éternelle amour aime aimé aimez aimer aimés esprit royaume alliance loi justice juste justifié justifiés
vérité fils sang croix mort ressuscité résurrection pardon pardonné gloire saint sainteté paix joie espérance promesse bénir béni bénirai bénédiction repentance jugement miséricorde bonté sagesse sacrifice
roi père terre pays cieux ciel coeur cœur âme parole peuple évangile corps chair obéir serviteur crois croit crut croyez croire prier prière crainte lumière ténèbres mal fidèle fidélité création créa commandement commandements héritage'''.split()}
def nat(r):
    if majus[r] > 3 * minus[r] and majus[r]: return 'P'
    f = formes.get(r)
    if not f: return '?'
    return f.most_common(1)[0][0]
LIEN = re.compile(r"^\s*(?:(?:de la|de l[’']|du|des|de|d[’'])\s*)?$")
def cles(c, i, j, x):
    ms = list(W.finditer(x)); rs = [racine(m[0]) for m in ms]; ch = chap[c, i]; vu = Counter(rs)
    cand = {}
    for n, r in enumerate(rs):
        w = norm(ms[n][0])
        if w in VIDES or plain(ms[n][0]) in VIDES or len(w) < 2: continue
        k = nat(r)
        # un mot en -ment non lié à l'original est presque toujours un adverbe
        if k == '?' and w.endswith('ment') and not formes.get(r): continue
        rare = min(math.log(N / df[r]), 5.8)
        s = rare * {'P': 1.15, 'N': 1.1, 'V': 1.0, 'A': .85, 'X': .45, '?': .7}[k]
        if k == 'P': s = max(s, 5.2)                        # qui : Dieu, l'Éternel, Israël comptent même s'ils sont fréquents
        s += .9 * math.log(ch[r])                           # le sujet du chapitre revient souvent
        if r in GRANDS: s += 1.6
        if vu[r] > 1: s += .8
        s += .9 * (1 - n / max(len(rs), 1))                 # le sujet vient en tête
        cand[n] = (s, k)
    if len(cand) < 2:
        for n, r in enumerate(rs):
            if n not in cand and norm(ms[n][0]) in LEGERS: cand[n] = (1, '?')
    if not cand: return []
    quota = max(3, min(7, round(3 + len(cand) * .36)))
    ordre = sorted(cand, key=lambda n: -cand[n][0])
    pris = []; tronc = []
    def ajoute(n):
        r = rs[n]; t = r[:5] if len(r) > 5 else r
        if t in tronc: return
        pris.append(n); tronc.append(t)
    v = [n for n in ordre if cand[n][1] == 'V']; p = [n for n in ordre if cand[n][1] == 'P']; o = [n for n in ordre if cand[n][1] == 'N']
    for L in (o, v, p):                                     # au moins un objet, une action, un nom propre
        if L: ajoute(L[0])
    for n in ordre:
        if len(pris) >= quota: break
        ajoute(n)
    pris.sort(); out = []
    for n in pris:
        if out and out[-1][1] == n - 1 and LIEN.match(x[ms[n-1].end():ms[n].start()]) is not None and x[ms[n-1].end():ms[n].start()].strip() == '' and (cand[out[-1][1]][1] + cand[n][1] in ('NA', 'AN', 'PP') or rs[out[-1][1]] in ('seigneur', 'christ', 'jesu', 'saint') and cand[n][1] in 'PNA'):
            out[-1][1] = n; continue
        if out and n > out[-1][1] + 1 and cand[out[-1][1]][1] in 'NP' and cand[n][1] in 'NP' and LIEN.match(x[ms[out[-1][1]].end():ms[n].start()]):
            out[-1][1] = n; continue
        out.append([n, n])
    for e in out:                                           # « ne mangerez pas » : la négation change le sens, on la garde
        if cand[e[0]][1] in 'NP':                           # « aucune condamnation », « point d'autres dieux »
            q = e[0] - 1
            while q > 0 and rs[q] in ('autre', 'd', 'de'): q -= 1
            if q >= 0 and rs[q] in ('aucun', 'aucune', 'point', 'pas', 'nul', 'nulle'): e[0] = q
            continue
        if e[0] != e[1] or cand[e[0]][1] not in 'V?': continue
        n = e[0]; a = next((q for q in range(n - 1, max(-1, n - 4), -1) if rs[q] in ('ne', 'n')), None)
        z = next((q for q in range(n + 1, min(len(rs), n + 3)) if rs[q] in ('pas', 'point', 'plu', 'plus', 'jamais', 'rien')), None)
        if a is not None and z is not None and not re.search(r'[.;:,?!]', x[ms[a].start():ms[z].end()]): e[:] = [a, z]
    return [e for k, e in enumerate(out) if k == 0 or e[0] > out[k-1][1]]
def montre(x, o):
    ms = list(W.finditer(x)); return ' · '.join(re.sub(r'[\[\]✶]', '', x[ms[a].start():ms[z].end()]) for a, z in o)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    if len(sys.argv) > 1:
        for q in sys.argv[1:]:
            b, c, v = re.match(r'(\w{3})(\d+):(\d+)', q).groups(); x = T[b][int(c)-1][int(v)-1]
            print(q, '|', montre(x, cles(b, int(c)-1, int(v)-1, x)), '\n     ', x[:170])
    else:
        D = {c: [[' '.join(f'{a}-{z}' if a != z else str(a) for a, z in cles(c, i, j, x)) if x else '' for j, x in enumerate(ch)] for i, ch in enumerate(t)] for c, t in T.items()}
        p = R / 'mots.json'; p.write_text(json.dumps(D, separators=(',', ':')), encoding='utf8')
        L = [v for t in D.values() for ch in t for v in ch]
        print(p, p.stat().st_size, 'octets,', len(L), 'versets,', sum(not v for v in L), 'sans mot clé')
