# L23a: Portée du tacle debout (lot porteur de D-43)

**Status:** livré (20/12/2026), validé expert + QC ; mesure seule (aucun fichier de `v2engine/` ni de `tests/`) ; source partielle (portée de jambe sans pas d'appel), rayon gardé « inconnu », D-43 précisée, rendez-vous porte 2 (DEC-195)

**Origine :** découpage du lot `L23` au lancement (5 h 35, au-delà du seuil de 4 h), décision du propriétaire du 20/12/2026 : « Oui au découpage en trois tickets, dans l'ordre L23a → L23b → L23c, chacun avec une seule série avant/après. » Phase 2 (défense), rang du lot `L23` ; premier des trois.

**Dette portée :** D-43 (`docs/DETTES.md`) : portée du tacle debout sans source, `match.TACKLE_RADIUS_M` (1,5 m, `match.py:113`), usages `match.py:1074` (`best_placed_tackler`, tacle debout), `:1085` (filtre `slide_candidates` du tacle glissé), référence de `duel.py:311` ; classée `inconnu` au registre (`docs/REGISTRE_CONSTANTES.md`). L'usage du `L20a1` (`match.py:2063`, point d'arrivée dans le dos du receveur, paramètre de loi à calibrer, CAL-01) est une ligne distincte du registre, hors de ce ticket.

**Ce que fera le joueur (si une source est trouvée et la loi gardée) :** un défenseur tente son tacle debout à une distance qui dépend de son corps (longueur de jambe, fente) ; un grand défenseur atteint le ballon d'un peu plus loin qu'un petit. Sans source, rien ne change à l'écran.

## Conditions du propriétaire (20/12/2026), avant tout code

« L23a (portée du tacle, D-43) : chercher une source réelle. Si aucune source, la valeur reste « inconnue » en dette — interdiction de fabriquer une loi taille/Agility qui reproduit 1,5 m pour justifier la constante. Le test de légitimité doit montrer une variation mesurable par attribut sur des scènes S1–S…, avant le code. »

« D-43 portée par L23a avec rendez-vous ; pas de dette orpheline. »

## Étapes

1. **Recherche de source** (aucun code) : biomécanique de la fente et du tacle debout (longueur de membre inférieur, longueur de pas maximale ou de fente, distance pied d'appui → pied d'intervention), proportions anthropométriques déjà utilisées par le moteur (Winter, `portee.HIP_SHARE`). Une source vaut si elle donne une grandeur physique mesurée sur des humains, transposable à la géométrie du moteur (distance entre centres des joueurs, ballon dans les pieds du porteur), sans réglage pour retrouver 1,5 m.
2. **Sans source :** clôture en mesure seule, D-43 reste ouverte avec un porteur et un rendez-vous nommés (pas de dette orpheline), aucun code.
3. **Avec source :** contrat écrit avant le code : loi (grandeur sourcée × attribut de la fiche, par exemple la taille `taille_fm`), test de légitimité de `docs/AUTHORED_RULES.md`, scènes S1 à Sn qui montrent la variation par attribut (portée du petit et du grand défenseur, même scène), effet attendu à l'écran et indicateur qui le mesure (DEC-187), garde de non-dégradation (batterie de `docs/agents/portes.md`, bande DEC-155), puis code, une seule série avant/après (100 matchs, PC), retrait si échec.

## Acceptance criteria

