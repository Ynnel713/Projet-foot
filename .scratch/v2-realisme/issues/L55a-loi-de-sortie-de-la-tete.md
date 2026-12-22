# L55a: Loi de sortie de la tête (choc tête contre ballon, cou, élan, départ à hauteur de tête) — remise de la tête

**Status:** livré (22/12/2026), validé expert + QC ; correctif local (fusion dans `main` sur GO du propriétaire)

**Origine :** découpage du `L55` au lancement (DEC-228, décision du propriétaire du 22/12/2026 : « 4. a) »), anciens `v2-realisme/15c2` (physique de la tête) et `15c4` (remise de la tête) pour la loi de sortie et la précision ; état au contact : `L55b` ; timing du saut et hauteur de contact : `L55c`. Phase 2 (défense), rang du `L55`.

**Blocked by :** aucun. **Bloque :** `L55b`, `L55c`, `L56`, `L57`, `L58`, `L80` (repris du `L55`).

## Constats du code (22/12/2026, branche `claude/v2-realisme-staging`, moteur `fb274824`, établis par lecture)

- Geste choisi au contact de la tête par un double aux notes du geste neutres (`decision.header_twin`, Passing, Technique, Crossing, Finishing, Long Shots à 50 ; `v2engine/match.py:1742`, `_header_choice`).
- Exécution (`match._head`, `match.py:1765`) : le ballon est posé au sol (`_ground`, z = 0) puis la remise est une passe au sol ordinaire du double (`_execute` → `possession.pass_launch`) : vitesse tirée de la distance (arrivée à environ 6 m/s, plafond 30 m/s), écart de direction et de longueur selon Passing 50, divisé par `one_touch_precision` (Technique 50).
- La vitesse et la direction du ballon reçu, l'orientation du corps, l'élan et la hauteur du contact ne jouent aucun rôle ; Heading n'est lu nulle part.

## Décisions du propriétaire (22/12/2026)

- Modèle (DEC-229, Fred niveau 3) : « Tout valider », après les remarques du propriétaire : « La force de la tête dépend d'où vient le ballon et de où le joueur veut placer sa tête » ; « exact je suis d'accord » (cou tordu et élan dans le `L55a`).
- Contexte « remise de la tête » : Heading 0,7, Passing 0,3 (« 2. b) je vois plus passing comme la passe au pied mais 30% me semblent correct »).
- Strength écartée de la puissance de la tête (« 3. a) »).
- Constantes validées (« Tout valider ») : restitution tête-ballon e = 0,7 ; vitesse de la tête u = 2,5 m/s (Heading 11) à 5 m/s (Heading 99), linéaire.

## Modèle (DEC-229)

