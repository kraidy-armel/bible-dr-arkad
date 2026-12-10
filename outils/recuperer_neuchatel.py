"""Bible annotée de Neuchâtel, notes verset par verset (essai : Genèse 1 à 3).

Télécharge (une seule fois) les pages de levangile.com dans outils/sources/neuchatel/
et écrit data/neuchatel/<LIVRE>.json : { "ch:v": [[genre, texte], ...] }
  p paragraphe, h titre, d début d'une partie longue (conclusion, appendice), à déplier.
Le texte est échappé ; seules les balises <i>, <b>, <sup> sont gardées.

Le commentaire (XIXe siècle) est libre de droits ; la transcription numérique (ThéoTeX)
demande une autorisation avant republication publique : theotex@gmail.com.
Usage : python outils/recuperer_neuchatel.py"""
import html, json, os, re, time, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, 'sources', 'neuchatel')
OUT = os.path.join(ICI, '..', 'data', 'neuchatel')
URL = 'https://www.levangile.com/Bible-Annotee-Amp.php?bible='

LIVRES = {'GEN': ('Genese', range(1, 4))}  # code -> (nom dans l'adresse, chapitres)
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
    return open(dest, encoding='utf-8').read()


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
    t = t[t.index('<h3>Notes</h3>'):t.index('Vous êtes actuellement sur une version')]
    part = re.split(r'<h4 id="note-verset-(\d+)">.*?</h4>', t, flags=re.S)
    res = {f'{c}:{v}': b for v, x in zip(part[1::2], part[2::2]) if (b := blocs(x))}
    avant = blocs(part[0])            # introduction placée avant le premier verset
    if avant:
        res[f'{c}:{part[1]}'] += avant
    return res


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for code, (nom, chs) in LIVRES.items():
        res = {}
        for c in chs:
            r = chapitre(page(f'{nom}-{c}'), c)
            print(f'{code} {c} : {len(r)} versets annotés')
            res.update(r)
        with open(os.path.join(OUT, f'{code}.json'), 'w', encoding='utf-8') as f:
            json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
