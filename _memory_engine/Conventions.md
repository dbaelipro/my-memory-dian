---
type: system
version: 6.1.2
updated: 2026-12-28
---
# Conventions

%% Orchestration du système : les principes qui valent partout, et le renvoi vers le standard de chaque geste. Les règles de détail vivent dans `_memory_engine/standards/` (un standard par tâche, révisé par PDCA, forme : [[standard-standard]]). Les instructions de chaque projet Claude et le skill « memory-engine » renvoient ici ; en cas d'écart, ces règles priment sur le skill. %%

## Principes
- **Une idée = une note.** On lie, on ne recopie jamais.
- **Ne pas réinventer la roue.** Avant de concevoir une méthode, un outil ou un skill, on se demande « suis-je en train de réinventer la roue ? » : on cherche d'abord dans `docs/` et `docs/resources/` de l'area, puis dehors (méthodes, outils, skills existants), et l'on demande à l'utilisateur s'il n'y a rien.
- **Chaque conversation est un incrément livré.** On peut s'arrêter après n'importe quelle session et l'état est propre.
- **Finir avant d'ouvrir.** Un seul projet actif (`organizing`, `running` ou `closing`) par area : le dernier lancé. Exception réservée aux areas à accompagnements parallèles : le frontmatter de leur Readme déclare un plafond, `max_active_projects: 2`. Les autres sont en collecte, en suivi ou abandonnés.
- **L'utilisateur valide chaque passage de phase.** Claude propose, l'utilisateur décide ; aucune phase ne change sans sa validation.
- **Faire sans attendre ce qui est évident et réversible.** Quand Claude est suffisamment sûr, il agit puis résume ce qu'il a fait : création d'une area ou d'une fiche en `brainstorming`, documents de `docs/`, retours d'usage, messages, petites maintenances. Tout est dans Git, donc réversible. N'attendent la validation de l'utilisateur que les passages de phase, les choix qui changent son objectif et ce qui ne se défait pas (suppression, envoi hors du dépôt).
- **Pas de projet sans fiche.** Une conversation qui travaille sur un projet crée sa fiche dès son premier travail ; un projet sans fiche échappe à `sessions.py` et à la règle « un projet actif par area ».
- **La continuité est dans les fiches, pas dans les conversations.** Une conversation peut être abandonnée sans rien perdre.
- **Ce qui n'entre jamais dans la mémoire** : secrets (mots de passe, clés, jetons), données internes d'un employeur ou d'un client, données personnelles de tiers. Le dépôt est privé, mais il est copié sur chaque appareil et dans chaque session Claude. Le confidentiel nécessaire va dans le Drive, lié et jamais copié.
- **Pas d'inbox pour ce qui passe par Claude.** Une conversation range directement à sa place dans l'area.
- **Claude tient la mémoire.** Claude écrit `areas/` et le cadre en suivant le rituel ; il récupère toujours `main` avant d'écrire et de pousser.
- **`sources/` est le point de stockage des sources brutes, à côté de `areas/` ; `sources/linkedin/` en est la première (d'autres suivront).** La collecte LinkedIn (agent `linkedin-collect`, lancé depuis la conversation Main) range chaque post enregistré directement dans `areas/<Area>/docs/resources/` (area `Autres` : `sources/linkedin/Autres/`) et l'inscrit au registre `sources/linkedin/registry.md` : un post inscrit n'est jamais réimporté, même déplacé ou supprimé. `linkedin.py move <Area>` et `pending` ne servent plus qu'à ranger d'anciennes notes restées dans `sources/linkedin/`. Hors de la collecte et du rangement, Claude ne le lit pas à l'ouverture et n'y écrit pas ; on ne fait aucun lien vers `sources/linkedin/`. La collecte ne remonte pas avant la première collecte : elle part des posts enregistrés les plus récents. Les autres sources web (vidéos YouTube, articles Substack, pages) suivent le même schéma : agent `source-collect` (lancé depuis Main), notes écrites dans `areas/<Area>/docs/resources/` (area `Autres` : `sources/web/Autres/`), registre `sources/web/registry.md` ; méthode dans `_memory_engine/agents/source-collect.md`. Méthode : [[Source filing method]] ; voir aussi le Guide, section « Étendre le système ».
- **Moi et le moteur sont séparés.** L'area **MyMain** est l'utilisateur lui-même (ses sujets, son organisation, sa veille, ses routines, ses principes) ; MyMemoryEngine est le moteur, qui range et exécute et ne contient rien de personnel. Détail : [[standard-repository-structure]].

## Les standards du système
Chaque geste du système a son standard, une page, avec son « bon » visible et la méthode dont il relève (`method` : `gtd`, `second-brain`, `lean` ou `software`). Un seul cadre à la fois par standard. Ordre de découverte pour quelqu'un de nouveau :

1. **Démarrer** (A3 Lean : une conversation, un objectif d'apprentissage ; une question à la fois, faire sans attendre) : [[standard-conversation-ritual]].
2. **S'orienter** (GTD : une area, un périmètre avec focus ; structure du dépôt, nommage, Readme, relations entre areas) : [[standard-repository-structure]].
3. **Ranger les connaissances** (Second Brain : `docs/`, resources, format ouvert, Drive) : [[standard-documents]]. Pour cadrer et rendre un deep research : [[standard-deep-research]].
4. **Mener un projet** (GTD : fiche, phases, un projet actif par area, `weight`, Waiting For) : [[standard-project-lifecycle]].
5. **Comprendre les méthodes** : [[standard-gtd-practice]] (GTD) et [[standard-second-brain-practice]] (Building a Second Brain) ; une area écrit la sienne dans son `docs/standards/` en partant d'elles.
6. **Écrire un standard** (Lean : standardized work, PDCA) : [[standard-standard]]. Pour noter un projet ou un contenu : [[standard-perfection-game]].
7. **Faire évoluer le système** (standard de Software Engineering : tout changement est commité dans le dépôt, version, CHANGELOG, déploiement des skills et agents, inner-sourcing) : [[standard-engine]].

## Versions des skills
%% Chaque skill a sa propre version, indépendante de celle du moteur (6.1 : tous repartent à 1.0). Le moteur dit laquelle il attend ; `sessions.py` compare avec la ligne « Version du skill » de chaque `SKILL.md`. Un skill ne se redéploie que lorsque sa version change. Fusionner deux skills se décidera à l'usage, si cela a du sens. %%
- `content-review` : 1.1
- `memory-engine` : 1.1
- `personal-monitoring` : 1.1
- `second-brain` : 1.0
- `validation` : 1.1

## Orchestration
- **Réglages** : tout ce qui est propre à l'utilisateur (propriétaire, dépôt, langue, tâches planifiées, pratique) est dans `areas/MyMain/docs/settings.md`, seul fichier à remplacer pour un autre utilisateur. **Le moteur ne nomme jamais l'utilisateur** : il dit « l'utilisateur », ce qui rend la démo simple à mettre à jour (copie du moteur sans adaptation, hors `settings.md`).
- **Skills** : `memory-engine` déroule le rituel (démarrage, phases, closing, Main, revue hebdomadaire) ; `second-brain` manipule les sources ; `personal-monitoring` fait la veille ; `validation` valide une démarche d'après les principes de l'utilisateur ; chacun applique les standards ci-dessus et porte sa propre version (voir « Versions des skills »).
- **Tâches planifiées** : les **messages du moteur** (chaque matin vers 6 h, dans le fil d'amélioration continue : retours d'usage et messages de MyMemoryEngine pris et mis en place, décisions de l'utilisateur seulement pour ce qui change son objectif), la **revue hebdomadaire** du samedi (préparation seule, puis cérémonie dans Main avec `/memory-engine revue`, prompt `prompts/revue-hebdomadaire.md`) et la **veille quotidienne** (skill `personal-monitoring`, comptes rendus dans `VEILLE.md` à la racine, dans un même fil ; un deep research accepté se lance dans la conversation de l'area concernée, jamais dans le fil de la veille). La **forme** des routines et de l'exercice du jour appartient à l'utilisateur (document nommé par la ligne « Routines » de `settings.md`) ; le moteur ne fait que les lancer. `SESSIONS.md` est régénéré par chaque session avec `_memory_engine/bin/sessions.py`, jamais à la main.
- **Revue de cohérence des areas** (à la demande, `/memory-engine revue-areas`) : prompt `prompts/revue-areas.md`, décisions dans `areas/MyMemoryEngine/docs/Areas coherence.md`, créé à la première revue.
- **Contrôle** : `sessions.py` vérifie la mémoire (types et phases connus, un seul projet actif par area, `session` et `weight`, `waiting_since`, agents déployés, skills à la version que le moteur attend, liens à alias dans les tableaux).
- **Mise au carré** d'une area (format v6, Readme en trois parties) : depuis Main seulement, sans attendre de validation, une area par commit, sauf area à projet actif.
- **Agents de collecte** `linkedin-collect` et `source-collect` : lancés depuis la Home de MyMain (conversation Main), source dans `_memory_engine/agents/`, déployés dans `.claude/agents/`.
