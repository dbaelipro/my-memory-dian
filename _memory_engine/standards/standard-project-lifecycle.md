---
type: standard
owner: user
method: gtd
revision: 3
updated: 2026-12-28
---
# Standard : mener un projet de la collecte au suivi

%% Extrait des Conventions (v6.0.17). Forme : [[standard-standard]]. Sommaire : [[Conventions]]. Déroulé : skill `memory-engine`. Pratique : [[standard-gtd-practice]]. %%

## Objectif
Finir les projets un par un, chaque phase validée par l'utilisateur, la continuité vivant dans la fiche.

## Étapes
1. **Une fiche dès le premier travail** (sinon `sessions.py` ne voit pas le projet) ; une conversation ne traite qu'un projet.
2. **Fiche** (modèle `01-PreparerLeSol.md`) : Objectif, Critères de succès, Cohérence, État, Prochaine action (une seule), Journal, Documents, puis Bilan et Annexe au closing. Frontmatter : `type: project`, `area`, `phase`, `weight` (0 à 1000, 0 = le plus important), `updated`, `session`, et si besoin `version` (MyMemoryEngine), `language`, `waiting_for`, `waiting_since`.
3. **`brainstorming`** : réunir le contexte, rédiger le brief, puis reformuler le problème sans solution, avec un niveau de confiance et la décision « Claude seul ou avec l'utilisateur ». Sortie : l'utilisateur valide la reformulation et demande le lancement.
4. **`organizing`** : état de l'area, projet actif, raison d'être, résultat visé et critères, prochaine action, check de cohérence. Sortie : tout validé par l'utilisateur.
5. **`running`** : une grande étape à chaque décision ou résultat. Sortie : objectif atteint, ou arrêt demandé.
6. **`closing`** : huit étapes d'apprentissage (succès, noté selon [[standard-perfection-game]], apprentissages, manques, raison d'être, Readme, récolte, outillage, décision). Sortie : `monitoring` ou `cancelled` (un projet mis en attente reste en `brainstorming` sans closing).
7. **`monitoring`** : petites évolutions, chacune validée avant son commit. **`cancelled`** : arrêt décidé, raison au Journal.

## Points clés
- **Une nouvelle area se lance par un projet de MyMain** : la fiche vit dans `areas/MyMain/projects/`, du premier cadrage jusqu'au Readme de l'area. Raison : MyMain pilote l'ensemble des areas, et l'on ne crée pas d'area au fil de l'eau.
- **Finir avant d'ouvrir** : un seul projet actif (`organizing`, `running`, `closing`) par area, sauf plafond `max_active_projects` du Readme ; alerte, sans blocage, au-delà de cinq actifs. Raison : l'ordre (`weight`) compte plus qu'un plafond.
- **L'utilisateur valide chaque changement de phase.** Un closing interrompu par un manque du projet revient en `running`.
- **Un closing ne propose aucune suite.** Ce qui ferait un 10 ou améliorerait l'existant devient une idée en partie 2 du Readme (Someday/Maybe), jamais un projet ; seule la revue en fait un projet, par décision de l'utilisateur. Raison : finir avant d'ouvrir.
- **À la fin, Claude ferme lui-même le fil.** Raison : l'utilisateur n'a rien à archiver.
- **`SESSIONS.md`** est généré, jamais écrit à la main.

## À quoi ressemble « bon »
Fiche à jour, prochaine action unique, poids et session renseignés ; `sessions.py` passe.

## Cas
- [[standard-conversation-ritual]], [[standard-engine]].