- [x] Recherche de source documentée (sources lues, grandeur retenue ou motif du rejet)
- [x] Source partielle (décision du propriétaire, DEC-195) : D-43 ouverte et précisée, porteur et rendez-vous nommés (porte 2, `L54`), registre gardé `inconnu` (composante candidate notée)
- [x] Avec source : sans objet (aucun code) ; scènes S1 à S7 de Fred inscrites pour le porteur futur ; aucune constante réglée sur 1,5 m
- [x] Avec source : sans objet (aucune série, aucun comportement changé) ; registre `CON-01` mis à jour (ligne de `TACKLE_RADIUS_M`)
- [x] Classification : **systémique** (corrigée le 20/12/2026, décision du propriétaire : le rayon est couplé à la distance d'arrêt du presseur selon Aggression, `defense._STOP_M`, et à la zone du tacle glissé, `duel.SLIDE_DISTANCE_POINTS` et `duel.slide_candidates` ; la première version de la fiche le disait local à tort) ; critère d'arrêt : la décision du propriétaire (DEC-195), appliquée telle quelle
- [x] Suite complète passée, compte comparé à l'attendu (PC, 4 548 passés, 5 ignorés, identique au `L20b2`)
- [x] Durée réelle relevée (`docs/agents/suivi-estimations.md`)

## Estimation

Analyse et recherche de source 40 min ; contrat, scènes et test de légitimité 30 min ; code et tests 30 min ; série, lecture et rapport 20 min ; total **2 h** (avec source) ou **50 min** (sans source, mesure seule). Confiance : moyenne. Hypothèses : la taille est déjà dans la fiche (`Player.taille_fm`, repli `portee.neutral_height_m`) ; une seule série. Machine (hors total) : une série de 100 matchs avant/après (environ 10 min chacune à 18 processus), suite complète (environ 6 min). Hausse de 30 min sur l'ajout chiffré au `L23` (1 h 30) : scènes et test de légitimité demandés par le propriétaire avant le code.

## Comments

### Étape 1 — recherche de source (20/12/2026, aucun code)

**Géométrie du moteur (vérifiée) :** le rayon est une distance centre à centre défenseur–porteur (`duel.best_placed_tackler`, `duel.py:269-270`) ; en possession, le ballon est au point du porteur (`ball.position = holder.position`, par exemple `match.py:371`, `:1716`), sans décalage en conduite ; l'approche du défenseur est déjà une course modélisée (Pace, Acceleration), le tacle part d'un taux (Aggression) une fois dans le rayon.

**Sources lues :**
1. *Applied Sciences* 2021, 11(16), 7193 (« Biomechanical Characteristics for Identifying the Cutting Direction of Professional Soccer Players », 12 professionnels, Vicon, section 4.2) : portée de jambe vers l'avant de 0,8 à 0,9 m en appui stable sur un pied, citation de seconde main de Rasool et George, *Phys. Ther. Sport* 2007, 8:177-184 (texte d'origine non lu ; point de départ non précisé). Même article (sections 2.4, 3.1) : l'attaquant crochète à 1,2 ± 0,1 m (orteil de l'attaquant → centre du thorax du défenseur), présenté comme au-delà de la portée d'un joueur debout.
2. Y-Balance, portée antérieure de footballeurs adolescents masculins (PubMed 24377061) : 83,9 ± 3,2 % et 76,5 ± 6,6 % de la longueur de jambe ; pied d'appui immobile, test lent et contrôlé.
3. Schulz, Ashton-Miller, Alexander, *Clin Biomech* 2007, 22:689-696 (PMC5321105) : pas maximal aller-retour en un pas, 78,5 ± 5,4 % de la taille (11 jeunes femmes, 163 cm) ; points du pied non précisés.

**Ordres de grandeur (calcul, taille 1,83 m) :** appui fixe ≈ 0,73 à 0,80 m du pied d'appui à l'orteil (76 à 84 % d'une longueur de jambe de 0,970 m, `portee.HIP_SHARE` × taille), soit ≈ 0,85 à 0,90 m jusqu'au centre du ballon une fois ajouté son rayon (0,11 m, `portee.BALL_RADIUS_M`) : c'est ce second chiffre, comparable au rayon du moteur (ballon au point du porteur), qui est repris dans DEC-195, D-43 et le registre ; avec un pas maximal ≈ 1,44 à 1,54 m. Les deux lectures divergent du simple au double selon que le tacle debout inclut ou non une fente ; question de conception soumise à Fred (options : appui fixe sourcé, fente sourcée, aucune source transposable, source partielle).

### Décision (Fred, niveau 3 ; propriétaire, 20/12/2026) — DEC-195

**Avis de Fred (niveau 3, option D) :** les sources ne donnent qu'une composante du rayon, la portée de la jambe pied d'appui fixé (≈ 0,85 à 0,90 m jusqu'au centre du ballon pour 1,83 m ; environ 0,11 m d'écart entre 1,70 et 1,95 m) ; le moteur, qui tranche le tacle d'un coup, lit portée + pas d'appel, et ce pas n'a pas de source. Un changement du rayon est systémique (couplage lu dans le code : `defense.py:40-41`, `:195`, `_STOP_M` ; `duel.py:322`, `SLIDE_DISTANCE_POINTS` ; `duel.py:340`, `slide_candidates`). Options rejetées : A (rayon ≈ 0,85 m : pas d'appel supprimé, Aggression devenue seuil, zone du glissé de 1,0 à 1,65 m), B (pas maximal de Schulz : population et geste non transposables, retombe sur 1,5 m), C (aucune source : composante sourcée perdue).

