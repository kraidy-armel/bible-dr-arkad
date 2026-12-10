"""Bible annotée de Neuchâtel, notes verset par verset, toute la Bible.

Télécharge (une seule fois) les pages de levangile.com dans outils/sources/neuchatel/
et écrit data/neuchatel/<LIVRE>.json : { "ch:v": [[genre, texte], ...] }
  p paragraphe, h titre, d début d'une partie longue (conclusion, appendice), à déplier.
Le texte est échappé ; seules les balises <i>, <b>, <sup> sont gardées.

Le commentaire (XIXe siècle) est libre de droits ; la transcription numérique (ThéoTeX)
demande une autorisation avant republication publique : theotex@gmail.com.
La numérotation des versets est ramenée à celle du Darby en comparant les deux traductions.
Usage : python outils/recuperer_neuchatel.py [LIVRE ...]   (sans argument : toute la Bible)
Un livre incomplet (pages pas encore téléchargées avec --sur-place) est écrit avec ce qu’on a."""
import html, json, os, re, sys, time, unicodedata, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, 'sources', 'neuchatel')
OUT = os.path.join(ICI, '..', 'data', 'neuchatel')
URL = 'https://www.levangile.com/Bible-Annotee-Amp.php?bible='

BIBLE = json.load(open(os.path.join(ICI, '..', 'data', 'books.json'), encoding='utf-8'))['books']
NOMS = ('Genese Exode Levitique Nombres Deuteronome Josue Juges Ruth 1Samuel 2Samuel 1Rois 2Rois 1Chroniques 2Chroniques '
        'Esdras Nehemie Esther Job Psaumes Proverbes Ecclesiaste Cantique Esaie Jeremie Lamentations Ezechiel Daniel Osee '
        'Joel Amos Abdias Jonas Michee Nahum Habakuk Sophonie Aggee Zacharie Malachie Matthieu Marc Luc Jean Actes Romains '
        '1Corinthiens 2Corinthiens Galates Ephesiens Philippiens Colossiens 1Thessaloniciens 2Thessaloniciens 1Timothee '
        '2Timothee Tite Philemon Hebreux Jacques 1Pierre 2Pierre 1Jean 2Jean 3Jean Jude Apocalypse').split()
LONG = re.compile(r'^(Contenu et division|Conclusion|Appendice|[IVX]+\) )')


