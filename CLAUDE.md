# Bible du Dr Arkad — consignes pour Claude

Propriétaire : Kraidy (pasteur, docteur en théologie, Abidjan). Répondre **toujours en français**.
Proposer le meilleur, dire la vérité, ne pas flatter. Avant un gros développement : reformuler la demande et confirmer.

## Le projet
Bible d'étude PWA hors connexion, publiée sur GitHub Pages (branche `main`, racine) :
https://kraidy-armel.github.io/bible-dr-arkad/

- Texte du corps : **Darby** (français).
- Titres de péricopes, lignes de références et références de versets : **Louis Segond 1910 à parallèles**, reproduits **à l'identique, parenthèses comprises**. **Ne jamais fabriquer de références.**
- Références TSK sans limite, dans un onglet bleu séparé.
- Introductions et fiches par livre, notes, surlignage (6 couleurs), étiquettes de grille (Pensée / Identité / Volonté / Œuvre / Modèle), recherche, lecture audio (Web Speech), sélection multiple et partage, balayage gauche/droite pour changer de chapitre.
- Couleurs des livres : Loi = rouge, Histoire = bleu, Prophétie = jaune, Poésie/Modèle de vie = bleu ciel. Numéros de versets toujours dorés. Police Noto Serif.

## Fichiers
- `index.html` : toute l'application (CSS et JS en ligne).
- `sw.js` : service worker. **À chaque modification**, augmenter `SHELL` (`bda-shell-vNN`) ; si les données changent, augmenter aussi `DATA` (`bda-data-vN`) ainsi que la clé `offlineN` et le nom de cache dans `offline()` de `index.html`.
- `data/` : données générées par `outils/` (voir `outils/README.md`). Ne pas les éditer à la main.

## En cours
Onglet « Commentaire » par péricope. Sources étudiées :
- Bible annotée de Neuchâtel (texte du XIXe siècle libre de droits ; transcription numérique ThéoTeX/Lueur : autorisation nécessaire pour une republication publique — theotex@gmail.com).
- Darby, *Études sur la Parole*, et commentaires frères (Bibliquest, qui propose son site entier en téléchargement gratuit ; écrire à courrier@bibliquest.net avant publication).
Ne pas intégrer la grille de lecture personnelle du Dr Arkad dans les commentaires pour l'instant.
