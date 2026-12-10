# L116: Erreur de Positioning qui dérive au lieu d'être retirée toutes les 5 s (P3)

**Origine :** `L112` (P3), `L115` (plan révisé, décision du propriétaire du 10/12/2026 : P3 en premier).

**Constat :** `Bloc.placement_error` (`bloc.py:764-773`) tire une nouvelle erreur toutes les `POSITIONING_REDRAW_S` (5 s), direction quelconque, 0 à 2 fois l'erreur moyenne de Positioning (jusqu'à 8 m) : la cible saute sans que le jeu change (5,1 sauts par minute, 17 % des sauts de cible de plus de 1 m, `L112`). La même erreur sert à la couverture (`defense.py:693`) et à la compensation (`:938`) ; le tirage de sortie du bloc (`LEAVE_REDRAW_S`) suit le même rythme.

**What to build :** même amplitude, même attribut, même temps de corrélation (les 5 s existantes) ; l'erreur passe en continu d'un tirage au suivant (interpolation entre tirages successifs, ou dérive bornée), sans constante nouvelle. Modèle proposé au propriétaire avant le code.

**Effet attendu chiffré (honnête, correctif local) :** le saut de cible dû au retirage de l'erreur disparaît (5,1 → moins de 1 par minute) et les sprints de replacement qu'il provoque baissent. Les **changements de rôle ne baissent pas nécessairement** : leur cause dominante est le rangement des rôles par porteur (S1, `L118`), que ce ticket ne touche pas. Une baisse éventuelle sera rapportée, pas visée. **Une hausse de plus de 5 % fait échouer le ticket** (critère d'arrêt ci-dessous).

**Attributs :** Positioning (seul). `LEAVE_REDRAW_S` : garder son rythme de 5 s, découplé de l'erreur (à confirmer au modèle).

**Blocked by :** `L115a` (comparateur). **Bloque :** `L117`.

**Status:** livré (10/12/2026), validé expert + QC

## Modèle proposé (10/12/2026, avant le code ; chronomètre du ticket parti à 17 h 47)

**Aujourd'hui** (`bloc.py:764-773`) : une erreur `e` est tirée toutes les 5 s (direction uniforme, distance uniforme entre 0 et
deux fois l'erreur moyenne de Positioning, `positioning_error_m`) et reste fixe jusqu'au tirage suivant, où elle saute d'un coup
(jusqu'à 16 m d'écart entre deux tirages pour une note de 11). La même erreur sert à la place dans le bloc (`target`), à la
couverture (`defense.py:693`), au gardien hors de sa cage (`:732`), au trou comblé et à la compensation (`:927`, `:938`).

**Proposé : glissement entre deux tirages successifs, amplitude conservée.** Chaque joueur garde deux erreurs tirées comme
aujourd'hui, `a` (la précédente) et `b` (la suivante), et l'instant `t0` du dernier tirage. À l'instant `t`, avec
`u = (t - t0) / 5 s` entre 0 et 1 :

    e(t) = cos(u · π/2) · a + sin(u · π/2) · b

À `u = 1`, `e = b` : `b` devient `a`, une nouvelle `b` est tirée, `t0` avance de 5 s.
- **Même attribut, même amplitude** : `a` et `b` sont indépendantes et isotropes, donc `cos² + sin² = 1` garde exactement
  l'écart quadratique moyen de l'erreur (4/3 de l'erreur moyenne au carré) à chaque instant ; l'écart moyen varie d'environ 2 %
  au plus. Une simple interpolation linéaire, elle, rétrécirait l'erreur au milieu (au milieu, écart quadratique moyen
  réduit de 29 %, variance de moitié) et affaiblirait Positioning : écartée.
- **Même temps de corrélation** : 5 s (`POSITIONING_REDRAW_S`, existante). Aucune constante nouvelle (π/2 vient de la
  formule, pas d'un réglage).
- **Plus de saut** : la cible glisse au plus de `π/10 · √(|a|² + |b|²)` m/s, soit environ 1 m/s pour une note moyenne et
  3,6 m/s au pire (note 11, deux tirages extrêmes) ; en un pas de 0,1 s, au plus 0,36 m, sous le seuil de 1 m qui compte un
  « saut de cible ».
- **Même nombre de tirages aléatoires** : un tirage toutes les 5 s par joueur, comme aujourd'hui (plus un au premier appel) ;
  flux `PLACEMENT` inchangé.

**Variante écartée** : dérive aléatoire à chaque pas (processus de retour à la moyenne) : un tirage par pas et par joueur,
dépendante du pas de temps, plus coûteuse, sans gain visible.

**Hors du modèle** : `LEAVE_REDRAW_S` (quitter le bloc, `defense.py:950-957`) reste un tirage de **décision** toutes les 5 s
(Teamwork) : une décision est discrète par nature, elle ne glisse pas. Inchangé, découplé de l'erreur.

**Risque surveillé (critère d'arrêt)** : l'erreur sert de seuil au trou comblé (`defense.py:927`) ; une erreur qui glisse
peut franchir ce seuil plus souvent qu'une erreur fixe, donc changer des rôles. D'où la garde à + 5 % sur les changements de
rôle, qui fait échouer le ticket.

**Clarification avant le code (décision du propriétaire du 10/12/2026).** Les « 2,31 m conservés » annoncés avec le
modèle étaient l'écart quadratique des **tirages** (simulation de 20 000 tirages, note moyenne) : vrais par construction,
ils ne prouvent rien sur le jeu. La métrique qui compte est **effective** :
- **Métrique** : distance entre la **position réelle** du joueur et sa **référence de bloc sans erreur**
  (`Bloc.reference`), à chaque pas, pour chaque joueur de champ au rôle replacement (se replacer ou tenir sa place) de
  l'équipe sans ballon ; moyenne générale et par tranche de Positioning effectif (moins de 50, 50 à 69, 70 et plus).
- **Méthode** : sonde `scripts/sonde_trace_sans_ballon.py` (relevé « placement effectif » ajouté par ce ticket),
  100 matchs, graines 0 à 99 (`AUDIT_SEED + i`), PC, `--processus 19` ; même sonde avant et après.
- **Avant** (moteur actuel, 10/12/2026, PC, 21 min) : **5,67 m** (7,7 millions de relevés) ; Positioning moins de 50 :
  6,70 m ; 50 à 69 : 5,60 m ; 70 et plus : 4,95 m. Changements de rôle : 15 614 par match (écart-type 925) ; sauts de
  cible dus au tirage : 5,07 par minute.
- **Après** : à mesurer. Critère : moyenne dans la bande de ± 5 % (5,39 à 5,95 m) et ordre des trois tranches conservé.

**Borne gardée** (vérifiée avant le code, 200 000 instants, note 11) : sans borne, le mélange de deux tirages proches de
leur maximum et de même direction dépasse l'ancienne borne (deux fois l'erreur moyenne) dans 3,5 % des instants, jusqu'à
11,2 m ; borné à la même borne qu'avant, l'écart quadratique baisse de 1 % et l'écart moyen reste à 1 % de l'ancien.

**Tests de scène prévus** : continuité (écart entre deux pas sous la borne ci-dessus) ; égalité aux tirages à `u = 0` et
`u = 1` ; écart quadratique moyen sur 2 000 joueurs-instants égal à l'ancien à 3 % près ; note 99 contre note 11 toujours
ordonnées ; déterminisme à graine fixée.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et modèle | 25 min |
| Développement | 30 min |
| Tests de scène | 30 min |
| Mesures et lecture | 45 min |
| Intégration | 20 min |
| **Total** | **2 h 30** |

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **3 h 40** = travail 2 h 20 (analyse et modèle 30 min, développement 30, tests 30, mesures et lecture 50) + 1 clôture 80 min. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Confiance : moyenne. Temps machine à part : sonde `L112b` et banc avant/après (environ 30 min par état, PC), suite complète.

## Acceptance criteria

- **Classification** : local (une fonction, un attribut).
- **Critère d'arrêt** : sauts de cible dus au tirage pas en baisse d'au moins 80 %, ou couverture, compensation, buts en transition, compacité dégradés au-delà de la bande de garde : arrêt, retour au propriétaire.
- **Critère d'arrêt, garde des changements de rôle** (décision du propriétaire du 10/12/2026) : si les changements de rôle augmentent de plus de 5 % (moyenne par match, sonde `L112b`, 100 matchs, graines 0 à 99, avant et après sur le PC), **le ticket échoue et le correctif est revu**. La garde ne se contente pas de mesurer : elle arrête le ticket. Entre 0 et + 5 % : rapporté, accepté. Une baisse : rapportée, sans cible.
- **Test de la chaîne** (décision du propriétaire du 10/12/2026) : si la durée réelle du `L116` dépasse 3 h 40 (réestimation), la chaîne s'arrête avant le `L117` et `L117` à `L121` sont réestimés avec les chiffres réels ; aucun `L117` lancé en attendant. Durée comptée du début de l'analyse à la clôture, hors temps machine et hors la règle de fusion inscrite dans `CLAUDE.md` le même jour.
- [x] Sauts de cible dus au tirage : 5,1 → moins de 1 par minute (sonde `L112b`, 100 matchs, PC)
- [x] Défense, replacement, cible ≥ 10 m/s : en baisse (36,0 par minute avant) ; écart moyen cible-place inchangé à ± 0,2 m ; écart cible-place selon Positioning rapporté (lectures de ligne et de profondeur, `L115` § 1.4)
- [x] Couverture et compensation : précision du placement dans le bruit
- [x] Changements de rôle : pas de hausse de plus de 5 % (critère d'arrêt ci-dessus, sonde `L112b`) ; une baisse est rapportée, sans cible
- [ ] (en attente du GO du propriétaire) Fusion : correctif **local**, il fusionne dans `main` dès sa validation, sur GO du propriétaire, sans attendre la porte A (`CLAUDE.md`, section « Méthode »)
- [x] Aucune constante nouvelle ; tests de scène ; déterminisme ; suite complète
- **Critères déclarés au banc, avant la série** (`bench_series --comparer --criteres`, testés seuls à 95 %) : `couverture du presseur;buts en transition;compacité autour du ballon` (couverture, buts en transition, compacité du critère d'arrêt ; la compensation n'a pas d'indicateur propre au banc, elle est lue dans la sonde par ses changements de rôle)

## Rapport (10/12/2026)

**Code** : `v2engine/bloc.py` (`glided_error`, `Bloc.placement_error`, `Bloc.error_at`, `Bloc._draw_error`) : l'erreur de
Positioning glisse d'un tirage au suivant (modèle ci-dessus), bornée comme avant ; aucune constante nouvelle. Sonde
`scripts/sonde_trace_sans_ballon.py` : relevé « placement effectif », lecture de l'erreur par `Bloc.error_at`. Tests :
`tests/test_v2engine_bloc.py` (glissement sans saut et borné ; taille de l'erreur conservée et Positioning qui classe
toujours), `tests/test_v2engine_defense.py` (erreur partagée au même instant, puis qui glisse).

**Sonde sans ballon, 100 matchs, graines 0 à 99, PC** (`.scratch/v2-realisme/mesures/L116-avant-sonde-*`, `L116-apres-sonde-*`) :

| Mesure | Avant | Après | Critère |
|---|---|---|---|
| Sauts de cible dus au tirage (par minute-joueur) | 5,07 | 0,50 | moins de 1 et − 80 % : **tenu** (− 90 %) |
| Placement effectif, distance joueur - référence (m) | 5,67 | 5,76 | ± 5 % : **tenu** (+ 1,6 %) |
| idem, Positioning < 50 / 50 à 69 / ≥ 70 | 6,70 / 5,60 / 4,95 | 6,87 / 5,71 / 4,95 | ordre conservé : **tenu** |
| Changements de rôle par match | 15 614 (é.-t. 925) | 15 554 (é.-t. 956) | pas plus de + 5 % : **tenu** (− 0,4 %) |
| Défense, replacement : cibles ≥ 10 m/s par minute | 35,5 | 30,1 | en baisse : **tenu** (− 15 %) |
| Défense, replacement : arrêts par minute | 9,88 | 8,57 | rapporté (− 13 %) |
| Défense, replacement : cibles ≥ 2 m/s par minute | 159,2 | 171,8 | rapporté (+ 8 %) : le glissement continu (environ 1 m/s, jusqu'à 3,6 m/s) passe parfois le palier de 2 m/s ; les paliers de 5 et 10 m/s baissent |
| Écart cible-place en replacement (m) | 3,47 | 3,51 | ± 0,2 m : **tenu** |
| Couverture / compensation : cibles ≥ 10 m/s par minute | 44,0 / 57,4 | 38,5 / 52,1 | précision dans le bruit, sauts en baisse |

**Banc, 100 matchs, graines 0 à 99, PC** (avant : copie de `83931e8` ; `.scratch/v2-realisme/mesures/L116-avant-100.*`,
`L116-apres-100.*`, `L116-comparaison.log`, `--criteres "couverture du presseur;buts en transition;compacité autour du
ballon"`). Bilan : 3 898 indicateurs, 3 593 testés ; critères déclarés : 1 significatif sur 3 ; autres : 226 bruts,
**6 après contrôle des fausses découvertes**.

| Critère déclaré | Avant | Après | Écart | Lecture |
|---|---|---|---|---|
| Couverture du presseur (part) | 0,610 | 0,606 | − 0,0044 [− 0,0084 ; − 0,0003] | significatif, **dans la bande** (− 0,7 %, bande ± 5 %) : pas rouge |
| Buts en transition par match | 2,11 | 1,99 | − 0,12 [− 0,53 ; 0,29] | dans le bruit |
| Compacité autour du ballon (m) | 11,90 | 11,95 | + 0,05 [− 0,03 ; 0,14] | dans le bruit |

Autres écarts retenus après contrôle : changements de course ou de ballon des attaquants (`cap`) en baisse, AD − 0,50,
AG − 0,66, BU − 0,55 par joueur et par minute (environ − 4 %, sur des niveaux de 13 à 14) : face à des défenseurs dont
la place ne saute plus, les attaquants corrigent moins souvent leur course ; trois lectures de rendement par tranche de
15 min et par Stamina (buts, tirs ; n = 67 pour deux d'entre elles), sans lien visible avec le placement, à relire si
elles reviennent. Volumes (garde seulement, règle d'or) : tirs par équipe 18,55 → 19,60 (+ 5,6 %, significatif brut
seulement, pas après contrôle), buts par match 6,39 → 6,48 (bruit) : signalé, pas une cible avant `L80`.

**Tests** : tests ciblés (bloc, défense, central couvert, presseur de zone, sonde) passés ; suite complète (PC, en
parallèle) : **4 404 passés, 5 ignorés** (NLG, venv absent du PC), 4 min 35. Déterminisme : deux exécutions de
`mesure_recuperations.play(3, 20 min)`, même empreinte `44c64e5a…`.

**Durée** (test de la chaîne, seuil 3 h 40) : début à 17 h 47 ; à la remise en clôture (19 h 40), environ **1 h 25 de
travail effectif** (modèle et clarification 30 min, métrique de la sonde 15, code et tests 25, lecture des mesures et
rapport 15), sur 1 h 55 écoulées dont environ 1 h 10 de temps machine (sondes 21 et 21 min, banc 20 min, suite 5 min),
pendant lesquelles le ticket et la roadmap demandée le même jour ont été préparés (roadmap exclue). Clôture (dossier, deux revues en parallèle, décision) : environ 15 min. **Total : environ 1 h 40 pour 3 h 40 estimées (− 55 %)** : le test de la chaîne est tenu, la chaîne continue. Cause de l'écart : le modèle était posé et vérifié avant le chronomètre du code, un seul passage de revue, les mesures ont tourné pendant la rédaction.

Les 0,50 sauts restants attribués au « nouveau tirage » sont des sauts d'une autre origine qui tombent au même pas
qu'un tirage (la sonde attribue un saut au tirage quand l'instant du tirage change à ce pas) : le tirage seul ne peut
plus déplacer la cible de plus de 0,36 m en un pas (test de scène).

## Comments

- **10/12/2026, passage 1** (empreinte `c3325ada…`, base `83931e8`) : expert `APPROVED` ; QC `VALIDÉ` ; clôture `VALIDÉ`. Facultatifs de l'expert : A1, précision de la couverture et de la compensation lue par des indicateurs indirects (même erreur, même carré moyen) ; A2, « tenir sa place → se replacer » + 8 % (3,66 → 3,94 par minute) et arrêts « arrivé à sa cible » 2,83 → 1,90, effets d'une cible qui glisse, **à relire au `L117`** (même mécanisme de tolérance). QC, non bloquant : cibles ≥ 2 m/s + 8 % (expliqué). Fusion : correctif local, sur GO du propriétaire.
