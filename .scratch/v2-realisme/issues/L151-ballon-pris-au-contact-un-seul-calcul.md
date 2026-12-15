# L151: Ballon pris au contact : un seul calcul, le tacle ; la perte en conduite devient une touche lâchée

**Status:** à faire (15/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; correctif moteur.

**Origine :** `L145` (diagnostic, livré le 15/12/2026) : double modèle du ballon pris au contact confirmé ; la dépossession après une perte en conduite (`decision.lost_carry_outcome`, ballon donné au plus proche, sans attribut) fait 85 % des ballons pris au contact et ne varie pas avec le Tackling du défenseur (rapport 1,02) ; le tacle (`duel.resolve_tackle`) varie (rapport 11). Décision du propriétaire du 15/12/2026 sur Q-L145 : « A : seul le tacle (Recommandé) » (DEC-045).

**Ce que verra le spectateur :** un défenseur collé au porteur ne récupère le ballon que s'il le tacle (un bon tacleur en prend plus, un porteur puissant le garde mieux) ; quand le porteur perd le ballon par maladresse, le ballon lui échappe d'une touche trop longue et le premier joueur qui l'atteint sur le terrain le récupère ; un contournement ou un crochet raté laisse le ballon au défenseur visé.

**What to build :**
- Supprimer la branche d'attribution de `decision.lost_carry_outcome` (ballon donné au plus proche sans attribut) ; la perte sous gêne (Dribbling) reste.
- En conduite, la perte devient une touche lâchée jouée sur le terrain, avec l'allongement existant `LOOSE_TOUCH_STRETCH` (2,0, validé le 07/12/2026 pour la touche lâchée après un contact perdu ; réutilisation acceptée par le propriétaire avec l'option A) ; pendant la rotation qui précède la passe ou le tir, touche trop longue.
- Contournement ou crochet raté : ballon au défenseur visé, maîtrisé ou contré sur le même tirage (modèle du `11u`).
- Registre des couches (`docs/REGISTRE_COUCHES_V2.md`), carte des attributs et test « attribut 99 contre 11 » mis à jour ; la réserve A1 du `04b` disparaît avec la branche.

**Critères (déclarés avant la série ; sonde du `L145` rejouée, graines 0 à 99, PC) :**
- **C1** : ballons pris au contact par pas d'exposition, quintile haut contre bas du Tackling du défenseur : rapport > 1, IC disjoints ; lu sur le total et sur chaque canal séparé, ballons gagnés par le tacle d'un côté, ramassés sur une touche lâchée de l'autre (réserve A1 de l'expert du `L145`).
- **C2** : même mesure selon la Strength du porteur : rapport < 1, IC disjoints.
- **C3** : aucune attribution du ballon sans attribut ni sans jeu sur le terrain.
- **Témoins** (lus, jamais visés) : buts, tirs, face-à-face, tacles tentés et gagnés, fautes, métriques de la porte `L141`.
- Neutralité de la sonde vérifiée sur quelques matchs complets (réserve A2 de l'expert du `L145`).

**Interdit :** ajouter Tackling ou Strength à la dépossession (deux calculs) ; seuil ou marge sans attribut ni repère ; cible de volume (règle d'or).

**Classification :** systémique (deux couches, conduite et duel ; cause commune) ; attend la porte 0 (`L141`) pour fusionner. **Critère d'arrêt :** échec de C1 ou C2, ou témoin hors de sa bande sans explication : arrêt et retour au propriétaire (avis de Fred d'abord).

**Blocked by :** `L145`. **Bloque :** `L141`.

## Estimation

Contrat et lecture du code 40 min ; développement 90 ; tests (unitaires, registre, carte, test 99 contre 11) 60 ; série avant/après, sonde et rapport 50 ; clôture complète 80. **Total 5 h 20**, confiance moyenne. Au-dessus du seuil indicatif de 4 h : examiné pour découpage, non découpé (un seul mécanisme : à qui va le ballon après la perte au contact ; séparer conduite et contournement laisserait un état intermédiaire à deux règles). Temps machine, hors total : séries avant/après (2 × 10 min), sonde (environ 25 min), suite complète (environ 7 min).

## Comments
- 15/12/2026, création (session du `L145`) sur décision du propriétaire : « A : seul le tacle (Recommandé) ».
