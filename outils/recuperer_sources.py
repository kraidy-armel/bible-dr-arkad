"""Télécharge les sources externes nécessaires (une seule fois) dans outils/sources/.
Usage : python outils/recuperer_sources.py"""
import os, subprocess
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources')
REPOS = {
    'bible_databases': 'https://github.com/scrollmapper/bible_databases',          # Darby FR (FreJND), KJV, références TSK/OpenBible
    'versification-specification': 'https://github.com/Copenhagen-Alliance/versification-specification',
}
os.makedirs(H, exist_ok=True)
for name, url in REPOS.items():
    d = os.path.join(H, name)
    if os.path.isdir(os.path.join(d, '.git')):
        print('déjà présent :', name); continue
    print('téléchargement :', url)
    subprocess.run(['git', 'clone', '--depth', '1', url, d], check=True)
print('Sources prêtes. Lancez ensuite : python outils/build_all.py')
