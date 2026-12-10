"""Sujet de chaque chapitre : « Arguments » et « Réflexions » de J.-F. Ostervald (domaine public).

Transcrits à l'oeil sur le fac-similé de La Sainte Bible, 3e édition, Bienne, Heilmann, 1771 :
https://archive.org/details/french-1771-ostervald-old-testament-la-sainte-bible (Genèse : vues n11 à n70).
Orthographe et ponctuation modernisées (étoit > était, Moyse > Moïse, & > et) ; aucun mot ajouté ni retiré.
Genèse complète : les 50 Arguments et les 50 Réflexions (chapitres 4 à 50 dans ostervald/GEN-reflexions.txt).

Autres livres : ostervald/<LIVRE>.txt, une ligne par texte (« chapitre A argument », « chapitre R réflexion »),
collationnés mot à mot sur l'édition de 1771, contrôlée par celle de Neuchâtel 1779 (https://doi.org/10.3931/e-rara-2321).

Écrit data/resumes/<LIVRE>.json : {"a": [argument par chapitre], "r": {"chapitre": réflexion}}
Usage : python outils/ostervald.py"""
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'resumes')

GEN_A = """
1 Le premier chapitre contient l’histoire de la Création du monde.
2 Dieu, après avoir créé le monde en six jours, consacre le septième jour. Il met Adam dans le Paradis terrestre, et il lui défend de manger du fruit d’un arbre, qui est appelé l’arbre de la connaissance du bien et du mal. Il crée la femme, et il institue le mariage.
3 Après que Moïse a rapporté l’histoire de la Création du monde, il récite dans ce chapitre : I. Comment Adam et Ève tombèrent dans le péché ; II. Comment Dieu les punit, en les assujettissant aux misères de cette vie et à la mort, et en les chassant du Paradis terrestre.
4 Moïse récite la naissance de Caïn et d’Abel ; le meurtre que Caïn commit en tuant Abel son frère ; et la punition de Caïn. Il fait ensuite le dénombrement des descendants de Caïn ; et il rapporte la naissance de Seth, qui fut un autre fils d’Adam, et de qui les Patriarches sont descendus.
5 Moïse fait dans ce chapitre le dénombrement des Patriarches, et leur généalogie depuis Adam jusqu’à Noé.
6 Dieu voyant l’extrême corruption des hommes, prend la résolution d’envoyer le Déluge, et il commande à Noé de bâtir une arche, pour s’y retirer avec sa famille, et avec les bêtes.
7 Ce chapitre contient l’histoire du Déluge, duquel Noé fut garanti, ayant été conservé dans l’arche avec sa famille, et avec les bêtes qu’il y avait fait entrer.
8 Moïse récite dans ce chapitre comment Noé sortit de l’arche, après que les eaux du Déluge se furent retirées, et comment il offrit un sacrifice à Dieu ; ensuite de quoi Dieu rétablit l’ordre de la nature.
9 On voit ici trois choses : I. Les lois que Dieu donna après le Déluge à Noé et au genre humain, particulièrement à l’égard de la nourriture, qui fut alors changée, et du meurtre. II. La promesse que Dieu fit de ne plus envoyer de Déluge universel. III. Ce qui arriva à Noé, lorsque ayant été surpris par le vin, Cam son fils se moqua de lui. Moïse rapporte sur la fin de ce chapitre la mort de Noé.
10 Ce chapitre contient le dénombrement des descendants de Sem, de Cam, et de Japhet, les trois fils de Noé, par le moyen desquels la terre fut peuplée après le Déluge.
11 Moïse raconte dans ce chapitre, que les hommes ayant entrepris de bâtir la ville et la tour de Babel, Dieu confondit leur langage ; ce qui fut cause qu’ils se dispersèrent par toute la terre. Moïse marque aussi quels furent les descendants de Sem, fils de Noé, jusqu’à Abraham.
12 C’est ici que commence l’histoire du Patriarche Abraham. Nous y voyons comment il quitta sa patrie par l’ordre de Dieu, pour venir au pays de Canaan, que le Seigneur promit de lui donner. II. Que la famine l’obligea de s’en aller en Égypte, où Sara sa femme lui fut enlevée, et ensuite rendue par le roi Pharaon.
13 Abraham et Lot étant retournés d’Égypte au pays de Canaan, se séparèrent, ne pouvant demeurer dans un même lieu, à cause de leurs grands biens. Lot s’établit à Sodome, et Abraham demeura dans le pays de Canaan, duquel Dieu lui promit de nouveau la possession.
14 C’est ici l’histoire de la guerre qu’il y eut entre le roi de Sodome et ses voisins, et le roi d’Élam et ses alliés, dans laquelle le roi de Sodome fut vaincu, et Lot pris avec tout son bien ; mais Abraham défit le roi d’Élam et délivra Lot. Comme il revenait de cette défaite, Melchisédec lui vint au-devant, et lui présenta du pain et du vin, et Abraham lui donna la dîme de tout le butin qu’il avait fait.
15 Dieu réitère les promesses qu’il avait faites à Abraham, de lui donner un fils et une postérité nombreuse, qui posséderait le pays de Canaan ; et il lui confirme cette promesse par un signe.
16 On voit dans ce chapitre : I. La naissance d’Ismaël, fils d’Agar ; II. La fuite d’Agar, qui sortit de la maison d’Abraham ; et la prédiction qu’un ange fit à Agar, qu’Ismaël serait un prince puissant, et qu’il aurait une postérité nombreuse.
17 Dieu confirme de nouveau l’alliance qu’il avait traitée avec Abraham, et les promesses qu’il lui avait faites ; et pour l’en assurer il lui change son nom. Il lui donne la loi de la circoncision ; il lui promet la naissance d’Isaac ; et Abraham obéissant à l’ordre de Dieu fut circoncis avec toute sa maison.
18 Trois anges apparaissent à Abraham, qui lui promettent la naissance d’Isaac, et qui l’avertissent que Dieu allait détruire Sodome et Gomorrhe. Abraham intercède auprès du Seigneur pour les habitants de Sodome ; mais inutilement ; Dieu lui ayant fait comprendre que la corruption de ces gens-là était parvenue à son comble, et que leur ruine était arrêtée et inévitable.
19 Ce chapitre contient l’histoire de la destruction de Sodome et des lieux voisins, qui furent consumés par le feu du ciel. Lot, ayant été préservé de cette destruction, se retira à Tsohar avec ses deux filles.
20 Abraham étant allé demeurer à Guérar, Abimélec, roi de ce lieu-là, lui enlève sa femme, et la lui rend ensuite par le commandement de Dieu.
21 Ce chapitre raconte : I. La naissance d’Isaac. II. L’occasion pour laquelle Ismaël fut chassé de la maison d’Abraham avec Agar sa mère, et la manière dont Dieu conserva la vie à Ismaël. III. L’alliance d’Abraham avec le roi Abimélec.
22 Ce chapitre contient l’histoire du sacrifice d’Abraham, et le dénombrement des enfants de Nacor son frère.
23 Sara étant morte, Abraham achète des Héthiens un champ pour l’enterrer.
24 C’est ici l’histoire du mariage d’Isaac avec Rébecca, fille de Béthuel, et petite-fille de Nacor, frère d’Abraham.
25 Il est parlé dans ce chapitre : I. Du mariage d’Abraham avec Kétura, sa seconde femme. II. De la mort d’Abraham. III. Des descendants d’Ismaël et de sa mort. IV. De la naissance d’Ésaü et de Jacob, les fils d’Isaac ; et enfin, de la manière dont Ésaü vendit son droit d’aînesse à Jacob son frère.
26 Isaac se retire, à cause de la famine, au pays des Philistins, où Dieu lui réitère ses promesses, et lui fait ressentir des effets de sa protection et de sa faveur. Il est ensuite obligé de quitter ce pays-là, à cause que les Philistins lui portaient envie, et il vient à Béerscébah ; il y bâtit un autel au Seigneur, et il y fait alliance avec Abimélec, roi de Guérar.
27 Moïse raconte comment Jacob obtint par surprise la bénédiction qu’Isaac son père voulait donner à Ésaü ; ce qu’Ésaü ayant appris, il en eut une vive douleur et résolut de tuer Jacob son frère ; ce qui obligea Rébecca d’envoyer Jacob en Mésopotamie.
28 Jacob s’en va en Mésopotamie, par l’ordre d’Isaac son père, pour s’y marier dans la famille de Laban, frère de sa mère. Dieu lui apparaît en chemin pendant la nuit, dans la vision d’une échelle, qui s’étendait de la terre au ciel ; et il lui promet de le bénir ; de quoi Jacob témoigna sa reconnaissance, en adorant Dieu dans ce lieu-là, et en faisant le vœu de lui donner la dîme de tout ce qu’il posséderait.
29 Jacob arrive chez Laban son oncle, et il épouse ses deux filles Léa et Rachel.
30 Moïse rapporte la naissance des enfants que Jacob eut de ses femmes. Ensuite Jacob, après avoir demeuré plusieurs années chez Laban son beau-père, voulut s’en retourner dans son pays, mais Laban l’engagea à demeurer encore avec lui, moyennant un salaire dont ils convinrent.
31 Jacob ayant demeuré vingt ans chez Laban son beau-père, s’en retourne en Canaan, par le commandement de Dieu, avec sa famille et tout son bien, sans le dire à Laban. Laban en ayant été averti le poursuivit ; mais Dieu l’empêcha de faire aucun mal à Jacob ; tellement qu’il le laissa aller en paix, et que même ils traitèrent alliance l’un avec l’autre.
32 Jacob, apprenant qu’Ésaü son frère venait à lui avec quatre cents hommes, implore le secours de Dieu, et envoie des présents à Ésaü pour l’apaiser. Un ange lutte avec Jacob, le bénit, lui donne le nom d’Israël, et l’assure que Dieu le protégerait.
33 Moïse récite, premièrement, ce qui se passa dans l’entrevue de Jacob et d’Ésaü ; et en second lieu, l’arrivée de Jacob à Sichem, où il bâtit un autel au Seigneur.
34 Sichem enlève Dina, fille de Jacob, et l’obtient en mariage, à condition que tous les habitants de la ville de Sichem seraient circoncis ; ce qui ayant été fait, deux des fils de Jacob prirent ce temps-là pour tuer les habitants de Sichem.
35 Jacob ôte les idoles de sa maison et va à Béth-el, où il bâtit un autel au Seigneur, et où Dieu lui réitère les promesses qu’il lui avait faites. Après cela, il part de Béth-el ; Rachel sa femme meurt en enfantant Benjamin ; et il arrive à Hébron, avec toute sa famille, vers son père Isaac, dont la mort est ici rapportée.
36 Ce chapitre contient le dénombrement des descendants d’Ésaü, frère de Jacob.
37 C’est ici que commence l’histoire de Joseph, l’un des fils de Jacob. Nous voyons dans ce chapitre, que Joseph eut des songes, qui marquaient l’élévation où il parviendrait un jour. II. Que ses frères, poussés par la jalousie et par la haine qu’ils avaient conçue contre lui, voulurent le faire mourir ; qu’ils le vendirent pour être mené en Égypte, et qu’ils firent croire à Jacob leur père, que Joseph avait été déchiré par des bêtes.
38 Moïse rapporte dans ce chapitre le mariage de Juda, et l’inceste qu’il commit avec Tamar sa belle-fille.
39 Joseph étant au service de Potiphar, Dieu le bénit, en sorte que son maître le fit intendant de sa maison. Mais parce qu’il ne voulut pas consentir aux désirs infâmes de la femme de Potiphar, elle l’accusa, et il fut mis en prison, où Dieu continua à prendre soin de lui.
40 Joseph explique les songes de deux officiers de Pharaon, qui étaient en prison avec lui. Il prédit à l’un d’eux qu’il serait rétabli dans sa charge ; et à l’autre qu’on le ferait mourir ; et il pria le premier de le faire tirer de prison. Ce que Joseph avait prédit arriva ; mais cet officier, qui sortit de la prison, oublia Joseph, en sorte qu’il demeura encore deux ans emprisonné.
41 Pharaon ayant eu deux songes, Joseph les explique, en lui disant qu’il y aurait sept années d’abondance, et ensuite sept années de famine. Il lui conseille après cela, de faire amasser du blé pendant les années d’abondance, afin que l’on pût en fournir au peuple, lorsque la famine viendrait. Pharaon élève Joseph au gouvernement de l’Égypte. Joseph se marie, et il lui naît deux fils, savoir Manassé et Éphraïm.
42 Les fils de Jacob viennent acheter du blé en Égypte, et se présentent devant Joseph. Joseph les reconnaît ; mais il ne se donne pas à connaître à eux. Il les fait mettre en prison, et il retient Siméon, afin de les obliger à lui amener Benjamin. Cependant il les renvoie avec du blé, et il leur fait rendre leur argent. Étant de retour auprès de leur père, ils lui rendent compte du succès de leur voyage.
43 Jacob étant contraint par la famine de renvoyer ses fils en Égypte, consent que Benjamin y aille avec eux. Étant arrivés en Égypte, ils se présentent devant Joseph, qui les reçut favorablement, et les fit manger avec lui.
44 Il y a deux choses à remarquer dans ce chapitre : I. L’ordre que Joseph donna à son maître d’hôtel, au départ de ses frères, de mettre son gobelet dans le sac de Benjamin, afin d’avoir un prétexte de les faire arrêter. II. Le discours que Juda tint à Joseph pour le fléchir, et pour l’engager à le retenir en Égypte, en la place de Benjamin.
45 Joseph se fait connaître à ses frères ; et il leur ordonne d’aller quérir leur père et de l’amener en Égypte. Jacob ayant appris que Joseph vivait encore, se dispose à partir pour y aller.
46 Moïse rapporte dans ce chapitre le voyage de Jacob, qui s’en alla du pays de Canaan en Égypte, avec toute sa famille.
47 Joseph présente ses frères et ensuite son père à Pharaon, qui leur permet d’habiter dans le pays de Goscen. II. La famine continuant, le peuple d’Égypte vend son bétail et ses terres à Pharaon. III. Jacob, sentant que sa fin approchait, fait promettre à Joseph de l’ensevelir au pays de Canaan.
48 Jacob étant malade à la mort, bénit Éphraïm et Manassé, les deux fils de Joseph, en préférant Éphraïm, qui était le cadet, à Manassé, qui était l’aîné. Il prédit aussi que Dieu retirerait les enfants d’Israël d’Égypte, et qu’il les ferait retourner au pays de Canaan.
49 Ce sont ici les derniers discours de Jacob, dans lesquels il prédit ce qui arriverait à ses douze fils et à leur postérité. Il réitère ensuite les ordres qu’il avait donnés à Joseph, de l’ensevelir au pays de Canaan, et il meurt.
50 Moïse récite ici trois choses : I. Comment Joseph alla ensevelir son père au pays de Canaan. II. La prière que ses frères lui firent de leur pardonner ce qu’ils avaient fait autrefois contre lui ; et ce que Joseph répondit à cette prière. III. La mort de Joseph.
"""

