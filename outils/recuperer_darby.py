"""Commentaire de J.N. Darby, « Études sur la Parole » (essai : Genèse 1 à 3).

Télécharge (une seule fois) la page de Bibliquest dans outils/sources/darby-etudes/,
en tire le texte de Darby et écrit data/etudes/<LIVRE>.json.
Les titres de section et les renvois entre crochets ont été ajoutés par Bibliquest :
ils sont retirés, pour ne garder que le texte de Darby.

Avant toute republication publique : écrire à courrier@bibliquest.net.
Usage : python outils/recuperer_darby.py"""
import html, json, os, re, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, 'sources', 'darby-etudes')
OUT = os.path.join(ICI, '..', 'data', 'etudes')
URL = 'https://www.bibliquest.net/JND/'

# livre -> (page, [(titre du chapitre chez Bibliquest, [ch, v] où commence la péricope, portée)])
LIVRES = {
    'GEN': ('JND-ETUDES-at01_plan-GENESE.htm', [
        ('Chapitre 1', [1, 1], 'Genèse 1:1 – 2:3'),
        ('Chapitre 2', [2, 4], 'Genèse 2:4-24'),
        ('Chapitre 3', [2, 25], 'Genèse 2:25 – 3:24'),
    ]),
}


def page(nom):
    dest = os.path.join(SRC, nom)
    if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
        os.makedirs(SRC, exist_ok=True)
        print('téléchargement :', nom)
        urllib.request.urlretrieve(URL + nom, dest + '.part')
        os.replace(dest + '.part', dest)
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


def section(t, titre):
    """Paragraphes (p) et notes (n), dans l'ordre, du chapitre `titre`, jusqu'au chapitre suivant (<h2>)."""
    m = re.search(r'<h2>(?:(?!</h2>).)*?\d+ - ' + re.escape(titre) + r'</a></h2>(.*?)<h2>', t, re.S)
    if not m:
        raise SystemExit(f'« {titre} » introuvable : la page de Bibliquest a changé.')
    blocs = []
    for attr, corps in re.findall(r'<p([^>]*)>(.*?)</p>', m[1], re.S):
        x = texte(corps)
        if x:
            blocs.append(['n' if 'Notes' in attr else 'p', x])
    return blocs


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for code, (nom, chs) in LIVRES.items():
        t, res = page(nom), []
        for titre, (c, v), portee in chs:
            x = section(t, titre)
            res.append({'c': c, 'v': v, 'ref': portee, 'x': x})
            print(f'{code} {portee} : {len(x)} paragraphes et notes, {sum(len(b[1].split()) for b in x)} mots')
        with open(os.path.join(OUT, f'{code}.json'), 'w', encoding='utf-8') as f:
            json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