- **Choc tête lourde contre ballon**, dans le plan horizontal : la tête frappe le long de la normale n du plan de frappe à la vitesse V_tête = vitesse horizontale du corps (élan) + u_eff·n ; vitesse relative w = v_in − V_tête ; composante normale de w renversée × e, composante tangentielle conservée ; v_out = V_tête + w'. Le joueur choisit n (recherche déterministe à une dimension, aucun tirage) pour que v_out parte dans la direction visée.
- **Cou tordu :** u_eff = u·cos φ, φ angle entre n et l'orientation du corps (`player.facing`) ; u_eff = 0 au-delà de 90° (reste la restitution).
- **Plafond :** la vitesse jouée est celle de la passe actuelle (`pass_launch`), plafonnée par la vitesse maximale du choc ; le joueur peut amortir (u plus faible, jusqu'à 0). Une remise longue sur un ballon mou arrive court : limite physique.
- **Départ** à la hauteur du contact (`z_contact`), plus à z = 0 ; vitesse verticale tirée du point visé.
- **Précision :** loi de passe (`pass_error_sigmas`) avec la note du contexte « remise de la tête » (Heading 0,7, Passing 0,3) à la place de Passing ; `one_touch_precision` (Technique) retirée pour la tête (précision calculée une seule fois) ; pression × Composure gardée ; dosage dans la course sur Passing (`dosage_quality`, autre effet).
- **Décision cohérente avec l'exécution :** `_header_choice` évalue la remise avec la même note et le même plafond.
- **Hors périmètre :** tir de la tête (30 m/s gardés, `L56` puis `L32`, D-18) ; dégagement (`L57`) ; état au contact (`L55b`) ; timing et hauteur de contact (`L55c`). La fonction de vitesse maximale est exposée pour eux.

## Contrat (écrit avant la série de base, 22/12/2026)

- **Classification :** local (cause unique : l'exécution de la tête n'existe pas, une seule couche) ; fusion dans `main` sur validation individuelle et GO du propriétaire.
- **Critère d'arrêt :** gradient de Heading absent ou inversé dans la scène 99 contre 11 ; ou une remise au-dessus du plafond ; ou un indicateur de la batterie fixe (12 clés) ou une garde de dette hors de la bande DEC-155 ; ou part des remises qui arrivent au visé en baisse de plus de 15 points contre la base sans que le plafond physique l'explique. Arrêt et retour au propriétaire, pas de seconde version.

### Base (mesure seule, sonde neutre)

Sonde `.scratch/v2-realisme/mesures/l55a_sonde.py` : enveloppes de `match._head` et `match._step_ball` (lecture seule, aucun tirage) ; empreintes identiques à `L65a-base-100.json` exigées (moteur inchangé depuis `fb274824`). Unité : remise de la tête (geste « remise »). Pour chacune : vitesse horizontale reçue, angle de déviation (ballon reçu / départ), vitesse de départ, z de départ et z du contact, écart angulaire entre le départ et la direction du visé, angle entre le départ et l'orientation du corps, vitesse du corps, Heading, premier joueur suivant à toucher le ballon (visé, coéquipier, adversaire, aucun en 6 s).

Base attendue (constat du code) : z de départ nul dans 100 % des remises ; vitesse de départ sans lien avec la vitesse reçue ; aucun écart selon Heading.

### Résultats de la base (22/12/2026, moteur `fb274824`, graines 0 à 99, PC, 18 processus, 15,5 min)

Fichiers : `.scratch/v2-realisme/mesures/L55a-base-100.log` et `.json` ; essai de 2 matchs (empreintes 2/2) avant la série.

- **Neutralité :** empreintes identiques à `L65a-base-100.json` : 100/100.
- **Remises :** 1 381 (13,81 par match) ; z du contact médian 2,31 m ; z de départ nul : 100 %.
- **Vitesse :** reçue médiane 9,52 m/s, départ médian 10,30 m/s ; corrélation départ / reçue − 0,044 (pente − 0,107) ; déviation 30-150° : 62,8 % des remises, au-delà de 150° : 36,3 %, sous 30° : 0,9 %.
- **Corps :** angle départ / corps médian 48,9°, au-delà de 90° : 5,3 % ; vitesse du corps médiane 0,66 m/s.
- **Issues :** visé 82,3 % [80,3 ; 84,4], coéquipier 9,2 %, adversaire 7,6 %, arrêt de jeu 0,8 %, aucun 0,1 %.
- **Par Heading :** 0-50 : au visé 84,3 % [80,8 ; 87,6], écart médian 4,98° ; 51-64 : 81,0 %, 5,49° ; 65-99 : 81,4 % [78,3 ; 84,6], 5,56° (aucun gradient, conforme au constat).
- **Témoins par match :** buts 5,97, tirs 35,46, têtes 20,31 (remises 13,81, dégagements 4,92, tirs 1,58).
- **Lecture :** base conforme au constat du code (départ au sol, vitesse sans lien avec le ballon reçu, Heading sans effet).

### Résultats après (22/12/2026, moteur `fb274824` + `L55a`, graines 0 à 99, PC, 18 processus)

Fichiers : `L55a-apres-100.json` / `.log` (`bench_series`, 10 min), `L55a-sonde-apres-100.json` / `.log` (sonde, 14,9 min), `L55a-batterie.log` (`scripts.porte batterie` contre `L188-apres-100.json`, même moteur que la base, PC) ; copie de série `C:\simulafoot-series\L55a-apres` (empreinte de `v2engine/` identique à l'arbre de travail : `ba07e482…`).

- **Départ :** z de départ = z du contact ± 0,05 m : 100 % (1 602 remises) ; z de départ nul : 0 %.
- **Plafond :** au-dessus du plafond du choc : 0 sur 1 602.
- **Vitesse :** départ médian 9,68 m/s (base 10,30) ; corrélation départ / reçue 0,071 (base − 0,044) : faible en série, la vitesse jouée reste celle de la passe (arrivée à environ 6 m/s), le plafond ne mord que sur les remises longues ou les ballons mous ; la loi du choc se vérifie sur le plafond (tests unitaires).
- **Issues :** visé 90,2 % [88,8 ; 91,6] (base 82,3 %), coéquipier 1,9 % (9,2), adversaire 6,1 % (7,6), arrêt de jeu 1,8 % (0,8).
- **Par Heading :** au visé 0-50 : 85,9 % [83,3 ; 88,5] ; 51-64 : 88,8 % ; 65-99 : 94,1 % [92,2 ; 95,9] (base : 84,3 / 81,0 / 81,4 %) : gradient apparu (+ 8,2 points entre les classes extrêmes) ; écart au visé médian 10,5° / 9,4° / 9,4° (la direction du visé ignore le jeu dans la course : le dosage lit désormais le vrai Passing, le double ne le neutralise plus).
- **Volume :** 16,02 remises par match (base 13,81, + 16 %) : la remise est jugée avec sa loi (sans la précision de première neutre) ; jamais une cible.
- **Batterie des 12 indicateurs (DEC-155) : 0 alerte.** Compacité + 0,3 %, distance défense-milieu + 0,1 %, hauteur du bloc + 0,2 %, pressings récupérateurs − 1,2 %, couverture du presseur + 0,3 %, défense préventive + 0,5 %, tirs adverses après une perte + 1,3 %, hors-jeu − 7,2 % (bande ± 12,5 %), course rapide + 0,5 % ; témoins (règle 4) : buts − 10,2 % (5,97 → 5,36, bande ± 12,1 %, baisse rapportée sans alerte), tirs par équipe + 1,6 %, face-à-face + 3,2 %.
- **Gardes des dettes :** ballons libres 125,3 → 126,1 (+ 0,7 %), course rapide DC + 0,2 %, MDC + 1,4 % : dans la bande ; série courante du registre `docs/agents/gardes-dettes.json` passée à `L55a-apres-100.json`.
- **Déterminisme :** 3 matchs rejoués dans l'arbre de travail, empreintes identiques à la série après (3/3).
- **Critère d'arrêt :** non atteint (gradient présent, aucun dépassement du plafond, batterie et gardes dans la bande, part au visé en hausse).

### Test de légitimité des constantes (`docs/AUTHORED_RULES.md`, section 2 ; registre `docs/REGISTRE_CONSTANTES.md`)

Ajouté le 22/12/2026 après le refus du contrôle qualité (premier passage) : les constantes étaient validées (DEC-229) mais ni classées ni inscrites au registre ; « la validation ne légitime pas un nombre ».

- **Restitution e = 0,7 (`tete.RESTITUTION`).** (a) Type : constante physique (`loi physique` au registre). (c) Référence : étude de Konstanz (têtes debout lentes, un joueur) vers 0,7 ; Townend 1988 vers 0,8 ; repère partiel. (d) Ablation : e = 0 donne un choc mou (le ballon renvoyé ne garde que la vitesse de la tête), e = 1 un choc parfait ; la loi générale du choc ne produit pas d'elle-même la part rendue : la constante n'est pas une rustine, c'est la propriété physique du contact. (e) Contradiction : aucune ; même loi pour la décision et l'exécution.
- **Vitesse de la tête 2,5 à 5 m/s selon Heading (`tete.HEAD_SPEED_POINTS`).** (a) Type : loi générale (`paramètre de loi`, courbe d'attribut). Fonction continue de Heading, sans seuil ; plafond croissant avec Heading par construction (courbe linéaire) ; écart entre Heading 11 et 99 vérifié par le test `test_slope_and_heading_gap_depend_on_the_deviation`. (c) Repère partiel 3,6 à 4,1 m/s debout (Konstanz) ; au-delà de 5 m/s non trouvé ; à calibrer (CAL-01). (d) Ablation : courbe plate, plus d'écart de force entre bons et mauvais joueurs de tête, ce que la loi générale ne produit pas autrement (Heading n'agissait nulle part ailleurs sur la remise). (e) Contradiction : aucune (Strength reste dans le duel aérien seul, décision « 3. a) »).
- **Pas de recherche (`tete._STEPS` 720, `tete._AIM_TOLERANCE_RAD` 1°).** (a) Type : constante de calcul (instrument numérique), sans effet de jeu attendu. (d) Ablation : affiner le pas ne change pas le plafond (vérifié le 22/12/2026 sur trois cas, 720, 1 440 et 2 880 orientations : 23,424 / 21,727 / 0,0 m/s identiques au millième). (e) Sans objet.
- **Poids du contexte « remise de la tête » (Heading 0,7, Passing 0,3).** (a) Paramètre de loi (pondération d'attributs d'un contexte, même forme que les contextes du `L14`), validé (« 2. b) ») ; sans seuil.
- **Aucune séquence authored** (aucun déclencheur sur une signature d'état).

Les trois premières sont inscrites au registre `docs/REGISTRE_CONSTANTES.md` (section « Registre : liste minimale »).

### Critères d'acceptation (100 matchs appariés, graines 0 à 99, PC, contre la base)

- [x] z de départ = z du contact ± 0,05 m dans 100 % des remises (1 602 sur 1 602).
- [x] Vitesse de départ jamais au-dessus du plafond du choc (0 dépassement sur 1 602).
- [x] Loi du choc (tests unitaires, `tests/test_v2engine_tete.py`) : déviation sous 30°, vitesse ≈ vitesse reçue (apport de la tête sous 1 m/s) ; renvoi (déviation au-delà de 150°), pente de la vitesse de départ sur la vitesse reçue 0,7 ± 0,1 ; écart entre Heading 99 et 11 d'environ (1 + e)·Δu ≈ 4 m/s au renvoi, proche de 0 en déviation.
- [x] Scène centre à angle droit à 15 m/s, joueur lancé à 5 m/s vers le but : tête croisée plus rapide que la décroisée d'au moins 2 m/s ; normale de frappe à 90° du corps : apport de la tête nul à 0,1 m/s près.
- [x] Scène Heading 99 contre 11 : écart angulaire médian plus faible à 99, part des remises qui arrivent au visé plus élevée d'au moins 10 points (seuil indicatif, aucune référence réelle).
- [x] Part des remises qui arrivent au visé : relevée (jamais une cible) : 82,3 → 90,2 %.
- [x] Batterie fixe des 12 indicateurs et gardes des dettes dans la bande DEC-155, contre `L188-apres-100.json` (moteur `fb274824`, PC) ; buts, tirs, face-à-face en témoins (règle 4).
- [x] Registre des couches (`docs/REGISTRE_COUCHES_V2.md`) et carte des attributs (Heading branché pour la remise) à jour ; test « attribut 99 contre 11 » à jour.
- [x] Diff de code moteur sous 200 lignes (dépassement signalé) : **207 lignes ajoutées, 46 retirées** (174 ajoutées hors commentaires et lignes vides) : cible dépassée de 7 lignes en brut, sous le budget du lot (400) ; suite complète : **4 585 passés, 5 ignorés** (PC, 22/12/2026, en parallèle à 18 processus, 6 min 12 ; 4 570 après le `L188`, + 13 tests nouveaux et 2 cas de la garde d'effet pour Heading ; tests NLG ignorés : venv absent) ; déterminisme (deux exécutions, PC) : 3/3.

## Décisions de Fred

- **DEC-229** (niveau 3, validée par le propriétaire le 22/12/2026 : « Tout valider ») : modèle ci-dessus, constantes, découpage.

## Rapport de clôture

- **Code moteur :** `v2engine/tete.py` (nouveau : loi du choc, vitesse de la tête, plafond) ; `possession.py` (`header_pass_note`, paramètre `header` / `header_cap_mps` de la loi de passe) ; `decision.py` (`evaluate_options(header_ball=…)`, plafond et note de la remise à la décision ; Passing retiré des notes neutres du double) ; `match.py` (`_launch_from_head`, `_execute(header=…)`, `_head` avec le ballon reçu et la hauteur du contact, origine aérienne `REMISE_TETE`) ; `contextes.py` (contexte « remise de la tête »).
- **Conséquence relevée :** Passing n'est plus neutre dans le double de la tête (`HEADER_NEUTRAL_ATTRIBUTES`) : il est lu par la remise (contexte et dosage) ; les options au pied après un amorti sont donc jugées avec le vrai Passing du joueur (plus cohérent avec leur exécution, au pied, par le vrai joueur).
- **Limites :** la remise est jugée comme une passe au sol pour les coupes (`pass_success_probability`), alors qu'elle part en l'air (approximation des contestations à la retombée) ; le choc se calcule dans le plan horizontal (vitesse verticale tirée du point visé, DEC-229) ; la vitesse verticale du ballon reçu n'entre pas.
- **Tests :** `tests/test_v2engine_tete.py` (nouveau, 13 tests) ; adaptés : `test_v2engine_geste_tete.py` (notes neutres), `test_v2engine_contextes.py` (registre), `test_v2engine_rayon_attributs.py` (Heading en transition avec un contexte, Passing sorti de la transition, exception de couverture retirée), `test_v2engine_garde_attributs.py` (Heading annoncé avec effet, scène du centre) ; registre des gardes : série courante `L55a-apres-100.json`.
- **Points à vérifier à l'écran :** remise de la tête qui part de la tête et retombe sur le coéquipier ; tête croisée d'un attaquant lancé plus forte que la décroisée ; remise sur un ballon mou plus courte.

## Estimation

| Poste | Durée |
|---|---|
| Analyse, conception (avec Fred) | 50 min |
| Base mesurée (sonde, lecture) | 40 min |
| Développement | 1 h |
| Tests unitaires et scènes | 40 min |
| Intégration, mesures après, documentation | 20 min |
| **Total** | **3 h 30** |

Confiance : moyenne. Hypothèses : la loi de passe existante sert de base ; `_launch_aerial` adaptable à un départ en hauteur. Temps machine, hors total : sonde de base (environ 15 min), série après et sonde après (environ 25 min), suite complète (environ 7 min).

**Durée réelle (22/12/2026) : environ 6 h 20** (conception 1 h 50, base 40 min, développement 1 h 15, tests 50 min, mesures, documentation et clôture 1 h 45), + 81 % : conception reprise deux fois sur les objections du propriétaire, test de légitimité et registre des constantes oubliés au contrat (deux passages de revue en plus), garde d'effet de Heading non prévue.

## Comments

- 22/12/2026, clôture (`/valider-ticket-simulafoot`) :
  - Passage 1 : expert REJECTED (A1 test de légitimité absent, A2 constantes absentes de `docs/REGISTRE_CONSTANTES.md` ; A3 réserve FOND ; A4 à A6 facultatives) ; QC REFUSÉ (même motif). Code jugé correct par les deux.
  - Correction documentaire : section « Test de légitimité des constantes » au ticket, trois lignes au registre des constantes.
  - Passage 2 : QC VALIDÉ ; expert APPROVED_WITH_RESERVATIONS (A1, A2 levées ; A3 FOND maintenue ; A7 RÉDACTION, exemple d'ablation faux au registre ; A8, A9 facultatives).
  - Passage 3 : expert APPROVED_WITH_RESERVATIONS (A7 levée, A8 et A9 corrigées ; A3 seule restante).
  - Réserve A3 (effet du choc peu visible en match : la remise est dosée comme une passe, le plafond ne mord que sur les remises longues ou les ballons mous ; condition : vérifier à l'écran la remise qui part de la tête et la tête croisée plus forte sur une remise longue, sinon dette nommée portée par `L55c` ou `L56`) : acceptée par le propriétaire le 22/12/2026 : « Oui, accepter A3 ».
  - Décision de clôture journalisée : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserves acceptées ; QC VALIDÉ).
