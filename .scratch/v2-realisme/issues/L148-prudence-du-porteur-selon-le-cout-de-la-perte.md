# L148: Prudence du porteur selon le coût de la perte, tous postes (diagnostic)

**Status:** à faire (14/12/2026) ; phase 4 (`L136`), ajouté à la fin de la phase, avant sa porte `L144` (règle 2).

**Origine :** réserve A1 de l'expert à la clôture du `L140a`, acceptée par le propriétaire le 14/12/2026 (« oui, j'accepte A1 »). Le `L140a` a retiré les deux rustines du `L94` (gardien « but vide » R5 et exception du dernier défenseur) au nom de la règle « Aucune rustine » ; le défaut d'origine est revenu, accepté par le propriétaire jusqu'à sa correction à la cause.

**Principe posé par le propriétaire (14/12/2026)** : « cela ne concerne pas que les gardiens, meme un défenseur central qui porte le ballon tentera rarement d'éliminer un attaquant adverse par le dribble à moins d'etre sûr de lui. Le but n'est pourtant pas vide derrière lui mais en général plus la perte de balle peut être couteuse et plus les décisions du porteur sont safe, ce que je ne vois pas actuellement dans simulafoot. A discuter en temps voulu sur comment corriger ça proprement avec les experts ». Contexte : « beaucoup de cas de gardiens kamikazes qui prenaient régulièrement des risques incensés et irréalistes (on ne voit jamais ça dans le vrai foot) ».

**Point de départ (mesures du `L140a`, PC, 100 matchs, graines 0 à 99, `mesures/L140a-apres-diag-100`)** : gardien : 11,14 conduites par match visant hors de sa surface (0,46 avec R5), part de conduite 32,6 % de ses décisions, 31 buts encaissés dans les 15 s après une perte du gardien (7 avec R5) ; centraux : part de conduite 26,0 %, 35 conduites par match visant au-delà de la ligne médiane.

**Causes repérées (`L94`, `L97`, `L140a`), à confirmer :**
1. Conduite libre presque sans risque : sans adversaire à 5 m, un dixième du risque au contact (`decision.FREE_TOUCH_SHARE`) ; la perte pèse peu, même près de son but.
2. Prix de la perte lu sur la grille xT (`danger.loss_cost`), qui suppose un but gardé : il ignore où est le gardien, pour tout porteur et toute action (conduite, passe, geste).
3. Erreur de perception plus grande que l'écart de valeur entre passe sûre et conduite.
4. Au contact, rien ne lie l'audace du porteur à son assurance (« à moins d'être sûr de lui ») quand la perte coûterait cher.

**What to build :** diagnostic sans code moteur : pour chaque poste, la part des décisions risquées (conduite, geste) selon le coût de la perte à l'endroit, comparée à la passe sûre disponible ; part due à chaque cause ci-dessus ; repères réels à rechercher. Puis proposition à discuter avec Fred et l'expert (décision du propriétaire), pour tous les postes, jamais une règle par poste (`CLAUDE.md`, « Aucune rustine »). Correctif dans un ticket enfant.

**Liens :** `L97` (centraux qui portent trop, même cause probable, phase 4), `L17c` (risque de conduite sur la perte réelle), `L94` (origine), `L140a` (retrait). Règles du `L94` restées hors du `L140a` (gestes du duel du gardien hors de sa surface, réception et marche du gardien) : à relire avec ce diagnostic.

**Témoins :** buts encaissés après une perte du gardien, isolés dans les rapports des phases 1 et 2 (ils gonflent le témoin « buts » jusqu'à ce ticket).

**Blocked by :** porte 3 (`L106`), comme toute la phase 4. **Bloque :** `L144`.

## Estimation

Diagnostic 1 h 30 ; proposition et consultation 45 min ; rapport 30 min ; clôture allégée (mesure seule) 40 min. **Total 3 h 25**, confiance faible (périmètre de la cause à établir). Temps machine à part : une série de diagnostic de 100 matchs (environ 25 min, PC).

## Comments
- 14/12/2026, création à la clôture du `L140a` (réserve A1 de l'expert, acceptée par le propriétaire).
