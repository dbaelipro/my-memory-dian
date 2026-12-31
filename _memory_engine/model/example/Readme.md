---
type: area
home: https://claude.ai/code/project/chan_<id>
language: fr
updated: 2026-11-15
---
# Jardin

%% Fiche area en trois parties : 1. État de l'art (lu au lancement d'un projet) ; 2. Manques et idées (pour choisir un incrément) ; 3. Bon à savoir (le minimum à ne pas ignorer). Cette forme est un prérequis du closing. Ce modèle est une area d'exemple (Jardin) : remplace ses noms et ses textes. Exemple réel : le Readme de MyMemoryEngine. %%

## Cadrage
%% Facultatif : instructions de comportement pour Claude dans tout projet de cette area, appliquées avant le reste ; copie des instructions du projet Claude. Retirée si le projet Claude n'en a pas. %%
> Par exemple : poser des questions plutôt que livrer des réponses, signaler les angles morts.

### Principes
%% Les principes propres à cette area, lus par le skill de validation en plus de ceux de l'utilisateur (MyMain). Un par ligne : le principe avec les mots datés de l'utilisateur, ce qui l'écarte, la question à poser ; sans ses mots, il sert au validateur mais ne rend pas l'area prête. En cas de contradiction l'area l'emporte sur son sujet. %%
- **Un potager qui se récolte** : « Je ne plante que ce qu'on mangera. » (dit le 2026-11-01) ; écart : planter pour planter ; question : qui mangera cette récolte ?

## 1. État de l'art
%% Raison d'être et standard à tenir : les mots de l'utilisateur, entre guillemets et datés, jamais une phrase de Claude ; vérifiés à chaque closing. Un texte déjà écrit qu'il juge suffisant compte aussi : ajouter `(jugé suffisant le AAAA-MM-JJ)`. Tant qu'il n'a ni dit ni jugé suffisante la raison d'être : `à préciser (noté le AAAA-MM-JJ)`, et pas de page pour l'area (standard-area-launch). Ce qui est déjà fait se calcule depuis les fiches closes ; s'il n'y en a aucune, une ligne `**Déjà fait** : « … » (dit le AAAA-MM-JJ)` ici. %%
**Raison d'être** : « Un potager qui nourrit la maison toute l'année, sans y passer tous mes week-ends. » (dit le 2026-11-01)

**Standard à tenir** : « Un légume du jardin à table chaque semaine, et deux heures de travail par semaine au plus. » (dit le 2026-11-01)

%% Dépendances, facultatif : les areas dont celle-ci a besoin et ce qu'elles apportent, écrites ici seulement (standard-repository-structure). Dans une vraie area, le nom est un lien vers son Readme. %%
**Dépendances** : Cuisine (ce qu'on mangera, donc ce qu'on plante).

**Situation** : le potager pilote de 2026 a donné des tomates mais peu de carottes ; le sol de la grande parcelle reste à préparer avant le printemps.

Apprentissages de [[00-PotagerPilote]] (2026-09-30) :
1. **Un sol non préparé coûte une saison** (principal) : les carottes ont fourché dans un sol tassé ; accepté, il motive le projet en cours.
- Remarques annexes : noter chaque semis le jour même, sinon le calendrier se perd.

**Projets**

| Projet | Phase | Prochaine action | Maj |
|---|---|---|---|
| [[01-PreparerLeSol]] | organizing | Rédiger le plan de préparation en trois parties | 2026-11-14 |
| [[02-PlanifierLesSemis]] | brainstorming | Lister les trois calendriers de semis possibles | 2026-11-10 |
| [[03-FaireLeCompost]] | brainstorming | — | 2026-11-02 |
| [[00-PotagerPilote]] | monitoring | — | 2026-09-30 |

**Next** : planifier les semis, une fois le sol prêt.

## 2. Manques et idées
**Manques** (laissés ouverts ; sévérité : haute, moyenne, basse)

| Manque | Sévérité |
|---|---|
| Pas de point d'eau près de la parcelle | Moyenne |

**Idées** (difficulté : faible, moyenne, forte ; incrément au format PDCA : Plan → Do → Check → Act)

| Idée | Difficulté | Incrément PDCA |
|---|---|---|
| Récupérer l'eau de pluie du garage | Faible | Choisir une cuve → la poser → vérifier le niveau après une pluie → décider d'en ajouter une |

## 3. Bon à savoir
**Pratique de l'area** : un standard dans `docs/standards/` (voir [[standard-gtd-practice]] et [[standard-second-brain-practice]]) ; à citer ici.

- Pas de traitement chimique sur la parcelle.
- Document clé : [[Plan de préparation du sol]].
- Sources : fiches de `docs/resources/`.

## Messages
%% Une ligne par message reçu, `- AAAA-MM-JJ — de X/Y : message`, retiré une fois traité ; section retirée quand elle est vide. %%
- 2026-01-01 — de Main : la parcelle est bêchée jusqu'à la clôture nord, pense à l'indiquer dans le plan.
