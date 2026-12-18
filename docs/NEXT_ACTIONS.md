# Prochaines actions (enchaînement confirmé)

Décision du propriétaire du 17/12/2026 (DEC-107), à la fin de la revue de la feuille de route (parties 1 à 3). Claude Code enchaîne dans cet ordre sans redemander ; chaque lot garde sa clôture (expert + contrôle qualité) et la règle des délégations de `CLAUDE.md`.

1. **CON-01** (1 h, instrument) : registre des constantes, deux lectures du 30 m/s, vérifications de continuité du `L53b` (90°), du `L96` (1 m) et du piège du hors-jeu (5 m) (DEC-103 à DEC-106), en lecture seule.
2. **CAL-01** (3 h, instrument) : protocole et gabarit (livrés à la partie 2). **Ne pas lancer avant `L142`.** Avec **CAL-01-LEVIERS** (2 h, DEC-109), annexe des leviers par volume, à faire avant le premier CAL-01.
3. **PER-01** (4 h, instrument) : spécification de la perception et audit des comportements défensifs.
4. **ATT-01** (3 h, instrument) : audit de visibilité à l'œil des attributs branchés (34, et non 44, comme corrigé à la partie 2).
5. **SCE-01** (5 h, instrument) : huit scénarios ; S1 mesuré une fois écrit le runner d'injection d'état initial. **Livré le 18/12/2026** : runner en fenêtre observée (DEC-117), S1 observé sur 60 matchs, dettes D-29 à D-31.
6. **VIS-01** (5 h, instrument) : grille et cadence ; premier visionnage (VIS-02) au créneau de `L142`.
7. **`L08b-d`** (3 h 50, moteur, `L08d` puis `L08b`, ordre de DEC-073 et DEC-083) → **`L44`** → **`L162b`** → **`L142`** (porte 1 verte). Au tableau, `L08b-d` attend `L169` (diagnostic des contre-pressings longs, 2 h, phase 1) : `L169` passe donc avant `L08b-d`. Mise à jour du 18/12/2026 : `L169` livré, `L170` clos sans correction (DEC-126 : la sortie du pressing par condition dégrade la structure sans ballon, y compris hors pressing ; code retiré, dette D-35) ; `L08b` reste bloqué par DEC-073 (il attend une sortie par condition) : suite à trancher par le propriétaire.
8. **POOL-01** (3 h, machine seule ; choix du nombre de paires au lancement, réserve A1) → **CAL-01 exécuté** → **ATT-01b** (livré le 18/12/2026 avant POOL-01 par dérogation, DEC-119 : Aggression, Tackling, Decisions visibles à 60 → 85 ; Anticipation et Passing effet faible ; First Touch et Long Shots non concluants ; D-28) → **VIS-02** (premier visionnage) → **`L54`** (phase 2).
9. **`L62`, `L63`, `L64`** (coups de pied arrêtés, désormais avant la calibration, DEC-099) : avant `L124` et `L80`.
10. **SJ05 à SJ08** avant la calibration (rang inchangé, DEC-097).

Lots d'outillage de la partie 3 : `AUTHORED-RULES` (`docs/AUTHORED_RULES.md`) et `DETTES` (`docs/DETTES.md`), 2 h chacun au tableau, rangés juste après `CON-01` ; leurs documents sont créés à la revue (partie 3) et le lot les relit et les complète (DETTES : rapprochement avec `docs/agents/portes.md`).

Ajouts du 17/12/2026 après la partie 3 : VIS-07 devient une porte dure de la calibration (deux matchs, grille signée ; DEC-110) ; les tickets nés des visionnages sont pris sur la réserve `RESERVE-VIS` (25 h, sur GO seulement ; DEC-111).

Ajouts du 18/12/2026, chaîne « mapping attribut → effet » (DEC-123 à DEC-125), **DIST-01** exécuté le 18/12/2026 (`.scratch/v2-realisme/mesures/dist-01.md` : écart-type inter-attributs 6,0, hétérogène ; P90 entre 65 et 83 pour les 33 notes ; First Touch → contrôle saturant, plafond dès 50 sur ballon idéal et dès 65 à 20 m/s sans pression, à lire par le critère d'équivalence d'ATT-01c) → **ATT-01c** exécuté le 18/12/2026 (70 contre 80 : Aggression et Decisions visibles, Tackling non concluant, Anticipation invisible au seuil de 15 % ; écarts compatibles avec une croissance proportionnelle entre 60 et 85, sans distinguer une droite d'une courbe en S, tableau 4 de `docs/ATTRIBUTS_VISIBLES.md`) → **SCURVE-01** (conditionnel, non activé : 3 h + 15 h de reprise de la calibration, hors total ; activation sur seule décision du propriétaire ; si activé, avant `L80`).
