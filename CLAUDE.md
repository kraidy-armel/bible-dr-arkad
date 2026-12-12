# Bible du Dr Arkad — consignes pour Claude

Propriétaire : Kraidy (pasteur, docteur en théologie, Abidjan). Répondre **toujours en français**.
Proposer le meilleur, dire la vérité, ne pas flatter. Avant un gros développement : reformuler la demande et confirmer.

## Le projet
Nom affiché depuis le 12-12-2026 : **Bible Péniel** (aucune mention « En mémoire de », retirée à la demande de Kraidy). Le dépôt, l'adresse du site et les clés de stockage gardent l'ancien nom. Le programme de synchronisation (`GS`, fichier Drive « Bible du Dr Arkad - synchronisation ») garde aussi l'ancien nom, sinon la synchro installée casserait.

Bible d'étude PWA hors connexion, publiée sur GitHub Pages (branche `main`, racine) :
https://kraidy-armel.github.io/bible-dr-arkad/

- Texte du corps : **Darby** (français) par défaut ; au choix Segond 1910, Ostervald ou Martin 1744 (`lecture()` dans `index.html`, choix gardé dans `cfg.ver`), toujours rangés sur les numéros de versets de Darby.
- Titres de péricopes, lignes de références et références de versets : **Louis Segond 1910 à parallèles**, reproduits **à l'identique, parenthèses comprises**. **Ne jamais fabriquer de références.**
- Abréviations des livres affichées : tableau `ABV` dans `index.html` (Gen., Nomb., Deut., Mat, Eccl., Act., 1 R., 1 Chron., Jn, 1 Jn, Apo.…, graphie choisie par Kraidy le 11-12-2026, à garder telle quelle). Les données gardent l'abréviation Segond ; `relab()` la remplace à l'affichage. Références écrites « 1R.2 :3 », « Jb.18 :1 » (`refTxt`, `relab`, espace insécable avant « : »). Introductions et commentaires : même écriture, par remplacement mécanique à l'affichage (`refsFmt`, données inchangées). Aussi dans la grille des livres (5 cases par ligne sur téléphone). La saisie accepte anciennes et nouvelles formes (`bkNames`).
- Onglet Références : boutons Copier et Partager (`refsText`) : texte du verset, sa référence, puis les références par période, AT/NT, « aucune » si vide. Menu : bouton « Retour au texte » en haut ; un verset ouvert depuis le menu offre « ← Retour à <page du menu> » (`backStack` avec `menu`).
- Fenêtre du verset : références Segond, TSK (sans limite) et personnelles (★) réunies sans doublon ni mention de source, par période dans l'ordre Histoire, Loi, Prophétie, Poésie ; dans chaque période, de la Genèse à l'Apocalypse, sur deux lignes AT et NT toujours affichées (« aucune » si vide) (`epList`, `epBox` dans `index.html`).
- Introductions et fiches par livre, notes, surlignage (6 couleurs), grille Pensée / Identité / Volonté / Œuvre / Modèle dans Classer, lettres devant les versets ; au menu, la grille est réunie avec les notes dans « Mes notes, surlignages et grille » (`gridList`) (retirée par malentendu puis **rétablie** le 12-12-2026 : Kraidy voulait seulement l'ôter de « Préparer une prédication » ; ne plus la retirer), thèmes par verset, recherche, lecture audio (Web Speech), sélection multiple et partage, balayage gauche/droite pour changer de chapitre.
- Classer : thèmes du verset en pastilles (✕ pour retirer) + case « Chercher ou ajouter un thème » avec liste déroulante (`thBox`, `thOpts`). Loupe dans l'en-tête du chapitre : recherche dans le chapitre ouvert, surlignage par CSS Highlight sans toucher au texte, flèches et compteur (`chsFind`, `chsGo`, `chsInit`) (12-12-2026).
- Couleurs des livres : Loi = rouge, Histoire = bleu, Prophétie = jaune, Poésie/Modèle de vie = bleu ciel. Numéros de versets toujours dorés. Police du texte : Tinos (jumelle libre de Times New Roman, dans `fonts/`, demandée par Kraidy) par défaut, Noto Serif au choix dans les Réglages (`--serif`, `cfg.police`).

- Plan de lecture par péricope (`data/pericopes.json`, `outils/pericopes.py`) : une péricope = chaque titre Segond **et** chaque ligne de références « V. 3-14 » (2825 unités ; 1145 suites sans titre propre, 6e case = 1). Ligne fine « Lu » à la fin de chacune (`planIn`). Migration unique `perSplit` (clé `per2`) : une section cochée avant le découpage coche ses suites (12-12-2026).

- Titres ajoutés aux péricopes sans titre propre : `outils/titres/{LIVRE}.txt` (« ch:v | titre », à la lettre du texte, sans application) → `python outils/titres.py` → `data/titres.json`. Affichés en italique (`.tadd`) au-dessus de la ligne de références, et dans le plan. **Toute la Bible** : les 1145 péricopes sans titre en ont un (accord de Kraidy, 12-12-2026), 8 mots au plus de préférence. Ne jamais toucher aux titres du Segond.

## Fichiers
- `index.html` : toute l'application (CSS et JS en ligne).
- `sw.js` : service worker. **À chaque modification**, augmenter `SHELL` (`bda-shell-vNN`) ; si les données changent, augmenter aussi `DATA` (`bda-data-vN`) ainsi que la clé `offlineN` et le nom de cache dans `offline()` de `index.html`.
- `data/` : données générées par `outils/` (voir `outils/README.md`). Ne pas les éditer à la main.

## En cours
Onglet « Commentaire » par péricope. Sources étudiées :
- Bible annotée de Neuchâtel (texte du XIXe siècle libre de droits ; transcription numérique ThéoTeX/Lueur : autorisation nécessaire pour une republication publique — theotex@gmail.com).
- Darby, *Études sur la Parole*, et commentaires frères (Bibliquest, qui propose son site entier en téléchargement gratuit ; écrire à courrier@bibliquest.net avant publication).
Ne pas intégrer la grille de lecture personnelle du Dr Arkad dans les commentaires pour l'instant.

## Onglet « Comparer » (fait le 11-12-2026)
Demandé par le Dr Arkad : comparer un verset dans d'autres versions. **Parole de Vie est refusée** (sous droits, Alliance biblique française) : ne pas l'intégrer sans autorisation écrite.
Données déjà publiées par `outils/build_versions.py` (relancer ce script après `build_all.py`, qui réécrit books.json) :
- `data/ost/{CODE}.json` (Ostervald, eBible fra_fob, domaine public) et `data/mar/{CODE}.json` (Martin 1744, CrossWire FreBDM1744, domaine public), plus `data/all-ost.json`, `data/all-mar.json` et leurs tailles dans `books.json` → `bundles`.
- Déjà rangées sur la **numérotation Darby** : `D[c-1][v-1]` avec les coordonnées du verset Darby affiché. Une case vaut soit un texte, soit `[texte, "c:v"]` quand la version numérote autrement (afficher « (c:v dans cette version) »), soit `null` : pour l'Ostervald `PSA x:1` = « Titre du psaume absent de cette édition », sinon « Verset réuni au verset voisin dans cette version ».
- Segond 1910 : `data/lsg` via `d2l(b,c,v)` comme ailleurs.
Interface (`showComp` dans `index.html`) : dans la fenêtre du verset, l'onglet « Comparer » affiche Segond 1910, Ostervald et Martin 1744 (nom de la version en or, texte en Noto Serif).
Vérification : Ésaïe 26:15 doit montrer Segond « Recule toutes les limites du pays », Ostervald « tu as reculé toutes les limites du pays ! », Martin « tu les as jetés loin dans tous les bouts de la terre ».

## Thèmes dans la note (essai sur Ézéchiel 47)
Un verset surligné reçoit ses thèmes dans Classer (`themes[k]`, `thList`, `kwFill` dans `index.html`) ; ils s'affichent en gras en tête de l'onglet Note (`vthHtml`) et chacun ouvre Menu › Mes thèmes › ce thème. Couleur retirée : ils partent s'ils n'ont pas été modifiés. Une note existante n'est jamais modifiée. Thèmes pris **uniquement** dans `outils/themes/catalogue.txt` (231, validés), 1 à 3 par verset, **lettre du texte seule, aucune application** ; « Fils d'homme » en Ézéchiel désigne le prophète. Un fichier par livre dans `outils/themes/`, puis `python outils/themes.py`. Les « Mots clés » (`outils/mots_cles.py`) ne sont plus ajoutés aux notes ; les anciens, restés tels quels, sont retirés au chargement (demande de Kraidy, 12-12-2026).

« Préparer une prédication » : **thèmes seulement**, jamais les axes de la grille (les pensées de péricopes différentes ne traitent pas la même chose, Dr Arkad 12-12-2026). Il suit le plan du Dr Arkad : I. Histoire (identité), II. Loi (volonté de Dieu), III. Prophétie (œuvre à accomplir ou conséquence de la désobéissance), IV. Poésie (modèle de vie). Chaque verset va dans la partie de la période de son livre, ordre biblique ; « Aucun verset. » si vide ; lignes « Ma conclusion » sous chaque partie. Pas de sous-parties bonne/mauvaise identité : le Dr Arkad les a fait retirer (le prédicateur le voit à la lecture). Les données `qual` déjà saisies restent stockées (KINDS `q`), sans affichage.

« Préparer une prédication » : bouton Aperçu (même rendu que le PDF, `docHtml`, `#pv`) avant Word et PDF (12-12-2026).
