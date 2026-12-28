---
type: standard
owner: user
method: lean
revision: 1
updated: 2026-12-28
---
# Standard : cadrer et rendre un deep research

%% Demandé par l'utilisateur le 2026-12-28, après un premier rapport trop large. Forme : [[standard-standard]]. Sommaire : [[Conventions]]. %%

## Objectif
Lancer une recherche dont l'utilisateur se servira, parce que la question est la sienne et qu'elle est étroite.

## Étapes
1. **Partir de ce qui existe** : chercher dans tout le dépôt (`docs/`, `docs/resources/`, `MAIN.md`, recherches passées) ce qu'on sait déjà. Raison : l'utilisateur a souvent déjà nommé le vrai problème.
2. **Reformuler l'objectif** en un brief d'une page :
   - **Scène** : un fait observé qui montre le problème.
   - **Question** : une phrase, qui finit par un point d'interrogation.
   - **Usage** : apprendre (une carte) ou décider (une recommandation), et quelle décision.
   - **Alternatives** à comparer, par familles, et **critères** fixés d'avance.
   - **Praticiens** : qui l'a fait, avec quel résultat ; qui fait pareil ou mieux.
   - **Autonomie** : ce que l'utilisateur maîtrise déjà du sujet, ce que Claude peut établir seul, ce qui demande l'utilisateur.
   - **Temps** : celui de la recherche et celui de la lecture.
   - **Enjeux de l'area** : ce que l'utilisateur comprendra mieux de son area, même si rien ne change.
   - **Hors périmètre** : ce qu'on n'essaie pas de résoudre.
3. **Passer le brief au grill** (skill `grilling`) : répondre soi-même à ce que le dépôt établit, avec le renvoi ; ne poser à l'utilisateur que les choix qui restent.
4. **Passer le brief au validateur** (skill `validation`) : avis en tête du brief. « À préciser » ou « attention » : le régler avec l'utilisateur avant de lancer.
5. **Lancer après l'accord** de l'utilisateur sur le brief.
6. **Vérifier** à la source chaque chiffre et chaque nom qui porte une conclusion ; retirer ou signaler le reste.
7. **Rendre** : titre en question, réponse en bref, carte des alternatives, retours d'expérience, incohérences, pistes. Une piste au plus est proposée comme essai.
8. **Relire** avec `content-review` avant de montrer.

## Points clés
- **Sinon, ne rien proposer** : sans alternatives, sans praticiens ou sans décision, ce n'est pas un deep research. Raison : un rapport non exploité est une note de plus.
- **Creuser sans tout résoudre** : les incohérences entre sources valent autant que les réponses. Raison : elles indiquent où apprendre.
- **Preuves classées** : retour d'expérience daté, mesure, discours d'éditeur ou d'auteur sur son propre outil. Raison : un README décrit une intention, pas un résultat.

## À quoi ressemble « bon »
L'utilisateur lit le brief en deux minutes et dit « c'est ma question ». Il lit la réponse en bref et sait quoi essayer, ou quoi laisser tomber.
