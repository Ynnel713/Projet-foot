# L35c: Gardien : justesse du placement selon Positioning, réglée avec la lecture du tireur

**Origine :** lot `L35` (06/12/2026), changement 3 (part « justesse selon Positioning » du `03n`) mesuré puis retiré du lot. **Priorité :** P2. **Catégorie :** placement et attribut.

**Constat mesuré (06/12/2026, PC, 100 matchs appariés) :** une erreur de placement tirée (0,5 m de moyenne à Positioning 60, de 0,95 m à 11 à 0,15 m à 99, direction au hasard, gardée 3 s) donne + 0,09 m d'écart à la bissectrice au tir, mais + 1,9 tir par équipe et par match (16,1 → 18,0) et + 2,5 sorties de but : le tireur lit la place exacte du gardien (`shooting.keeper_position_factor`, chance du tir), voit une meilleure occasion et frappe plus souvent, plus souvent à côté. Le moteur tire déjà trop. Effet secondaire aussi : gardien moins souvent posé au tir (− 3,8 points), corrigé en gardant l'erreur tant que le tireur arme.

**What to build :** reprendre l'erreur de placement du gardien selon Positioning (code du changement 3 du `L35`, à retrouver dans la session du 06/12/2026 ou à réécrire), avec un réglage qui ne gonfle pas le volume de tirs : par exemple une erreur surtout latérale, plus petite, ou une décision de tir qui lit la place du gardien avec la perception du tireur (erreur de lecture) plutôt qu'au centimètre près. Garder l'erreur tant que le tireur arme. Positioning : rôle à inscrire à la carte ; contexte du registre à décider avec le propriétaire (ADR 0002).

**Mesurer :** écart à la bissectrice par tranche de Positioning (indicateur déjà au banc), tirs par équipe, sorties de but, part cadrée, buts ; essai A/B gardiens forcés à 25 et à 80.

**Blocked by :** `L35`.

