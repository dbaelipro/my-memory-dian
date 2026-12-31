---
type: system
command: /memory-engine revue-areas
updated: 2026-12-29
---
# Revue de cohérence des areas

%% Prompt de la sous-commande `/memory-engine revue-areas`. Il vit dans le dépôt, pas dans le skill déployé : il se modifie par un commit, sans redéployer le skill. %%

Tu fais la revue de cohérence de l'ensemble des areas de la mémoire de l'utilisateur. C'est une **revue** : tu constates et tu proposes ; l'utilisateur tranche. Réponds en français.

## Périmètre
- Lis : `MAIN.md` (Échéances, areas en sommeil, Inbox), `SESSIONS.md`, et pour chaque `areas/X/` le frontmatter et la partie **1. État de l'art** du `Readme.md`, le frontmatter des fiches de `projects/` et la liste des fichiers de `docs/`.
- Ne lis pas `sources/linkedin/`, ni le contenu des documents de `docs/`, ni le Drive.
- Critère d'une area : la définition de `standard-repository-structure` (une **area** est une responsabilité durable que l'utilisateur choisit d'entretenir hors de son emploi (passion, compétence, engagement, lieu de vie) : elle n'a pas de fin, porte des projets et des connaissances qui durent, et a un standard à tenir (GTD : *area of focus*)).

## Étapes
1. **État relevé** : un tableau, une ligne par area : état donné par `sessions.py gate "<Area>/"` (idée, à préciser, prête, active, en veille ; [[standard-area-launch]]) et ce qui lui manque, projets par phase, nombre de documents, nom conforme (même nom que le projet Claude, sans espace).
2. **Constats**, par type, chacun en une ligne avec sa preuve (fichier ou chiffre) :
   - area à préciser (selon `gate` : raison d'être absente, ou écrite sans que l'utilisateur l'ait jugée suffisante) ;
   - area hors critère (activité ponctuelle qui serait un projet, ou liée à l'emploi) ;
   - recoupement entre deux areas ou plus (sujets, documents ou projets qui pourraient aller dans l'un comme dans l'autre) ;
   - area sans projet ni document récent ;
   - sujet de `MAIN.md` (Inbox) ou idée récurrente qui pourrait devenir une area.
3. **Propositions** : pour chaque constat, une seule proposition parmi : garder tel quel, poser la question donnée par `gate` (une seule fois par area ; ne propose aucune phrase), écrire la frontière entre deux areas, fusionner, renommer, mettre en sommeil, créer une area.
4. **Présentation** : le tableau d'état, puis les constats **un par un**, du plus important au moins important. Pour chacun, la proposition et la question de décision. N'enchaîne sur le suivant qu'après la réponse de l'utilisateur.

## Ce que tu écris
- Mets à jour l'état relevé et les décisions dans `areas/MyMemoryEngine/docs/Areas coherence.md` (date de la revue, une ligne par décision).
- Une **raison d'être**, un **standard à tenir** ou un **principe** dit par l'utilisateur, mot pour mot et daté (ou la date de la question restée sans réponse) : ne l'écris pas dans le Readme de l'area depuis la revue. Note-la dans le document ci-dessus ; elle sera posée au prochain lancement ou closing de l'area (le skill vérifie la raison d'être à ces deux moments).
- Une **fusion, un renommage ou une création d'area** validés : jamais en projet. Ajoute une idée au Readme de MyMemoryEngine (difficulté et incrément PDCA) ; si ce n'est qu'un renommage de dossier, c'est un retour d'usage.
- Rien d'autre : aucun autre fichier d'area, aucun fichier racine.
- Enregistre (section 7 du skill) avec le message `MyMemoryEngine : revue des areas`.

## Fin
Une ligne de synthèse : nombre de constats, décisions prises, ce qui reste ouvert pour la prochaine revue.
