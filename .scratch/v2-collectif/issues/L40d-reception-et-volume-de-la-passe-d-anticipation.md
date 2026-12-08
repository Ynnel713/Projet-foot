# L40d: Réception et volume de la passe d'anticipation

**Créé le 08/12/2026** à la clôture du `L40b` (décision du propriétaire : « Clôt le L40b et crée le ticket de report dans la roadmap »). **Chantier :** `v2-collectif`. **Catégorie :** décision et mouvement sans ballon.

**Constat (L40b, 100 matchs, PC) :** la passe d'anticipation existe et la part non lue suit l'entente du duo (41 % pour le tiers d'équipes à faible entente, 22 % pour le tiers fort, série `L40b-apres-100c`), mais :

1. **Réception** : même lue, la passe d'anticipation est perdue plus d'une fois sur deux. Le receveur qui la lit « vient au ballon » vers le point de rencontre le plus proche de la trajectoire : il recule vers le passeur au lieu de partir dans l'espace derrière la ligne. Essai du `L40b` (le faire courir vers le point visé, au-delà, puis vers le point de rencontre dès qu'il est devant lui) : bon en scène, mauvais en match (passes d'anticipation gardées 19 à 23 %, grosses occasions − 7,6 par match, passes réussies − 0,5 point), retiré.
2. **Volume** : environ 11 passes d'anticipation par match, 56 à 58 % des passes en profondeur (plafond visé : moins de la moitié), concentrées sur les équipes à forte entente. Le passeur les estime trop bien : la valeur d'option (`decision._pass_option`, chance de réussite × chance d'être lue) ne voit pas la course perdue d'un receveur parti de l'arrêt.
3. **Écart de réussite** : passes en profondeur gardées sans écart entre le tiers fort et le tiers faible d'entente (+ 15 points visés au `L40b`).
4. **Mésentente « appel servi dans les pieds »** (réserve A2 de l'expert au `L40b`, acceptée) : toute passe au sol vers un coureur en appel dans le dos est marquée, sans condition de retard du passeur (20,5 par match contre 3,1 passes d'anticipation non lues). Ne la marquer que si une passe en profondeur vers ce coureur aurait été proposée sans le retard de lecture ; scène : passeur au timing 99, appel sans espace derrière, passe dans les pieds non marquée.

**What to build :** à préciser avant le code, à partir d'une scène jouée pas à pas (`tests/scenes.run`) : course du receveur qui lit l'intention (direction, moment, freinage à l'arrivée, correction de l'écart de la passe) ; dosage de la passe pour un coureur parti de l'arrêt (`decision.through_spot`, `from_rest`) ; valeur perçue par le passeur (chance que le coureur gagne la course). Mesurer d'abord : où et contre qui la passe d'anticipation lue est perdue.

**Critères repris du `L40b` :** passes d'anticipation sous la moitié des passes en profondeur ; part non lue au moins deux fois plus basse dans le tiers fort que dans le tiers faible ; passes en profondeur gardées au moins 15 points plus haut dans le tiers fort ; pas de coût mesuré (passes réussies, pertes, grosses occasions, buts) contre la série du `L40b`.

**Blocked by :** `L40b`.

**Bloque :** `L80` (règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration ; réserve A1 de l'expert au `L40b` : avant toute calibration ou tout réglage qui s'appuie sur la réussite des passes en profondeur).

**Status:** à faire

## Estimation

Analyse 45 min (scène pas à pas, diagnostic des pertes), développement 1 h, tests 30 min, intégration et vérifications 30 min : **2 h 45**. Confiance faible. Temps machine à part : séries avant et après de 100 matchs (≈ 19 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic chiffré des passes d'anticipation lues et perdues (où, contre qui, à quel moment), avant le code
- [ ] Les quatre critères ci-dessus, en match (100 matchs, PC), contre la série du `L40b`
- [ ] Déterminisme à graine fixée ; suite complète passée ; V1 inchangée

## Comments
