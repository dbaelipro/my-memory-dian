# « Ne sommes-nous pas en train de réinventer la roue ? » Interview par le moteur de mon second brain
v1.0 - 2026-12-27 - Dimitri BAELI & Claude

*Pendant six semaines, j'ai construit avec Claude un harness personnel : une mémoire en fichiers Markdown, versionnée dans Git, qui garde le contexte de chacun de mes projets d'une conversation à l'autre. Pour en parler, j'ai laissé ce moteur m'interviewer, une question à la fois, en mode « grill-me », sur la trame des épisodes du podcast Artisan Développeur auxquels j'ai participé.*

## Présente-toi en une minute.
Je suis Head of Engineering chez BackMarket depuis quatre ans, en charge de la construction technique de BackMarket for Business en France et aux États-Unis. Je suis passionné d'organisation des équipes de développement, de Lean et des problématiques des CTO. Je suis aussi cofondateur de FlowCon et de Tech Rocks.

## Qu'as-tu construit ces six dernières semaines, et pourquoi maintenant ?
Au départ, ce système a une vocation simple : tester la capacité de Claude à m'aider à rester focus sur mes projets personnels. Avec en tête l'idée que je pourrais un jour le mettre en place à l'échelle d'une équipe de développement : rester focus sur les projets en cours, et commencer par finir, seul mais aussi en équipe.

## Demander à Claude, l'outil qui nous disperse le plus, de t'aider à rester focus, ce n'est pas contradictoire ?
Un peu d'esprit contradictoire ne fait pas de mal : demander à un expert de la dispersion de m'aider à rester focus, ça m'assure au moins d'avoir exploré toutes les pistes !

Plus sérieusement, l'interaction texte et voix avec Claude me donne enfin l'espoir de passer d'un mode « prise de notes qui se perdent » à un mode « conversation qui se structure au fil du temps ». Je construis un assistant qui écrit dans Git le résumé de l'avancement de chacune des conversations en cours. C'est ce que je fais de tête, mais sans pouvoir le partager. L'espoir, c'est de laisser libre cours à ma capacité d'avoir des conversations sur des sujets précis, avec un but précis à chaque fois.

## Le partager avec qui ? Et pourquoi dans Git plutôt que dans un outil de notes ?
À ce stade, je ne le partage qu'avec des agents, Claude ou OpenCode, et avec moi-même dans le temps. Si un jour c'est l'équipe, il faudra peut-être faire évoluer l'outillage vers une base de données, mais c'est trop tôt pour décider. Pourquoi Git plutôt qu'un outil de notes ? L'idée est d'être agnostique sur le support, et de pouvoir relire l'ensemble des notes comme une prise de notes manuelle. J'ai un assistant, que ce soit Claude, OpenCode, ou moi-même si j'ai envie d'écrire quelque part. Nous avons un endroit partagé, historisé, sur lequel je sais que je peux revenir, y compris dans l'historique.

## Raconte une session type : tu as vingt minutes pour un projet perso.
Dans la méthode GTD, tout repose sur le contexte par domaine et les techniques pour avoir un contexte déjà préparé. Au moment où j'ouvre un projet dans un domaine, ça doit me revenir en tête facilement : pourquoi je le fais, comment il est cadré. Pour être directement sur des rails, efficace.

Que ce soit la ruche ou la préparation d'un article d'astronomie, comme j'applique GTD, j'ai une note de la prochaine action à faire. J'ouvre le projet, je la connais déjà, ou Claude me la demande. C'est vraiment incrémental : je réponds à ses questions, je donne mon avis, et le projet avance.

Ce que j'aime bien : si quelque chose se passe mal, je peux noter une amélioration pour le moteur. Mais c'est Claude qui prend la note et la range dans le moteur, sans interrompre mon fil de pensée ni mon travail sur le projet. Je reste donc beaucoup plus focus pendant ces vingt minutes. Ça n'arrive pas à chaque fois, mais l'idée est là : une approche centrée sur la prochaine étape, qui définit la suite, et une session riche en livrables.

## « Ça n'arrive pas à chaque fois » : raconte une session qui a déraillé.
Aujourd'hui, les sessions déraillent presque toutes sur le même sujet : l'amélioration du moteur lui-même. Je passe beaucoup (trop) de temps sur le moteur, plus que sur mes projets. Je me suis peut-être ajouté un projet de plus pour gérer mes projets, ce qui est plutôt drôle.

