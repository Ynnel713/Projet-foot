# L55b: État au contact de la tête (précision de la remise selon le duel, le déséquilibre et la difficulté du geste)

**Status:** livré (22/12/2026), validé expert + QC ; correctif local (fusion dans `main` sur GO du propriétaire)

**Origine :** découpage du `L55` au lancement (DEC-228, décision du propriétaire du 22/12/2026 : « 4. a) »), changement B du modèle de Fred (DEC-229). Phase 2 (défense), après `L55a`.

**Blocked by :** `L55a`. **Bloque :** `L55c`, `L56`, `L57`, `L58`, `L80`.

## What to build

Un facteur multiplie les écarts-types de la remise de la tête (direction et longueur, loi du `L55a`) selon l'état au contact : contact perdu (`off_balance`, ticket `12c`, Balance reste seul à le calculer), duel disputé (ticket `15b1`, appliqué au perdant de la position du corps, sans relire Strength), angle de déviation demandé et vitesse du ballon reçu (ballon dur et déviation forte : plus difficile ; tête décroisée plus dure à cadrer).

## Constats du code (22/12/2026, branche `claude/v2-realisme-staging`, moteur `a0ffbe25`, établis par lecture)

- Précision de la remise : `possession.pass_error_sigmas(header=True)` (note du contexte « remise de la tête », pression × Composure) ; ni le déséquilibre, ni le duel, ni la déviation, ni la vitesse reçue n'y entrent.
- Déséquilibre (`PlayerState.off_balance`, `v2-attributs-contextes/06`) : posé au contact perdu pour `duel.OFF_BALANCE_S` (1 s), pénalité 0 à 0,30 selon le contexte « geste en déséquilibre » (Balance) ; lu par le contrôle (`possession`, × (1 − pénalité)) et par le tir (`shooting.shot_error_sigma`, × (1 + pénalité)) ; pas par la passe ni par la tête. Le joueur ne joue pas le ballon pendant `after_contact_delay_s` (0,1 à 0,6 s) : il reste une fenêtre où il peut faire une tête déséquilibré.
- Duel aérien (`match._step_ball`, `duel_aerien.resolve`) : le gagnant joue la tête ; `contact_loser` (Strength, égalité : les deux) perd le contact par `_land` → `_unsettle`, appelé **après** le geste : le gagnant du ballon qui a perdu le contact n'est pas déséquilibré au moment de sa tête.

## Base (contrat écrit avant la série, 22/12/2026)

