# L57a: Ballon laissé descendre seulement si c'est possible

**Status:** livré (23/12/2026), validé expert + QC

**Origine :** découpage du `L57` au lancement (DEC-249, Fred niveau 3), propriétaire, 23/12/2026 : « Découper en trois (Recommandé) ». Phase 2, avant la porte 2 (`L54`). Porteur de la dette D-78 et de la condition de la réserve A1 du `L55c`.

**Blocked by :** `L55c`. **Bloque :** `L57b`, `L57c`, porte 2 (`L54`).

## What to build

**Effet attendu à l'écran :** un joueur seul sous un ballon aérien ne le laisse plus filer quand il est trop rapide pour être pris de la poitrine ; il le joue de la tête. Quand c'est possible, il le laisse descendre et le contrôle.

**Cause :** le choix « laisser descendre » (43i) est offert sans vérifier que le ballon descend à la poitrine avant de sortir de la portée du joueur.

- Condition : à partir du contact, le bas du ballon passe sous la poitrine (`portee.player_body_ceiling_m`) avant la sortie de la portée (`match._reach_window`, vol prolongé au-delà du pas). Sinon, geste de la tête, par la voie du ballon disputé (43i). Aucune constante, aucun attribut nouveau.
- Même cause, dans le pas : si le ballon atteint la poitrine avant la fin du pas en cours, il est pris à cet instant ; il ne l'était pas quand il sortait de la portée avant le pas suivant (résultat dépendant du pas de calcul).

## Contrat (écrit avant le code et avant la série « après », 23/12/2026)

