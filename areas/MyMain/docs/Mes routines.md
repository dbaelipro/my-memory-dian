---
type: doc
area: "[[areas/MyMain/Readme|MyMain]]"
updated: 2026-12-28
---
# Mes routines

%% Modèle à adapter. Ici, la **forme** de vos routines ; le **câblage** est dans le moteur (skill `personal-monitoring`, prompts `veille-quotidienne` et `revue-hebdomadaire`), qui lit ce fichier par la ligne « Routines » de [[settings]]. Toutes les routines se déroulent dans la Home de MyMain (le projet Claude MyMain), dans un fil fixe : une tâche planifiée écrit toujours dans la même conversation. %%

## Les routines d'exemple
| Routine | Quand | Ce qu'elle fait | Prompt (dans le moteur) |
|---|---|---|---|
| Veille quotidienne | chaque matin, 7 h 42 | cherche ce qui sert vos projets en cours, garde le compte rendu dans `VEILLE.md`, propose au plus quelques sujets | `_memory_engine/skills/personal-monitoring/prompts/veille-quotidienne.md` |
| Rangement quotidien | chaque matin, 8 h 00 | range les sources en attente de la veille, de l'Inbox et des messages de `MAIN.md`, ne vous laisse que les décisions | à écrire à l'installation, d'après le skill `second-brain` |
| Revue hebdomadaire | samedi, 8 h 12 | prépare `REVUE.md` (préparation seule) ; la cérémonie se fait avec vous dans Main, avec `/memory-engine revue` | `_memory_engine/skills/memory-engine/prompts/revue-hebdomadaire.md` |

## Mettre en place une routine
1. Dans le projet Claude **MyMain**, ouvrez la conversation qui sera la Home (un seul fil par routine ou par groupe de routines).
2. Créez une **tâche planifiée** liée à ce fil, à l'heure voulue. Son texte est court : récupérer `main` du dépôt mémoire, puis lire et suivre le prompt du dépôt (colonne de droite). Le prompt vit dans le dépôt : vous le changez par un commit, sans toucher à la tâche.
3. Ne créez jamais une tâche qui ouvre un nouveau fil à chaque passage : le compte rendu doit s'accumuler dans le même fil.
4. Pour arrêter une routine, désactivez la tâche ; ne la supprimez pas, car la supprimer efface son fil.

## Exemple de texte d'une tâche (veille)
> Veille quotidienne de 7 h 42, dans ce fil. Réponds en français. Dans le dépôt `<votre-compte>/<votre-memoire>` (clone-le s'il manque), fais `git pull --ff-only origin main`, puis lis et suis à la lettre `_memory_engine/skills/personal-monitoring/prompts/veille-quotidienne.md`. Si le dépôt est inaccessible, n'écris rien et dis ce qui a échoué.

## Alerte projets actifs (exemple)
Après la veille : si `python3 _memory_engine/bin/sessions.py` signale plus de 5 projets actifs sur tout le brain, le dire en une ligne avec la liste, sans rien décider.

## Exercice du jour (facultatif)
Un petit geste d'apprentissage ajouté à la veille : redire une source avec vos mots, à côté d'une idée à vous.
- **Choisir** : une idée à vous (une phrase écrite ou dite dans vos areas) et une source gardée dans `docs/resources/` qui n'a pas encore de résumé de votre main, qui l'éclaire, la contredit ou en montre l'absence. Aucune ne convient : pas d'exercice ce jour-là.
- **Demander**, en six lignes au plus : votre idée en une phrase, la source (titre, lien, deux phrases, une citation courte), puis la question : « En une phrase, avec tes mots : qu'est-ce qu'elle change ou ajoute à ton idée ? » « Rien » est une réponse valable.
- **Ne pas souffler** : le moteur n'écrit pas la phrase à votre place ; si elle dit seulement que la source vous plaît, il relance une fois.
- **Garder** votre phrase telle quelle, en section « Résumé » de la note de la source, avec un lien vers votre idée.
- **Le samedi** : relire les phrases de la semaine, puis une seule question : « Laquelle a changé une de tes idées ? »