- **Sonde** `.scratch/v2-realisme/mesures/l55b_sonde.py` : sonde du `L55a` (champs repris) plus enveloppes de `match.resolve_aerial_duel`, `match.aerial_rival`, `match.aerial_under` (appel réel, résultat relevé ; lecture seule, aucun tirage). Neutralité : empreintes identiques à `L55a-sonde-apres-100.json` exigées (essai 2 matchs : 2/2).
- **Unité :** remise de la tête. **État au contact**, exclusif, dans cet ordre : déséquilibré (pénalité `off_balance` active au contact) ; disputé perdu au corps (gagnant du duel aérien dans `contact_loser`) ; disputé gagné au corps ; adversaire dessous ; seul.
- **Relevés :** pour chaque état, effectif, écart angulaire au visé (médian, moyen), part au visé [IC 95 % bootstrap par match] ; chez les seuls, mêmes relevés par vitesse reçue (0-8, 8-12, 12-16, > 16 m/s), par déviation (0-60, 60-90, 90-120, 120-150, 150-180°) et par angle départ / corps (0-30, 30-60, 60-90, > 90°).
- **Attendu (constat du code) :** aucun écart d'écart angulaire selon l'état, la vitesse reçue ou la déviation, au bruit près (la loi ne lit aucun d'eux) ; un écart éventuel viendrait de la composition (Heading, pression) et sera lu comme tel.
- **Suite selon le résultat :** effectifs des états non seuls sous 2 % des remises → le facteur correspondant ne change rien de visible, il est proposé quand même au propriétaire s'il modélise une cause réelle, avec cette mention ; sinon les facteurs sont chiffrés (Fred, puis propriétaire) contre cette base.

### Résultats de la base (22/12/2026, moteur `a0ffbe25`, graines 0 à 99, PC, 18 processus)

Fichiers : `.scratch/v2-realisme/mesures/L55b-base-100`, `L55b-base2-100` (écart tiré ajouté à la sonde : enveloppe de `match.pass_launch`, `pass_error_sigmas` et point idéal recalculés, déterministes), `L55b-base3-100` (mesures M1 et M2 de Fred) ; `.json` et `.log`. Neutralité : 100/100 à chaque série.

- **États** (1 602 remises) : seul 415 (26 %), dessous 97 (6 %), disputé gagné au corps 687 (43 %), disputé perdu au corps 203 (12,7 %), déséquilibré au contact 200 (12,5 %, pénalité médiane 0,094).
- **Au visé :** 94,2 / 90,7 / 91,7 / 83,7 / 83,0 %.
- **Écart tiré |direction|** médian (RMS) : seul 2,57° (4,03°), dessous 2,80° (4,34°), gagné au corps 2,88° (4,49°), perdu au corps 3,52° (5,26°), déséquilibré 3,00° (5,13°) ; σ appliqué moyen 4,01 / 4,44 / 4,36 / 5,15 / 5,06° : l'écart entre états vient de la pression (adversaire proche), la loi ne lit pas l'état.
- **Seuls, par vitesse reçue et par déviation :** σ appliqué 3,8 à 4,2° dans toutes les tranches : aucune dépendance (conforme au constat).
- **M1, sensibilité S** (loi du choc, définition de Fred) : médiane 1,891, p05 1,52, p95 2,43, p99 2,62, max 8,92 ; par état, médianes 1,84 à 1,92.
- **M2 :** 1 691 duels aériens, gagnant qui laisse descendre : 0 ; remises de gagnants perdants au corps : 346, dont 32 (9,2 %) où le plafond, recalculé avec la vitesse perdue au contact (12c), passe sous la vitesse jouée (au-dessus du seuil de 5 % de Fred : à soumettre au propriétaire).

## Décisions de Fred

- **DEC-230 (niveau 3, validée par le propriétaire le 22/12/2026 : « Modèle de Fred avec S_ref 1,90, je valide ») :** écart de direction × (1 + off_balance) × S / S_ref, écart de longueur × (1 + off_balance) (contexte « geste en déséquilibre » existant) ; `_unsettle` des perdants du contact du duel aérien déplacé avant le geste de la tête (retiré de `_land`, appel unique) ; aucun facteur « disputé » (la pression le porte), aucune pente inventée, aucun facteur propre de la tête décroisée ; S_ref = médiane mesurée (1,90) ; trou hors périmètre : `off_balance` non lu par les passes au pied, à inscrire en dette. Classification : local.
- **DEC-232 (niveau 3, validée par le propriétaire le 22/12/2026 : « Oui, comme Fred ») :** réserve A1 de l'expert ; prise réduite gardée, perte du délai en dette D-67 (0 cas sur 1 538 duels, 100 matchs PC).
- **DEC-231 (niveau 3, validée par le propriétaire le 22/12/2026 : « Oui, accepter avec C3 relu comme Fred ») :** C3 global non tenu (+ 7,6 %) par la seule hausse voulue du déséquilibre ; hypothèse d'un S mal défini démentie par la mesure ; acceptation avec C3 relu sur les remises sans déséquilibre ni contact perdu (+ 4,0 %, bande ± 6,0 %).

## Contrat (écrit avant le code et la série après, 22/12/2026)

- **Modèle (DEC-230, Fred niveau 3, validé par le propriétaire le 22/12/2026 : « Modèle de Fred avec S_ref 1,90, je valide ») :** écart de direction de la remise × (1 + `off_balance`) × S / S_ref ; écart de longueur × (1 + `off_balance`) ; contact perdu des perdants du contact du duel aérien appliqué avant le geste ; S = sensibilité de la direction de sortie à l'orientation du front (`tete.sensitivity`), S_ref = 1,90. Les pentes, le facteur du duel et la tête décroisée de la première rédaction sont écartés (DEC-230).
- **Classification :** local (cause unique : l'exécution de la remise ignore l'état au contact, et l'ordre de deux événements du même contact ; une seule couche par cause) ; fusion dans `main` sur validation individuelle et GO du propriétaire.
- **Critère d'arrêt :** un des critères C1 à C4 non tenu ; arrêt et retour au propriétaire, pas de seconde version.

### Critères d'acceptation (déclarés avant la série après ; 100 matchs appariés, graines 0 à 99, PC, contre la base)

- [x] C1 : écart tiré |direction| moyen (RMS) « disputé perdu au corps » et « déséquilibré » plus grand que « seul » d'au moins 5 %.
- [x] C2 (tenu en estimation ; en renvoi, faiblement : 4,11 contre 3,98°) : chez les seuls, écart tiré croissant avec la vitesse reçue (tranches de plus de 30 remises) et plus grand en renvoi (> 150°) qu'entre 30 et 90°.
- [x] C3, relu (DEC-231, décision du propriétaire du 22/12/2026 : « Oui, accepter avec C3 relu comme Fred ») sur les remises sans déséquilibre ni contact perdu, bande max(± 5 %, ± 1,96·SE) : + 4,0 % (RMS + 4,9 %) pour ± 6,0 % (± 6,2 %) ; écrit avant la série : écart tiré |direction| sur toutes les remises dans ± 5 % de la base (RMS) ; part au visé relevée, jamais une cible.
- [x] C4 : batterie fixe des 12 indicateurs sans alerte et gardes des dettes dans la bande DEC-155 (contre `L55a-apres-100.json`, même moteur que la base, PC) ; buts, tirs, face-à-face en témoins (règle 4).
- [x] À rapporter sans seuil : p50, p95, p99 de S ; part des remises à écart tiré > 20° (au-delà de 1 % : montrée au propriétaire) ; remises de perdants au corps dont le plafond ne suffit plus.
- [x] Tests unitaires et scène (`tests/test_v2engine_tete_etat.py`) ; suite complète ; déterminisme (deux exécutions, PC) ; registres à jour (couches, constantes, carte, dettes).

### Résultats après (22/12/2026, moteur `a0ffbe25` + `L55b`, graines 0 à 99, PC, 18 processus)

Fichiers : `L55b-apres-100.json` / `.log` (`bench_series`), `L55b-sonde-apres-100.json` / `.log` (sonde, 14,6 min), `L55b-sonde-apres-S-50.json` / `.log` (S du moteur relevé, 50 matchs, neutre 50/50), `L55b-batterie.log` (contre `L55a-apres-100.json`, même moteur que la base).

- **C1 (tenu) :** écart tiré RMS seul 4,17° ; perdu au corps 5,85° (+ 40 %, base 5,34) ; déséquilibré hors perdu au corps 6,29° (n 59, IC bootstrap par match [4,86 ; 7,81] ; base 4,22°, n 57 : petit sous-groupe, sensible aux queues). C1 était déjà tenu par la base, par la pression (+ 30 % et + 27 %) : la preuve du changement est la vérification de la loi ci-dessous (erreur tirée / σ appliqué par tranche de S).
- **C2 (tenu en estimation, faiblement en renvoi) :** seuls, 0-8 m/s 3,13° (n 31) < 8-12 m/s 4,27° (n 318) ; > 150° 4,11° (n 111) contre 30-90° 3,98° (n 58), IC recouvrants ; gradient net par tranche de S : moyenne |e| + 4,1 / + 5,1 / + 6,6 / + 26,8 % (S < 1,7 / 1,7-2,0 / 2,0-2,3 / ≥ 2,3).
- **C3 (non tenu) :** toutes remises, moyenne |e| 3,53 → 3,80° (+ 7,6 %), RMS 4,56 → 4,95° (+ 8,6 %) ; cause : la hausse voulue sur les remises déséquilibrées ou perdues au corps (environ 25 %) ; remises sans déséquilibre ni contact perdu : + 4,0 % (RMS + 4,9 %), bande appariée par graine max(± 5 %, ± 1,96·SE) = ± 6,0 % (± 6,2 %) : dans la bande.
- **Vérification de la loi (S du moteur relevé) :** S moteur / S sonde médian 0,995 (0,97 à 1,02 par tranche) ; S/1,90 moyen 1,003 ; erreur tirée / σ appliqué (RMS) 0,94 / 1,07 / 0,97 / 0,90 par tranche de S (sans S : 0,78 → 1,18) : loi appliquée telle quelle ; hypothèse d'un S mal défini (Fred, puis Claude) démentie.
- **C4 (tenu) :** batterie 0 alerte (compacité − 0,1 %, défense-milieu 0,0 %, bloc + 0,4 %, pressings récupérateurs + 1,7 %, couverture − 0,1 %, défense préventive − 0,5 %, tirs après une perte − 7,0 % (bande ± 8,8 %), hors-jeu − 1,4 %, course rapide − 0,1 % ; témoins : buts + 2,4 %, tirs par équipe − 4,2 %, face-à-face − 7,8 % rapportée) ; gardes : ballons libres − 2,3 %, DC − 1,0 %, MDC + 1,7 % contre leurs références, dans la bande ; registre `docs/agents/gardes-dettes.json` passé à `L55b-apres-100.json`.
- **Sans seuil :** S médiane 1,893, p95 2,46, p99 2,61, max 3,31 ; écarts tirés > 20° : 0,28 % (base 0) ; perdus au corps dont le plafond ralenti ne suffit plus : 5,1 % ; remises 16,02 → 14,35 par match ; au visé 90,2 → 88,9 % ; gagnant du duel qui laisse descendre : 0.
- **Critère d'arrêt atteint (C3) :** arrêt, avis de Fred (niveau 3 : C3 mal posé, accepter avec C3 relu) et retour au propriétaire.

### Test de légitimité des constantes (`docs/AUTHORED_RULES.md`, section 2 ; registre `docs/REGISTRE_CONSTANTES.md`)

- **Sensibilité de référence S_ref = 1,90 (`tete.S_REF`).** (a) Type : normalisation (registre : `normalisation`) ; elle ne règle que le niveau moyen de l'écart de direction de la remise, la répartition selon la difficulté vient de la loi du choc (`tete.sensitivity`, sans constante propre). (b) Sans seuil ni déclencheur. (c) Référence : médiane de S mesurée sur 1 602 remises de la base (`L55b-base3-100`, PC, graines 0 à 99) ; repli physique 2,0 (renvoi d'un ballon rendu à sa vitesse) ; validée par le propriétaire (DEC-230). (d) Ablation : sans S_ref (S brut), l'écart de direction de toutes les remises serait multiplié par environ 1,9, niveau sans repère ; S_ref = 2,0 : remises en moyenne environ 5 % plus précises, même répartition. (e) Contradiction : aucune ; même loi pour la décision et l'exécution (`possession.header_spread`), vérifiée en match (S moteur / S sonde médian 0,995).
- **Pénalité du geste en déséquilibre** (0 à 0,30, `duel.off_balance_penalty`) et `duel.OFF_BALANCE_S` (1 s) : existantes (`v2-attributs-contextes/06`), relues sans changement ; le contexte annonçait déjà « écart de la frappe × (1 + pénalité) ».
- **Aucune séquence authored** (aucun déclencheur sur une signature d'état) ; aucune autre constante.

## Rapport de clôture

- **Code moteur (79 lignes ajoutées, 29 retirées) :** `tete.py` (`sensitivity`, `S_REF`) ; `possession.py` (`header_spread` ; `pass_error_sigmas(header=True)` : × (1 + `off_balance`), direction × `header_spread` ; paramètre `header_spread` passé par `pass_accuracy_probability`, `pass_success_probability`, `pass_aim`, `pass_launch`) ; `decision.py` (même facteur à la décision de la remise, `_pass_option`) ; `match.py` (`_head` calcule le facteur, `_execute` le transmet ; `_unsettle` des perdants du contact du duel aérien appelé juste après `resolve_aerial_duel`, avant le geste, retiré de `_land`).
- **Conséquences relevées :** le gagnant du duel qui a perdu le contact choisit et joue sa tête avec l'élan réduit (5,1 % de ces remises ne peuvent plus atteindre la vitesse voulue, limite physique) ; un gardien qui gagne un duel aérien en perdant le contact puis contrôle le ballon reçoit le délai du contact perdu comme joueur sans ballon (délai d'action) et non plus comme porteur (décision repoussée, touche lâchée tirée) : cas rare, non mesuré ; remises par match 16,02 → 14,35 (la décision voit les remises difficiles, jamais une cible).
- **Limites :** S est calculé vers la position actuelle du receveur (décision et exécution), sans le jeu dans la course ; vérifié en match contre le S de la trajectoire jouée (rapport médian 0,995) ; la précision de la remise reste jugée comme une passe au sol pour les coupes (limite du `L55a`).
- **Tests :** `tests/test_v2engine_tete_etat.py` (nouveau, 12 tests : S en renvoi, différence finie de la loi du choc, ballon dur et déviation, `header_spread`, déséquilibre × (1 + pénalité) et passe au pied inchangée, tirage et chance de la décision, scène du duel aérien, flux intact) ; adapté : `tests/test_sonde_figes.py` (graine 7 → 11 : la 7 n'a plus de joueur figé en 45 min, même correction qu'au `L140a`) ; suite complète **4 597 passés, 5 ignorés** (PC, 22/12/2026, en parallèle à 18 processus, 7 min 30 ; tests NLG ignorés : venv absent) ; déterminisme : 3 matchs rejoués, 3 534 indicateurs identiques à la série après.
- **Dettes créées :** D-66 (passe au pied en déséquilibre, porteur à nommer à la porte 2) ; D-67 (contact perdu et réception simultanés, réserve A1, phase 3).
- **Points à vérifier à l'écran :** remise de la tête d'un joueur bousculé dans un duel aérien qui part à côté ; remise d'un ballon dur renvoyé moins juste qu'une remise d'un ballon lent.

## Estimation

| Poste | Estimé | Réel |
|---|---|---|
| Analyse, conception (avec Fred) | 50 min | 50 min |
| Base mesurée (sonde, trois séries, lecture) | 30 min | 45 min |
| Développement | 50 min | 35 min |
| Tests unitaires et scènes | 30 min | 25 min |
| Mesures après, critère d'arrêt, documentation | 30 min | 75 min |
| **Total** | **3 h 30** | **environ 3 h 50 (+ 10 %)** |

Annoncée au lancement : 3 h 30 (fiche : 1 h 30, Fred, confiance faible), confiance moyenne. Écart dans la marge : base reprise deux fois (écart tiré, puis mesures de Fred), critère C3 non tenu (vérification de la loi, deux avis de Fred, question au propriétaire). Temps machine, hors total : trois sondes de base (3 × 15 min), série et sonde après (25 min), sonde S (7 min), deux suites complètes (15 min).

## Comments

- 22/12/2026, clôture (`/valider-ticket-simulafoot`), passage 1 :
  - Expert : APPROVED_WITH_RESERVATIONS (A1 FOND ; A2 RÉDACTION, case non cochée ; A3, A4 facultatives).
  - QC : VALIDÉ (observation non bloquante : contact perdu appliqué sur le chemin « laisser descendre », 0 cas mesuré).
  - A2 corrigée (case cochée) ; A4 traitée (effectif et IC du sous-groupe déséquilibré, C1 déjà tenu par la base signalé) ; A3 laissée aux tickets des notes de la tête.
  - Réserve A1 acceptée par le propriétaire le 22/12/2026 : « Oui, comme Fred » (compter, puis dette si au plus 1 cas par match) ; mesure : 0 cas sur 100 matchs ; dette D-67 (phase 3), DEC-232.
  - Décision de clôture journalisée : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserves acceptées ; QC VALIDÉ).
