# L125: Coulissement latéral : retard des joueurs sur leur place (diagnostic seul)

**Origine :** porte A (`L121b`, 12/12/2026) et décision du propriétaire du 12/12/2026 (dette n° 2 du tableau des dettes, `docs/agents/portes.md`) : le coulissement est vert à la porte A (« pas de dégradation depuis le `L116` »), mais le sujet n'est pas réglé : sur 5 s, les joueurs suivent **0,25** du déplacement latéral de leur place quand la place en suit **0,39** (sonde de suivi, `L119`, `L121b`). C'est un retard des joueurs sur leur place, pas un défaut de la place.

**What to build :** diagnostic, **mesure seule, aucune modification du moteur**. Mesurer, par rôle et par poste : écart joueur-place pendant les déplacements latéraux du ballon ; vitesse réelle contre allure demandée (loi de retour du `L119`, `return_share`, Work Rate) ; part du retard due à la cible (place avec l'erreur de Positioning, ligne de passe, autre rôle) ; effet du retard sur la couverture du presseur et la compacité autour du ballon.

**Blocked by :** porte A (`L121b`, verte). **Bloque :** tout correctif du coulissement (ticket à créer d'après ce diagnostic).

**Status:** livré (12/12/2026), validé expert + QC

## Estimation

**3 h 10** = travail 2 h 30 (sonde dérivée de `sonde_suivi_place` 60 min, essai de 2 matchs 15, lecture et décomposition 45, rapport 30) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 40 min (100 matchs, PC, sonde de suivi et sonde dérivée).

## Acceptance criteria

- **Classification** : systémique (le retard peut venir de plusieurs couches : loi d'allure, cible, rôle) ; ce ticket est un diagnostic, sans code moteur ; à faire avant `L80`.
- **Critère d'arrêt (sortie)** : cause identifiée (loi d'allure, cible, rôle, autre), chiffres à l'appui, ou « non attribuable » écrit. **Pas de correctif dans ce ticket.**
- [x] Méthode et classes de cause fixées avant la série (essai de 2 matchs documenté)
- [x] 100 matchs, PC : écart joueur-place, vitesse réelle contre allure demandée, part due à la cible, par rôle et par poste
- [x] Effet du retard sur la couverture et la compacité
- [x] Conclusion écrite (cause ou « non attribuable ») et options au propriétaire, sans code

## Comments

- 12/12/2026, **méthode et classes de cause, déclarées avant la série de 100 matchs** (sonde `.scratch/v2-realisme/mesures/L125-decomposition.py`, hors moteur, dérivée de `scripts/sonde_suivi_place.py`) :
  - Fenêtres : 5 s où le ballon se déplace latéralement d'au moins 8 m, et 2 s où il se déplace d'au moins 5 m ; chaque défenseur de champ donne une ligne par fenêtre. Grandeurs : suivi du joueur, de sa place (sans erreur de Positioning) et de sa **cible** (point vers lequel le cerveau l'envoie), chacun en part du déplacement latéral du ballon.
  - Décomposition de l'écart place - joueur = **part cible** (place - cible : la cible ne suit pas la place, erreur de Positioning, ligne de passe, autre rôle) + **part poursuite** (cible - joueur : il ne rejoint pas sa cible).
  - Lignes regroupées par rôle : replacement toute la fenêtre, replacement en partie, autre rôle toute la fenêtre. Puis par rôle dominant et par poste.
  - Classes de la poursuite en replacement toute la fenêtre, dans cet ordre : (1) **loi d'allure** : allure demandée plus lente que la vitesse latérale de la place ; (2) **freinage d'arrivée** : la moitié au moins des relevés dans la distance de freinage de la cible (la place mobile traitée comme fixe) ; (3) **exécution** : le reste, avec le rapport vitesse réelle / demandée et le facteur de direction (course de côté ou à reculons).
  - Effet : compacité locale autour du ballon et couverture du presseur en fin de fenêtre, par tiers du retard moyen de l'équipe.
  - **Règle de conclusion** : sur les fenêtres de 5 s, une couche est **la cause** si elle porte au moins 40 % de l'écart place - joueur (la part cible, les rôles autres que replacement, ou une classe de poursuite rapportée à l'écart total). Si plusieurs couches dépassent 25 % sans qu'aucune n'atteigne 40 %, la conclusion est **multicouche**, avec les couches nommées. Si aucune n'atteint 25 %, elle est **non attribuable**.
  - Essai de 2 matchs (graines d'audit, PC) : la cible suit la place (part cible − 0,011 sur 5 s) ; la poursuite porte l'écart (0,154 sur 0,143). En replacement toute la fenêtre, l'exécution donne 92 % de la poursuite, la loi d'allure 3 % et le freinage 4 %. Vitesse réelle 1,74 m/s contre 2,89 m/s demandée sous la tolérance de Teamwork. Sur 2 s : exécution 73 %, loi d'allure 25 %. Après l'essai, le facteur de direction a été ajouté (aucune autre modification).

- 12/12/2026, **résultat** (PC, 100 matchs, graines d'audit, base `9683cc4`, moteur inchangé ; relevés `.scratch/v2-realisme/mesures/L125-decomp-100.{json,log}`, 3,6 millions de lignes joueur-fenêtre sur 5 s, 3,2 millions sur 2 s ; durée 39 min) :
  - Suivi sur 5 s : joueur 0,249, place 0,391, cible 0,396. Les chiffres de la porte A sont retrouvés (0,25 contre 0,39). Écart place - joueur 0,142 = **part cible − 0,005** + **part poursuite 0,148**. La part cible n'est nulle **qu'en moyenne** : elle compense deux termes opposés (voir plus bas). Sur 2 s : écart 0,238 = cible + 0,004 + poursuite 0,234.
  - Par rôle, sur 5 s : replacement toute la fenêtre 25 % de l'écart ; replacement en partie 74 % (part cible 0,050, part poursuite 0,134) ; autre rôle toute la fenêtre 1 %. Contribution à la part cible (lignes × part du groupe) : replacement complet + 1 % de l'écart, replacement en partie + 20 %, autre rôle toute la fenêtre − 26 %. La somme fait − 4 %. Dans les fenêtres de replacement en partie, la cible ne suit pas la place pour environ 27 % de leur écart (0,050 sur 0,184). Sur 2 s, même compensation : + 20 % contre − 19 %. Par rôle dominant hors replacement complet (part de l'écart total) : marquage 15 %, repli 8 %, couverture 4 %, compensation 2 %, lecture de passe 2 %, zone de surface 1 %, presseur − 2 %, soit **environ 30 %** à eux tous.
  - Poursuite en replacement toute la fenêtre, par classe, sur 5 s : **exécution 91 %**, freinage d'arrivée 7 %, loi d'allure 2 %. Sur 2 s : exécution 76 %, loi d'allure 20 %, freinage 4 %. La classe « exécution » est un **résidu**, pas une cause identifiée. Elle regroupe la montée en vitesse, les virages, la course de côté, l'évitement des coéquipiers et le mouvement hors de la largeur. L'allure demandée relevée est celle de l'intention, avant l'évitement (`match.py:2061-2064`, cible infléchie ou intensité réduite). Les vitesses sont des normes tous axes confondus, alors que le suivi se mesure en largeur. Le rapport vitesse réelle sur demandée de 0,66 (1,79 m/s contre 3,05 m/s sous la tolérance de Teamwork) et le facteur de direction moyen de 0,87 décrivent ce résidu ; ils ne le décomposent pas.
  - Par poste, retard joueur - place sur 5 s : latéraux et ailiers + 0,22 à + 0,24, DC + 0,15, MC + 0,14, MDC + 0,07, MOC et BU environ 0. Plus la place coulisse loin, plus le retard est grand.
  - Effet, par tiers du retard moyen de l'équipe sur 5 s : compacité autour du ballon 9,9 m, puis 11,1 m et 11,1 m ; couverture du presseur 0,68, puis 0,61 et 0,61. C'est une corrélation, pas une preuve de cause. Sur 2 s, l'effet n'est pas monotone.
  - **Conclusion selon la règle déclarée** (fenêtres de 5 s) :
    - **Lecture par fenêtre** : part cible − 4 %, fenêtres d'un autre rôle toute la fenêtre 1 %, exécution 91 % × 25 % ≈ 23 %, freinage ≈ 2 %, loi d'allure < 1 %. Aucune couche n'atteint 25 % : **non attribuable**.
    - **Lecture par rôle dominant**, que la méthode annonçait aussi : les rôles autres que replacement portent environ 30 % de l'écart. Une seule couche se situe alors entre 25 et 40 %. La règle déclarée ne prévoit pas ce cas : elle demande plusieurs couches au-dessus de 25 % pour conclure « multicouche ». Elle est **muette** ici, et je ne la change pas après coup.
    - La poursuite n'est classée que dans les fenêtres de replacement complet, soit le quart de l'écart. Les 74 % du replacement en partie n'ont pas de classe.
  - **Constats limités au replacement complet** (25 % de l'écart ; aucun n'est établi pour le reste) :
    - la part cible y est faible (0,008) ;
    - la loi d'allure du `L119` y pèse 2 % sur 5 s, mais 20 % sur 2 s. Ce diagnostic ne dit donc pas si le double comptage du `L126` joue sur le retard d'ensemble ;
    - le reste de la poursuite y est un résidu d'exécution, au sens ci-dessus.
  - Constat d'ensemble : les changements de rôle dans la fenêtre (replacement en partie, 74 % de l'écart) et les autres rôles (environ 30 % par rôle dominant) pèsent lourd. La cible y ajoute ou retranche jusqu'à un quart de l'écart.
  - **Options au propriétaire** (aucun code) :
    - **(a) Diagnostic complémentaire**, mesure seule, environ 2 h 30 :
      - classer la poursuite dans toutes les fenêtres, replacement en partie compris ;
      - séparer l'effet des changements de rôle sur la cible ;
      - relever l'intensité et la cible après l'évitement ;
      - projeter vitesses réelle et demandée sur la largeur ;
      - fixer avant la série une règle qui couvre le cas d'une seule couche entre 25 et 40 %.
    - **(b)** Rattacher la dette n° 2 à la porte C (physique et allure), seulement si (a) attribue le retard au mouvement.
    - **(c)** Faire bouger la cible avec la place dans la loi d'arrivée (`target_velocity`). Non prioritaire en l'état : le freinage pèse 2 à 7 %, mais n'est mesuré que sur le quart de l'écart.
    - Recommandation : (a) d'abord.
  - La relation entre retard, compacité et couverture est une corrélation. Elle n'est pas monotone sur 2 s et ne doit pas servir de cible.
- Durée réelle : environ 1 h 50 de travail (sonde 50 min, essais 15, lecture 25, rapport 20), hors clôture ; temps machine 39 min pour la série, plus deux essais de 2 matchs.

- 12/12/2026, clôture, premier passage : expert **REJECTED**, contrôle qualité VALIDÉ avec trois réserves de formulation ; décision REFUSÉ (désaccord journalisé). Les trois anomalies bloquantes de l'expert portaient sur la conclusion, pas sur la mesure : rôles autres environ 30 % par rôle dominant, part cible nulle par compensation, faits (2) et (3) limités au replacement complet avec l'exécution comme résidu. Elles recoupent les réserves du QC. La conclusion est réécrite sans nouvelle série ni modification de la sonde, et la dette n° 2 est alignée dans `docs/agents/portes.md` et `docs/PLAN_V2.md`. A4, facultative, est appliquée : option (c) non prioritaire.

- 12/12/2026, clôture, second passage : expert APPROVED (A1 à A3 corrigées, A4 appliquée ; trois remarques facultatives de tenue documentaire, faites), contrôle qualité VALIDÉ ; clôture VALIDÉ. Durée réelle totale : environ 2 h 50 (travail 1 h 50, clôture en deux passages 60 min) pour 3 h 10 estimées.
