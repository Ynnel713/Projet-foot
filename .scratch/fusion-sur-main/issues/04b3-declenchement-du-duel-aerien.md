# 04b3: Déclenchement du duel aérien à l'instant de contact de chacun (réserve A2 de l'expert au 04b1)

**Créé le 30/11/2026** (décision du propriétaire : « J'accepte, ticket à part »).

**What to build:** aujourd'hui (`match._step_loose_ball`, 04b1), la hauteur du contact est ramenée au plafond du premier joueur atteint, puis `duel_aerien.rival` exige que l'adversaire atteigne cette hauteur : un défenseur plus petit, collé à un attaquant plus grand qui touche le premier un ballon qui descend, ne dispute jamais (2,6 duels par match contre 7,6 sur la branche ; le premier au ballon ne gagne qu'environ 35 %). Proposition de l'expert : juger l'éligibilité de l'adversaire à son propre instant d'atteinte pendant le pas (`_reach_instant` avec son plafond, ballon à `DUEL_RADIUS_M`), sans nouvelle constante ni retour à la règle de la branche (hauteur à l'entrée horizontale, contraire au 03a). Décision du propriétaire avant le code.

**Blocked by:** 04b1.

**Estimation** (01/12/2026, au lancement) : total 1 h 35 de travail effectif ; confiance moyenne. Temps machine à part : suite complète (cloud, environ 17 min), séries avant / après de 50 matchs (PC, 9,2 et 9,7 min), déterminisme (cloud).

**Principe** validé par le propriétaire le 01/12/2026 (« oui ») ; aucune constante nouvelle.

**Status:** livré (01/12/2026), validé expert + QC

## Acceptance criteria

- [x] Scène : attaquant de 1,95 m premier atteint par un ballon qui descend, défenseur de 1,80 m à 0,6 m : duel, le défenseur gagne environ 20 % — mesuré (cloud) : avant 0 duel / 400 bascules, après 400 duels / 400 contacts épaule contre épaule, défenseur gagnant 29 % ; conforme à la courbe validée (30,3 % à 15 cm d'écart de taille) : le « environ 20 % » du ticket était une estimation trop basse
- [x] Série appariée (PC, 50 matchs, graines 0 à 49, avant `9b9d2c8` / après avec le patch) : duels aériens 2,28 → 6,48 par match (z = 9,1) ; gagnés par le premier au ballon 31,4 → 64,0 % (z = 5,5) ; par le plus grand 54,6 → 60,9 % (z = 0,9) ; buts 4,96 → 4,76 (z = − 0,35) ; centres par équipe 1,28 → 1,38 (z = 0,5) ; centres réussis 23,0 → 25,0 % (z = 0,3) ; fautes 21,44 → 20,92 (z = − 0,5)
- [x] Réserve A1 de l'expert au 04b2 (acceptée par le propriétaire : « J'accepte, mesure au 04b3 ») : contacts et fautes aériennes par situation remesurés, cible proche de la branche (environ 5,5 contacts de côté, 2 par derrière, 1 bascule et 0,8 faute aérienne par match ; base au 04b2 : 1,58 / 0,84 / 5,64 et 1,28) ; la scène ci-dessus vérifie aussi « situation = contact de côté, pas bascule » — PC : épaule contre épaule 1,60 → 4,12, par derrière 0,94 → 2,84, bascule 5,48 → 0,84 ; fautes aériennes 1,20 → 0,66 par match (z = − 3,1) ; bascule et fautes atteignent la cible, contacts de côté en dessous (4,1 contre 5,5), par derrière au-dessus (2,8 contre 2)
- [x] Total des fautes et cartons jaunes des fautes aériennes (à surveiller, réserve du 04b2) — fautes 21,44 → 20,92 par match (bruit) ; fautes aériennes inconsidérées (jaune) 15 → 8 sur 50 matchs (0,30 → 0,16 par match), excès d'engagement (rouge) 0 → 1 ; le banc ne compte pas les cartons au total
- [x] Suite complète au compte attendu ; déterminisme à graine fixée — cloud : 3 773 passés, 0 échec, 14 désélectionnés (3 770 + 3) ; PC (01/12/2026, 16 min 50) : 3 768 passés, 5 ignorés, 14 désélectionnés, 0 échec ; les 5 ignorés sont les tests NLG (`test_export_match_to_nlg.py:59`, `test_nlg_end_to_end.py:77` et `:136` ×3 : « venv du NLG absent (simulafoot_nlg/.venv) »), 3 768 + 5 = 3 773 ; déterminisme (cloud, graine AUDIT_SEED + k, trace complète en sha256) : matchs 0 et 1 joués deux fois, empreintes identiques (2726dfec5880c7dc, f2292704743e3c82)

## Résultats (01/12/2026)

- Code : `v2engine/duel_aerien.py` (paramètre `reaches` dans `rival` et `under`) ; `v2engine/match.py` (`_reaches_after` : l'adversaire est jugé à son propre instant d'atteinte pendant le pas, ballon à `DUEL_RADIUS_M` de lui) ; `tests/test_v2engine_duel_aerien.py` (3 tests).
- Machines : scène, suite et empreintes dans le cloud (Linux) ; séries avant / après toutes deux sur le PC (`docs/agents/poste-pc.md`) ; suite complète refaite sur le PC (premier compte de référence du poste local, `projet/poste-local`).
- Lecture : la bascule cesse d'être la situation majoritaire ; le duel aérien redevient fréquent (près de la branche, 7,6) et le premier au ballon le gagne majoritairement ; aucun effet mesurable sur buts, centres et fautes. Hausse des duels sur corner (1,36 → 2,30, z = 3,1).
- Durée : estimée 1 h 35 ; réelle non mesurée (développement, scène, suite et déterminisme faits en session cloud, durée inconnue du propriétaire : « Je ne sais pas ») ; écart non calculable. Sur le PC, environ 15 min de travail effectif (comparaison des séries, ticket) ; temps machine à part : séries 9,2 et 9,7 min, suite complète 16 min 50.

## Comments

- 01/12/2026, passage 1 : expert APPROVED (empreinte `008b3a20…`, puis confirmé sur `a0910b99…` après retrait du fichier du ticket du périmètre, comme au 04b2 : code identique) ; QC VALIDÉ ; clôture VALIDÉ.
  - Facultatif A1 (expert) : la marge de hauteur laissée à l'adversaire est le reste du pas (0 à 0,1 s de chute) ; refaire la série si `tick_seconds` change ; une fenêtre fixe demanderait une constante produit.
  - Facultatif A2 (expert) : un adversaire plus grand à 1 m du sauteur que le ballon ne frôle pas peut être compté en bascule ; marginal (0,84 bascule par match) ; ticket ultérieur si les bascules redeviennent un enjeu.
  - À surveiller : penaltys − 0,14 par match (limite du significatif), duels sur corner 1,36 → 2,30. QC : contacts de côté (4,1 contre 5,5) et par derrière (2,8 contre 2,0) hors de la cible « proche », documentés au § 88, à arbitrer si le propriétaire le souhaite.
