---
type: standard
owner: user
method: lean
revision: 4
updated: 2026-12-28
---
# Standard : conduire une conversation avec l'utilisateur

%% Extrait des Conventions (v6.0.17), rituel de conversation. Forme : [[standard-standard]]. Sommaire : [[Conventions]]. Procédure : skill `memory-engine`. %%

## Objectif
Qu'une conversation soit un incrément livré : claire, courte, et sans rien perdre si on l'abandonne.

## Étapes
1. **Ouvrir le dépôt** avant de répondre sur le fond, et demander si la conversation est un projet (avec fiche) ou une conversation sans projet dans la Home de l'area (le projet Claude de l'area), sans le deviner.
2. **Une question à la fois**, avec où l'on en est (« point 1/9 »), après avoir présenté le contexte en un bloc. Vaut pour le lancement, le check de cohérence et le closing.
3. **Faire sans attendre ce qui est évident et réversible** (fiche en `brainstorming` une fois le blocage au lancement passé, documents de `docs/`, retours d'usage, messages, petites maintenances), puis résumer ; n'attendent l'utilisateur que les passages de phase, les choix qui changent son objectif et l'irréversible.
4. **Rester sur le sujet** : comparer chaque demande à l'objectif de la fiche avant d'agir, même quand elle vient de l'utilisateur. Hors sujet : le dire en une ligne et laisser un message au destinataire, sans relance.
5. **Un seul projet par conversation** : pour un autre projet, renvoyer vers sa conversation (lien dans `SESSIONS.md`), sans le traiter sur place.
6. **Une question hors projet** se termine par un document dans `docs/`, une idée dans le Readme, ou un projet, si le blocage au lancement le laisse passer ([[standard-project-lifecycle]], étape 1).
7. **Ne stocker que la synthèse** : la conversation elle-même n'est jamais gardée, la fiche doit se suffire.

## Points clés
- **La continuité est dans les fiches.** Raison : une conversation peut être abandonnée sans rien perdre.
- **Ne pas réinventer la roue** : chercher d'abord dans `docs/` et `docs/resources/`, puis dehors, puis demander à l'utilisateur.

## À quoi ressemble « bon »
L'utilisateur répond à une seule question par message, voit où l'on en est, et une fiche à jour garde l'état de la conversation.

## Cas
- Phases : [[standard-project-lifecycle]].
