# L164c: Délai de réaction unique et coût du virage dans le temps d'arrivée

**Status:** découpé (25/12/2026, DEC-283) : `L164c1` diagnostic, mesure seule (fait), puis `L164c2` (loi du virage, 25/12/2026, DEC-287) et `L164d` (cible en mouvement, créé) ; `L164c3` (délai de réaction) non créé (DEC-285) ; phase 3 (gardien), juste avant le `L187`, par dérogation du propriétaire (23/12/2026, valable pour ce seul ticket : « En phase 3, avec le L187 (Recommandé) », DEC-253)

**Origine :** découpage du `L164` (DEC-207) ; annoncé à la clôture du `L164b`, resté sans fiche jusqu'au 23/12/2026 (relevé de Fred au lancement du `L54`).

**Ce que fera le joueur :** un défenseur lancé de côté ou dans le mauvais sens ne se croit plus aussi vite sur le ballon qu'un défenseur bien orienté : le temps de tourner et de freiner est compté. Le délai de réaction est le même partout où la défense estime une course (l'élan est gardé pendant ce délai, dont la durée dépend d'Anticipation).

**Dettes portées :** D-44 et D-54 (`docs/DETTES.md`), avec leurs conditions : instrument indépendant de la loi de pilotage de la sonde et de tout rayon d'arrêt, validé sur des cas faits à la main avant sa série ; cas « départ arrêté, 5 et 10 m » avec sa source. `decision.py` reste au `L165` (DEC-076).

**Ajoutée à la porte 2 (24/12/2026, DEC-265) :** D-22 (toute l'équipe part au pressing au même instant). Ce lot rejoue la sonde des grappes (`l23c_sonde_melees.py`) contre `L54a2-cand-grappes-100.json` (7,61 %, D-49).

**Classification :** systémique ; fusion après la porte de sa phase (`L106`). **Critère d'arrêt :** à écrire au contrat, avant le code ; instrument non validé : pas de série, retour au propriétaire.

**Blocked by :** porte 2 verte, `L196`, `L54b2a`, `L54b2b`, lots D-88 et D-87 (DEC-272), `L54c` (DEC-268), `ATT-02` sauf `ATT-02c` (DEC-280). **Bloque :** `L187` (même grandeur), solde de D-41, porte 3 (`L106`), qui relit les lignes de défense de la porte 2.

## Estimation

3 h, confiance faible (deux instruments ont échoué au `L164a`) ; à reprendre au lancement, découpage à examiner (diagnostic, puis loi). Machine : environ 1 h.

## Acceptance criteria

- [ ] Instrument de D-54 validé avant toute série ; hypothèses et issues écrites avant
- [ ] Un seul modèle du délai dans la défense ; registre des couches à jour
- [ ] Lecteurs du `L164b` remesurés si la loi commune change (DEC-209) ; lignes de défense de la porte 2 relues
- [ ] Série avant/après, suite complète, durée réelle relevée

## Comments

- 25/12/2026, Claude : lancé sur « Go l164c » ; découpage en trois, avis de Fred (niveau 3) et décision du propriétaire : « Trois étapes (Recommandé) » (DEC-283).
- 25/12/2026, Claude : `L164c1` : virage positif, `L164c2` créé avec la loi B. Délai de réaction : D-44 acceptée pour les estimations de la défense, règle du `L117` gardée, D-22 et reprise de cible du marqueur au lot « aller au bout de sa course » (phase 4) ; `L164c3` non créé (décisions du propriétaire, DEC-285). Le `L164c` se clôt avec le `L164c2`.