GEN_R = {
 1: "Le premier chapitre de la Genèse nous enseigne la première vérité de la Religion ; c’est qu’il y a un Dieu, qui a créé le ciel et la terre, et toutes les choses qui y sont ; que c’est lui qui a donné à toutes les créatures la nature et les qualités qu’elles ont, et que c’est par sa volonté que le monde subsiste dans l’ordre admirable que l’on y remarque. Mais nous apprenons surtout dans ce chapitre, que Dieu a fait l’homme à son image, qu’il lui a donné la domination sur les autres créatures, et une âme spirituelle et immortelle, capable de connaître et d’aimer son Créateur. Ainsi notre devoir est de reconnaître et d’adorer la puissance, la grandeur, et la sagesse de Dieu, qui paraissent dans tous ses ouvrages ; de célébrer sa bonté envers nous, et de lui rendre continuellement les actions de grâces, l’amour, et l’obéissance que nous lui devons si justement.",
 2: "Nous devons remarquer trois choses dans ce chapitre : La première, que le monde ayant été créé en six jours, Dieu se reposa le septième jour, et qu’il le consacra, afin que la célébration du jour du Repos servît dans la suite à conserver parmi les hommes la mémoire de la Création du monde. Il faut remarquer, en second lieu, qu’Adam fut mis dans le Paradis terrestre, pour y être heureux ; et que Dieu, pour éprouver son obéissance, lui donna une loi, accompagnée de menaces, en lui défendant, sous peine de mort, de manger du fruit de l’arbre de la connaissance du bien et du mal. Cette conduite de Dieu marque sa grande bonté envers l’homme innocent ; mais cela montre aussi que l’homme ne pouvait pas être indépendant ; qu’il était obligé de se soumettre aux lois de son Créateur, et que ce n’était que par l’obéissance qu’il pouvait avoir part aux effets de l’amour de Dieu. III. Ce que Moïse rapporte de l’institution du mariage nous engage à reconnaître la grande sagesse et la bonté de Dieu, qui paraissent dans cet ordre qu’il établit au commencement, pour la conservation et pour le bien du genre humain. Cela nous oblige à respecter le mariage, comme un état sacré, et dont Dieu est l’auteur ; et à nous éloigner de tout ce qui est contraire à une si sainte institution, et particulièrement de l’impureté et de toute sorte de souillure.",
 3: "Le but de ce chapitre est de nous apprendre comment le péché et la mort sont entrés dans le monde ; et cette histoire du péché d’Adam a été rédigée par écrit, afin qu’il parût que Dieu n’est pas l’auteur du péché, mais que l’homme y est tombé volontairement et par sa faute. Outre cela, on voit dans la chute de notre premier père, combien il est dangereux de ne pas croire ce que Dieu a dit ; de prêter l’oreille aux tentations, et de suivre les désirs de la chair ; et avec quel soin nous devons veiller sur nous-mêmes, et obéir à toutes les lois du Seigneur, même dans les choses qui paraissent de la moindre importance. Ce qui arriva à Adam et à Ève après leur péché, et la punition que Dieu leur infligea, en les assujettissant aux misères de cette vie et à la mort, et en les chassant du jardin d’Héden, fait voir que les menaces de Dieu ne sont jamais vaines, et qu’il ne peut laisser la désobéissance de l’homme impunie. Mais Dieu fit paraître en même temps sa miséricorde, en promettant que la postérité de la femme écraserait la tête du Serpent ; ce qui voulait dire que Dieu délivrerait les hommes du péché et de la mort, qui étaient entrés au monde par la séduction du Diable. Nous devons bénir Dieu, de ce qu’il a accompli cette promesse en envoyant Jésus-Christ pour détruire les œuvres du Démon, et pour nous procurer l’entrée dans le Paradis céleste, où il nous prépare un bonheur qui ne finira jamais.",
}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ostervald', 'GEN-reflexions.txt'), encoding='utf8') as f:
    for l in f:
        if l.strip():
            n, t = l.strip().split(' ', 1)
            GEN_R[int(n)] = t
