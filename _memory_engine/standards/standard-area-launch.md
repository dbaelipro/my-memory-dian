---
type: standard
owner: user
method: gtd
revision: 3
updated: 2026-12-29
---
# Standard : savoir si une area est prête

%% Né de l'échec d'un essai : des pages d'area écrites sans que l'utilisateur ait dit pourquoi l'area compte. Forme : [[standard-standard]]. Sommaire : [[Conventions]]. Règle fondée sur des avis d'auteurs, pas sur une mesure : à éprouver à l'usage. %%

## Objectif
Qu'aucune page d'area ne repose sur une raison inventée : l'utilisateur dit pourquoi, ou juge suffisant ce qui est écrit ; Claude cite, l'area démarre et s'affine au fil du temps.

## Étapes
1. **Lire l'état** : `sessions.py gate "<Area>/"` (barre finale, n'écrit rien). Il se calcule, il ne se tient pas à la main :
   - **idée** : pas encore de Readme ; une ligne d'idée, puis un projet de MyMain ;
   - **à préciser** : sa raison d'être manque, ou l'utilisateur ne l'a ni dite ni jugée suffisante ;
   - **prête** : sa raison d'être est dite ou jugée suffisante, le reste s'affine ;
   - **active** : prête, avec un projet actif ou une activité au long cours ;
   - **en veille** : sa raison d'être est écrite, rien n'y est en cours, et `MAIN.md` la range dans « Areas en sommeil ».
2. **Vérifier la raison d'être** (partie 1), la seule chose nécessaire. Deux formes comptent : ses mots, `« … » (dit le AAAA-MM-JJ)` ; ou un texte déjà écrit qu'il a jugé suffisant, `… (jugé suffisant le AAAA-MM-JJ)`.
3. **Laisser le reste s'affiner** : `gate` signale ce qui manque, « sans bloquer », et Claude n'en fait pas une question :
   - **Standard à tenir** (partie 1), sous l'une des deux mêmes formes ;
   - **Principes** (Cadrage) : au moins un, avec ses mots datés : `- **Titre** : « … » (dit le AAAA-MM-JJ) ; écart : … ; question : …` ;
   - **Déjà fait** : `gate` donne la suite des projets clos (terminés ou arrêtés), calculée depuis les fiches. Aucune fiche close : une ligne `**Déjà fait** : « … » (dit le AAAA-MM-JJ)` en partie 1 ;
   - **Idées** (partie 2) : au moins une pour la suite.
4. **Prête ou active** : une page est permise. Elle cite les mots datés de l'utilisateur, avec leur date, et ne présente pas comme sien un principe sans date. Un champ encore vide se dit (« tes notes ne le disent pas »).
5. **À préciser** : ni page ni artefact. À la place, une ligne datée à la place de la raison d'être, si elle est vide : `à préciser (noté le AAAA-MM-JJ)`.
6. **Poser une seule question**, celle que donne `gate`, quand une page est demandée ou quand l'area se crée : si un texte existe, « est-ce suffisant pour démarrer ? » ; sinon, pourquoi l'area compte. « Je ne sais pas encore » est une réponse.
7. **Écrire la réponse** : ses mots, mot pour mot et datés ; ou, s'il dit que le texte suffit, la seule mention `(jugé suffisant le AAAA-MM-JJ)` à la fin de la ligne, texte inchangé. Sans réponse, ou « je ne sais pas encore » : `à préciser (question posée le AAAA-MM-JJ : « … »)`. Claude ne la repose plus ; l'utilisateur y revient quand il veut.

## Points clés
- **Claude ne rédige jamais le pourquoi ni les principes**, même en proposition à valider. Raison : on finit par endosser une phrase toute faite.
- **« C'est suffisant » suffit** pour une phrase déjà écrite : l'utilisateur n'a pas à la redire (sa décision, 2026-12-29 : « ok pour démarrer une area. Elle s'affinera au fil du temps »). Raison : une area s'éclaire en travaillant, pas avant.
- **Seul l'utilisateur juge suffisant** : Claude n'ajoute jamais cette mention de lui-même, et une page ne met pas un tel texte entre guillemets comme si c'étaient ses mots. Raison : l'accord porte sur le texte, pas sur son auteur.
- **Les principes donnent de la profondeur à l'area** : ce qu'il ne veut pas y trahir, pas un résumé du Readme. Raison : sans eux, une page ne dit que des faits.
- **« À préciser » n'est pas « en veille »** : pas commencé d'un côté, en pause de l'autre. Raison : la suite n'est pas la même, une question ou une date de revue.
- **La règle porte sur les pages qui présentent une area.** Elle ne bloque ni un projet, ni ses livrables, ni une vue d'ensemble déjà en service. Raison : on peut travailler avant de savoir dire pourquoi.
- **Un ancien texte sans guillemets, ni date, ni accord reste en place**, sans compter comme prêt. Raison : on ne sait plus qui l'a écrit.

## À quoi ressemble « bon »
Une area dont la raison d'être est écrite : une question, un « c'est suffisant », et elle démarre. Le Readme du modèle (`model/example/`) montre une area prête.

## Cas
- Définition d'une area : [[standard-repository-structure]]. Projets : [[standard-project-lifecycle]].
