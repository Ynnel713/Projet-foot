# 04b2: Fautes du duel aérien (15b2 de la branche)

**Découpé du 04b le 30/11/2026** (décision du propriétaire : « 04b1 puis 04b2 »).

**What to build:** reporter `v2-realisme/15b2` (branche, `87c3a01`) sur la base, au-dessus du 04b1 : épaule contre épaule (0,10 × faute d'un tacle, fautif possible : le gagnant du contact), par derrière (0,50, plus de 120° du cap de la victime), bascule (0,80, adversaire collé qui n'atteint pas le ballon) ; prudence de surface ; coup franc ou penalty immédiat, gravité propre (20 % jaune, 1 % rouge). Constantes de la branche validées le 24/11/2026.

**Blocked by:** 04b1.

**Bloque :** 04c.

**Estimation** (30/11/2026, révisée au lancement avec la mesure de la réserve A1 du 04b1) : analyse 10 min, développement 25 min, tests 15 min, mesure des buts (A1) 20 min, intégration et vérifications 30 min ; total 1 h 40 ; confiance moyenne. Temps machine à part (machine plus lente depuis le 30/11 au matin) : série après (environ 53 min), mesures des buts (3 × 12 matchs, environ 30 min), suite (environ 26 min), déterminisme (environ 13 min) ; si buts ou penaltys bougent : matchs 50 à 99 avant / après (environ 1 h 45).

**Status:** livré (30/11/2026), validé expert + QC

## Acceptance criteria

- [x] Tests du `15b2` repris et verts (`tests/test_v2engine_fautes_aeriennes.py`) ; suite complète au compte attendu : 10 tests ; scènes de bascule avec un sauteur de 1,85 m au lieu de 1,95 m (plafond de `portee` diminué du rayon du ballon : le ballon doit passer au-dessus de sa taille, sous son plafond, au-dessus de celui du défenseur de 1,60 m) ; `tests/test_v2engine_duel_aerien.py` : fautes neutralisées pour le duel loyal seul (comme sur la branche) ; suite : 3 770 passés, 0 ignoré, 14 désélectionnés (3 760 + 10)
- [x] Série appariée : fautes aériennes par match et par situation, comparées à la branche (§ 80 du patch : 0,78 par match) ; buts, tirs, fautes : 1,28 par match ; contacts épaule contre épaule / par derrière / bascule 1,58 / 0,84 / 5,64 par match (branche 5,52 / 2,04 / 1,02), sifflés 1,3 / 21,4 / 19,2 % ; fautes + 0,16, buts − 0,40, tirs + 0,12, penaltys − 0,06 : bruit ; `docs/INDICATEURS_V2.md` § 87
- [x] Mesure de la réserve A1 du 04b1 (acceptée par le propriétaire : « J'accepte, mesure au 04b2 ») : buts marqués dans les 10 s après un duel aérien et après une interception aérienne (ballon aérien repris par l'équipe qui défend), à `0235fd5`, après le 04b1 et après le 04b2, mêmes matchs : script `.scratch/fusion-sur-main/mesures/04b2-buts.py` ; buts dans les 10 s après un duel aérien : 1 sur 27 duels (04b1), 1 sur 26 (04b2) ; après une interception aérienne, buts de l'équipe qui la fait : 7 / 4 / 2 sur 12 matchs ; la hausse des buts du 04b1 ne passe pas par le duel (§ 87)
- [x] Déterminisme à graine fixée : matchs 0 et 1 rejoués deux fois, empreintes identiques (eec17d5d6311036f, 2484c1ae74e4d41a)

## Résultats (30/11/2026)

- Code : `v2engine/duel_aerien.py` (fautes du 15b2 réécrites sur `portee` : `from_behind`, `challenge`, `under` avec `player_ceiling_m`, `foul_chance`) ; `duel.foul_severity` paramétrable (parts propres au duel aérien) ; `match._aerial_foul` (coup franc ou penalty tout de suite, sans avantage), appelé avant le duel loyal ; `trace.AerialChallengeRecord`, `MatchTrace.aerial_challenges` ; indicateurs (`Collector.on_aerial_challenges`, lignes « fautes aériennes » de `measure_v2`) ; `docs/CARTE_ATTRIBUTS_V2.md` (Aggression, Strength). Constantes de la branche (24/11/2026) reprises sans changement.
- Lecture (§ 87) : fautes aériennes conformes à leurs facteurs, sans effet mesurable sur fautes, buts, penaltys ; bascule majoritaire (règle de déclenchement du 04b1, réserve A2, ticket `04b3`), d'où 1,28 faute aérienne par match au lieu de 0,78.
- Suggestions du propriétaire (gestes fautifs, 30/11/2026, « Finir 04b2, tableau aux 21c ») : inscrites dans `v2-realisme/21c2`, `21c3`, `21c4`, `21c7`.
- Écart de méthode : trois fichiers de documentation (`docs/INDICATEURS_V2.md`, `CLAUDE.md`, ticket `15b2`) modifiés pendant la suite complète ; aucun test ne les lit (vérifié), le code n'a pas changé. Les tickets `21c*` ont été modifiés pendant la mesure des buts (empreinte du dépôt c3ffd224… → 2bb75966…), sans effet sur le code mesuré.
- Durée : estimée 100 min, réelle environ 105 min (+ 5 %), plus 10 min pour les suggestions du propriétaire ; temps machine à part : mesure des buts 3 × 12 matchs, série 52 min, suite 25 min, déterminisme 13 min.

## Comments

- 30/11/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ (non bloquant : tirs cadrés et tirs contrés significatifs non commentés un à un) ; clôture VALIDÉ.
  - Réserve A1 (fautes aériennes gonflées par la règle de déclenchement du 04b1 : 5,64 bascules par match contre 1,02 sur la branche, 1,28 faute aérienne contre 0,78) acceptée par le propriétaire : « J'accepte, mesure au 04b3 ». Suivi : critère ajouté au `04b3` (contacts et fautes aériennes par situation, scène « contact de côté, pas bascule »).
  - Facultatif : A2 (§ 87 : « hausse des fautes plus faible qu'attendu, + 0,16 contre + 1,28 mécanique, à surveiller » au lieu de « sans effet mesurable »). À surveiller : total des fautes, cartons jaunes des fautes aériennes (non mesurés).
