---
type: standard
owner: user
method: gtd
revision: 3
updated: 2026-12-29
---
# Standard : écrire et tenir l'artefact d'une area

%% Né d'un projet mené en autonomie, après trois essais en échec : une page par area prête, lue sur téléphone, qui dit où en est l'area et vers où elle va. Forme : [[standard-standard]]. Sommaire : [[Conventions]]. Les contenus viennent de l'obeya (cap, trajectoire, problèmes, mesures), pas ses rituels d'équipe. L'usage dans la durée n'est pas encore prouvé : à éprouver. %%

## Objectif
Qu'en ouvrant la page d'une area sur son téléphone, l'utilisateur retrouve en une minute pourquoi elle compte, d'où il vient, où il en est et ce qui coince, avec des faits vrais et ses propres mots.

## Étapes
1. **Vérifier que l'area est prête** : `sessions.py gate "<Area>/"` ([[standard-area-launch]]). À préciser : aucune page, aucun fichier de données. Le programme de l'étape 4 relance `gate` et refuse d'écrire.
2. **Lire la règle de confidentialité de l'area**, si son Readme en a une, et l'appliquer à la page, même privée.
3. **Écrire les données** dans l'area elle-même, `areas/<Area>/docs/artefact-area/<Area>.json`, d'après les notes seules, chaque ligne avec la note d'où elle vient (`src`, en mots simples) :
   - `pourquoi` : ses mots datés, étiquetés (raison d'être, standard, principe) ;
   - `constat` : une phrase de jugement signée de Claude, que les faits de la page soutiennent ;
   - `cap` et `prochaine` : où ça va, puis la prochaine étape, datée si la note la date ;
   - `trajectoire` : `fait` (d'où il vient), `encours` (une phrase, au plus trois mesures avec leur total, les faits des deux dernières semaines), `ensuite` (vers où) ;
   - `durs` : ce qui coince, et les contradictions entre notes, dites sans trancher ;
   - `sources` : une phrase, les quatre sources les plus récentes avec leur état ; les chiffres sont comptés par le programme ;
   - `satisfaction` : une liste `{d, n, pourquoi}` donnée par l'utilisateur. Vide tant qu'il ne l'a pas dite.
4. **Construire**, dans le même dossier : `python3 _memory_engine/artefact-area/construire.py areas/<Area>/docs/artefact-area/<Area>.json areas/<Area>/docs/artefact-area/<Area>.html`. Le programme refuse d'écrire ailleurs. La page a un en-tête et cinq onglets :
   - **en-tête, sur tous les onglets** : le nom de l'area en titre, puis **sa raison d'être**, mot pour mot et datée ;
   - **Cap** : le constat, ce qu'il veut y tenir (standard, principes), où ça va, la prochaine étape ;
   - **Trajectoire** : d'où il vient, en ce moment, vers où ;
   - **À trancher** : ce qui coince ;
   - **Sources** : gardées, reprises dans l'area, reprises ailleurs, et celles qui servent hors inventaire ;
   - **Satisfaction** : ses notes datées, et la phrase à dire pour en donner une.
5. **Faire vérifier par un lecteur neuf**, sur une copie où l'on a glissé trois erreurs de fait, la clé écrite avant la lecture. S'il ne les trouve pas toutes, sa lecture ne compte pas. Corriger les défauts réels.
6. **Contrôler l'affichage** à largeur de téléphone (390 px) : trois écrans au plus par onglet, rien qui déborde en largeur.
7. **Créer la page en privé, depuis une conversation du projet Claude de l'area** (champ `home` de son Readme), ou la mettre à jour au même lien. Une page en ligne appartient au projet où elle a été créée et n'en change pas : depuis une autre conversation, on prépare données et page dans le dépôt, on signale « page à créer depuis <Area> », et on ne la crée pas. Le lien s'écrit dans les données (`lien`) et dans « Bon à savoir » du Readme de l'area. On ne recrée jamais une page qui existe, sauf pour la ramener dans son area : la nouvelle d'abord, l'ancienne retirée ensuite par l'utilisateur.
8. **Relire la vue d'ensemble** quand il y en a une, en entier : objectif, projets, prochaine action et chiffres de l'area doivent dire la même chose que la page.
9. **Tenir la page** : la revue du samedi (prompt `revue-hebdomadaire`, étape 9) le fait. `construire.py --a-revoir areas` liste les areas dont les notes ont changé depuis leur page ; on corrige alors les seules lignes que les notes démentent ou complètent, on les relit une par une face à leur note, et on republie au même lien. La copie piégée de l'étape 5 sert à une page neuve ou réécrite, pas à une retouche. Quand l'utilisateur dit « <Area> : N sur 10, parce que… », ajouter la ligne datée à `satisfaction` et reconstruire.

## Points clés
- **Tout ce qui fait la page d'une area vit dans cette area** : données et page dans son dossier, lien dans son Readme, page en ligne dans son projet Claude. Raison : l'utilisateur cherche la page d'une area dans cette area ; onze pages rangées dans une autre area et créées dans un autre projet lui ont été introuvables.
- **La raison d'être ouvre la page.** Raison : sans elle, on lit des nouvelles sans comprendre pourquoi l'area compte.
- **Claude cite, il ne rédige pas le pourquoi** ; seul le constat est de lui, et il est signé. Raison : [[standard-area-launch]].
- **Ce qui se compte est compté par le programme** (état de l'area, sources), jamais saisi. Raison : un chiffre saisi à la main a été faux dès le deuxième essai.
- **« Reprise » est une mention, pas un usage** : nom de fichier, titre, adresse ou identifiant de la source présent dans une note d'une area. Une note qui nomme cinq sources ou plus est un inventaire ; y figurer ne suffit pas pour « servir ». Raison : la page ne doit pas flatter l'usage réel. `construire.py --compter <Area>` recompte sans rien écrire.
- **Un fait daté s'appuie sur un journal ou une phrase datée**, pas sur la date de mise à jour d'un fichier ; une citation est mot pour mot ; une coupe se marque « […] ».
- **Quand les notes ne disent pas, la page le dit** (« tes notes ne le disent pas »). Raison : un trou visible vaut mieux qu'une invention.
- **Couper plutôt qu'ajouter** ; aucun sigle sans sa phrase ; un seul mot pour un même état de projet (lancé, en lancement, en préparation).
- **La satisfaction ne vient que de l'utilisateur**, jamais calculée ni préremplie.
- **Une vue d'ensemble ouverte à d'autres ne porte aucun nom de tiers.**
- **On note la page sur ce qui se prouve tout de suite** ; l'usage (elle est tenue, ouverte, utile) se juge dans la durée, par l'utilisateur. Raison : [[standard-project-lifecycle]], [[standard-perfection-game]].

## À quoi ressemble « bon »
Un lecteur qui ne connaît pas le dépôt lit la page seule et redit : pourquoi l'area compte, où elle en est, ce qui a avancé en deux semaines, sur quelles sources elle repose. Chaque chiffre se retrouve par commande. Aucun fait n'est introuvable dans les notes.

## Cas
- Où trouver les données et le lien d'une page : `areas/<Area>/docs/artefact-area/` et « Bon à savoir » du Readme de l'area. La ligne « Artefacts » de `settings.md` nomme la note qui dit ce qui est propre à l'utilisateur (vue d'ensemble, rendez-vous).
- Modèle et programme : `_memory_engine/artefact-area/` (`modele.html`, `construire.py`).
- La mise à jour d'une page existante peut se faire depuis une autre conversation (revue du samedi), au même lien ; seule la création est réservée à l'area.
- États d'une area : [[standard-area-launch]]. Noter un résultat : [[standard-perfection-game]].
