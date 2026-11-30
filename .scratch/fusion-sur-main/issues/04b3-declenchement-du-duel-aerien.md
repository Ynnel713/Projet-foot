# 04b3: Déclenchement du duel aérien à l'instant de contact de chacun (réserve A2 de l'expert au 04b1)

**Créé le 30/11/2026** (décision du propriétaire : « J'accepte, ticket à part »).

**What to build:** aujourd'hui (`match._step_loose_ball`, 04b1), la hauteur du contact est ramenée au plafond du premier joueur atteint, puis `duel_aerien.rival` exige que l'adversaire atteigne cette hauteur : un défenseur plus petit, collé à un attaquant plus grand qui touche le premier un ballon qui descend, ne dispute jamais (2,6 duels par match contre 7,6 sur la branche ; le premier au ballon ne gagne qu'environ 35 %). Proposition de l'expert : juger l'éligibilité de l'adversaire à son propre instant d'atteinte pendant le pas (`_reach_instant` avec son plafond, ballon à `DUEL_RADIUS_M`), sans nouvelle constante ni retour à la règle de la branche (hauteur à l'entrée horizontale, contraire au 03a). Décision du propriétaire avant le code.

**Blocked by:** 04b1.

**Estimation** : à faire au lancement.

**Status:** à faire

## Acceptance criteria

- [ ] Scène : attaquant de 1,95 m premier atteint par un ballon qui descend, défenseur de 1,80 m à 0,6 m : duel, le défenseur gagne environ 20 %
- [ ] Série appariée : duels aériens par match, part gagnée par le premier au ballon et par le plus grand ; buts, tirs, centres réussis
- [ ] Réserve A1 de l'expert au 04b2 (acceptée par le propriétaire : « J'accepte, mesure au 04b3 ») : contacts et fautes aériennes par situation remesurés, cible proche de la branche (environ 5,5 contacts de côté, 2 par derrière, 1 bascule et 0,8 faute aérienne par match ; base au 04b2 : 1,58 / 0,84 / 5,64 et 1,28) ; la scène ci-dessus vérifie aussi « situation = contact de côté, pas bascule »
- [ ] Total des fautes et cartons jaunes des fautes aériennes (à surveiller, réserve du 04b2)
- [ ] Suite complète au compte attendu ; déterminisme à graine fixée

## Comments