**Décision du propriétaire (20/12/2026) :** « Choix 1. L23a se clôt en mesure seule, aucun code. Inscris dans D-43 la mesure sourcée de la jambe (85–90 cm, variation ~11 cm selon la taille) comme constante candidate, et précise que les 1,5 m actuels comptent ~60 cm de pas sans source ; la donnée manquante reste la distance de départ du tacle ou la durée du pas d’appel. Corrige la fiche : le rayon est systémique (distance d’arrêt du presseur selon Aggression, zone du tacle glissé), pas local. Rendez-vous porte 2 ; pas de dette orpheline. Toute réduction future du rayon devra être un seul lot avec ces deux réglages, pas un correctif isolé. »

**Appliqué :** DEC-195 (`docs/DECISION_LOG.md`) ; D-43 précisée (`docs/DETTES.md` : constante candidate, environ 0,6 m de pas sans source, donnée manquante, couplage, lot unique imposé, porteur porte 2) ; ligne de `TACKLE_RADIUS_M` du registre (`docs/REGISTRE_CONSTANTES.md`), gardée `inconnu` ; aucun fichier de `v2engine/` ni de `tests/`.

**Pour le porteur futur (scènes exigées par Fred avant tout code) :** S1 distance balayée de 0,6 à 1,8 m, défenseurs de 1,70 et 1,95 m (seuils distincts d'au moins 0,08 m) ; S2 Aggression 11, 55, 99 à taille égale (seuil identique, fréquence seule) ; S3 Agility 11 contre 99 (seuil identique) ; S4 presseur à sa distance d'arrêt selon Aggression (couplage `_STOP_M`) ; S5 porteur qui s'éloigne à 3 m/s (zone du glissé) ; S6 porteur qui vient sur un défenseur arrêté ; S7 approche par derrière. Critère proposé par Fred : part des épisodes de pressing avec au moins un tacle debout par tiers d'Aggression (échec si le tiers bas tombe sous la moitié de sa base) ; part des glissés dans la bande DEC-155 ; batterie de non-dégradation ; retrait sans seconde version.

## Rapport de clôture

- **Fait :** recherche de source (trois sources lues, une composante sourcée, aucune source du rayon complet) ; avis de Fred (niveau 3) ; décision du propriétaire ; dette, registre, décision et enchaînement mis à jour. Aucun code, aucune série.
- **Tests :** suite complète (PC, 20/12/2026, 18 processus, 6 min 53) : **4 548 passés, 5 ignorés** (tests NLG, venv absent), compte identique à celui du `L20b2` ; aucun échec ; aucun test ajouté (aucun comportement changé). Non exécuté : aucune série (aucun code). À l'écran : rien ne change.
- **Durée :** estimée 50 min (sans source, mesure seule) ; réelle environ 1 h 10 ; écart + 40 % : la source partielle a demandé la vérification des textes d'origine et une consultation de Fred (niveau 3), non prévues dans l'estimation « sans source ».
- **Suite logique :** `L23b` (duel au ballon libre), rang suivant du lot `L23`.

### Validation de clôture (20/12/2026)

- **Passage 1 :** expert APPROVED_WITH_RESERVATIONS ; A1 RÉDACTION (registre des durées non tenu) et A2 RÉDACTION (conversion 0,73-0,80 m → 0,85-0,90 m non écrite), corrigées sans solliciter le propriétaire (DEC-148) ; A3 facultative (porteur de D-43 = la porte 2, lot à nommer à la porte si la réduction couplée est retenue).
- **Contrôle qualité :** VALIDÉ (absence de code moteur vérifiée, décision du propriétaire et conditions du découpage reprises).
- **Passage 2 :** expert APPROVED (A1 et A2 corrigées, chiffres recalculés).
- **Clôture :** VALIDÉ (empreinte 71317e17). Point à surveiller à la porte 2 (expert) : un presseur de faible Aggression s'arrête à 1,6 m, hors du rayon ; lire la scène S4 avant tout changement du rayon, traité en un seul lot avec la distance d'arrêt et la zone du glissé.
