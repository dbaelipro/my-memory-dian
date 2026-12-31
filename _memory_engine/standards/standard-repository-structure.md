---
type: standard
owner: user
method: gtd
revision: 11
updated: 2026-12-29
---
# Standard : structure du dépôt, nommage et correspondances

%% Fusion de `standard-naming` dans la structure (v6.0.21) : une area est un périmètre avec focus (GTD), son nom et sa place se décident ensemble. Forme : [[standard-standard]]. Sommaire : [[Conventions]]. %%

## Objectif
Qu'on sache où chercher, où ranger et comment nommer : le moteur d'un côté, le contenu des areas de l'autre, et un nom qui dit où est la chose, dans le dépôt comme dans Claude.

## Étapes
1. **Racine** : `README.md` (la mémoire), `MAIN.md` (tableau de bord de Main), `SESSIONS.md` (généré), `REVUE.md` (réécrit chaque samedi), `VEILLE.md` (comptes rendus de la veille quotidienne, 30 derniers jours), `CLAUDE.md` (contrat court).
2. **`_memory_engine/`** : tout l'opérationnel, rien du contenu des areas : `Conventions.md`, `CHANGELOG.md`, `skills/`, `agents/`, `bin/`, `model/example/`, `standards/`, `tests/`.
3. **`areas/<Area>/`** : une **area** est une responsabilité durable que l'utilisateur choisit d'entretenir hors de son emploi (passion, compétence, engagement, lieu de vie, ou lui-même : **MyMain**) : elle n'a pas de fin, porte des projets et des connaissances qui durent, et a un standard à tenir (GTD : *area of focus*). Une par projet Claude, même nom exact : `Readme.md` (seul fichier lu au démarrage), `projects/` (un fichier par projet, nom de sa conversation, rien d'autre), `docs/` (`resources/`, `standards/`, `archives/`). Tout sauf la fiche se crée au premier besoin. **MyMain** est l'area de l'utilisateur lui-même : son pilotage de l'ensemble et son organisation (veille, routines, principes). C'est une area comme les autres, sans cas à part ; les fichiers racine (`MAIN.md`, `VEILLE.md`, `REVUE.md`) sont ses tableaux de bord. **Home** : le projet Claude de l'area (le mode projet de Claude), où vivent ses conversations sans fiche (questions, notes, ad hoc) ; le champ `home` du Readme, facultatif, porte le lien de ce projet Claude, toujours écrit « Home » ; le fil d'amélioration du moteur vit dans la Home de MyMemoryEngine. **Main** : le nom de la conversation de la racine, qui est la Home de MyMain. `README.md` et `MAIN.md` sont en majuscules (racine), `Readme.md` en casse mixte (area).
4. **`sources/`** : sources brutes à côté de `areas/` (`sources/linkedin/` et son `registry.md`).
5. **Noms** : un nom d'area sans espace ni accent, mots accolés (`MyCareer`) ; renommer côté Claude impose de renommer côté dépôt. Dossiers, fichiers du système, champs et valeurs du frontmatter en anglais ; noms d'areas, de projets et contenu dans la langue de l'utilisateur. Un nom de projet : `NN-MotsAccolés`, sans espace ni accent. Un titre de document en clair, avec espaces, dans la langue du document. `type` du frontmatter : `area`, `project`, `doc`, `standard`, `source`, `activity`, `linkedin-post`, `linkedin-registry`, `system` ou `root` (`sessions.py` le vérifie). `updated` à chaque modification, sauf une : écrire le champ `page` d'un Readme ne change pas `updated` (la page affiche la date des notes, et les notes n'ont pas changé).
6. **Readme d'une area** en trois parties : **1. État de l'art** (raison d'être et standard à tenir, avec les mots de l'utilisateur ([[standard-area-launch]]), **Dépendances** s'il y en a (étape 7), **Déjà fait** si aucun projet n'est clos, situation, apprentissages, tableau **Activités** s'il y en a, projets, Next), **2. Manques et idées** (sévérité ; difficulté et incrément PDCA), **3. Bon à savoir**. Frontmatter : `type: area`, `home`, `language`, `updated`. **Cadrage** facultatif en tête (avec une sous-section **Principes** lue par le skill de validation), **Messages** en fin.
7. **Entre areas** : lecture seule de toutes ; pour écrire, une ligne `- AAAA-MM-JJ — de X/Y : message` dans les Messages du destinataire. Une question sur tout le brain va à la Home de MyMain. Une area qui a besoin d'une autre, la suit ou en est nourrie le dit en une ligne de sa partie 1 : `**Dépendances** : [[areas/Y/Readme|Y]] (ce qu'elle apporte)`. La ligne s'écrit du seul côté qui reçoit, pour ne pas avoir deux listes à tenir ; elle vient des mots de l'utilisateur ou d'un fait de ses notes. Quand le sujet d'un projet touche une area citée, lis aussi son Readme.

## Points clés
- **Une correspondance exacte Claude ↔ dépôt.** Raison : aucune table de traduction.
- **Les noms de fichiers sont uniques dans le dépôt** (sauf `Readme.md`). Raison : les liens `[[Nom]]` n'ont pas de chemin.
- **Seuls les projets ont leur répertoire, et le moteur ne contient pas le contenu des areas.** Raison : une area se lit en deux dossiers et le moteur s'extrait sans perte.
- **Moi et le moteur sont séparés.** MyMain contient ce qui ne vaut que pour l'utilisateur ; `_memory_engine/` ne nomme jamais l'utilisateur et se donne sans MyMain ; les réglages de l'utilisateur sont dans MyMain (`docs/settings.md`). Raison : le moteur reste réutilisable, et l'utilisateur sait où chercher et où écrire.
- **Une nouvelle area passe par un projet de MyMain**, de la fiche au Readme ([[standard-project-lifecycle]]). Raison : MyMain pilote l'ensemble des areas.

## À quoi ressemble « bon »
`areas/MyCareer/projects/01-CV.md` correspond au projet Claude « MyCareer » et à sa conversation « 01-CV » ; un Readme en trois parties ; aucun champ en français ; `sessions.py` passe.

## Cas
- [[standard-documents]], [[standard-project-lifecycle]].
