# L148: Prudence du porteur selon le coût de la perte, tous postes, incluant passes en retrait à contre-sens et centraux qui portent trop le ballon

**Status:** à faire (14/12/2026) ; phase 4 (`L136`), ajouté à la fin de la phase, avant sa porte `L144` (règle 2).

**Fusion du 17/12/2026** (DEC-085, décision du propriétaire) : `L95` (passes en retrait à contre-sens) et `L97` (défenseurs centraux qui portent trop le ballon) sont fusionnés ici : même question, la décision du porteur sous pression ; un diagnostic, un correctif. Fichiers d'origine conservés (statut « fusionné dans `L148` ») : causes probables et pistes des `L95` et `L97` à reprendre au diagnostic. Le lot hérite de leur marque « urgent » (visionnage du 08/12/2026).

**Origine :** réserve A1 de l'expert à la clôture du `L140a`, acceptée par le propriétaire le 14/12/2026 (« oui, j'accepte A1 »). Le `L140a` a retiré les deux rustines du `L94` (gardien « but vide » R5 et exception du dernier défenseur) au nom de la règle « Aucune rustine » ; le défaut d'origine est revenu, accepté par le propriétaire jusqu'à sa correction à la cause.

**Principe posé par le propriétaire (14/12/2026)** : « cela ne concerne pas que les gardiens, meme un défenseur central qui porte le ballon tentera rarement d'éliminer un attaquant adverse par le dribble à moins d'etre sûr de lui. Le but n'est pourtant pas vide derrière lui mais en général plus la perte de balle peut être couteuse et plus les décisions du porteur sont safe, ce que je ne vois pas actuellement dans simulafoot. A discuter en temps voulu sur comment corriger ça proprement avec les experts ». Contexte : « beaucoup de cas de gardiens kamikazes qui prenaient régulièrement des risques incensés et irréalistes (on ne voit jamais ça dans le vrai foot) ».

**Point de départ (mesures du `L140a`, PC, 100 matchs, graines 0 à 99, `mesures/L140a-apres-diag-100`)** : gardien : 11,14 conduites par match visant hors de sa surface (0,46 avec R5), part de conduite 32,6 % de ses décisions, 31 buts encaissés dans les 15 s après une perte du gardien (7 avec R5) ; centraux : part de conduite 26,0 %, 35 conduites par match visant au-delà de la ligne médiane.

**Causes repérées (`L94`, `L97`, `L140a`), à confirmer :**
1. Conduite libre presque sans risque : sans adversaire à 5 m, un dixième du risque au contact (`decision.FREE_TOUCH_SHARE`) ; la perte pèse peu, même près de son but.
2. Prix de la perte lu sur la grille xT (`danger.loss_cost`), qui suppose un but gardé : il ignore où est le gardien, pour tout porteur et toute action (conduite, passe, geste).
3. Erreur de perception plus grande que l'écart de valeur entre passe sûre et conduite.
4. Au contact, rien ne lie l'audace du porteur à son assurance (« à moins d'être sûr de lui ») quand la perte coûterait cher.

**What to build :** diagnostic sans code moteur : pour chaque poste, la part des décisions risquées (conduite, geste) selon le coût de la perte à l'endroit, comparée à la passe sûre disponible ; part due à chaque cause ci-dessus ; repères réels à rechercher. Puis proposition à discuter avec Fred et l'expert (décision du propriétaire), pour tous les postes, jamais une règle par poste (`CLAUDE.md`, « Aucune rustine »). Correctif dans un ticket enfant.

