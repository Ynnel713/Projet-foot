# L113: Suivi du pressing d'équipe stable (P1 révisé par le `L112b`)

**Origine :** `L112` (audit du déplacement sans ballon, 10/12/2026, 100 matchs, PC) : un attaquant resté dans les 25 m du but est marqué par l'équipe un pas, puis plus au suivant (ou l'inverse) : 4,2 changements de rôle par joueur et par minute (27 %), et avec le marquage gagné ou perdu pour une autre raison, 40 % des changements de rôle et 57 % des allers-retours en 2 s. Le presseur, la couverture et les zones gardent leur titulaire (`DefensiveRoles._keep`) ; le marquage non (`_closest_to`, `defense.py`).

**Décision du propriétaire (10/12/2026) :** « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »

**Révision par le `L112b` (10/12/2026, validé expert + QC) :** le marquage des attaquants à 25 m ou moins du but n'est pas en cause (6 pas sans marqueur sur 1 147 454, 100 matchs, PC). Le clignotement relevé au `L112` est le **suivi du pressing d'équipe** (`DefensiveRoles.update`, fin : les partenaires dont le tirage de Teamwork suit prennent en marquage un receveur à `FOLLOW_M` = 15 m ou moins du porteur) : 2,02 changements de rôle par joueur et par minute, 23 % des allers-retours en 2 s ; 57 % des lâchers quand le receveur sort du rayon de 15 m (plafond : 68 % de ces lâchers ont lieu pendant une passe, où la sonde mesure depuis la position et le moteur depuis le point de réception ; ballon tenu, sûrs : 18 % des lâchers).

**What to build :**
1. Diagnostic d'abord (sonde du `L112b`) : « sorti du rayon » mesuré depuis le point de réception du moteur pendant les passes ; part réelle du seuil de 15 m.
2. Une seule correction, si le diagnostic la confirme : le suiveur en place garde son receveur au-delà de `FOLLOW_M` d'une marge, la distance qu'il parcourt en `HOLD_MARGIN_S` (hystérésis du même type que celle du central, `_leaves_uncovered`) ; sans constante produit nouvelle ; toute constante nouvelle est proposée au propriétaire avant le code.

**Mesure avant/après** (100 matchs par état, mêmes graines, PC) : changements de rôle et allers-retours (sonde `scripts/sonde_trace_sans_ballon.py`), invariants par rôle du `L112b` aux paliers de 5 et 10 m/s (tableau du `L112b`, même sonde, PC) ; effets secondaires : pressing, couverture, compacité du bloc, fatigue, transitions (buts, xG, tirs), attaquants. **Si la couverture ou le pressing se dégradent : arrêt et retour au diagnostic.**

**Blocked by :** aucun (`L112b` livré le 10/12/2026).

