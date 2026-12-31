---
type: standard
owner: user
method: second-brain
revision: 4
updated: 2026-12-27
---
# Standard : écrire et ranger les documents d'une area

%% Extrait des Conventions (v6.0.17). Forme : [[standard-standard]]. Sommaire : [[Conventions]]. Sources : [[Source filing method]]. %%

## Objectif
Que tout ce que l'area sait soit retrouvable, sans doublon, lisible par l'utilisateur, par Claude et par un futur site statique.

## Étapes
1. **Écrire dans `docs/` sans validation de phase** dès que la fiche existe, puis commiter et signaler en une ligne. Raison : `docs/` est la mémoire de l'area.
2. **Jamais de doublon** : enrichir le document existant ; lier chaque document produit depuis la section **Documents** de la fiche.
3. **Frontmatter** d'un document de Claude : `type: doc`, `area`, `updated`, `verified` pour les faits qui vieillissent, `tags` facultatif ; `type: activity` pour une activité au long cours ([[standard-project-lifecycle]]). Les documents bruts restent tels quels. **Provenance** (facultative, pour un document qui énonce des faits) : `source` (lien, fichier de `docs/resources/` ou conversation), `recorded_by` (`user` ou `claude`), `status` (`verified-by-human`, `inferred`, `unverified`, ou `draft` pour une ébauche), `valid_to` (AAAA-MM-JJ, quand un fait cesse d'être vrai) et `supersedes` (note remplacée). Un fait écrit par Claude sans source reste `unverified` et ne se cite pas comme un fait ; les sources brutes ne se modifient jamais ; un fait faux reçoit `valid_to`, on ne l'efface pas. `sessions.py` vérifie les valeurs de `status` et les dates.
4. **Standards et pratiques** dans `docs/standards/` ([[standard-standard]], [[standard-gtd-practice]], [[standard-second-brain-practice]]) : on part d'elles au lieu de réinventer la roue.
5. **Resources** : `docs/resources/`, une fiche par source externe, texte et URL intacts, sans index ni résumé ; un projet qui s'en sert ajoute une couche.
6. **Markdown ouvert** : une note par fichier, métadonnées en frontmatter, liens `[[Nom]]` sans chemin (sauf `[[areas/X/Readme|X]]`), aucune syntaxe propre à un outil.
7. **Jamais de `|` dans une cellule de tableau** : un lien Markdown `[X](areas/X/Readme.md)` ; un `|` de texte s'écrit `\|`. `sessions.py` le vérifie.
8. **Journal de bord d'une area** (sorties, séances, observations répétées) : un fichier JSON Lines `areas/<Area>/docs/Journal de bord <area>.jsonl`, **une entrée par ligne**, ajoutée en fin de fichier, jamais réécrite. Chaque ligne est un objet JSON avec les **champs communs** `Date` (AAAA-MM-JJ), `Type` (nature de l'entrée, propre à l'area) et `Résumé` (texte libre, long si besoin, dans une chaîne JSON), puis les **attributs propres à l'area** (valeur `null` quand inconnue). Exemple : `areas/PersonalTrips/docs/Journal de bord voyages.jsonl`. Le journal se lie depuis la section Documents de la fiche ; la synthèse qu'on en tire va dans un document markdown.
9. **Documents lourds dans le Drive partagé**, même chemin que dans le dépôt, jamais copiés ; liés depuis la section Documents de la fiche ; le Drive ne s'ouvre qu'au besoin.

## Points clés
- **Pas d'inbox pour ce qui passe par Claude** : on range à sa place. Raison : la capture se fait où l'on se trouve.
- **Un dépôt de textes ouverts** : markdown pour les notes, JSON Lines pour les journaux de bord, rien de binaire ni de propre à un outil. Raison : tout reste lisible sans outil et migrable vers un site de lecture.

## À quoi ressemble « bon »
Un seul document par sujet, lié depuis sa fiche ; aucun fichier lourd dans le dépôt ; un journal de bord où chaque ligne est un objet JSON valide avec `Date`, `Type` et `Résumé` ; `sessions.py` ne signale rien.

## Cas
- [[standard-repository-structure]].