**Découpage au lancement (audit de la feuille de route du 18/12/2026, lot 3, DEC-142, sur le modèle de `L157`, DEC-101) :** découpé en `L148a` (diagnostic) et `L148b` (correctif) à son lancement ; ni l'un ni l'autre n'est créé avant. Total inchangé : 6 h. **Pas de code moteur avant le verdict du diagnostic.**
- **`L148a` — diagnostic (2 h, mesure seule, clôture allégée)** : le « What to build » ci-dessus, partie diagnostic (part des décisions risquées par poste selon le coût de la perte, contre la passe sûre disponible ; part de chacune des quatre causes ; repères réels) et les deux diagnostics repris des `L95` et `L97`. **Hypothèse actionnable (DEC-108 point 3)** : les décisions risquées viennent d'un prix de la perte qui ne grandit pas assez avec son coût (causes 1 et 2). Négatif (aucune cause ne rend compte de l'écart, ou volume sous le seuil posé au lancement) : clore en dette nommée (`docs/DETTES.md`), `L148b` retiré. Positif : créer `L148b` avec la proposition soumise à Fred puis au propriétaire. Ambigu : étendre la série (graines 100 à 199) avant de trancher.
- **`L148b` — correctif (4 h, conditionnel au verdict de `L148a`, retiré si le diagnostic est négatif)** : la correction à la cause, pour tous les postes, jamais une règle par poste ; critères d'acceptation des `L95` et `L97` repris ci-dessous ; test de légitimité de toute constante au contrat (`docs/AUTHORED_RULES.md`, section 2).

**Liens :** `L97` (centraux qui portent trop, même cause probable, phase 4), `L17c` (risque de conduite sur la perte réelle), `L94` (origine), `L140a` (retrait). Règles du `L94` restées hors du `L140a` (gestes du duel du gardien hors de sa surface, réception et marche du gardien) : à relire avec ce diagnostic.

**Témoins :** buts encaissés après une perte du gardien, isolés dans les rapports des phases 1 et 2 (ils gonflent le témoin « buts » jusqu'à ce ticket).

**Blocked by :** porte 3 (`L106`), comme toute la phase 4. **Bloque :** `L144`.

## Estimation

**Total 6 h** après la fusion du 17/12/2026 (L148 3 h 25 + L95 3 h 40 + L97 3 h 25 = 10 h 30, ramenées à 6 h par le propriétaire ; au-delà de 4 h : découpage à examiner au lancement). Avant la fusion : diagnostic 1 h 30 ; proposition et consultation 45 min ; rapport 30 min ; clôture allégée (mesure seule) 40 min, total 3 h 25, confiance faible (périmètre de la cause à établir). Temps machine à part : une série de diagnostic de 100 matchs (environ 25 min, PC).

## Acceptance criteria

Depuis le `L95` :
- [ ] Diagnostic rapporté (100 matchs, PC) : part des retraits à contre-sens, cause dominante, repère réel sourcé ou « non trouvé »
- [ ] Correction et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur non pressé dans le tiers offensif, 3 attaquants contre 2 défenseurs devant lui, ailier libre : il joue vers l'avant ou conduit, pas le retrait long
- [ ] Scène : porteur pressé, axe saturé, aucune option vers l'avant sûre : le retrait reste choisi
- [ ] En match (100 matchs, PC) : retraits à contre-sens en forte baisse (seuil posé après le diagnostic) ; part totale des passes en retrait en baisse ; pertes dans les 5 s sans hausse notable ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

Depuis le `L97` :
- [ ] Diagnostic rapporté (100 matchs, PC) : part des conduites de centraux avec une passe sûre disponible, part due à l'erreur de perception, repère réel sourcé ou « non trouvé »
- [ ] Correction et constantes validées par le propriétaire avant le code
- [ ] Scène : central libre, coéquipier libre à 10-15 m, aucun adversaire à 15 m : il passe plus souvent qu'il ne conduit
- [ ] Scène : central à Dribbling, Composure et Flair élevés, espace libre devant lui : il peut encore conduire
- [ ] En match (100 matchs, PC) : part de conduite des centraux nettement sous celle des milieux (seuil posé après le diagnostic) ; possession et buts dans le bruit ou écart expliqué
- [ ] (réserve A1 du `L94`) Buts encaissés dans les 15 s après une perte d'un central en conduite ou sur un geste : de 14 (après le `L94`) vers 3 à 7 sur 100 matchs (PC), relevé `.scratch/v2-realisme/mesures/L94-pertes-centraux.py`
- [ ] (réserve A2 du `L94`) Scène : central pressé, gardien marqué ou retiré, aucune solution courte sûre : relance longue ou dégagement (part de passes en l'air ou de dégagements vérifiée), jamais un contournement dans son tiers
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
- 14/12/2026, création à la clôture du `L140a` (réserve A1 de l'expert, acceptée par le propriétaire).
- 17/12/2026, Claude : `L95` et `L97` fusionnés ici (DEC-085).