def page(nom):
    dest = os.path.join(SRC, nom + '.htm')
    if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
        os.makedirs(SRC, exist_ok=True)
        print('téléchargement :', nom)
        req = urllib.request.Request(URL + nom, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as r, open(dest + '.part', 'wb') as f:
            f.write(r.read())
        os.replace(dest + '.part', dest)
        time.sleep(2)  # ménager le site
    return open(dest, encoding='utf-8', errors='replace').read()  # l’en-tête des pages est parfois coupé


def texte(x):
    for a, b in (('em', 'i'), ('strong', 'b'), ('sup', 'sup')):
        x = re.sub(rf'<(/?){a}(?:\s[^>]*)?>', lambda m: f'\x01{m[1]}{b}\x02', x)
    x = html.unescape(re.sub(r'<[^>]+>', '', x))
    x = html.escape(re.sub(r'[ \t\r\n]+', ' ', x).strip(), quote=False)
    x = x.replace('\x01', '<').replace('\x02', '>')
    for b in ('i', 'b', 'sup'):      # balise ouverte ou fermée dans un autre paragraphe
        x += f'</{b}>' * max(0, x.count(f'<{b}>') - x.count(f'</{b}>'))
        x = f'<{b}>' * max(0, x.count(f'</{b}>') - x.count(f'<{b}>')) + x
    return x


def blocs(h):
    o = []
    h = h.replace('<blockquote>', '</p><p>').replace('</blockquote>', '</p>')
    for tag, corps in re.findall(r'<(h[2-5]|p|li)\b[^>]*>(.*?)</\1>', h, re.S):
        x = texte(corps)
        if not x or re.fullmatch(r'Versets? [\d à]+|Plan|Notes', x):
            continue
        if tag[0] == 'h' and len(x) < 80:
            o.append(['d' if LONG.match(x) else 'h', re.sub(r'</?[ib]>', '', x)])
        else:
            o.append(['p', ('• ' if tag == 'li' else '') + x])
    return o


def chapitre(t, c):
    """(traduction {v: texte}, notes {v: blocs})"""
    tr = t[t.index('<p id="logos">'):t.index('<h3>Notes</h3>')]
    tr = re.split(r'id="traduction-verset-(\d+)">.*?</span>', tr, flags=re.S)
    trad = {int(v): html.unescape(re.sub(r'<[^>]*>?', ' ', x)) for v, x in zip(tr[1::2], tr[2::2])}
    t = t[t.index('<h3>Notes</h3>'):t.index('Vous êtes actuellement sur une version')]
    part = re.split(r'<h4 id="note-verset-(\d+)">.*?</h4>', t, flags=re.S)
    notes = {}
    for v, x in zip(part[1::2], part[2::2]):
        if b := blocs(x):
            notes.setdefault(int(v), []).extend(b)
    avant = blocs(part[0])            # introduction placée avant le premier verset
    if avant:
        v = min(trad, default=1) if len(part) < 2 else int(part[1])
        notes[v] = avant + notes.get(v, [])
    return trad, notes


def mots(x):
    x = unicodedata.normalize('NFD', x.lower())
    x = ''.join(a for a in x if not unicodedata.combining(a))
    return {m[:5] for m in re.findall(r'[a-zœ]{4,}', x)}


def aligner(N, D, bande=90):
    """N, D : [((c, v), mots)]. Alignement croissant des deux traductions : {(c, v) Neuchâtel: (c, v) Darby}."""
    n, m, moins = len(N), len(D), -1e9
    sc = [[moins] * (m + 1) for _ in range(n + 1)]
    ch = [bytearray(m + 1) for _ in range(n + 1)]
    for j in range(m + 1):
        sc[0][j] = 0
    for i in range(1, n + 1):
        sc[i][0] = 0
        ki, mi = N[i - 1]
        for j in range(max(1, i - bande), min(m, i + bande + max(0, m - n)) + 1):
            kj, mj = D[j - 1]
            p = len(mi & mj) / (len(mi | mj) or 1) + (.03 if ki == kj else 0)
            sc[i][j], ch[i][j] = max((sc[i - 1][j - 1] + p, 1), (sc[i - 1][j], 2), (sc[i][j - 1], 3))
    i, j, r = n, max(range(m + 1), key=lambda x: sc[n][x]), {}
    while i > 0 and j > 0:
        k = ch[i][j]
        if k == 1:
            r[N[i - 1][0]] = D[j - 1][0]
            i, j = i - 1, j - 1
        elif k == 2:
            i -= 1
        else:
            j -= 1
    # verset sans vis-à-vis : le voisin, avant ou après, qui partage le plus de mots avec lui
    mD, av, seuls = dict(D), D[0][0], {}
    for q, (k, _) in enumerate(N):
        if k in r:
            av = r[k]
        else:
            ap = next((r[x] for x, _ in N[q + 1:] if x in r), av)
            seuls[k] = max((av, ap), key=lambda d: len(mD[d] & N[q][1]))
    r.update(seuls)
    return r


def livre(code, nom, nch):
    D = json.load(open(os.path.join(ICI, '..', 'data', 'darby', f'{code}.json'), encoding='utf-8'))['t']
    nch = {'JOL': 3, 'MAL': 4}.get(code, nch)         # le Darby compte 4 et 3 chapitres, Neuchâtel 3 et 4
    TR, NO, absents = {}, {}, []
    for c in range(1, nch + 1):
        if '--sur-place' in sys.argv and not os.path.exists(os.path.join(SRC, f'{nom}-{c}.htm')):
            absents.append(c)
            continue
        tr, no = chapitre(page(f'{nom}-{c}'), c)
        TR.update({(c, v): x for v, x in tr.items()})
        NO.update({(c, v): x for v, x in no.items()})
    A = [(k, mots(TR[k])) for k in sorted(TR)]
    B = [((c + 1, v + 1), mots(re.sub(r'<[^>]+>', '', x))) for c, vs in enumerate(D) for v, x in enumerate(vs)]
    if absents:                       # livre incomplet : pas d'alignement
        B = [b for b in B if b[0][0] not in absents]
    M = aligner(A, B)
    res = {}
    for k in sorted(NO):
        c, v = M.get(k, k)
        c = min(c, len(D)); v = min(max(v, 1), len(D[c - 1]))
        res.setdefault((c, v), []).extend(NO[k])
    ecarts = [(k, M[k]) for k in sorted(M) if M[k] != k]
    sans = [c for c in range(1, nch + 1) if c not in absents and not any(k[0] == c for k in res)]
    print(f'{code} : {len(res)} versets annotés ; décalés {len(ecarts)} {ecarts[:3]} ; sans note {sans} ; absents {len(absents)}', flush=True)
    return {f'{c}:{v}': res[c, v] for c, v in sorted(res)}


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    choix = [a for a in sys.argv[1:] if a[0] != '-']
    for b, nom in zip(BIBLE, NOMS):
        if choix and b['c'] not in choix:
            continue
        res = livre(b['c'], nom, b['ch'])
        if res:
            with open(os.path.join(OUT, f"{b['c']}.json"), 'w', encoding='utf-8') as f:
                json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