**Status:** livré (06/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 35 min |
| **Total (travail effectif)** | **2 h 20** |

Confiance : faible (interaction avec la décision de tir). Temps machine hors total : deux à trois séries de 100 matchs (≈ 19 min chacune sur le PC), essai A/B, suite complète.

## Acceptance criteria

- [x] Constantes proposées avant le code (celles du `L35`, validées par délégation : « je valide toujours tes recommandations », propriétaire, 03/12/2026)
- [x] Scène A/B : Positioning 99 s'écarte moins que 11 (test : 0,15 / 0,5 / 0,95 m en moyenne à 99 / 60 / 11)
- [x] Série : tirs par équipe dans le bruit (+ 0,51, IC [− 0,24 ; + 1,26]), écart à la bissectrice ordonné par tranche dans l'essai A/B (25 : 0,73 m ; 80 : 0,58 m, IC disjoints)
- [x] Rayon des attributs conforme à la carte ; déterminisme ; suite complète au compte attendu (4 148 passés, 5 ignorés, PC)

## Comments

### Réalisation (06/12/2026, PC)

**Explication simple.** Un gardien peu doué en placement se tient un peu à côté de sa place idéale ; un bon gardien y est presque exactement. Le tireur, lui, décide de frapper en voyant le gardien « à sa place » : il ne remarque pas un écart de moins d'un mètre. Le tir réel (visée, arrêt) se joue sur la vraie place du gardien. Un gardien mal placé encaisse donc davantage, sans que les attaquants tirent plus souvent.

**Code.**
- `gardien.positioning_error_m` (erreur moyenne 0,5 m à 60, − 0,01 m par point, bornée 0,15-0,95 m ; 0 sans notes ou sans la colonne Positioning, comme `rushing_out`), `gardien.placement_error` (distance uniforme de 0 au double, direction au hasard, flux `placement`, tirée toutes les 3 s, gardée tant que le porteur adverse arme : `shooter_arms`), `gardien.in_area` (place dans la surface), `gardien.as_read_by_shooter` (le gardien lu par le porteur, sans l'erreur).
- `BallState.keeper_errors` (erreur, prochain tirage) et `BallState.keeper_misplaced` (erreur appliquée au tick, seulement en état `placement`, effacée sinon), comme `keeper_rushes`.
- `cerveau._keeper` : place visée en `placement` décalée de l'erreur (après la passe d'approche ; les appuis posés jugent la place erronée). Face-à-face, sortie, tir en vol : sans erreur.
- `match._step_ball` (deux décisions du porteur) et `match._header_choice` : décision sur `as_read_by_shooter(keeper)` ; résolution (`_execute`) sur le vrai gardien.
- Carte des attributs : rôle du gardien inscrit à Positioning. Positioning reste dans la liste de transition du test de rayon (rôle hors registre, ADR 0002 ; recommandation par délégation : pas de contexte nouveau).

**Mesures (100 matchs appariés, `--processus 19`).** Avant : `L35b-c1-apres-100.json` (code livré du `L35b`, même machine) ; après : `L35c-apres-100.json` ; comparaison `L35c-comparaison.txt`.
- tirs par équipe 16,43 → 16,95 (+ 0,51, IC [− 0,24 ; + 1,26], bruit ; L35 : + 1,9 significatif) ; tirs de près − 0,14 (bruit) ;
- sorties de but + 0,27 par match (bruit ; L35 : + 2,5 significatif) ;
- écart à la bissectrice au tir + 0,07 m (significatif) ; tranche [0 ; 50[ + 0,29 m (significatif, n = 11), [50 ; 65[ + 0,06, [65 ; +[ + 0,06 (bruit) ;
- gardien posé au tir − 1,1 point (bruit) ; part cadrée + 1,3 point (bruit) ; buts + 0,35 (bruit) ; passes + 2,3 (bruit) ;
- tirs contrés − 2,8 points (significatif), tirs cadrés jugés à moins de 11 m + 0,72 par match (significatif) : petits, non expliqués ; à surveiller.

**Essai A/B** (`L35c-ab.py`, Positioning des seuls gardiens forcé à 25 et à 80, côté alterné à chaque match, `L35c-ab-100.json`) : écart à la bissectrice au tir 25 → 0,73 m [0,68 ; 0,77], 80 → 0,58 m [0,52 ; 0,63] : ordonné, intervalles disjoints.

**Déterminisme** : trois matchs de 15 min à graine fixée, deux exécutions, mêmes empreintes (`L35c-empreintes.txt`). **Suite complète** : 4 148 passés, 5 ignorés (NLG), PC, en parallèle, 2 min 49 (`L35c-suite.txt`) ; 5 tests ajoutés (`tests/test_v2engine_gardien.py`).

**Point à vérifier à l'écran** : gardien légèrement décalé de sa bissectrice (au plus 1,9 m), sur ses appuis quand le tireur arme.

**Durée** : estimée 2 h 20, réelle ≈ 2 h (analyse 35 min, développement 30, tests 20, intégration, mesures et documentation 35) : − 14 %. Temps machine hors total : deux séries de 100 matchs (≈ 19 min chacune), deux suites complètes (≈ 3 min), empreintes (≈ 1 min) ; série avant reprise du `L35b` (19 min gagnées).

#### Validation, passage 1 (06/12/2026)

- Expert : APPROVED_WITH_RESERVATIONS. Contrôle qualité : VALIDÉ. Décision de clôture : VALIDÉ (réserves acceptées : « J'accepte A1, A2, A3 », propriétaire, 06/12/2026).
- A1 (réserve) : le tireur ne lit jamais l'erreur, même à 1,9 m ; simplification à documenter, piste : masquer seulement la part sous un seuil (constante produit à proposer).
- A2 (réserve) : erreur tirée dans toutes les directions, pas surtout latérale ; écart A/B 25/80 de 0,15 m contre ≈ 0,35 m attendu ; si Positioning doit peser davantage, privilégier la composante perpendiculaire à la bissectrice.
- A3 (réserve) : tirs contrés − 2,8 points et tirs à faible xG en hausse (significatifs, non expliqués) ; à surveiller à la prochaine série touchant le tir.
- A4 (facultatif) : commentaire de `match.py` (« le gardien, devant le tireur, reste à sa vraie place ») devenu inexact pour la décision.
