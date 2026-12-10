"""Commentaire de J.N. Darby, « Études sur la Parole », toute la Bible.

Télécharge (une seule fois) les pages de Bibliquest dans outils/sources/darby-etudes/,
en tire le texte de Darby et écrit data/etudes/<LIVRE>.json :
  [{c, v, e, ref, x}]  c chapitre, e dernier chapitre couvert (s'il diffère), v premier verset
  (900 et plus : repère de rangement pour un morceau qui couvre un ou plusieurs chapitres entiers,
  998 l'introduction, 999 le livre entier), ref le titre affiché, x les blocs [p|n, texte].
Les titres de section et les renvois entre crochets ont été ajoutés par Bibliquest : ils sont
retirés, pour ne garder que le texte de Darby. Ils servent seulement à situer chaque morceau.

Les morceaux situés au verset près sont rangés sous la péricope du Segond (data/ref) où ils commencent.
Usage : python outils/recuperer_darby.py [LIVRE ...]"""
import html, json, os, re, sys, time, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, 'sources', 'darby-etudes')
DATA = os.path.join(ICI, '..', 'data')
OUT = os.path.join(DATA, 'etudes')
URL = 'https://www.bibliquest.net/JND/'
LIVRES = json.load(open(os.path.join(DATA, 'books.json'), encoding='utf-8'))['books']
PAGES = '''at01_plan-GENESE at02_plan-EXODE at03_plan-LEVITIQUE at04_plan-NOMBRES at05_plan-DEUTERONOME at06_plan-JOSUE
at07_plan-JUGES at08_plan-Ruth at09_plan-1SAMUEL at10_plan-2SAMUEL at11_plan-1ROIS at12_plan-2ROIS at13_plan-1Chroniques
at14_plan-2Chroniques at15_plan-Esdras at16_plan-NEHEMIE at17_plan-ESTHER at18_plan-Job at19_plan-PSAUMES
at20_plan-Proverbes at21_plan-ECCLESIASTE at22_plan-CantiqueDesC at23_plan-ESAIE at24_plan-Jeremie at25_plan-Lamentations
at26_plan-Ezechiel at27_plan-Daniel at28_plan-Osee at29_plan-Joel at30_plan-Amos at31_plan-ABDIAS at32_plan-Jonas
at33_plan-MICHEE at34_plan-Nahum at35_plan-Habakuk at36_plan-Sophonie at37_plan-AGGEE at38_plan-Zacharie at39_plan-MALACHIE
nt01_plan-MATTHIEU nt02_plan-MARC nt03_plan-Luc nt04_plan-JEAN nt05_plan-Actes nt06_plan-Romains nt07_plan-1CORINTHIENS
nt08_plan-2CORINTHIENS nt09_plan-GALATES nt10_plan-EPHESIENS nt11_plan-PHILIPPIENS nt12_plan-COLOSSIENS
nt13_plan-1THESSALONICIENS nt14_plan-2THESSALONICIENS nt15_plan-1TIMOTHEE nt16_plan-2TIMOTHEE nt17_plan-TITE
nt18_plan-PHILEMON nt19_plan-HEBREUX nt20_plan-JACQUES nt21_plan-1Pierre nt22_plan-2Pierre nt23_plan-1JEAN nt24_plan-2JEAN
nt25_plan-3JEAN nt26_plan-JUDE nt27_plan-APOCALYPSE'''.split()
# essai de départ, gardé tel quel : les péricopes de Genèse 1 à 3
GEN = {1: (1, 'Genèse 1:1 – 2:3'), 2: (4, 'Genèse 2:4-24'), 3: ((2, 25), 'Genèse 2:25 – 3:24')}


def page(nom):
    dest = os.path.join(SRC, nom)
    if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
        os.makedirs(SRC, exist_ok=True)
        print('téléchargement :', nom)
        urllib.request.urlretrieve(URL + nom, dest + '.part')
        os.replace(dest + '.part', dest)
        time.sleep(1)
    return open(dest, encoding='utf-8-sig').read()


