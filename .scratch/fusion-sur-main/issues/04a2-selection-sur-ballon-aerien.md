# 04a2: Sélection des joueurs sur ballon aérien (15a2 de main), tête du receveur sur un centre du jeu

**Découpé du 04 le 29/11/2026.**

**What to build:** le `v2-realisme/15a2` de main (règles et constantes du 15a, validées le 27/11/2026 ; décision du propriétaire du 29/11/2026 : « Règle de main ») : au lancement d'un ballon aérien, chaque équipe retient au plus deux joueurs de champ éligibles au point d'attaque (`15a1`), marge 0 s, epsilon 1e-6 s, départage par le nom, receveur éligible toujours retenu, receveur non éligible sans place mais cible prioritaire, gardien exclu ; sélection stable jusqu'au premier contact. Code et scènes de la branche repris où ils servent (`jeu_aerien.py` de `eb16120` : structure de la sélection, trace, indicateurs ; `tests/test_v2engine_jeu_aerien.py`), réécrits sur `anticipation.aerial_attack_point` et `portee`. Repris de la clôture du `03` (réserve A1, « Corriger au ticket 04 ») : le receveur visé d'un centre du jeu dans la surface garde sa tête (`ball.set_piece_cross` vrai aussi pour un centre du jeu). Réserve A3 du 15a1 : distance receveur / défenseur à la réception aérienne, mesurée dans la série. Tickets de la branche `v2-realisme/15a4` et `15a3` clos sans objet.

**Blocked by:** 04a1.

**Bloque :** 04b.

**Estimation** (29/11/2026) : analyse 25 min, développement 45 min, tests 30 min, intégration et vérifications 30 min ; total 2 h 10 ; confiance moyenne ; seuil de 2 h dépassé de peu (une série). Temps machine à part : série après (40 min), suite (17 min), déterminisme (9 min).

**Status:** à faire

## Acceptance criteria

- [ ] Critères du `v2-realisme/15a2` (scènes, trace, indicateur, série, déterminisme), critère A2 chiffré par le 04a1
- [ ] Centre du jeu : scène où le receveur visé touche de la tête ; série appariée
- [ ] Touches par match avant / après, décomposées par cause (script `.scratch/fusion-sur-main/mesures/04a1-touches.py`, mêmes matchs) ; toute baisse appariée au-delà du bruit expliquée (réserve A1 de l'expert au 04a1)
- [ ] Passes longues réussies (plus de 32 m) : écart apparié au plus + 2 points (le moteur ne s'éloigne pas du repère réel d'environ 50 %, critère proposé au 04a1, à valider par le propriétaire avant le code)
- [ ] Suite complète au compte attendu ; `15a2` (main) livré, `15a4` et `15a3` (branche) clos sans objet

## Comments
