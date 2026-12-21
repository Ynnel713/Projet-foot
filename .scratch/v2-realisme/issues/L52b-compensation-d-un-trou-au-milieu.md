# L52b: Compensation d'un trou au milieu (base mesurée d'abord)

**Status:** livré (22/12/2026), validé expert + QC ; clos en mesure seule (aucun fichier de `v2engine/` ni de `tests/`), issue négative (DEC-222), étape 2 (correctif) non créée, dette D-59 ; phase 2 (défense), rang du `L52`, après `L52a`.

**Origine :** découpage du `L52` au lancement, DEC-217 (décision du propriétaire du 21/12/2026 : « Oui, découper ») : `L52a` (défense du centre en retrait, `v2-realisme/10h`) → `L52b` (ce ticket, ticket fusionné `v2-realisme/10i`). Base mesurée d'abord, correctif à la cause seulement si le défaut est confirmé ; clôture propre.

**Blocked by :** `L52a` (ordre seulement, pas de dépendance de code). **Bloque :** la porte 2 (`L54`).

**Ce que le ticket doit changer à l'écran (si la base confirme le défaut) :** le milieu défensif sort presser loin de sa place et un attaquant adverse entre dans l'axe devant la surface : un relayeur ou, à défaut, un défenseur central (si un autre central couvre) vient combler la place, au lieu de laisser l'axe vide.

**Constat du code (21/12/2026) :** la détection des trous du ticket `v2-collectif/09` ne surveille que les places des postes `DC`, `LB`, `RB` (`defense._HOLE_POSTES`, `v2engine/defense.py:215` ; boucle de `_compensate`, `:901`) ; la place du milieu défensif (`MDC`) n'est jamais un trou. Mécanique à reprendre si le défaut est confirmé : temps d'arrivée, Teamwork, un tirage par trou (ticket 09).

## Contrat (écrit avant la série)

Contrat de l'étape 1 (base) : DEC-222 (avis de Fred, niveau 1, 21/12/2026), écrit avant la série. Seuils d'instrument, aucun n'est une constante produit ; aucun repère réel pour les seuils (à dire tel quel au rapport) ; 30 % et 10 points repris du DEC-218 pour la cohérence, 5 m repris du rayon « place tenue » du ticket 09. Sonde : `.scratch/v2-realisme/mesures/l52b_sonde_trou.py`.

