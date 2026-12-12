# Outils de fabrication des données

Ces programmes Python fabriquent les fichiers du dossier `data/` de la Bible du Dr Arkad.

## Lancer

```
python outils/recuperer_sources.py   # une seule fois : télécharge les sources externes (~45 Mo, fichiers utiles seulement)
python outils/build_all.py           # reconstruit tout data/ (environ 15 s)
```

Python 3.10+ suffit, sans dépendance externe.

## Les sources

| Source | Rôle | Emplacement |
|---|---|---|
| Louis Segond 1910 « à parallèles » (USFM, domaine public, UBS) | titres de péricopes, lignes de références, paragraphes, introductions | `sources/lsg/p.sfm/` (inclus ; origine : github.com/BibleCorps/FRA-B-LSG1910-PD-UBS) |
| scrollmapper/bible_databases | texte Darby français (FreJND), KJV (noms anglais), références TSK/OpenBible | `sources/bible_databases/` (téléchargé par recuperer_sources.py) |
| Copenhagen-Alliance/versification-specification | correspondance de versification anglaise ↔ originale | `sources/versification-specification/` (téléchargé par recuperer_sources.py) |

## Les fichiers

- `build_all.py` : programme principal. Écrit `data/darby`, `data/lsg`, `data/ref`, `data/books.json` et les paquets `data/all-*.json` (téléchargement hors connexion).
- `lsgparse.py` : lecture du Segond USFM, paragraphes, nettoyage, analyse des références.
- `align.py` : alignement des versets Segond ↔ Darby (cartes `maps` de books.json).
- `vmap.py` : versification anglaise → originale (pour les références TSK).
- `build_data.py` : extraction des références TSK/OpenBible (toutes, sans limite de votes).
- `proposals.py` : corrections de coquilles dans les références Segond (38 corrections).
- `intro.py` : introductions de livres tirées du Segond.
- `fiches.py` : fiches de livre (auteur, date, destinataires, but, thème, clé), rédigées comme synthèse.
- `ostervald.py` : sujet de chaque chapitre (Arguments et Réflexions d'Ostervald, 1771, domaine public), orthographe modernisée. La Genèse est dans le programme ; les autres livres sont dans `outils/ostervald/<LIVRE>.txt` (lignes « n A sujet » et « n R orientation »), contrôlés sur l’édition de 1771 (et 1779 pour l’OCR). Écrit `data/resumes/`.
- `bad_refs.json` / `fixed_refs.json` : références non résolues (6) et corrigées, régénérées à chaque build.

Après un changement de données, augmenter les versions de cache dans `sw.js` (SHELL et DATA)
et, si DATA change, la clé `offlineN` et le nom de cache dans `offline()` de `index.html`.

## Lexique hébreu et grec

`strong.py` écrit `data/strong`, `data/lex` et `data/conc` (environ 2 min). À relancer si le texte Darby change.
Il lit les fichiers de STEPBible (Tyndale House, licence CC BY 4.0, https://STEPBible.github.io/STEPBible-Data) à placer
dans `sources/step/` (non republiés ici, comme le demande la licence) : `tahot-*.txt` (4 fichiers TAHOT), `tagnt-*.txt`
(2 fichiers TAGNT), `tbesh.txt` et `tbesg.txt`.
Le lien entre le mot de Darby et le mot original est calculé, non saisi à la main : les liens peu sûrs sont écartés.

## Plan de lecture par péricope

`python outils/pericopes.py` (depuis la racine) refait `data/pericopes.json` à partir des titres de `data/ref/`.

## Mots clés

`python outils/mots_cles.py` écrit `data/mots.json` : pour chaque verset, les mots de Darby qui aident à le comprendre
(qui, quelle action, sur quoi). L'application les met dans la note d'un verset qu'on surligne, si cette note est vide.
Essai sans rien écrire : `python outils/mots_cles.py EZK47:13`. À relancer après `strong.py`.

## Thèmes

`python outils/themes.py` écrit `data/themes.json` à partir de `outils/themes/catalogue.txt` (liste fixe validée) et d'un fichier
par livre (`outils/themes/EZK.txt`…). Un verset surligné reçoit ses thèmes dans sa note ; les chapitres pas encore préparés
gardent les mots clés. Règle : la lettre du texte seule, 1 à 3 thèmes, jamais d'application.

## Suites de références (12-12-2026)
`python outils/refs_suite.py`, à relancer après `build_all.py` : rend cliquables « Jos 15 à 17 », « Ex 4:28 à 5:4 », « Am 1-7 », « 2 Co 8 et 9 », « …, etc.; 19:24 » que `lsgparse.py` laissait en texte, puis refait `data/all-ref.json`.
