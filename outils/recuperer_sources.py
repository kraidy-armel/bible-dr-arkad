"""Télécharge (une seule fois) les fichiers externes nécessaires dans outils/sources/.
Seuls les fichiers utiles sont téléchargés (~45 Mo), pas les dépôts entiers.
Usage : python outils/recuperer_sources.py"""
import os, urllib.request

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources')
SM = 'https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/'
VS = 'https://raw.githubusercontent.com/Copenhagen-Alliance/versification-specification/master/versification-mappings/standard-mappings/'
FILES = {
    # Darby français, KJV (noms des livres), références TSK / OpenBible
    'bible_databases/formats/json/FreJND.json': SM + 'json/FreJND.json',
    'bible_databases/formats/json/KJV.json': SM + 'json/KJV.json',
    **{f'bible_databases/formats/sqlite/extras/cross_references_{i}.db': SM + f'sqlite/extras/cross_references_{i}.db' for i in range(7)},
    # versification anglaise -> originale
    'versification-specification/versification-mappings/standard-mappings/eng.json': VS + 'eng.json',
}
for rel, url in FILES.items():
    dest = os.path.join(H, *rel.split('/'))
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print('déjà présent :', rel); continue
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    print('téléchargement :', rel)
    urllib.request.urlretrieve(url, dest + '.part')
    os.replace(dest + '.part', dest)
print('Sources prêtes. Lancez ensuite : python outils/build_all.py')