**Lien :** `L112` (P2 à P4 ensuite, dans l'ordre, une correction par ticket), `L98b`, `L54` (validation de la défense).

**Status:** livré (10/12/2026), validé expert + QC (variante étroite, après refus de la première version) ; branche `claude/v2-realisme-L113` (depuis `main`, `a7d8517`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse (d'après le `L112b`) | 20 min |
| Développement | 40 min |
| Tests de scène | 40 min |
| Mesures et lecture (effets secondaires compris) | 1 h |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 20** |

Confiance : faible (dépend du diagnostic depuis le point de réception). Temps machine à part : sonde de trace et banc avant/après (environ 20 et 10 min par état, PC), suite complète.

## Acceptance criteria

Posés avant le code (10/12/2026). Références : sonde `scripts/sonde_trace_sans_ballon.py` et `scripts.bench_series`, 100 matchs par état, mêmes graines, PC.
- [x] Diagnostic : lâchers au rayon mesurés depuis le centre du moteur (porteur, ou point de réception), ventilés en « centre du rayon déplacé » et « receveur sorti », et part dans la marge du titulaire (distance parcourue en `HOLD_MARGIN_S`). La correction n'est faite que si au moins la moitié des lâchers au rayon tombent dans cette marge (essai sur 20 min : 69 %)
- [ ] Changements de rôle dus au suivi du pressing (avant : environ 2,0 par joueur et par minute) en baisse d'au moins 20 % ; allers-retours dus au suivi (avant : environ 0,75 par minute) en baisse d'au moins 20 %
- [ ] Pressing et couverture non dégradés (récupérations, pressings d'équipe et leurs suites, couvertures, banc) : aucun écart significatif défavorable ; sinon arrêt et retour au diagnostic
- [ ] Invariants du `L112b` (défense marquage et replacement, paliers de 5 et 10 m/s ; arrêts) sans hausse significative ; compacité, distances et charge, buts et xG en transition, attaquants dans le bruit
- [x] Sans constante produit nouvelle ; tests de scène (le suiveur garde son receveur dans la marge, le lâche au-delà) ; déterminisme (deux exécutions, mêmes empreintes, PC) ; suite complète passée

## Comments

### Rapport (10/12/2026)

**Diagnostic avant correction** (sonde, 100 matchs, PC, `mesures/L113-trace-avant-100.log`, centre du rayon comme le moteur : porteur, ou point de réception de la passe) : 185 741 lâchers au rayon ; **70,5 % dans la marge du suiveur en place** (distance qu'il parcourt en `HOLD_MARGIN_S`, environ 2,5 m), pour un seuil de 50 % posé avant le code. Cause : le centre du rayon glisse ou saute (passe, nouveau porteur) dans 80,5 % des lâchers, dont 42,7 % avec un dépassement de 1 m ou moins (le point de réception bouge pendant la passe) ; le receveur qui s'éloigne vraiment au-delà de la marge : 0,4 %.

**Correction** (`v2engine/defense.py`, `DefensiveRoles.update`, pressing d'équipe ; 13 lignes) : un receveur que son suiveur suivait au tick précédent (`following`, nouveau champ d'état, pas une constante) reste candidat jusqu'à `FOLLOW_M` plus la distance que ce suiveur parcourt en `HOLD_MARGIN_S` (vitesse de pointe, Pace) ; un receveur nouveau n'est pris qu'à `FOLLOW_M`. Même marge que le titulaire du presseur et que l'hystérésis du central. Aucune constante nouvelle. Test de scène `test_the_follower_in_place_keeps_his_receiver_within_his_margin` (échoue sans la correction). Déterminisme : deux exécutions, même empreinte (`a3a071e9…`, match 3, 20 min, PC).

**Mesures avant/après** (100 matchs par état, mêmes graines, PC ; sonde `L113-trace-avant/apres-100`, banc `L113-avant/apres-100`, `L113-comparaison.log`) :

| Indicateur | Avant | Après | Écart |
|---|---|---|---|
| Changements de rôle dus au suivi du pressing (par joueur et par minute) | 2,02 | 1,58 | − 22 % (critère − 20 %) |
| Allers-retours dus au suivi (par minute) | 0,75 | 0,42 | − 44 % (critère − 20 %) |
| Lâchers au rayon | 185 741 | 142 797 | − 23 % |
| Défense, replacement : arrêts / cible ≥ 10 m/s (par minute) | 9,99 / 36,0 | 9,85 / 35,4 | stable |
| Défense, marquage : rôle quitté / allers-retours (par minute) | 30,97 / 7,30 | 27,39 / 5,84 | en baisse |
| Défense, presseur et couverture : invariants | — | — | identiques à 1 % près |
| Pressings suivis d'une récupération en 5 s | — | + 0,3 point | non significatif |
| Couverture du presseur | — | − 0,06 point | non significatif |
| Compacité autour du ballon, buts, buts en transition, buts dans les 15 s d'une perte | — | — | non significatifs |
| Distance au-dessus de 19,8 km/h par joueur | AD 1 678 m, AG 1 825, LB 705, MDC 750 | + 46, + 50, + 21, + 33 m | **significatif, + 3 à 4 %** |
| km par joueur (AD, AG, LB, RB) | 14,6 à 15,0 ; LB 12,2 | + 0,11 | **significatif, + 0,8 %** |
| Contre-pressings par match | 177,1 | + 3,9 | significatif, + 2 % |
| Ballon libre : épisodes disputés par match | environ 509 | − 31,5 | **significatif, − 6,2 %** (réserve A2 de l'expert) |
| Ballon libre : désignations de chasseur par match | 651,7 | − 37,9 | **significatif, − 5,8 %** |
| Ballon libre repris par l'équipe qui l'avait | — | − 1,4 point | significatif |
| Contacts francs par match | 1 045 | + 22,9 | **significatif, + 2,2 %** |
| Passes réussies | — | − 0,39 point | significatif |

Lecture : la correction fait ce qu'elle vise (le suiveur ne lâche plus son receveur à la limite pour le reprendre), sans dégrader le pressing ni la couverture : pas d'arrêt. Contrepartie : les suiveurs restent plus longtemps sur leur receveur et courent un peu plus (+ 3 à 4 % de haute intensité pour les ailiers, latéraux et MDC, + 0,8 % de km), sur une charge déjà au-dessus du réel (14,6 à 15 km pour un ailier, connu, chantier charge à part). Critère « distances et charge dans le bruit » non tenu : à soumettre au propriétaire (accepter, ou compenser ailleurs). Texture du jeu (réserve A2 de l'expert) : le suiveur plus proche à la réception transforme une partie des ballons libres en contacts ou en interceptions (ballons libres disputés − 6 %, contacts francs + 2 %, passes réussies − 0,4 point) ; plausible, à soumettre au propriétaire avec la charge.

Durée : environ 2 h 30 de travail effectif pour 3 h 20 estimées.

### Revue de la première version et décision du propriétaire (10/12/2026)

Expert APPROVED_WITH_RESERVATIONS (`L113-expert-1.md` : A1 charge en hausse, critère 4 non tenu ; A2 texture du jeu ; A3 facultatif, marge accordée par receveur et non au seul titulaire ; A4 facultatif, lisibilité de la sonde). QC REFUSÉ (critère 4, charge ; refus 1, journalisé).

Décision du propriétaire : « Décision : je refuse la correction L113 en l’état. Ne lève pas le refus QC par acceptation. Garde L113 ouvert. Implémente la variante étroite : la marge ne s’applique que lorsque le centre du rayon de 15 m glisse pendant une passe, et seulement pendant cette passe. Supprime le 0,3 s : ce n’est pas une constante acceptable ; utilise un temps déjà existant (durée de passe, latence de perception/décision) ou dérive-le, sans nouvelle constante. Remesure sur 100 matchs, mêmes graines : clignotement (changements de rôle, allers-retours), charge (haute intensité, km) par rôle, texture (ballons libres, contacts, passes), pressing/couverture, compacité, buts/xG en transition, saccades. Critères bloquants : charge dans le bruit et pressing/couverture intacts. Si la charge reste au-dessus, arrête et reviens au diagnostic. Aucun commit avant acceptation. L114 attend la clôture de L113. »

**Variante étroite, modèle (posé avant le code)** : pendant une passe en vol seulement, le centre du rayon est le point de réception, qui glisse avec le ballon ; le suiveur en place (celui qui suivait ce receveur au tick précédent) le garde s'il est à `FOLLOW_M` ou moins du point de réception tel qu'il était au premier tick de cette passe (point d'ancrage). La marge est donc le glissement du centre lui-même, sans temps ni constante : `HOLD_MARGIN_S` n'est plus lu ici. Ballon contrôlé, ballon libre ou nouvelle passe : ancrage oublié, `FOLLOW_M` strict. Seul le suiveur en place en profite (A3) : un autre suiveur ne prend pas ce receveur au-delà de `FOLLOW_M`.

**Critères de la variante, qui remplacent les cases ci-dessus pour la variante (bloquants en gras ; état coché dans le rapport de la variante)**, mêmes graines que l'état « avant » (`L113-avant-100`, `L113-trace-avant-100`), PC :
- **charge (distance au-dessus de 19,8 km/h, km) par poste : aucun écart significatif défavorable** ; sinon arrêt et retour au diagnostic ;
- **pressing et couverture intacts** (pressings suivis d'une récupération en 5 s, couverture du presseur, pressings d'équipe, contre-pressings) ;
- clignotement : changements de rôle et allers-retours dus au suivi en baisse (sans seuil imposé, mesure rapportée) ;
- texture (ballons libres, contacts, passes), compacité, buts et xG en transition, saccades (arrêts, cible ≥ 5 et ≥ 10 m/s) : rapportés.

### Rapport de la variante étroite (10/12/2026)

**Code** (`v2engine/defense.py`) : champ d'état `pass_anchor` (receveur visé, point de réception au premier tick de la passe), remis à None ballon contrôlé ou libre ; pendant la passe, un receveur au-delà de `FOLLOW_M` du point courant reste candidat s'il est à `FOLLOW_M` du point d'ancrage et que son suiveur du tick précédent est en place, et seul ce suiveur peut le prendre (A3). `HOLD_MARGIN_S` n'est plus lu par le suivi ; aucune constante, aucun temps. Tests de scène : `test_the_follower_keeps_his_receiver_while_the_reception_point_glides` (échoue sans la correction) et `test_no_margin_for_a_receiver_who_runs_away_or_a_new_one`. Déterminisme : deux exécutions, même empreinte (`dbf6bad1…`, match 3, 20 min, PC). Suite complète, PC : 4 397 passés, 5 ignorés (NLG).

**Mesures** (100 matchs, mêmes graines que l'état avant, PC ; `L113-etroite-trace-apres-100`, `L113-etroite-apres-100`, `L113-etroite-comparaison.log`) :

| Indicateur | Avant | Variante étroite | Première version |
|---|---|---|---|
| **Charge : distance au-dessus de 19,8 km/h par poste** | — | **aucun écart significatif** (AD + 10 ± 35 m, AG + 11 ± 37, LB + 12 ± 23, MDC + 7 ± 26, MC − 18 ± 26) | AD + 46, AG + 50, LB + 21, MDC + 33 (significatifs) |
| **Charge : km par poste** | — | **aucun écart significatif** (+ 0,02 à + 0,08 ± 0,08 à 0,12) | + 0,11 (significatifs) |
| Sprints par joueur | — | aucun significatif sauf RB − 0,78 ± 0,7 (baisse) | AG, MDC + 1 |
| **Pressings suivis d'une récupération en 5 s** | — | **+ 0,18 ± 0,37 point, non significatif** | + 0,3 point |
| **Couverture du presseur** | — | **+ 0,02 ± 0,35 point, non significatif** | − 0,06 point |
| Pressings d'équipe ; contre-pressings | — | + 3,5 ± 12 ; + 2,9 ± 3,9, non significatifs | − 2,7 ; + 4,4 (significatif) |
| Clignotement : changements de rôle dus au suivi (par minute) | 2,02 | 1,73 (− 14 %) | 1,58 (− 22 %) |
| Clignotement : allers-retours dus au suivi (par minute) | 0,75 | 0,59 (− 21 %) | 0,42 (− 44 %) |
| Lâchers au rayon | 185 741 | 170 912 (− 8 %) | 142 797 (− 23 %) |
| Défense, marquage : rôle quitté / allers-retours (par minute) | 30,97 / 7,30 | 29,46 / 6,61 | 27,39 / 5,84 |
| Saccades (sonde : arrêts, cible ≥ 5 et ≥ 10 m/s), replacement, presseur, couverture | — | identiques à 2 % près | identiques à 1 % près |
| Texture : ballons libres disputés par match | environ 509 | − 28,3 ± 6,1 (significatif, − 5,6 %) | − 31,5 (− 6,2 %) |
| Texture : désignations de chasseur par match | 651,7 | − 35,7 ± 7,5 (significatif) | − 37,9 |
| Texture : contacts francs par match | 1 045 | + 12,8 ± 12 (significatif, + 1,2 %) | + 22,9 (+ 2,2 %) |
| Texture : passes réussies | — | − 0,18 ± 0,25 point, non significatif | − 0,39 point (significatif) |
| Compacité autour du ballon | — | − 0,03 ± 0,08 m, non significatif | non significatif |
| Buts ; buts en transition ; buts dans les 15 s d'une perte | — | − 0,27 ± 0,59 ; − 0,25 ± 0,36 ; − 0,13 ± 0,36, non significatifs | non significatifs |
| xG neutre par match | — | − 0,15 ± 0,31, non significatif | — |

Lecture : les deux critères bloquants sont tenus (charge dans le bruit à tous les postes, pressing et couverture intacts). Le clignotement baisse moins que dans la première version (− 14 % de changements de rôle, − 21 % d'allers-retours) : la variante étroite ne traite que le glissement du centre pendant la passe, pas le receveur qui sort du rayon ballon au pied. Reste un effet de texture significatif : moins de ballons libres disputés (− 5,6 %) et un peu plus de contacts (+ 1,2 %), à soumettre au propriétaire.

Durée : variante environ 1 h 10 pour 1 h 15 estimée ; avec le correctif A1 et la série refaite, total du ticket environ 4 h 50 pour 4 h 35 estimées (3 h 20 + 1 h 15 annoncée pour la variante), + 5 %.

### Deuxième revue et correctif A1 (10/12/2026)

Expert, deuxième passage (`L113-expert-2.md`) : APPROVED_WITH_RESERVATIONS. A1 réserve : un receveur gardé au-delà de `FOLLOW_M` dont le suiveur en place n'était plus disponible arrêtait toute la boucle de suivi (`break`), et les autres receveurs n'étaient plus suivis à ce tick ; A2 réserve : texture du jeu (à faire accepter par le propriétaire) ; A3 facultatif : cases du ticket périmées (corrigé : les cases d'origine sont décochées, les critères de la variante font foi) ; A4 facultatif : lignes fusionnées dans la sonde (corrigé).

**Correctif A1** : pour ce receveur, `continue` au lieu de `break`. Test de scène `test_a_receiver_beyond_the_radius_does_not_stop_the_others_being_followed` (échoue sans le correctif). Déterminisme : deux exécutions, même empreinte (`99e4a0e8…`, match 3, 20 min, PC). Série refaite (le comportement change) : `L113-etroite2-trace-apres-100`, `L113-etroite2-apres-100`, `L113-etroite2-comparaison.log` (100 matchs, mêmes graines que l'état avant, PC).

| Indicateur (écart à l'état avant) | Variante corrigée |
|---|---|
| **Charge : distance au-dessus de 19,8 km/h par poste** | **aucun écart significatif** (AD − 10 ± 36 m, AG − 1 ± 34, LB + 7 ± 22, MDC + 12 ± 21, MOC − 37 ± 45) |
| **Charge : km par poste ; sprints** | **aucun écart significatif** (+ 0,00 à + 0,07 km) |
| **Pressings suivis d'une récupération en 5 s ; couverture du presseur** | **− 0,21 ± 0,39 point ; − 0,09 ± 0,45 point, non significatifs** |
| Pressings d'équipe ; contre-pressings | + 0,2 ± 13 ; − 1,3 ± 4,1, non significatifs |
| Changements de rôle dus au suivi (par minute) | 2,02 → 1,69 (− 16 %) |
| Allers-retours dus au suivi (par minute) | 0,75 → 0,58 (− 23 %) |
| Lâchers au rayon | 185 741 → 169 733 (− 9 %) |
| Saccades (sonde : arrêts, cible ≥ 5 et ≥ 10 m/s, replacement, marquage, presseur, couverture) | identiques à 2 % près |
| Compacité ; buts ; buts en transition ; buts dans les 15 s d'une perte ; xG neutre | non significatifs |
| Texture : ballons libres disputés par match | − 30,5 ± 5,9 (significatif, − 6 %) |
| Texture : désignations de chasseur par match | − 37,6 ± 7,4 (significatif) |
| Texture : ballon libre repris par l'équipe qui l'avait | − 0,61 ± 0,56 point (significatif) |
| Texture : contacts francs par match | + 14,5 ± 11 (significatif, + 1,4 %) |
| Texture : passes réussies | + 0,13 ± 0,25 point, non significatif |

Critères bloquants de la variante tenus (charge dans le bruit à tous les postes, pressing et couverture intacts). Effet de texture significatif, à accepter par le propriétaire (réserve A2).

### Clôture (10/12/2026)

Expert, troisième passage (`L113-expert-3.md`, empreinte `98bf9d96…`) : APPROVED_WITH_RESERVATIONS ; réserve A1 : texture des seconds ballons (ballons libres disputés − 6 %, contacts francs + 1,4 %) ; facultatifs : A2 marge non bornée sur une passe longue (à surveiller), A3 ligne vide en trop dans le test. QC : VALIDÉ (variante ; le REFUSÉ de la première version reste au journal, non levé par acceptation). Réserve A1 acceptée par le propriétaire : « J'accepte, clôture ». Décision de clôture : VALIDÉ.

À surveiller (P2 à P4) : texture des seconds ballons ; passes longues ; clignotement restant ballon au pied (receveur qui sort du rayon), volontairement non traité. Suite : `L114` (Teamwork, une lecture pour l'écart toléré et le retard de ligne).
