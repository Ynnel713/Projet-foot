# L132: Viser la glissade de sa place (option (a) du `L129`) : contrat

**Status:** livré (13/12/2026), validé expert + QC (option (a) retirée, clos sans correction : critère d'arrêt de la section 7 franchi et confirmé, code annulé, décision du propriétaire ; clôture allégée, aucun fichier de `v2engine/`)

**Origine :** `L129` (arrêts de la ligne 3b, à moins de 1 m de sa place) ; `L131` (régime de la glissade mixte ; à l'écran, 6 arrêts avec demi-tour en 20 s). Décision du propriétaire du 12/12/2026 : option (a), garde de l'expert d'abord. **Classification : systémique** (loi de retour, trois rôles). Fusion après la porte de son thème. Le `L128` est fusionné dans `main` (12/12/2026, `a8f0f34`).

## 1. Hypothèse causale

- **Cause des arrêts** (établie au `L129`) : dans les trois rôles de retour, le joueur vise sa place à vitesse nulle (`cerveau.py:102`, rien n'est passé à `make` pour `tenir sa place`, `replacement` et `garde`). Or la place glisse : médiane 1,6 m/s, 90e centile 4,4 (`L131`). Il s'arrête dessus, puis repart quand elle s'éloigne.
- **Cause des sauts en conduite** (hypothèse, lue dans le code, non mesurée) : en possession, la place est `Bloc.reference` sans erreur de Positioning (`bloc.py:803-804`). Ses termes discontinus sont des candidats :
  - (i) la ligne perçue avec retard, lue dans un historique par paliers (`_line_for`, `bloc.py:709-726`) ;
  - (ii) le placement de construction, qui s'allume et s'éteint, avec un compte d'adversaires entier (`build_up`, `bloc.py:700-703`, 25b) ;
  - (iii) la largeur tenue, qui dépend de la situation (`_held_width`, 09b) ;
  - (iv) le changement de situation perçue, qui change de forme (`shapes_ball`).
- **Étape 0, sans code moteur** : attribuer chaque saut de 1 m ou plus à son terme. Faite au sous-ticket `L132a` (12/12/2026, 100 matchs) : 72 % des sauts viennent du placement de construction appliqué en tout ou rien, un défaut ; le reste est une glissade légitime.
  - Si un terme est un défaut, sa correction est une décision séparée du propriétaire. On ne le lisse pas (rustine, réserve de l'expert au `L131`).
  - Sinon, on passe à (a).

## 2. Changement proposé

- La vitesse visée sur sa place est celle de la place, au lieu d'un arrêt. C'est le mécanisme `target_velocity` du marquage et de la couverture.
- Cette vitesse est **bornée par son allure de retour**, déjà calculée (Work Rate, `replacement_intensity`). Pas de buff : il ne va jamais plus vite qu'aujourd'hui, et aucun attribut ne gagne de rôle (R1).
- Elle est **lissée** si la borne seule ne suffit pas (constante, section 6).
- La loi du dernier mètre du `L128` reste.

## 3. Effet attendu chiffré (100 matchs, PC, graines 0 à 99, contre la référence du `L128`)

| Métrique (sonde) | `L128` | Attendu |
|---|---|---|
| Arrêts 3b par minute (porte A) | 5,50 | 5,05 ou moins (niveau d'avant le `L128`) |
| Arrêts à moins de 1 m de sa place, par match (`L129`) | 2 017 | 1 900 ou moins (au moins la moitié de la hausse du `L128` effacée) |
| Cycles arrêt-départ-arrêt en 3 s ou moins, par match (`L129`) | 361 | 290 ou moins (au moins la moitié de la hausse effacée) |
| Demi-tours du joueur (plus de 90° entre deux fenêtres de 0,5 s), par minute de rôle | **4,84** (étape 0, 100 matchs ; moyenne des matchs 4,83 ± 0,07) | **4,36 ou moins** (baisse d'au moins 10 %), et sous ceux de sa place (12,50 à l'étape 0) |

- **Raison** : en suivant la vitesse de sa place, il ne passe plus sous 0,5 m/s que quand elle s'arrête elle-même.
- La métrique des demi-tours du joueur est celle de la sonde `mesures/L132-etape0.py` (`L132a`), la même pour les séries « avant » et « après ».

## 4. Effets secondaires surveillés

- **DC figés** (ligne 5, dette n° 1) : 5,21 par match au `L128`.
- **Coulissement** (ligne 6, dette n° 2) : 0,2617 au `L128`. Concerné directement : le rôle `replacement` sans ballon change aussi.
- **Ligne 3b**, lignes 1 à 15 de la porte A (`porte.py`).
- **Garde de volume** (dette n° 10) : km par joueur dans ± 5 % du `L128` ; course au-dessus de 19,8 km/h par poste dans ± 5 %.
- La ligne 4 n'est pas fiable avant le `L130` (étiquette) : rapportée sans verdict.

## 5. Plan de mesure

- Métriques, seuils et graines sont figés et commités **avant** la série « avant ».
- « Avant » : moteur du `L128`, sondes `L129` et `L131` (avec les demi-tours du joueur), plus les relevés de la porte A.
- « Après » : mêmes sondes, 100 matchs, graines 0 à 99, PC, comparaison appariée.
- Toute alerte est rejouée sur les graines 100 à 199, soit 200 matchs.
- **Si un correctif du placement de construction précède (a)** (réserve A1 de l'expert au `L132a`, acceptée par le propriétaire le 12/12/2026) : la série « avant » de (a) est rejouée sur ce nouveau moteur, mêmes graines 0 à 99, et les seuils des demi-tours sont refigés selon la même règle (−10 % pour l'effet, +5 % pour la garde) avant le code de (a). Les valeurs 4,84, 4,36 et 5,08 ne valent que pour le moteur du `L128`.
- Profils Work Rate 99 contre 11 : la borne ne doit pas créer d'écart d'allure nouveau à distance égale, critère 1 du `L128` (± 5 % pour Teamwork).

## 6. Constantes (soumises au propriétaire, une par une, avant le code)

- **C1, durée de lissage** de la vitesse de la place, **seulement si l'étape 0 et la borne ne suffisent pas**.
  - Proposition à justifier par la mesure : la plus courte durée qui ramène les demi-tours du joueur sous ceux de sa place.
  - Aucune valeur ne sera codée sans GO.
- Aucune autre constante : la borne vient de l'allure de retour existante.

## 7. Critères d'arrêt (une seule clôture, pas de seconde version)

- La ligne 3b ne remonte pas au-dessus de 5,50 par minute (bande de 5 %).
- Pas d'à-coups de direction : les demi-tours du joueur restent sous ceux de sa place et ne dépassent pas **5,08 par minute** (4,84 + 5 %, seuil figé à l'étape 0).
- DC figés non amplifiés : pas de hausse significative au-delà de la bande de 5 % contre le `L128`.
- Coulissement non dégradé : pas de baisse significative au-delà de 5 %.
- Si un critère échoue, ou si l'effet attendu de la section 3 n'est pas atteint : arrêt, retour au propriétaire, sans seconde version.

## Estimation

**4 h 35** = étape 0 1 h + code 30 min + tests 45 + sondes 30 + lecture et rapport 50 + clôture complète 80. Confiance : moyenne. Au-dessus du seuil de 4 h : l'étape 0 peut être détachée si le propriétaire le souhaite. Temps machine à part : environ 1 h 45 (étape 0 5 min ; « avant » et « après » environ 27 min chacune pour les sondes du `L129` et du `L131` ; porte A environ 45 min ; profils environ 18 min).

## Comments

- 12/12/2026, l'étape 0 est exécutée et clôturée à part, au sous-ticket `L132a` (choix du propriétaire : « Sous-ticket L132a »). Les seuils des demi-tours (sections 3 et 7) y sont mesurés et figés. Contrat toujours en attente de validation, aucun code.
- 12/12/2026, **décision du propriétaire** : « GO validation du contrat (a), A1 incluse. Mais exécution de (a) bloquée jusqu'à : correction construction → rejeu de la série « avant » sur le nouveau moteur (graines 0–99) → refige des seuils selon la règle A1 (−10 % effet, +5 % garde) → puis code de (a). » ; « Ordre : fusion L128 → ticket correction construction → rejeu/refige A1 → (a). » Ticket de la correction : `L133`.

## Rejeu de la série « avant » sur le moteur du `L133` (règle A1, 12/12/2026, PC, `main` `07a30c4`, branche `claude/v2-realisme-L132`)

- Demi-tours (sonde `mesures/L133-etape0.py`, relevé du `L133`, `mesures/L133-etape0c-lecture.log`, graines 0 à 99) : joueur **4,83** par minute de rôle (moyenne des matchs 4,82 ± 0,07) ; sa place **11,82**.
- Arrêts (sonde `L129-arrets.py`, `mesures/L132-avant-L129-100.json`, graines 0 à 99, 28,7 min) contre le `L128` : 3b 5,503 → **5,512** (identique à la porte A du `L133`, contrôle de cohérence) ; arrêts à moins de 1 m 2 017 → **2 046** par match ; cycles courts 361 → **363** par match.
- Glissade (sonde `L131-glissade.py`, `mesures/L132-avant-L131-10.json`, 10 matchs) : vitesse de la place sur 0,5 s, médiane 1,59 m/s, 90e centile 4,28, 99e 7,03 (`L128` : 1,56 ; 4,37 ; 9,16) ; sauts 12 % du déplacement de la place (17 %) ; changements de sens de la place 11,97 par minute (12,54).
- **Seuils refigés proposés** (règle A1 : − 10 % effet, + 5 % garde), soumis au propriétaire avant le code :
  - demi-tours du joueur : effet **4,35 ou moins** ; garde **5,07 au plus** et sous ceux de sa place (11,82) ;
  - garde 3b : **5,79 au plus** (5,512 + 5 %) ; effet 3b inchangé (5,05 ou moins) ;
  - effets absolus des arrêts inchangés : moins de 1 m, 1 900 ou moins ; cycles courts, 290 ou moins ;
  - références des gardes : porte A et banc du `L133` (`L133-apres-*`, DC figés 5,42, coulissement 0,261).
- 12/12/2026, **décisions du propriétaire** : seuils refigés : « Valider (Recommandé) » ; conception de Fred (DEC-026, niveau 2, troisième soumise, DEC-020) : « Accepter (Recommandé) » ; zone morte (DEC-027, niveau 3) : « A : suivre la cible (Recommandé) ». Périmètre élargi à `movement.py` (zone morte, tous les appelants) : gardes ajoutées, porte A lignes 1 à 15 sans alerte, arrêts à moins de 1 m de la cible pour presseur, marquage et couverture dans ± 5 %. Réévaluation de la restriction du niveau 2 de Fred à faire à la clôture.
- **Déclencheur de C1** (Fred, niveau 1, déclaré avant la série « après ») : C1 n'est demandé que si (a) un critère du contrat échoue et (b) la majorité de l'excès de demi-tours suit un saut de place de 1 m ou plus ; (a) sans (b) : arrêt et retour au propriétaire avec l'attribution.

## Gardes et lectures figées avant la série « après » (12/12/2026, 23 h 09, PC)

- **Code figé** pour la série : diff de `v2engine/bloc.py`, `cerveau.py`, `movement.py` (DEC-026, DEC-027) ; suite complète 4 442 passés, 5 ignorés (NLG). Un test corrigé : `test_v2engine_tacle_glisse.py`, scène du porteur figé à 6 m/s déclarés (il avance désormais à sa vitesse, ballon au pied) ; la scène corrigée passe sur l'ancien et le nouveau `movement.py`.
- **Effet** (section 3, seuils refigés) : demi-tours du joueur 4,35 ou moins (sonde `mesures/L133-etape0.py`) ; 3b 5,05 ou moins ; arrêts à moins de 1 m de sa place 1 900 ou moins par match ; cycles courts 290 ou moins (sonde `mesures/L132-contact.py`, qui reprend la sonde du `L129`).
- **Arrêt** (section 7) : 3b au plus 5,79 ; demi-tours du joueur au plus 5,07 et sous ceux de sa place ; DC figés et coulissement dans ± 5 % (porte A, références `L133-apres-100`, `-trace-`, `-suivi-`, `-bloc-` ; banc `L117-apres-100` pour la ligne info) ; porte A, lignes 1 à 15, sans alerte (garde de DEC-027) ; volume (critères déclarés `mesures/L132-criteres.txt`, `bench_series --comparer --criteres` contre `L133-apres-100.json`) dans ± 5 % ; rôles de contact (presseur, marquage, couverture) : arrêts à moins de 1 m de la cible, par minute de rôle, dans ± 5 % (sonde `L132-contact.py`, « avant » sur `main` `07a30c4`, copie `C:\simulafoot-series\L132-avant`) ; profils (critère 1 du `L128`, `L126-decomposition.py` puis `L128-critere1.py`) : Teamwork dans ± 5 % par tranche, Work Rate positif par tranche.
- **Règle de lecture** (`docs/agents/portes.md`) : alerte = hors de la bande **et** écart significatif ; rejouée sur les graines 100 à 199 ; si elle persiste, arrêt et retour au propriétaire. Hors bande sans écart significatif : rapporté, n'arrête pas.
- **Lectures sans seuil** : lecture (a) de DEC-025 (sonde `L133-etape0.py`) ; sauts de place tous termes. L'attribution des demi-tours aux sauts de place (déclencheur de C1) n'est calculée que si un critère des demi-tours échoue. La part des pas où la borne coupe la vitesse de la place, lecture proposée par Fred, n'est pas mesurée (pas de sonde ; rapportée comme non exécutée).
- Empreinte sha256 de `mesures/L132-criteres.txt` : `4075166fac842379a42192125997ecc20b7c6e482e9f6d636ef614b5debbb61b`.

## Résultats et arrêt (13/12/2026, PC ; sonde `mesures/L132-contact.py`, qui reprend celle du `L129` ; avant = `main` `07a30c4`)

| Métrique | Graines 0 à 99 : avant → après | Graines 100 à 199 : avant → après | Seuil | Verdict |
|---|---|---|---|---|
| Arrêts 3b, par minute | 5,512 → **6,020** (+ 9,2 %, ± 1,0 %) | 5,541 → **6,031** (+ 8,9 %, ± 0,7 %) | garde 5,79 ; effet 5,05 | **critère d'arrêt franchi**, confirmé |
| Arrêts à moins de 1 m de sa place, par match | 2 046 → 2 261 | 2 045 → 2 275 | effet 1 900 | non atteint (hausse) |
| Cycles courts (3 s ou moins), par match | 363 → 488 | 363 → 492 | effet 290 | non atteint (hausse) |
| Presseur, arrêts à moins de 1 m de la cible, par minute | 1,46 → 1,06 (− 27 %) | 1,48 → 1,05 (− 29 %) | ± 5 % | hors bande, sens favorable |
| Marquage, idem | 1,72 → 1,40 (− 19 %) | 1,73 → 1,40 (− 19 %) | ± 5 % | hors bande, sens favorable |
| Couverture, idem | 1,04 → 0,80 (− 23 %) | 1,02 → 0,78 (− 23 %) | ± 5 % | hors bande, sens favorable |

- **Lecture** (sans code) : le joueur colle à sa place (part du temps à moins de 0,5 m : 18 % → 26 %), mais il reprend les arrêts et les départs de la place elle-même : départs à moins de 0,5 m de sa place 98 → 741 par match ; arrêts de moins de 0,5 s 618 → 825. L'hypothèse du contrat (« il ne passe plus sous 0,5 m/s que quand elle s'arrête elle-même ») se vérifie, mais la place s'arrête et change de sens souvent (12 changements de sens par minute, `L131`) : suivre sa vitesse transmet ces à-coups au joueur, que le retard de la loi du dernier mètre filtrait.
- **Non exécutés** (arrêt avant) : demi-tours (`L133-etape0.py`), banc, porte A, profils.
- **Section 7 appliquée** : arrêt, retour au propriétaire, sans seconde version (code annulé ensuite, voir la section suivante).

## Décision du propriétaire après l'arrêt (13/12/2026, avis de Fred, niveau 3, DEC-028)

- **Avis de Fred** : diagnostic juste sur le fond ; une vitesse suivie exactement passe par zéro à chaque changement de sens de la place (environ 12 par minute), le retard de la loi du dernier mètre filtrait ces allers-retours ; la zone morte (DEC-027) seule est neutre sur la 3b (sans (a), la vitesse visée reste nulle, `movement.py`) ; part propre de l'estimateur (pics après les sauts de place, remises à zéro) plausible, non mesurée. Erreur reconnue dans DEC-026 : l'inertie borne l'amplitude, elle ne supprime pas les passages par zéro.
- **Décisions du propriétaire** :
  - option (a) : « Retirer (Recommandé) » ; code annulé (moteur et tests revenus à `main` `07a30c4`), diff archivé `mesures/L132-option-a.diff` ; pas de C1 ni de seconde version ;
  - zone morte : « Ticket séparé (Recommandé) » ; ticket `L134` (systémique, attend la porte A), diff de départ `mesures/L132-zone-morte.diff` (avec la correction de la scène du tacle glissé) ;
  - diagnostic des changements de sens de la place : « Plus tard » ; ticket `L135` ouvert en attente ;
  - restriction du niveau 2 de Fred : « Maintenir (Recommandé) » (DEC-026, sa troisième décision de niveau 2, a échoué à son critère).
- **Leçon** inscrite dans `docs/agents/revision-feuille-de-route.md`, section 9.
- **Non exécutés** : demi-tours, banc, porte A, profils (aucune décision n'en dépend, Fred).

## Durée

Estimation : 4 h 35, puis 5 h avec la zone morte. Réel : environ 4 h (rejeu et refigeage 30 min, avis de Fred et décisions 30, code 40, tests 40, sondes et critères 40, lecture de l'arrêt et documentation 30), plus la clôture allégée. Écart (− 30 %) : arrêt au premier relevé « après », sans porte A ni clôture complète. Temps machine : environ 2 h 10 (sonde des arrêts 29 min, glissade 3, sonde de contact 4 × 20 min, suites complètes 3 × 4 min, interruption d'une série par la fin de session).
- 13/12/2026, **clôture allégée** (`/valider-ticket-simulafoot`, base `07a30c4`, fichier revu `mesures/L132-contact.py`, empreinte `30eba4f4…`) : expert APPROVED (passage 1) ; QC VALIDÉ ; décision de clôture VALIDÉ. Aucune anomalie bloquante. Facultatives de l'expert : A1, les baisses des rôles de contact viennent de la série combinée, à ne pas reprendre comme effet chiffré du `L134` sans série de la zone morte seule (reporté au `L134`) ; A2, journaux de comparaison en encodage de la console (à rediriger en UTF-8). Observation du QC : empreinte des critères non recalculée faute d'outil (recalculée par la session : identique, `4075166f…`).