def texte(x):
    """HTML d'un paragraphe -> texte échappé, avec <i> pour les mots soulignés par Darby."""
    x = re.sub(r'\[[^\]]*\]', '', x)                       # ajouts de Bibliquest
    x = re.sub(r'<q>(\s*)(.*?)(\s*)</q>', '\\1\x01\\2\x02\\3', x, flags=re.S)
    x = html.unescape(re.sub(r'<[^>]+>', '', x))
    x = re.sub(r'[ \t\r\n]+', ' ', x).strip()
    x = re.sub(r' +([.,)])', r'\1', x)
    x = html.escape(re.sub(r' +(?=\xa0)', '', x), quote=False)
    return x.replace('\x01', '<i>').replace('\x02', '</i>')


# Joël 2:28-32 -> 3:1-5 ; chapitre 3 -> 4
JOEL = lambda c, v: (4, v) if c == 3 else (3, v - 27) if c == 2 and v and v >= 28 else (c, v)

CV = re.compile(r'(?:chapitres?|chap\.?|ch\.|psaumes?|ps\.)\s*(\d+)(?:\s*v\.\s*(\d+))?'
                r'(?:\s*(?:-|–|à|et|,)\s*(chapitres?|chap\.?|ch\.|ps\.)?\s*(\d+)(?:\s*v\.\s*(\d+))?)?', re.I)
VV = re.compile(r'^v\.\s*(\d+)(?:\s*(?:-|à)\s*(\d+))?')


def portee(titre, nch, parent):
    """Portée annoncée par un titre : (c1, v1 ou None, c2, v2 ou None), contenue dans celle du parent ; sinon None."""
    titre = re.sub(r'(v\. \d+)-\d+ et (?=ch)', r'\1 à ', re.sub(r'(\d+):(\d+)', r'\1 v. \2', titre))
    if m := CV.match(titre):
        mot = m[3]
        a, b, c, d = (int(x) if x else None for x in (m[1], m[2], m[4], m[5]))
        if b and c and not d and not mot and (c >= b or a >= c):      # « ch. 3 v. 1-12 » : le second nombre est un verset
            r = (a, b, a, c)
        elif b and not c:
            r = (a, b, a, b)
        else:
            r = (a, b, c or a, d)
    elif (m := VV.match(titre)) and (nch == 1 or parent and parent[0] == parent[2]):
        a = parent[0] if parent else 1
        r = (a, int(m[1]), a, int(m[2] or m[1]))
    else:
        return None
    if not (1 <= r[0] <= r[2] <= nch) or parent and not (parent[0] <= r[0] <= r[2] <= parent[2] + 1):
        return None
    return r