- **Classification :** étape 1 diagnostic, mesure seule (aucun fichier de `v2engine/` ni de `tests/`) ; étape 2 (correctif) seulement sur issue positive, avec son propre contrat et un nouvel avis de Fred (vraisemblablement niveau 3 : lecture d'attribut « compenser », Teamwork 0,6 et Positioning 0,4 non validés ; MC ajouté à `_rank` ; réemploi des seuils 10, 5 et 20 m du ticket 09). **Critère d'arrêt :** une seule série de sonde, graines 0 à 99, PC, 18 processus ; graines 100 à 199 seulement si l'issue est ambiguë ou la puissance insuffisante ; aucune seconde version de la sonde après lecture.
- **Effet attendu à l'écran et indicateur qui le mesure (DEC-187) :** le MDC sorti, un attaquant reçoit dans l'axe devant la surface ; un relayeur ou un central doit être près de lui. I1 compte les réceptions sans aucun défenseur de champ à 5 m ou moins du receveur.
- **Zone Zaxe (décisive) :** 16,5 à 30 m de la ligne de but défendue, écart latéral au centre du but `PITCH_WIDTH_M / 6` au plus (tiers central de la largeur, 11,33 m). **Zaxe' (sensibilité) :** même profondeur, écart latéral 20,16 m au plus.
- **Situation S :** réception, premier pas où un joueur de champ adverse devient porteur (temps de réception) après une passe de son équipe, en jeu courant (passeur sans coup de pied arrêté ni remise en jeu en cours), point de réception dans Zaxe ; positions lues après le pas, comme à l'écran (convention du `L52a`).
- **Strates, au premier pas de la passe en vol** (moment où `_compensate` voit le receveur à son point de réception, `v2engine/defense.py:625-631`), place = `bloc.reference(mdc, porteur virtuel, DEFENSE_PLACEE, now_s)`, l'appel exact du moteur : **S1 (décisive)** au moins un MDC de l'équipe qui défend « sorti » (`line_exit` vrai) ; **S0 (témoin)** chaque MDC à 5 m ou moins de sa place ; **Sint (rapportée)** sinon. Équipes sans MDC comptées et rapportées, hors I1. Rapportés par strate : nombre de MDC, rôle du MDC sorti (presseur, couvreur, marqueur, compensateur, zone de surface, lecteur de passe, sans rôle — sorti du bloc ou non).
- **I1 (décisif) :** part des réceptions de S1 sans défenseur de champ à 5 m ou moins du receveur.
- **Rapportés au même pas :** I1 à 3 m ; I1 dans Zaxe' ; place vide (aucun défenseur de champ à 5 m ou moins de la place du MDC calculée au départ de la passe) ; Zaxe vide ; distance et poste du défenseur le plus proche ; tir du receveur en 3 s et buts (volumes, jamais décisifs) ; entrées d'attaquants sans ballon dans Zaxe en S1 et en S0, libres à 5 m au pas d'entrée.
- **Indicateurs de cause**, pour chaque réception I1 de S1 : clone sans tirage de `_compensate` qui lit les entrées réelles de l'appel du moteur au même pas (liste des libres, `previous`, niveaux) et ses sorties (compensateurs choisis), avec le MDC comme poste surveillé ; candidats : MC (rang 0, proposé au `10i`), puis DC à condition qu'un autre DC reste à 5 m ou moins de sa place (rang 1) ; clauses du moteur (10 m, place dans sa moitié et plus près du but que le ballon, aucun coéquipier à moins de 5 m de la place, menace non marquée à 20 m ou moins, arrivée plus délai de réaction avant l'attaquant). Acceptation attendue 1 − Π(1 − `follow_probability`) sur les candidats libres à temps, sans tirage. Classement exclusif, dans l'ordre : **C4** trou non détecté (clause qui bloque rapportée ; position de la place rapportée) ; **C1** au moins un candidat libre au moment de `_compensate` (rôle pris après : zone de surface, suiveur du pressing d'équipe, compté libre) arrive à temps ; **C2** un candidat arriverait à temps mais tient déjà un rôle (presseur, couvreur, marqueur, compensateur, lecteur) ; **C3** aucun candidat n'arrive avant l'attaquant. Rapportés aussi : le même classement au pas où le trou s'ouvre (sensibilité), l'acceptation moyenne en C1. Deux MDC sortis : le premier dans l'ordre des joueurs est classé, le cas est compté.
- **Issues (DEC-108) :**
  - **Positive (cause visée) :** I1(S1) ≥ 30 % avec borne basse > 20 %, ET S1 − S0 ≥ 10 points avec IC de la différence excluant 0, ET C1 ≥ 50 % des réceptions I1 de S1 → contrat du correctif (étendre la détection à la place du MDC), nouvel avis de Fred, constantes et poids au propriétaire.
  - **Défaut, cause ailleurs :** condition sur I1 remplie, S1 − S0 ou C1 non rempli → pas de correctif dans ce ticket, dette nommée (`docs/DETTES.md`), porteur selon la cause dominante (C2 : structure du marquage, lien D-57, porteur à nommer à la porte 2 ; C3 : compacité du bloc ; C4 : place de référence du bloc ou `10d2` ; S1 ≈ S0 : défaut indépendant du MDC, lien D-57 et `L189`) ; retour au propriétaire à la porte 2.
  - **Négative :** borne haute de l'IC de I1(S1) < 30 % → dette nommée pour la lecture résiduelle, pas de correctif.
  - **Ambiguë :** IC qui chevauche un seuil → graines 100 à 199, puis le propriétaire tranche.
- **Puissance :** au moins 300 réceptions en S1 et 300 en S0, demi-largeur de l'IC à 95 % de I1(S1) ≤ 7,5 points ; sinon graines 100 à 199 ; si elle reste insuffisante, ou moins d'une réception S1 par match : la rareté est le résultat (fréquence rapportée), dette « situation rare » et propriétaire. **IC :** bootstrap par match, 2 000 rééchantillonnages, graine 20261221.
- **Validation de la sonde (DEC-185), avant la série :** empreintes identiques à `L188-l99-sonde-100.json` (moteur `fb274824`, inchangé depuis, mesure seule) ; contrôle de recalcul à 0 écart (le clone, MDC exclu et lisant les tirages Teamwork réels après l'appel, retrouve chaque compensateur réel DC, LB, RB ; les places recalculées égalent la référence portée par les rôles du moteur au même pas) ; autotest en scène (I1, C1 à C4, S0) ; 10 cas vérifiés à la main par catégorie ; atteignabilité sur les graines 100 à 109, sans fixer de seuil ; aucun appel à `_willing`, `placement_error`, `leaves_the_bloc`, ni aux flux `PLACEMENT` et `PERCEPTION`. Point 5 du DEC-185 : le contrefactuel simule un comportement absent du moteur, utilisé pour la cause seulement.

## Validation de la sonde (DEC-185), avant la série

- **Neutralité :** essai de 2 matchs (graines 0 et 1) : empreintes identiques à `L188-l99-sonde-100.json`, 2 sur 2.
- **Contrôle de recalcul à 0 écart :** sur l'essai, 94 992 appels de `_compensate` relus ; le clone (postes et rangs du moteur, accords Teamwork relus juste après l'appel, erreur de placement du titulaire relue par `Bloc.error_at`, sans tirage) retrouve les 11 951 compensations réelles : 0 écart, 0 tirage absent ; 325 119 références de place portées par les rôles, 0 hors recalcul.
- **Autotest en scène :** géométrie de Zaxe et Zaxe' ; strates S1 (MDC sorti de 22 m vers l'avant), S0, Sint (8 m, ou plus bas que sa place), sans MDC ; I1 vrai sans défenseur à 5 m, faux avec un milieu à 4,1 m ; C1 (MC libre à 6 m de la place, la place étant à 13,4 m du receveur ; à moins de 5 m, la place serait déjà tenue), C2 (le même MC marque ailleurs), C3 (MC à 25 m), C4 (menace à plus de 20 m ; place pas plus près du but que le ballon), DC candidat seulement si l'autre DC tient sa place. OK.
- **Atteignabilité** (graines 100 à 109, hors série, aucun seuil tiré) : S1 avec I1 vrai 7, S1 avec I1 faux 30, S0 74, Sint 118 réceptions dans Zaxe ; parmi les 7 I1 de S1 : C1 0, C2 0, C3 1, C4 6 (C1 et C2 non atteintes sur l'essai, rapporté tel quel).
- **Cas vérifiés à la main :** exemples imprimés (`.scratch/v2-realisme/mesures/L52b-validation-exemples-100-109.log`), recalculés hors de la sonde depuis les seules positions imprimées par `.scratch/v2-realisme/mesures/l52b_verif_main.py` (défenseur le plus proche, I1, Zaxe vide, place vide, cohérence de la strate, clause C4 « place pas plus près du but que le ballon ») : 44 sur 44 identiques (10 par catégorie quand la catégorie en compte autant : S1 I1 vrai 7, S1 I1 faux 10, S0 10, Sint 10, C3 1, C4 6) ; tolérance sur la distance 0,015 m (positions imprimées arrondies au centimètre : deux écarts de 0,010 et 0,013 m au premier passage, avec une tolérance de 0,01 m). Un cas vérifié aussi de bout en bout par la session (match 100, t = 195,7 s : central à 6,40 m, MC à 9,0 m, Zaxe tenue par ce central, place vide, MDC presseur à 10,18 m de sa place, place à 32,9 m du but contre 26,5 m pour le receveur).
- **Précision d'instrument (écrite avant la série) :** strate et cause se lisent au premier pas de la passe en vol, sur les positions d'avant le déplacement (celles que voit la défense), réception et I1 sur les positions d'après le pas (celles de l'écran) ; la « place vide » se lit sur la place calculée au départ de la passe. Deux MDC sortis : le premier dans l'ordre des joueurs est classé, le cas est compté.
- **Essai vu avant la série (DEC-185, point 4) :** l'essai de neutralité (graines 0 et 1, dans la série) a imprimé l'analyse complète (S1 2,5 réceptions par match) ; le contrat était écrit avant ; aucun seuil n'en vient.
- **Empreinte de la sonde :** sha256 `b8389c3e5d81…` (vérification à la main : `fd5f3a19eb53…`), code figé pour la série.

## Résultat de la base (22/12/2026)

Données `.scratch/v2-realisme/mesures/L52b-base-100.json`, journal `L52b-base-100.log` (100 matchs, graines 0 à 99, PC, 18 processus, 17,9 cœurs effectifs, 15,6 min ; sonde `b8389c3e5d81…`). **Validité :** empreintes identiques à `L188-l99-sonde-100.json` 100 sur 100 ; contrôle de recalcul : 4 455 156 appels de `_compensate`, 695 054 compensations réelles retrouvées par le clone, 0 écart, 0 tirage absent ; 15 217 419 références de place, 0 hors recalcul. Réceptions dans Zaxe' écartées : passeur non retrouvé 344, sans instantané de passe 213, coup de pied arrêté ou remise 57.

| Indicateur (à la réception, dans Zaxe) | S1 (MDC sorti, décisive) | S0 (MDC à sa place, témoin) | Sint | Sans MDC |
|---|---|---|---|---|
| Réceptions (par match) | 379 (3,79) | 583 (5,83) | 1 404 (14,04) | 1 650 (16,50) |
| **I1 receveur sans défenseur à 5 m** | **19,3 % [15,2 ; 23,5]** | 15,1 % [12,3 ; 18,0] | 17,2 % [15,3 ; 19,1] | 18,7 % [16,8 ; 20,6] |
| Sans défenseur à 3 m | 50,1 % | 49,1 % | 50,4 % | 50,2 % |
| I1 dans Zaxe' (sensibilité) | 23,2 % | 20,8 % | 22,6 % | 24,0 % |
| Zaxe vide | 2,4 % | 2,2 % | 2,4 % | 1,9 % |
| Défenseur le plus proche (médiane ; poste le plus fréquent) | 3,01 m ; DC 54 % | 2,97 m ; DC 54 % | 3,02 m ; DC 47 % | 3,01 m ; DC 47 % |
| Tir du receveur en 3 s ; buts | 12,7 % ; 5 | 14,8 % ; 8 | 14,6 % ; 26 | 12,1 % ; 16 |

S1 − S0 (I1) : + 4,2 points [− 0,8 ; + 9,3]. En S1 : place du MDC sorti vide à la réception 63,6 % ; un MDC 175, deux MDC 204 (deux sortis 45) ; rôle du MDC sorti : sans rôle 218 (dont 19 sortis du bloc), marquage 68, presseur 54, couverture 11, lecteur de passe 9. **Cause des 73 réceptions I1 de S1 (au départ de la passe) :** C1 0, C2 0, C3 13 (17,8 %), C4 60 (82,2 % : place du MDC pas plus près du but que le ballon 47, place déjà tenue 12, place au-delà de la moitié 1) ; au pas où le trou s'ouvre (sensibilité) : C1 2, C2 3, C3 25, C4 43. Entrées sans ballon dans Zaxe, libres à 5 m au pas d'entrée : 49,6 % en S1 (64,4 par match), 38,2 % en S0 (106,6 par match). Témoins : buts 5,97, tirs 35,46 par match (moteur d'aujourd'hui, inchangé).

**Issue (règle du contrat) : négative.** Borne haute de I1 en S1 (23,5 %) sous 30 % ; puissance tenue (379 réceptions en S1 et 583 en S0, au-dessus de 300 ; demi-largeur 4,2 points ≤ 7,5 ; 3,79 réceptions S1 par match ≥ 1). À l'écran : quand le milieu défensif est sorti et qu'un attaquant reçoit dans l'axe devant la surface, un défenseur est à 5 m ou moins de lui dans quatre réceptions sur cinq, le plus souvent un central ; l'axe vide décrit par le `10i` n'est pas observé dans le moteur d'aujourd'hui, et la part de receveurs seuls ne dépend pas nettement de la place du MDC (S1 − S0 non significatif, quatre strates entre 15 et 19 %). Le recalcul confirme qu'étendre la détection des trous à la place du MDC ne changerait presque rien à ces réceptions : aucun relayeur libre n'arriverait à temps (C1 0 sur 73) ; le trou n'est même pas détecté dans 82 % des cas (C4) : dans 64 % (47 sur 73), le receveur est déjà plus près du but que la place du MDC, c'est-à-dire entre le milieu et la défense, où combler cette place ne le couvrirait pas ; dans 16 % (12 sur 73), la place est déjà tenue par un coéquipier. **Suite (DEC-108) :** pas de correctif, étape 2 non créée ; lecture résiduelle en dette D-59 (receveur dans l'axe devant la surface libre à 5 m dans environ 17 % des réceptions, toutes strates confondues, et libre à 3 m dans environ 50 % ; réception entre les lignes, au-delà de la place du milieu ; lien avec la poche entre les lignes du `10d2`, déclassé en attente d'un repère réel, et avec D-57), relecture à la porte 2.

Seuils d'instrument sans repère réel (dit tel quel) ; aucun repère réel trouvé pour la part de réceptions libres dans cette zone.

**Points à vérifier à l'écran :** aucun changement de jeu ; à l'occasion d'un visionnage, un attaquant qui reçoit entre le milieu et la défense, sans défenseur à 5 m (D-59).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (avis de Fred) | 30 min |
| Sonde de base et validation (DEC-185) | 50 min |
| Lecture de la base, documentation | 30 min |
| Correctif à la cause, tests, série avant/après (si la base confirme) | 1 h 30 |
| **Total (travail effectif)** | **3 h 20** |

Confiance : moyenne. Hypothèses : sonde reprise de celle du `L52a` ; cascade limitée à deux niveaux, comme au ticket 09.
Temps machine, non compté : série de base 100 matchs (environ 10 min), série après (environ 10 min), suite complète (environ 7 min).

Durée réelle (mesure seule) : 2 h 20 contre 1 h 50 estimées pour la partie diagnostic (analyse et contrat 30, sonde et validation 75, lecture et documentation 35) ; partie correctif (1 h 30) non engagée ; total 2 h 20 contre 3 h 20 (− 30 %, cause : issue négative, correctif non créé ; partie diagnostic + 27 %, sonde plus lourde que celle du `L52a` : enveloppe de `_compensate` et clone contrôlé à 0 écart). Temps machine : essai de 2 matchs, exemples de 10 matchs, série de 100 matchs (15,6 min), suite complète.

## Acceptance criteria

- [x] Contrat écrit avant la série : classification, critère d'arrêt, hypothèses et issues (DEC-108, DEC-222)
- [x] Sonde validée avant la série (DEC-185) : empreintes identiques au moteur d'aujourd'hui, clone de `_compensate` à 0 écart, autotest en scène, 44 cas vérifiés hors de la sonde
- [x] Base mesurée sur 100 matchs (PC, graines 0 à 99) : issue négative, dette D-59
- [x] Partie correctif sans objet (issue négative, aucun code moteur) : ni constante, ni série avant/après, ni batterie, ni registre des couches à changer
- [x] Suite complète passée : PC, 22/12/2026, en parallèle (`-n 18`), 7 min 43 : 4 570 passés, 5 ignorés (tests NLG), égal à l'attendu après le `L188`
- [x] Durée réelle relevée : 2 h 20 contre 3 h 20 (− 30 %, correctif non engagé ; diagnostic 2 h 20 contre 1 h 50, + 27 %), `docs/agents/suivi-estimations.md`

## Comments

- 22/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 RÉDACTION : part de la clause « place pas plus près du but que le ballon » reportée à 82 % au lieu de 64 %, 82 % étant le total C4 ; corrigée dans le ticket, D-59 et `docs/NEXT_ACTIONS.md`) ; QC VALIDÉ (réserves non bloquantes : 614 réceptions de Zaxe' écartées, rapportées ; C1 et C2 non atteintes à la validation ; sonde non rejouée par le QC).
- 22/12/2026, passage 2 : expert APPROVED (A1 corrigée et vérifiée contre `L52b-base-100.log:25`) ; clôture VALIDÉ (`cloture.py decision`, base `46ef8af3`, empreinte `2d380aa0…`).
