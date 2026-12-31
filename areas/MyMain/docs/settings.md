---
type: doc
area: "[[areas/MyMain/Readme|MyMain]]"
updated: 2026-12-28
verified: 2026-12-28
---
# Settings (everything the engine knows about its user)

%% Tout ce que le moteur doit savoir de son utilisateur, au même endroit. À l'installation, remplacez ces valeurs ; le reste du moteur reste générique et se met à jour sans adaptation. Ce fichier vit dans votre area MyMain (depuis la 6.1) : le moteur ne contient plus rien de personnel. Pointé par [[Conventions]], les skills et `MAIN.md`. %%

- **Owner** : vous (« l'utilisateur » des standards, la personne qui valide chaque phase). Le moteur ne vous nomme jamais.
- **Memory repository** : `<votre-compte>/<votre-memoire>` (les skills le citent une fois, à leur étape d'accès au dépôt, car ils en ont besoin avant de pouvoir lire ce fichier).
- **Language** : français (fiches, documents, réponses) ; l'arborescence et les noms de champs restent en anglais.
- **Validator** : vos principes, fichier `areas/MyMain/docs/Validateur MyMain.md` ; le skill `validation` le lit, et chaque area peut le compléter dans la section Cadrage de son Readme.
- **Routines** : fichier `areas/MyMain/docs/Mes routines.md` (la forme de vos routines et de l'exercice du jour) ; lu par la veille quotidienne et par la revue hebdomadaire.
- **Skills** : `memory-engine`, `second-brain`, `validation` ; option : `content-review` (relecture) ; veille : prompt `veille-quotidienne` du skill `memory-engine`, lu dans le dépôt ; agent `collect-sources` (option).
- **Scheduled tasks** (options) : revue hebdomadaire le samedi à 8 h (préparation seule, cérémonie dans Main avec `/memory-engine revue`) ; veille quotidienne le matin.
- **Dossier de favoris** (collecte des pages web, option) : `<votre-memoire>`, un dossier que vous créez dans Chrome, du même nom que votre liste de lecture YouTube ; seul ce dossier est lu.
- **Own practice** : les Gap analysis de [[standard-gtd-practice]] et [[standard-second-brain-practice]] (vierges dans le modèle), les problèmes favoris de chaque Readme d'area.
