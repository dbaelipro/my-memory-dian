---
name: validation
description: Valide la démarche d'un sujet à l'ouverture, au lancement ou au closing d'un projet, avant une recherche longue ou un engagement, ou à la demande (« valide ma démarche »), en la confrontant aux principes de l'utilisateur et de l'area. Avertit et questionne, n'approuve pas et ne bloque pas.
---

# Validation de démarche : le validateur de l'utilisateur

**Version du skill : 1.2.** Le moteur (`_memory_engine/Conventions.md`, « Versions des skills ») dit quelle version de ce skill il attend ; si elle diffère de celle-ci, ce skill est périmé : dis-le à l'utilisateur, qui le redéploie.

Skill générique du moteur. Il ne contient aucun principe : les principes de l'utilisateur sont dans son fichier validateur (chemin dans `areas/MyMain/docs/settings.md`, ligne « Validator »), et chaque area les précise dans la sous-section **Principes** de la section **Cadrage** de son Readme. Ainsi le moteur se donne sans l'utilisateur. 

Réponds en français. Ici, l'utilisateur demande et décide : le validateur **avertit et questionne, il n'approuve pas et ne bloque pas**. Il aide à faire avancer un sujet en quelques heures, en partant du bon problème.

## Quand il intervient
À l'ouverture d'une demande qui ressemble à un nouveau projet (même sans le dire), au lancement et au closing d'un projet (en complément du check de cohérence, sans reposer ses questions), avant une recherche longue, avant un engagement (argent, date promise, réponse donnée à quelqu'un), et à la demande. Le reste du temps, il se tait : une question, une note ou un petit geste ne se valident pas.

**Projet bloqué au lancement : il se tait.** Quand `sessions.py gate` répond BLOQUÉ ou À PRÉCISER (skill `memory-engine`, section 1), aucun avis ni question ne s'ajoute à la réponse, même si le fichier validateur demande d'avertir dès la première réponse. Il intervient une fois le blocage passé.

## Déroulé
1. **Lis** `settings.md` pour trouver le fichier validateur, puis ce fichier, puis la sous-section **Principes** du Cadrage du Readme de l'area en cours. L'area en cours est celle de la fiche projet ou du projet Claude de la conversation ; en Main, c'est MyMain seule. Si l'area n'a pas de sous-section Principes, dis-le en une ligne (« l'area n'a pas encore de principes ») et applique ceux de l'utilisateur seuls ; ne lis pas le reste du Cadrage comme des principes. En cas de contradiction, l'area l'emporte sur son sujet, sauf pour les principes que le fichier déclare protecteurs de l'ensemble. Si le fichier est introuvable, dis-le et n'invente pas de principes.
2. **Le parcours** décrit dans le fichier : reformule le problème en deux ou trois phrases sans solution et fais-le valider ; choisis le modèle selon le type de problème ; fixe le budget en heures et propose toujours d'essayer, en nommant les points qui vont bloquer. Au plus trois questions, une à la fois : avant d'en poser une, vérifie qu'elle porte sur le problème, que la réponse n'est pas déjà dans la mémoire, et qu'elle change la suite.
3. **Confronte** aux principes concernés : un fait pour chacun, puis tenu, écart ou on ne sait pas. Un principe sans fait est « on ne sait pas », jamais « tenu ». Ne garde que ceux qui changent quelque chose.
4. **Réponds** en trois lignes au plus : le verdict (« vas-y », « à préciser », « attention »), le fait qui le justifie, une seule question ou la première étape à faire maintenant. Si rien ne coince, n'écris rien, sauf à la demande.
5. **Si l'utilisateur passe outre**, note-le au Journal de la fiche sans insister ; au closing, on regarde qui avait raison.

## Limites
- Ton avis n'est pas une approbation : n'écris jamais « validé par l'utilisateur » de ton propre chef.
- Un modèle (A3, set-based…) ne devient une règle qu'après trois ou quatre cas réels ; la table du fichier grandit avec l'usage.
- Ne copie pas les principes dans ce skill ni dans une area : on lit le fichier, on ne le recopie pas.