- **Classification :** local (condition de faisabilité absente d'un seul choix).
- **Indicateur direct :** part des ballons laissés descendre que le joueur touche ensuite le premier (`l57_sonde.py`).
- **C1 :** 75 % ou plus, borne basse à 95 % de 68 % ou plus (base 51,4 % [47,9 ; 55,1], 701 cas ; Fred, sans repère réel).
- **C2 :** batterie des 12 indicateurs sans alerte, gardes des dettes dans leur bande (DEC-155), contre le moteur du `L55c`.
- **Lecture sans seuil, réserve A1 du `L55c` :** ballons nés d'une attente du front contre les autres, à faisabilité égale. Puissance déclarée : à la base, 49 contre 324 cas faisables ; un écart de moins d'environ 15 points n'est pas détectable.
- **Témoins :** têtes par match et par geste, ballons laissés descendre, duels aériens, buts, tirs, face-à-face (règle 4) ; receveurs qui reprenaient un ballon jugé impossible.
- **Critère d'arrêt :** C1 ou C2 non tenu : arrêt et retour au propriétaire, pas de seconde version. Alerte de batterie : rejeu sur les graines 100 à 199.
- **Constantes :** aucune.

## Base et diagnostic M1 (moteur du `L55c`, `3c8b1e1f`, 100 matchs, graines 0 à 99, PC, empreintes 100 sur 100)

- `L57-base-100.log` : 7,01 ballons laissés descendre par match ; repris par lui 51,4 %, coéquipier 26,2 %, adversaire 18,1 %, arrêt 4,3 %. Ballon de 0 à 5 m/s 93,1 %, 5 à 8 m/s 62,9 %, 8 à 11 m/s 49,5 %, plus de 11 m/s 0 % (35 cas).
- `L57-m1-100.log`, règle de Fred écrite avant (faisable à 75 % ou plus, infaisable à 35 % ou moins : coder) : **faisable 81,5 % [77,0 ; 85,3] (373 cas), infaisable 17,1 % [13,5 ; 21,0] (328 cas)**.
- Validation de la sonde (DEC-185) : 6 matchs d'essai, empreintes 6 sur 6, traces lues à la main ; un critère écarté avant usage (`aerial_attack(...).on_time`, 98 % « pas à temps », il ignore la portée).
- Reste connu : faisable et ballon adverse 60,9 % (46 cas), non-receveur de l'équipe du ballon 66,7 % (21 cas). Pas de correction ici (Fred : cause non établie, environ 0,1 ballon par match) ; résidu noté dans D-78 (soldée), lu par le `L57c`.

## Ce qui a changé

- `match._chest_instant` : instant où le ballon passe sous la poitrine, ou rien s'il sort de la portée avant ; seul calcul.
- `match._step_loose_ball` : « laisser descendre » offert seulement si cet instant existe ; sinon geste de la tête (même voie que le ballon disputé). Instant dans le pas en cours : le joueur est remis dans l'ordre des contacts, et un autre peut toucher le ballon avant lui.
- `decision`, `cerveau` et attributs inchangés ; aucun tirage nouveau.

## Résultats (100 matchs, graines 0 à 99, PC, 18 processus ; `L57a-apres-sonde-100.log`, `L57a-lecture.log`, `L57a-batterie.log`, `L57a-comparaison.log`)

| Critère | Attendu | Mesuré | Verdict |
|---|---|---|---|
| C1 | 75 % ou plus, borne basse 68 % | 51,4 % → 90,5 % [87,1 ; 93,4] (398 cas) | tenu |
| C2 | batterie sans alerte, gardes dans la bande | 0 alerte ; gardes vertes | tenu |

- **Aucun contrôle perdu :** 7,01 → 3,98 ballons laissés descendre par match, mais 3,60 repris par le joueur avant comme après ; ce qui disparaît, ce sont les ballons qui filaient, vers l'adversaire mais aussi vers un partenaire (point suivant). Laissés descendre puis touchés par l'adversaire : 1,27 → 0,18 par match.
- **Ballons qui arrivaient à un partenaire :** laissés descendre puis touchés d'abord par un coéquipier, 1,84 → 0,17 par match (184 puis 17 cas en 100 matchs). Le joueur intermédiaire joue maintenant ces ballons de la tête ; le sort de ces têtes n'est pas mesuré (un dégagement de la tête est repris par son équipe 31 % du temps ; part des remises inconnue). Passes, toutes : non perdues + 0,06 point ± 0,22, aucune dégradation visible (`L57a-comparaison.log`). Lecture confiée au `L57c`.
- **Réserve A1 du `L55c` :** à la base et à faisabilité égale, nés d'une attente 65,3 % [52,2 ; 77,8] contre 84,0 % [79,9 ; 87,8] (`L57-m1-100.log`), soit 18,7 points d'écart ; il a disparu après (cause probable, non isolée : poitrine prise dans le pas en cours). Après, à faisabilité égale (seuls les ballons faisables sont laissés descendre), nés d'une attente 92,6 % [84,5 ; 98,3] (54 cas) contre 90,1 % [86,7 ; 93,3] (344) : aucun écart visible ; un écart de moins de 15 points n'était pas détectable.
- **Conséquence :** plus de têtes ; dégagements de la tête 5,49 → 6,82 par match (+ 24,2 %, hors bande ± 10,9 %, seul volume qui sort), attendu du mécanisme ; ils partent encore du sol et droit devant (`L57b`, D-80).
- **Têtes par geste (témoin) :** + 2,17 têtes par match (± 1,3 ; significatif brut, pas après contrôle des fausses découvertes) ; part des dégagements + 3,3 points, des remises - 3,5, des tirs + 0,2 (`L57a-comparaison.log`).
- **Receveurs visés jugés « impossible » (témoin, base `L57-m1-100.log`) :** 35 cas en 100 matchs, repris par lui 62,9 %, mais presque toujours plus tard, en courant après (2,9 % en 0,5 s) ; ils jouent maintenant le ballon de la tête : environ 0,2 reprise par match remplacée par une tête.
- **Témoins (règle 4) :** buts 5,69 → 6,05 (+ 6,3 %, bande ± 12,8 %), tirs par équipe 17,20 → 16,92 (- 1,6 %), face-à-face 19,04 → 19,51 (+ 2,5 %, bande ± 6,3 %) ; duels aériens 16,11 → 15,41 (- 4,3 %, bande ± 6,0 %). Aucune baisse des buts.
- **Cumul à lire à la porte 2 :** contre le moteur du `L191` (`L57a-batterie-contre-L191.log`), buts 5,34 → 6,05, + 13,3 % pour une bande de ± 13,4 % : tout près de la borne, hausse probable du `L55c` et du `L57a` ensemble, non démontrée.
- **Déterminisme :** 18 matchs rejoués sans sonde, empreintes 18 sur 18 (`L57a-empreintes.log`).
- **Non vérifié à l'écran.**

## Décisions de Fred

- Niveau 3 : découpage (propriétaire, 23/12/2026 : « Découper en trois (Recommandé) »). Niveau 2 : condition de faisabilité, appliquée ; critère d'arrêt C1 tenu. Niveau 1 : mesure M1.
- Pas de branche nouvelle dans `cerveau` pour le joueur de l'équipe qui n'a pas lancé le ballon (cause non établie).
- Ajout de Claude, à relire par l'expert : contact de la poitrine pris dans le pas en cours (résultat indépendant du pas, test demandé par Fred).

## Tests

- 4 tests nouveaux (`tests/test_v2engine_laisser_descendre.py`), trois en échec avec l'ancien comportement et une garde : ballon trop rapide joué de la tête ; instant exact et indépendant du pas ; poitrine atteinte dans le pas ; quatrième, ajouté à la demande du contrôle qualité : 240 chutes balayées, le joueur n'est jugé qu'une fois quel que soit l'arrondi (garde, il passait déjà).
- 3 tests existants adaptés, premier passage de la suite en échec (`L57a-suite-1.txt`) parce qu'ils décrivaient l'ancienne règle : `test_v2_portee.py` (deux scènes à 30 m/s : le ballon ne peut pas descendre à la poitrine, il est maintenant joué de la tête ; la tranche tête est vérifiée sur la hauteur du contact) et `test_v2_point_attaque_aerien.py` (ballon atteint de la tête puis repris de la poitrine dans le même pas : la tranche se lit au choix du geste).
- Suite complète (PC, 23/12/2026, deux parties lancées en parallèle, 5 min 58) : 4 687 passés (4 662 + 25), 5 ignorés, 0 échec (`L57a-suite.txt`) ; 4 683 au `L55c`, + 4.

## Estimation

1 h 45 (analyse et mesures 40 min déjà faites, développement 20, tests 15, mesures et lecture 15, documentation et revue 15 ; confiance moyenne). Machine à part : environ 60 min.

**Réel :** environ 55 min de travail effectif (- 48 %), estimé sur l'horloge (99 min écoulées, attentes machine et revues déduites) ; écart : diagnostic et sonde communs aux trois lots, correctif de 25 lignes. Un passage de revue en plus. Machine : séries environ 45 min, trois suites 18 min.

## Comments

- 23/12/2026, passage 1 : expert `APPROVED_WITH_RESERVATIONS` ; contrôle qualité `REFUSÉ`.
  - A1 (FOND) : ballons qui arrivaient à un partenaire, maintenant joués de la tête, non déclarés et non mesurés. **Acceptée par le propriétaire le 23/12/2026 : « Accepter A1 (Recommandé) »** ; écrite aux résultats, mesurée par le `L57c`.
  - A2, A3 (RÉDACTION) : D-78 et écart de la base à faisabilité égale, corrigées. A4 (facultatif, commentaires sur `cushion`) : au `L57b`.
  - Refus du contrôle qualité (remise en boucle possible du joueur à l'arrondi du seuil de la poitrine) : prémisse démentie. `let_drop` est posé avant la remise dans l'ordre des contacts, donc `_contact_ceiling` rend la poitrine et `z_contact` y est ramené : 184 280 chutes balayées, arrondi au-dessus 71 691 fois à l'état brut, 0 fois avec le plafond du moteur ; l'expert conclut de même. Couverture de test insuffisante : fondée, quatrième test ajouté.
- 23/12/2026, passage 2 : expert `APPROVED_WITH_RESERVATIONS` (seule A1, déjà acceptée par le propriétaire ; A5, rédaction de la section Tests, corrigée) ; contrôle qualité `VALIDÉ` (motif de refus retiré) ; clôture `VALIDÉ`.