Sinon, c'est surtout de l'interruption : passer d'un sujet à l'autre, parce qu'il commence à y en avoir pas mal en cours. Je n'ai pas encore réussi à limiter mon nombre de projets, malgré mes efforts, mais je peux au moins les compter. C'est déjà un progrès énorme : de la clarté. Et j'ai aussi le droit de contourner un peu les règles de temps en temps, sinon ce n'est pas drôle.

Au moins je sais que j'investis du temps utile, car chaque amélioration du moteur part d'une problématique d'utilisation rencontrée, pas d'une idée en l'air.

## Ta dernière revue compte 24 projets ouverts, dont 7 actifs, et environ 40 % des commits sont de l'outillage. Que dirais-tu à un tech lead qui te montrerait ça ?
Ça montre que je travaille l'outillage pour accélérer l'ensemble : au final, chaque action des projets prend probablement de moins en moins de temps, et les projets sont plus efficaces. Ça ne se mesure pas avec ces chiffres-là (nombre de projets, en cours). Mais investir 30 à 40 % dans l'outillage, ce n'est pas si surprenant, tant que l'ensemble progresse. Et en plus, ça m'amuse.

## Alors avec quoi mesurerais-tu l'efficacité de cet outillage ?
Une bonne façon de faire serait de refaire une tâche d'il y a trois mois avec le nouveau moteur, et de comparer. Ce serait une démonstration formelle de l'amélioration, qu'on pourrait aussi mettre dans des tests.

Mais c'est un outillage personnel. Ce que je mesure, c'est plutôt mon plaisir à l'utiliser, et le fait que les sessions se passent bien. On peut le mesurer comme Claude le fait dans nos conversations : est-ce que je suis satisfait ? Est-ce que ça s'est bien passé ? Le nombre de fois où ça se passe bien doit augmenter. La satisfaction client, tout simplement.

## C'est quoi, un harness personnel ?
C'est la gestion du contexte et de l'information. La question est : comment je passe à un agent ce qui est dans ma tête, les points importants de mes priorités ? C'est le partage de contexte avec un agent, pour qu'il se comporte de façon acceptable et que je n'aie pas à tout lui réexpliquer quand je lui demande quelque chose.

Un exemple : en préparant cette interview, tu as retrouvé mes anciens épisodes d'Artisan Développeur. Tu avais cette information, je n'ai pas eu besoin de te la répéter, et elle enrichit ta façon d'interagir avec moi.

## Tu avais la possibilité d'utiliser Obsidian, la mémoire intégrée de Claude ou une base de données. Pourquoi un dépôt Git de fichiers Markdown, sans serveur ?
Justement parce que j'utilisais Obsidian, beaucoup pour capturer des notes, mais très peu pour les relire. Un contenu structuré et riche était présent, mais je le réutilisais rarement pour faire avancer mes sujets. Je n'ai d'ailleurs toujours pas gagné la bataille de la réutilisation, mais j'avance mieux, avec une liste claire des sujets en cours, et de ceux que je n'ouvre pas. Par exemple, la rédaction de cet article est la finition de la création de la démo publique, avant de passer à une nouvelle architecture du moteur : jamais les deux à la fois.

Je voulais passer à un mode vraiment vocal et conversationnel, avec Claude ou un autre moteur. La structure du dépôt vient d'Obsidian.

C'est une architecture de documents très simple, posée au-dessus d'une conversation Claude. Elle est très structurée autour de Claude, mais la base minimum ne l'est pas : la source de vérité, c'est GitHub. Claude facilite, il n'est pas indispensable, et OpenCode ou d'autres harness peuvent aussi être utilisés. La question de départ était : comment relier le plus simplement possible Claude et une architecture Obsidian ? L'intégration GitHub de Claude fait des merveilles.

## Et qu'est-ce que ce choix te coûte ?
Au quotidien, tout se passe très bien. Claude gère GitHub sans que j'aie rien à faire, et plusieurs sessions dans le même dépôt ne posent pas de problème. Il y a l'abonnement Claude, évidemment. L'utilisation du moteur devrait tenir dans le forfait à 20 euros ; c'est sa conception qui m'a fait passer, avec plaisir, au forfait à 90 euros. C'est un surcoût, mais je pense que les bénéfices vont bien au-delà.

Le vrai prix, c'est le temps passé à construire mon propre moteur. Mais c'est aussi ce qui me permet d'apprendre à maîtriser cette technologie.