def livre(code, nom, nch, pg):
    t = page(f'JND-ETUDES-{pg}.htm')
    t = t[re.search(r'<h1', t).start():]
    D = json.load(open(os.path.join(DATA, 'darby', f'{code}.json'), encoding='utf-8'))['t']
    S = sorted({(m[2], m[3]) for m in json.load(open(os.path.join(DATA, 'ref', f'{code}.json'), encoding='utf-8'))['m'] if m[0] == 's'})
    fin = lambda i: prec(*S[i + 1]) if i + 1 < len(S) else (len(D), len(D[-1]))
    prec = lambda c, v: (c, v - 1) if v > 1 else (c - 1, len(D[c - 2]))
    sing = 'Psaume' if code == 'PSA' else nom
    pile, morceaux, vu = [], [], False                    # pile : [(niveau, portée, introduction ?)]
    for tag, attr, corps in re.findall(r'<(h[1-6]|p)\b([^>]*)>(.*?)</\1>', t, re.S):
        if tag != 'p':
            n = int(tag[1])
            x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', corps))).strip()
            num, x = re.match(r'([\d.]*)(?:\s*-\s*)?(.*)', x).groups() if re.match(r'\d[\d.]* - ', x) else ('', x)
            x = x.strip(' []')
            while pile and pile[-1][0] >= n:
                pile.pop()
            par = pile[-1] if pile else (0, None, False)
            intro = par[2] or num.split('.')[0] == '0' or bool(re.match(r'(introduction|généralités)', x, re.I))
            r = None if intro else portee(x, nch, par[1])
            if code == 'JOL' and r:                       # Bibliquest compte trois chapitres, le Darby quatre
                r = JOEL(*r[:2]) + JOEL(*r[2:])
            vu = vu or bool(r)
            pile.append((n, r or par[1], intro))
            continue
        x = texte(corps)
        if not x or 'MsoToc' in attr:
            continue
        morceaux.append([pile[-1] if pile else (0, None, False), vu, 'n' if 'Notes' in attr else 'p', x,
                         [tuple(map(int, r)) for r in re.findall(r'\[(\d+):(\d+)', corps)]])
    situes = any(m[0][1] for m in morceaux)
    res = {}
    dernier = None
    for (n, r, intro), v, genre, x, rep in morceaux:
        if genre == 'n' and dernier:                      # une note suit son paragraphe
            res[dernier]['x'].append(['n', x])
            continue
        rep = [q for q in rep if 1 <= q[0] <= nch and (not r or r[0] <= q[0] <= r[2])]
        if not r and not intro and rep and v:             # morceau sans titre situé : ses renvois le situent
            r = (rep[0][0], None, rep[-1][0] if rep[-1][0] >= rep[0][0] else rep[0][0], None)
        if code == 'GEN' and r and r[0] == r[2] <= 3:
            vv, ref = GEN[r[0]]
            k = vv if isinstance(vv, tuple) else (r[0], vv)
            e = {'c': k[0], 'v': k[1], 'e': r[0], 'ref': ref, 'f': k}
        elif nch == 1 and not r:
            k, e = (1, 999), {'c': 1, 'v': 999, 'ref': nom}
        elif r and r[1] and r[1] <= len(D[r[0] - 1]) and code != 'PSA':
            # la péricope où commence le morceau, bornée au chapitre ; un chapitre entier se range avec son chapitre
            c = r[0]
            i = max((i for i, s in enumerate(S) if s <= r[:2]), default=None)
            d = max(S[i], (c, 1)) if i is not None else (c, 1)
            f = min(fin(i) if i is not None else (c, len(D[c - 1])), (c, len(D[c - 1])))
            if r[2] > c:                                  # à cheval sur plusieurs chapitres : la portée annoncée
                d, f = (c, r[1]), (r[2], min(r[3] or 999, len(D[r[2] - 1])))
            else:
                f = max(f, (c, min(r[3] or 0, len(D[c - 1]))))
            if nch > 1 and d == (c, 1) and f == (c, len(D[c - 1])):
                k, e = (c, 900), {'c': c, 'v': 900, 'ref': f'{sing} {c}'}
            else:
                k, e = d, {'c': c, 'v': d[1]}
                f = max(f, tuple(res[k]['f'])) if k in res else f
                e.update(f=f, ref=f'{sing} {c}:{d[1]}' + (f'-{f[1]}' if f[0] == c else f' – {f[0]}:{f[1]}'))
                if f[0] > c:
                    e['e'] = f[0]
        elif r:
            k = (r[0], 900 + r[2] - r[0])
            e = {'c': r[0], 'v': k[1], 'ref': f'{sing} {r[0]}' if r[0] == r[2] else f'{nom} {r[0]} – {r[2]}'}
            if r[0] == r[2] and nch == 1:
                e['ref'] = nom
            if r[2] > r[0]:
                e['e'] = r[2]
        elif intro or (situes and not v):
            k, e = (1, 998), {'c': 1, 'v': 998, 'ref': f'{nom} : introduction'}
        else:
            k, e = (1, 999), {'c': 1, 'v': 999, 'ref': f'{nom} : vue d’ensemble', 'e': nch}
        res[k] = {**res.get(k, {'x': []}), **e}
        res[k]['x'].append([genre, x])
        dernier = k
    L = [res[k] for k in sorted(res, key=lambda k: (k[0], -k[1] if k[1] >= 900 else k[1]))]
    for e in L:
        e.pop('f', 0)
    cov = {c for e in L for c in range(e['c'], e.get('e', e['c']) + 1)}
    print(f"{code} : {len(L)} morceaux, {sum(len(b[1].split()) for e in L for b in e['x'])} mots ; sans rien : {[c for c in range(1, nch + 1) if c not in cov]}")
    return L


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for b, pg in zip(LIVRES, PAGES, strict=True):
        if len(sys.argv) > 1 and b['c'] not in sys.argv[1:]:
            continue
        with open(os.path.join(OUT, f"{b['c']}.json"), 'w', encoding='utf-8') as f:
            json.dump(livre(b['c'], b['n'], b['ch'], pg), f, ensure_ascii=False, separators=(',', ':'))
