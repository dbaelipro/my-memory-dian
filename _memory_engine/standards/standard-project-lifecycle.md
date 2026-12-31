---
type: standard
owner: user
method: gtd
revision: 7
updated: 2026-12-29
---
# Standard : mener un projet de la collecte au suivi

%% Extrait des Conventions (v6.0.17). Forme : [[standard-standard]]. Sommaire : [[Conventions]]. Déroulé : skill `memory-engine`. Pratique : [[standard-gtd-practice]]. %%

## Objectif
Finir les projets un par un, chaque phase validée par l'utilisateur, la continuité vivant dans la fiche.

## Étapes
1. **Respecter le plafond de l'area** : `sessions.py gate "<Area>/<Projet>"` avant toute collecte. BLOQUÉ (l'area a atteint son plafond de projets actifs) : tous les projets en cours sont montrés et l'utilisateur choisit (reprendre le projet qui bloque, renoncer au projet ou le noter en idée, annuler le projet actif et prendre sa place). Une annulation se vérifie (`gate … --cancel`) et se fait confirmer avant d'être écrite.
2. **Une fiche dès le premier travail** (sinon `sessions.py` ne voit pas le projet) ; une conversation ne traite qu'un projet.
3. **Fiche** (modèle `01-PreparerLeSol.md`) : Objectif, Critères de succès, Cohérence, État, Prochaine action (une seule), Journal, Documents, puis Bilan et Annexe au closing. Frontmatter : `type: project`, `area`, `phase`, `weight` (0 à 1000, 0 = le plus important), `updated`, `session`, et si besoin `version` (MyMemoryEngine), `language`, `waiting_for`, `waiting_since`, `autonomous: true` (projet mené seul par Claude). `session` est le lien du **fil** où le projet se travaille (`https://claude.ai/code/session_…`), pas celui du projet Claude, qui est déjà le `home` du Readme ; s'il manque ou s'il pointe vers le projet Claude, la prochaine reprise dans le fil le remplace. `SESSIONS.md` dit où chaque lien mène.
4. **`brainstorming`** : réunir le contexte, rédiger le brief, puis reformuler le problème sans solution, avec un niveau de confiance et la décision « Claude seul ou avec l'utilisateur ». Sortie : l'utilisateur valide la reformulation et demande le lancement.
5. **`organizing`** : état de l'area, projet actif, raison d'être, résultat visé et critères, prochaine action, check de cohérence. Sortie : tout validé par l'utilisateur, **point par point**. La fiche en garde la trace, sous Cohérence, avec ses mots propres à chaque point :
   ```
   ### Validation au lancement
   - Objectif : « … » (dit le AAAA-MM-JJ)
   - Critères : « … » (dit le AAAA-MM-JJ)
   - Cohérence : « … » (dit le AAAA-MM-JJ)
   ```
   Projet autonome : une seule ligne, `- Kickoff : « … » (dit le AAAA-MM-JJ)`. `sessions.py` refuse un passage en `running` sans cette trace.
6. **`running`** : une grande étape à chaque décision ou résultat. Sortie : objectif atteint, ou arrêt demandé.
7. **`closing`** : huit étapes d'apprentissage (succès, noté selon [[standard-perfection-game]], apprentissages, manques, raison d'être, Readme, récolte, outillage, décision). Sortie : `monitoring` ou `cancelled`.
8. **`monitoring`** : petites évolutions, chacune validée avant son commit ; c'est là que l'usage se juge : si l'usage est mauvais, l'utilisateur peut invalider le projet (`cancelled`, raison au Journal). **`cancelled`** : arrêt décidé, raison au Journal (sans closing quand un autre projet prend sa place au lancement, ou quand le projet n'a jamais quitté la collecte).

## Points clés
- **Une nouvelle area se lance par un projet de MyMain** : la fiche vit dans `areas/MyMain/projects/`, du premier cadrage jusqu'au Readme de l'area. Raison : MyMain pilote l'ensemble des areas, et l'on ne crée pas d'area au fil de l'eau.
- **Finir avant d'ouvrir** : un seul projet actif (`organizing`, `running`, `closing`) par area, sauf plafond `max_active_projects` du Readme ; alerte, sans blocage, au-delà de cinq actifs sur tout le brain. Raison : l'ordre (`weight`) compte plus qu'un plafond.
- **Une activité au long cours n'est pas un projet** : elle ne se construit pas et n'a pas de fin prévue. Elle vit dans `docs/` (`type: activity`, section « Prochaine action »), sans phase ni poids. Raison : la compter comme un projet rend le plafond toujours dépassé, et l'alerte ne dit plus rien.
- **Un projet autonome a son propre plafond** : un seul actif, dans MyMemoryEngine, lancé par l'utilisateur, hors des cinq. Il compte quand même comme le projet actif de son area. Raison : deux projets sur les mêmes fichiers se gênent, quel que soit celui qui les mène.
- **Un closing commencé se finit** : `sessions.py` le signale chaque jour tant qu'il dure. Raison : un projet presque fini s'oublie facilement.
- **Aucun projet n'en double un autre** sans l'annuler ; ni pause, ni changement de poids au lancement. Raison : sans renoncement, ouvrir est trop facile et rien ne finit. `max_active_projects` ne lève pas ce blocage. Reprendre un projet déjà actif n'est pas un lancement.
- **Un accord global est ambigu** (« ok, lançons ») : il demande à commencer le lancement, il ne valide pas des points jamais montrés. Montrer l'objectif, puis les critères, puis la cohérence. Raison : un projet a été lancé ainsi, puis annulé.
- **L'utilisateur valide chaque changement de phase.** Un closing interrompu par un manque du projet revient en `running`.
- **Un closing ne propose aucune suite.** Ce qui ferait un 10 ou améliorerait l'existant devient une idée en partie 2 du Readme (Someday/Maybe), jamais un projet ; seule la revue en fait un projet, par décision de l'utilisateur. Raison : finir avant d'ouvrir.
- **À la fin, Claude ferme lui-même le fil.** Raison : l'utilisateur n'a rien à archiver.
- **`SESSIONS.md`** est généré, jamais écrit à la main.

## À quoi ressemble « bon »
Fiche à jour, prochaine action unique, poids et session renseignés ; `sessions.py` passe.

## Cas
- [[standard-conversation-ritual]], [[standard-engine]].