assert sorted(GEN_R) == list(range(1, 51))

if __name__ == '__main__':
    a = [l.split(' ', 1) for l in GEN_A.strip().split('\n')]
    assert [int(n) for n, _ in a] == list(range(1, 51)) and '@' not in GEN_A
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'GEN.json'), 'w', encoding='utf8', newline='\n') as f:
        json.dump({'a': [t for _, t in a], 'r': GEN_R}, f, ensure_ascii=False, indent=0)
    print('Genèse :', len(a), 'arguments,', len(GEN_R), 'réflexions')
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ostervald')
    for fn in sorted(os.listdir(src)):
        if len(fn) != 7: continue # <LIVRE>.txt
        A, R = {}, {}
        with open(os.path.join(src, fn), encoding='utf8') as f:
            for l in f:
                n, k, t = l.strip().split(' ', 2)
                (A if k == 'A' else R)[int(n)] = t
        assert sorted(A) == list(range(1, len(A) + 1)), fn
        with open(os.path.join(OUT, fn[:3] + '.json'), 'w', encoding='utf8', newline='\n') as f:
            json.dump({'a': [A[n] for n in sorted(A)], 'r': R}, f, ensure_ascii=False, indent=0)
        print(fn[:3], ':', len(A), 'arguments,', len(R), 'réflexions')