## Et la confidentialité ? Tes notes passent par le cloud.
J'ai deux cerveaux, pour bien séparer le pro du perso. L'usage personnel, c'est Claude et un GitHub privé, sur des comptes à mon nom. L'usage professionnel est sur OpenCode et le GitHub de l'entreprise, sans aucune donnée partagée avec mes comptes personnels. Dans le cerveau perso, je raconte ma carrière, pas les projets de mon employeur. Et une règle vaut dans les deux : ni secrets (mots de passe, clés, jetons), ni données internes d'un employeur ou d'un client, ni données personnelles de tiers n'entrent dans la mémoire.

## Quelle règle de GTD ou de Building a Second Brain a le plus changé ta façon de travailler ?
C'est plutôt une redécouverte de ces méthodes. GTD d'abord, pour sa notion de contexte, qui s'adapte extrêmement bien aux intelligences artificielles : c'est une méthode qui construit les projets, les areas et la prochaine action sur le contexte. C'est rassurant de travailler dans le cadre d'une méthode qui a fait ses preuves : je ne réinvente pas la roue.

Au départ, pourtant, le moteur n'avait rien à voir avec GTD ou Second Brain : c'étaient mes prises de notes Obsidian. Un jour, j'ai demandé à Claude : « Ne sommes-nous pas en train de réinventer la roue ? » Nous, parce que nous étions fautifs tous les deux. Il m'a répondu oui. À partir de là, j'ai décidé de coller le plus possible aux méthodes, et j'ai redécouvert que j'appliquais déjà GTD, inconsciemment. Aujourd'hui, je l'applique plus à la lettre, parce que je dois l'expliquer à mon agent. Et je découvre Second Brain. GTD appliqué, Second Brain en découverte, et tout le Lean management qui attend derrière pour récolter les fruits de ces deux structures.

## Qu'apporterait le Lean que ces deux méthodes n'apportent pas ?
Ça reste à découvrir, et ce vide me dérange un peu, mais je l'assume : c'est la marque d'un travail incrémental. Le Lean attendra.

## Raconte le moment où tu t'es dit : « ça marche vraiment ».
Il n'y a pas eu de moment révélateur : c'est venu progressivement, chaque étape a apporté son fruit. Je suis parti d'une structure Obsidian déjà en place, qui capturait bien mes informations, et j'ai pu reconstruire mes projets à partir de toutes mes notes.

Je sais que ça marche parce que je ne change ni d'outil ni de méthode : je les améliore, et je m'en sers en permanence. Le moment le plus marquant reste celui où j'ai arrêté de réinventer la roue pour appliquer les méthodes.

## Depuis le début de cette interview, as-tu changé d'avis sur un point ?
Peut-être sur le Lean. Je pensais savoir ce qu'il allait m'apporter, mais j'ai plutôt envie de le laisser émerger. GTD et Second Brain sont arrivés assez naturellement. Le Lean est bien ancré chez moi : il n'y a pas d'apprentissage à faire, il faut le faire ressortir. Je vais le laisser venir dans le système, probablement encore plus fortement dans la version professionnelle, sur OpenCode et le GitHub de l'entreprise, que je construis d'abord pour moi, chez BackMarket, et qui pourrait s'étendre à mon équipe, BackMarket for Business : c'est un vrai besoin, pas seulement un exercice.

## Le mot de la fin, pour un CTO qui hésite à essayer ce week-end ?
Construis le tien. Je n'ai pas pour but d'en faire un produit ou un moteur pour les autres : j'apprends en faisant, et je partage l'expérience pour donner envie, avec quelques apprentissages. Le mien n'est pas fait pour être utilisé tel quel, mais l'exercice en vaut la chandelle. Jette-toi à l'eau : essaie le modèle public pour l'exercice, puis construis le tien, et on en parle.

## Pour essayer
Le modèle public est sur GitHub : [github.com/dbaelipro/my-memory-dian](https://github.com/dbaelipro/my-memory-dian) (licence Apache 2.0). Créez un dépôt privé vide, installez-y l'application GitHub de Claude, ouvrez une session Claude Code nommée Main et collez cette seule ligne :

**Clone https://github.com/dbaelipro/my-memory-dian à côté et suis son INSTALL.md.**

Le README explique les cinq principes du système et les méthodes qui l'ont inspiré : Getting Things Done, Building a Second Brain, le Lean et les pratiques du génie logiciel.
