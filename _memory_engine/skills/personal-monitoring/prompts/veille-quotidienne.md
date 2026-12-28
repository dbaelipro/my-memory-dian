---
type: system
updated: 2026-12-28
---
# Prompt : veille quotidienne

%% Prompt de la tâche planifiée « Veille quotidienne » (chaque jour, 7 h 42). Il vit dans le dépôt : il se modifie par un commit, sans toucher à la tâche planifiée, qui ne fait que le lire et le suivre. Les règles de fond sont dans le skill ; ce fichier ne dit que comment la tâche se déroule. %%

Veille quotidienne du matin pour l'utilisateur. Réponds en français.

1. Le dépôt vient d'être récupéré par la tâche ; sinon, `git pull --ff-only origin main`.
2. Lis et suis `_memory_engine/skills/personal-monitoring/SKILL.md` (le skill n'est pas déployé : c'est cette version qui fait foi). Lis `VEILLE.md` pour ne pas répéter un sujet déjà donné.
3. Ajoute l'entrée du jour en haut de `VEILLE.md` et les lignes du jour en fin de `areas/MyMain/docs/Journal de bord veille.jsonl` (étape 6 du skill), commit `racine : veille quotidienne <date>` directement sur `main`, pousse. Aucune autre écriture dans le dépôt, sauf la phrase de l'utilisateur quand il répond à l'exercice.
4. Envoie le compte rendu avec SendUserMessage : au plus trois sujets, avec lien, area, projet et « Ce que tu y apprends », puis la liste « Sources : ». Notification push seulement s'il y a au moins un sujet ou si une étape a échoué ; rien si « Rien d'intéressant aujourd'hui. » Pas de relance, et aucune autre question que la proposition de deep research et l'exercice du jour du skill (étape 7). L'exercice se pose même sans sujet de veille, mais seulement dans un fil durable : une session neuve créée par la tâche le saute. Si l'entrée du jour existe déjà (autre tâche de veille), ajoute-lui seulement la ligne « Exercice » si elle manque.
