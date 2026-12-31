# Notes de version

Les grandes étapes du modèle MyMemoryEngine, pour celles et ceux qui l'utilisent. Le détail version par version, correctifs compris, est dans [`_memory_engine/CHANGELOG.md`](_memory_engine/CHANGELOG.md). Pour mettre votre mémoire à jour, voir [Mettre à jour le moteur](README.md#mettre-à-jour-le-moteur).

## 6.2 — Des areas prêtes, des lancements tracés (2026-12-31)

Versions 6.1.3 à 6.2.12. Le moteur vérifie davantage avant d'ouvrir : une area dit pourquoi elle existe, un projet ne se lance qu'avec votre accord écrit, et un seul projet avance par area.

**Nouveautés**
- **Blocage au lancement** : dans une area, un projet ne s'ouvre pas tant qu'un autre est actif (`python3 _memory_engine/bin/sessions.py gate "<Area>/<Projet>"`). Le plafond se règle par `max_active_projects` dans le Readme de l'area. Entre areas, aucune contrainte : seulement un rappel au-delà de cinq projets actifs.
- **États d'une area** : idée, à préciser, prête, active, en veille. `sessions.py gate "<Area>/"` dit l'état d'une area et ce qui lui manque, `sessions.py areas` celui de toutes. Une area est prête quand vous avez dit sa raison d'être, ou jugé suffisante celle qui est écrite, à une date (`standard-area-launch`).
- **Page d'area** (facultative) : une page par area prête, construite par `_memory_engine/artefact-area/construire.py` et tenue à jour par la revue du samedi (`standard-area-artifact`).
- **Trace de validation au lancement** : `sessions.py` refuse un passage en `running` sans vos mots datés pour l'objectif, les critères et la cohérence.
- **Trois sortes de travail** : les projets, un projet autonome au plus (`autonomous: true`, mené par l'agent `projet-autonome`) et les activités au long cours (`type: activity`, sans phase ni poids).
- **Un seul agent de collecte**, `collect-sources` (pages web, Substack, YouTube, LinkedIn), à la place de `linkedin-collect` et `source-collect`.
- **La veille devient une revue quotidienne** : veille, rangement, signaux et exercice, en un seul compte rendu. Le skill `personal-monitoring` est retiré ; son prompt vit dans `_memory_engine/skills/memory-engine/prompts/veille-quotidienne.md`.
- **Dépendances entre areas** : une ligne facultative dans le Readme de l'area qui reçoit.

**Pour passer de la 6.1 à la 6.2**
1. Remplacez `_memory_engine/` par celui de la 6.2. Dans `.claude/agents/`, retirez `linkedin-collect.md` et `source-collect.md`, puis copiez `collect-sources.md` et `projet-autonome.md` depuis `_memory_engine/agents/`. Si vous aviez adapté les règles de classement de l'ancien agent, reportez-les dans la section « Choisir l'area » de `collect-sources.md`.
2. Redéployez les skills `memory-engine` (1.7), `second-brain` (1.1) et `validation` (1.2). Retirez `personal-monitoring` de votre compte si vous l'aviez ajouté.
3. Si vous avez une tâche planifiée de veille, changez le chemin qu'elle lit : `_memory_engine/skills/memory-engine/prompts/veille-quotidienne.md`. Corrigez de même `areas/MyMain/docs/Mes routines.md` et la ligne « Skills » de `areas/MyMain/docs/settings.md`.
4. Remplacez `linkedin-collect` par `collect-sources` dans `CLAUDE.md`, `README.md` et `sources/linkedin/README.md`.
5. Lancez `python3 _memory_engine/bin/sessions.py areas` : chaque area « à préciser » attend que vous disiez sa raison d'être, ou que vous jugiez suffisante celle qui est écrite. Rien n'est bloqué pour les projets déjà en cours.
6. Lancez `python3 _memory_engine/bin/sessions.py` : il doit passer sans erreur.

## 6.1 — Moi et le moteur, séparés (2026-12-28)

Versions 6.1.0, 6.1.1 et 6.1.2. Le moteur ne nomme plus personne : tout ce qui vous est propre vit dans votre area **MyMain**.

**Nouveautés**
- **Area MyMain** : vous-même (priorités, routines, veille, principes). La conversation Main en est la Home. Une nouvelle area se lance par un projet de MyMain.
- **`settings.md` déménage** dans `areas/MyMain/docs/settings.md`.
- **Skill `validation`** : lit votre validateur (`areas/MyMain/docs/Validateur MyMain.md`, à remplir), avertit et questionne, n'approuve pas.
- **Une version par skill**, listée dans `_memory_engine/Conventions.md` (« Versions des skills ») ; `sessions.py` la vérifie.
- **Validateur exemple** : cinq principes classiques (Lean, GTD, Second Brain) dans `areas/MyMain/docs/Validateur MyMain.md`, à garder, retirer ou remplacer. Le skill lit aussi la sous-section **Principes** du Cadrage de l'area en cours (skill `validation` 1.1).
- **Standard `standard-deep-research`** pour cadrer un deep research.

- **Standard `standard-perfection-game`** (6.1.1) : une note sur 10 au closing, ce qui ferait un 10 devient une idée, jamais un projet.
- **Routines décrites dans MyMain** : `areas/MyMain/docs/Mes routines.md` donne les routines d'exemple (veille, rangement, revue du samedi, exercice du jour) et la façon de les mettre en place dans la Home de MyMain.
- **Exercice du jour** (6.1.2, facultatif) : la veille quotidienne pose une question et garde la réponse ; la forme se règle dans la ligne « Routines » de `areas/MyMain/docs/settings.md`.

**Pour passer de la 6.0 à la 6.1**
1. Créez `areas/MyMain/` (Readme et `docs/`), déplacez-y `_memory_engine/settings.md` vers `areas/MyMain/docs/settings.md`.
2. Ajoutez le fichier `Validateur MyMain.md` (modèle fourni) et la ligne **Validator** dans les réglages.
3. Remplacez `_memory_engine/` par celui de la 6.1 et redéployez les skills (`memory-engine`, `second-brain`, `validation` nouveau, `personal-monitoring`, `content-review`).
4. Corrigez les références à `_memory_engine/settings.md` (README, MAIN.md).
5. Lancez `python3 _memory_engine/bin/sessions.py`.

## 6.0 — Le vocabulaire des méthodes (2026-12-17)

Versions 6.0.0, 6.0.21, 6.0.22, 6.0.24, 6.0.26, 6.0.27, 6.0.28 et 6.0.30. La démo prend le vocabulaire de GTD et de Building a Second Brain, comme le moteur dont elle est tirée, et sa numérotation rejoint la sienne (d'où le saut de 1.1 à 6.0).

**Nouveautés**
- **Areas, projets, Main.** Une area par projet Claude (`areas/<Area>/`), un projet par conversation (`areas/<Area>/projects/`), et la conversation **Main** pour le tableau de bord `MAIN.md`. Les mots « domaine », « epic » et HOME disparaissent.
- **Une Inbox dans `MAIN.md`** pour ce qui n'a pas encore d'area, vidée à chaque revue.
- **Phases du Natural Planning Model** (GTD) : `brainstorming`, `organizing`, `running`, `closing`, puis `monitoring` ou `cancelled`.
- **En attente** : `waiting_for` et `waiting_since` sur une fiche projet, colonne « En attente » dans `SESSIONS.md`, relance par la revue après sept jours.
- **Tout en anglais dans l'arborescence** : dossiers, fichiers du système, champs et valeurs du frontmatter (`updated`, `weight`, `type: project`). Le contenu reste dans votre langue.
- **PARA complet par area** : `docs/resources/` (ex-`docs/biblio/`), `docs/standards/`, `docs/archives/`. `References.md` disparaît : chaque source est une fiche.
- **Collecte LinkedIn directe** : les posts vont directement dans `docs/resources/` de leur area ; `sources/linkedin/` ne garde que le registre et les posts sans area.
- **Revue hebdomadaire en deux temps** : préparation seule le samedi, puis cérémonie avec vous dans Main (`/memory-engine revue`).
- **Veille quotidienne (option)** : skill `personal-monitoring`, au plus trois sujets par jour d'après vos projets en cours.
- **Pratiques de référence** : `standard-gtd-practice` et `standard-second-brain-practice`, avec un Gap analysis à remplir pour votre propre pratique.
- **Collecte de sources web** (6.0.30) : l'agent `source-collect` range dans `docs/resources/` les vidéos YouTube « À regarder plus tard », les articles Substack enregistrés et les pages web que vous donnez, avec un registre `sources/web/registry.md`, comme pour LinkedIn.
- **Home d'une area** (6.0.29) : la Home est le projet Claude de l'area, pas une conversation précise ; champ `home` facultatif du Readme.
- Chaque skill porte la version du moteur ; `sessions.py` signale un skill périmé.

**6.0.21 — un moteur neutre et ses standards**
- **Un seul fichier personnel** : `_memory_engine/settings.md` (propriétaire, dépôt, langue, skills, tâches planifiées). Le reste du moteur dit « l'utilisateur » et se met à jour sans adaptation. `MAIN.md` y renvoie depuis sa section « Réglages personnels ».
- **Des Conventions aux standards** : les Conventions gardent les principes et renvoient à six standards du moteur, un par geste, chacun rattaché à une méthode (GTD, Second Brain, Lean, Software Engineering). Le README les présente dans un tableau.

**6.0.22 — un vocabulaire unique**
- Les notes d'origine des skills, standards et prompts sont neutres ; « domaine », Master et HOME disparaissent du moteur au profit d'**area**, **Main** et **Home** (la conversation hors projet d'une area), avec un glossaire.
- Les types du frontmatter sont unifiés, et `sessions.py` contrôle les types et les phases.
- Les règles de version et de branche du moteur sont précisées (`standard-engine`).
- La notion de projet continu disparaît : un projet a une fin ; ce qui n'en a pas est une area.

**6.0.24 — des skills cohérents et une installation en une ligne**
- Les skills suivent la 6.0 : la priorité 1 se lit dans l'ordre des `weight`, la ligne « À ne pas travailler » de `MAIN.md` disparaît, et `docs/archives/` compte dans les Archives de PARA.
- L'installation tient en une ligne à coller dans Main ; tout ce que Claude fait est dans `INSTALL.md`.

**6.0.26 — une suite de test en un prompt**
- `_memory_engine/tests/test_suite.md` rejoue tous les scénarios, chacun dans son fil et sa copie jetable, sans rien pousser, puis rassemble les écarts.
- Le modèle d'exemple passe `sessions.py`, et les skills sont précisés sur les écarts trouvés.

**6.0.27 — archiver sans rien perdre**
- Le skill `second-brain` sait archiver une note : `git mv` dans `docs/archives/` de l'area, liens corrigés, jamais de suppression.
- Au lancement d'un projet, il propose un nettoyage juste à temps : au plus cinq notes de l'area qui n'aident pas ce projet, archivées après validation.

**6.0.28 — une définition de l'area, un modèle parlant**
- Une area est une responsabilité durable que vous choisissez d'entretenir hors de votre emploi : passion, compétence, engagement, lieu de vie.
- Le modèle d'area devient un exemple concret (un potager, trois projets, un document), et `SESSIONS.md` montre l'état de chaque projet actif.
- La veille quotidienne se lit dans le dépôt, sans skill à installer, et garde son compte rendu dans `VEILLE.md`.

**Pour passer de 1.1 à 6.0**
- Lancez le prompt [Mettre à jour le moteur](README.md#mettre-à-jour-le-moteur) dans votre conversation HOME, puis renommez-la **Main**.
- Renommez : `domains/` en `areas/`, chaque `epics/` en `projects/`, chaque `docs/biblio/` en `docs/resources/`, `HOME.md` en `MAIN.md` (ajoutez-y une section Inbox), `linkedin/` en `sources/linkedin/` et `registre.md` en `registry.md`. Supprimez les `References.md` après avoir fait une fiche de `docs/resources/` pour chaque source qui compte.
- Frontmatter : `maj` → `updated`, `poids` → `weight`, `langue` → `language`, `verifie` → `verified`, `domaine` → `area`, `max_epics_actifs` → `max_active_projects` ; `type: domaine` → `area`, `type: epic` → `project`, `type: racine` → `root` ; phases `collecting` → `brainstorming`, `launching` → `organizing`, `abandonne` → `cancelled`.
- Remplissez `_memory_engine/settings.md` (copié du modèle) avec votre dépôt et vos réglages.
- Réinstallez tous les skills, et ajoutez `personal-monitoring` si vous voulez la veille. Lancez `python3 _memory_engine/bin/sessions.py` : il signale ce qui reste.

**Exemples** : PersonalTrips montre un projet en attente (`waiting_for`), MyCareer un standard d'area, TechEngineering une archive.

## 1.1 — Le second cerveau (2026-12-12)

Version 1.1.0. La mémoire ne suit plus seulement vos epics : elle garde aussi ce que vous apprenez des autres.

**Nouveautés**
- **Vos sources, rangées par domaine.** Un article, un talk, un Google Doc ou un post qui vous apprend quelque chose se range dans `domains/<Domaine>/docs/biblio/`, une note par source, sans résumé à la capture. C'est la méthode Building a Second Brain (Tiago Forte) : GTD pour les epics, le second cerveau pour les connaissances.
- **Consolidation progressive.** Quand un epic se sert d'une note, Claude y ajoute une couche, une seule à la fois : gras, puis surlignage, puis résumé avec vos mots. Une idée qui revient dans plusieurs sources devient une note de concept dans `docs/`.
- **Nouveau skill `second-brain`** : capture, rangement, consolidation et recherche dans un domaine. La méthode complète est dans `domains/MyMemoryEngine/docs/Méthode de rangement des sources.md`.
- **Collecte LinkedIn en deux temps.** La collecte dépose les posts dans `linkedin/`, un point de stockage. Ensuite, depuis HOME, vous rangez un domaine à la fois dans son `docs/biblio/`. Le registre `linkedin/registre.md` garantit qu'un post vu n'est jamais réimporté.
- **Revue hebdomadaire planifiée (option).** Chaque samedi, une tâche Claude Code écrit `REVUE.md` : messages en attente, epics actifs, avancées de la semaine, dispersion, signaux.
- **Conversation Home d'un domaine (option).** Une conversation hors epic pour les questions et les notes sans fiche, avec son lien dans le champ `home` du Readme. Elle est distincte de HOME, l'accueil de toute la mémoire.
- **Poids des epics.** Chaque epic porte un `poids` de 0 à 1000 (0 = le plus important). `SESSIONS.md` est trié dessus, et une alerte se déclenche au-delà de cinq epics actifs.
- **Standards.** `_memory_engine/standards/standard-standard.md` explique comment écrire la meilleure façon connue de faire une tâche.
- Claude fait sans attendre ce qui est évident et réversible, puis le résume. Seuls les passages de phase et les choix qui changent votre objectif attendent votre accord.

**Pour passer de 1.0 à 1.1**
- Lancez le prompt [Mettre à jour le moteur](README.md#mettre-à-jour-le-moteur) dans HOME.
- Ajoutez le skill `second-brain` à votre compte, et réinstallez `memory-engine`, qui a changé.
- Donnez un `poids` à chacun de vos epics en cours ou en collecte : `sessions.py` le demande.
- Si vous utilisez la collecte LinkedIn, lancez `python3 _memory_engine/bin/linkedin.py register` une fois : l'ancien `linkedin/ignores.md` est alors fusionné dans le registre.

**Exemples** : TechEngineering montre une source consolidée, une source brute et la note de concept qui les relie.

## 1.0 — Le modèle initial (2026-12-11)

Versions 1.0.0 et 1.0.1. La première version publique.

- **Un domaine par projet Claude, un epic par conversation.** Chaque epic a sa fiche, avec un objectif, des critères de succès, une seule prochaine action et un journal. Il passe par les phases `collecting`, `launching`, `running`, `closing` et `monitoring`, chacune validée par vous.
- **Un closing obligatoire** : mesure du succès, apprentissages, manques. C'est là que le Readme du domaine se consolide.
- **La conversation HOME** : le tableau de bord (`HOME.md`) avec vos priorités, vos accès et les messages reçus. Elle installe le système, puis veille au focus d'ensemble.
- **Des messages entre domaines**, par la section Messages des Readme et de `HOME.md`.
- **L'installation par un prompt**, puis cinq messages de bienvenue dans HOME : domaines, Google Drive, LinkedIn, message entre domaines, bilan.
- **Des options** : Google Drive pour les documents lourds, collecte LinkedIn par Claude dans Chrome, skill de relecture `content-review`, lecture dans Obsidian.
- **Trois domaines d'exemple fictifs** : MyCareer, TechEngineering et PersonalTrips.
