---
type: standard
owner: user
method: lean
revision: 2
updated: 2026-12-29
---
# Standard : noter avec le perfection game

%% Demandé par l'utilisateur le 2026-12-27. Généralise la notation du skill `content-review`. Forme : [[standard-standard]]. Sommaire : [[Conventions]]. %%

## Objectif
Donner une note sur 10 qui dit quoi améliorer, pour un projet, un contenu ou un livrable.

## Étapes
1. **Dire ce qu'on note** : l'objet, et la part réellement vue. On ne note que celle-là.
2. **Dire ce qui fait la qualité** : ce qu'il faut garder.
3. **Partir de 10** et chercher ce qui ferait un 10.
4. **Écrire chaque amélioration, puis sa retenue** (0,2, 0,5, ou davantage pour un point bloquant).
5. **Calculer la note** : 10 moins toutes les retenues.
6. **Classer** les améliorations, de la plus rentable à la moins rentable.
7. **Laisser l'utilisateur corriger** les retenues : ce sont des avis de Claude.

## Points clés
- **Pas de retenue sans proposition.** Raison : une note sans geste à faire n'aide personne.
- **L'usage à long terme ne compte pas dans la note** : il devient un objectif à atteindre au `monitoring`, avec une date et le signe attendu. Raison : personne ne peut agir aujourd'hui sur ce que seul le temps prouvera (décision de l'utilisateur, 2026-12-29).
- **Jamais une moyenne.** Raison : une moyenne cache un point bloquant.
- **Sans proposition, écrire « aucune proposition »**, pas « parfait ». Raison : n'avoir rien trouvé ne prouve rien.
- **Les améliorations sont des idées, pas des engagements.** Raison : on finit avant d'ouvrir.

## Échelle
- **9 à 10** : points mineurs.
- **7 à 8** : très bon, un ou deux points importants à discuter.
- **Sous 7** : des points bloquants.
- **Sous 5** : désaccord de fond.

## À quoi ressemble « bon »
« 8 sur 10. À garder : la démo s'installe en une ligne. Pour un 10 : la faire installer par un lecteur neuf et corriger ce qui le bloque (1), raccourcir le README (0,5), ajouter une capture (0,5). Hors note, objectif de monitoring : deux personnes l'utilisent encore dans un mois. »

## Cas
- Clôture d'un projet : [[standard-project-lifecycle]] et skill `memory-engine`, closing, étape 1.
- Relecture de contenu : skill `content-review`, avec une note par critère en plus.
