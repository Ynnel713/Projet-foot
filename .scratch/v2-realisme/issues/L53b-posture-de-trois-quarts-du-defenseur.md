# L53b: Posture de trois-quarts du défenseur de la dernière ligne

**Status:** livré (16/12/2026), validé expert + QC ; phase 1, lot `L53` (ancien `08g`), créé par le diagnostic `L53a` (DEC-064, 16/12/2026) ; clôture d'abord bloquée par le contrôle « attribut 99 contre 11 » (quatre paires préexistantes, diagnostic `L53b1`, DEC-066), levée par la correction de méthode `L53b2` (DEC-067, `456bd08`).

**Origine :** `L53a`, Q1 : au départ d'une passe adverse en profondeur, l'attaquant direct qui est dans le dos d'un défenseur de la dernière ligne est hors de son champ de vision dans 55,4 % des cas [52,5 ; 58,0], et non perçu (position perçue fausse de plus de 2 m) dans 18,2 % des cas (40 matchs, PC, `134ad37`, `mesures/L53a-diag-40.log`). Avec le cône de ± 100°, un cap de trois-quarts met toujours ballon et attaquant dans le champ.

**Ce que verra le spectateur :** un défenseur de la dernière ligne qui marque ou tient sa zone se tient de trois-quarts, entre le ballon et l'attaquant qu'il surveille ; il voit partir l'appel dans son dos et se retourne plus vite. Aucun bonus de réaction : seule la vision existante change d'effet.

**Périmètre :** le choix du cap des non-porteurs (`match.py`, `look_at = ball.position`) : même couche, aucune couche nouvelle ; ligne « orientation sans ballon » à ajouter au registre `docs/REGISTRE_COUCHES_V2.md`. L'attribut qui déclenche ou règle la posture se diagnostique contre la carte des attributs (R1) avant le code ; aucun effet nouveau par attribut.

**Classification :** systémique (la posture change la perception, que lisent le plafond de la ligne et le marquage). **Critère d'arrêt :** à poser au lancement, avant le code (critères `--criteres` déclarés avant la série) ; garde : face-à-face et retournements de la dernière ligne suivis (ligne trop clairvoyante), buts, tirs, face-à-face en témoins.

**Blocked by :** `L53a`. **Bloque :** `L53c` (mesuré contre la série « après » du `L53b`).

## Estimation

Analyse et Fred 45 min ; code et tests 1 h ; registre des couches 15 min ; séries et lecture 45 min ; clôture 45 min. **Total 3 h 30** (dont 45 min déjà passées au lancement ; 3 h 15 annoncées au propriétaire pour la suite), confiance moyenne. Temps machine à part : environ 50 min (série « après » de 100 matchs 10 min, sonde `L53a` 40 matchs 6 min, ligne 2 de la porte A 10 min, suite complète 7 min, test « attribut 99 contre 11 » environ 20 min). Série « avant » : `mesures/L51b-apres-100.json` (moteur `134a5f2`, identique à la base `6e55164` : `git diff 134a5f2 6e55164 -- v2engine scripts/bench_series.py` vide).

## Contrat (16/12/2026, avis de Fred, niveau 3, DEC-065, **validé par le propriétaire le 16/12/2026 : « validé »**)

**Comportement** : un défenseur de la dernière ligne (bande la plus basse de la forme de départ de son équipe, gardien exclu), quand son équipe n'a pas le ballon (porteur adverse, ou passe adverse en vol), ballon en jeu, dans un rôle de placement (replacement, marquage, couverture, compensation, zone de surface ; ni presseur, ni désigné sur ballon libre ou aérien, ni receveur visé, ni geste en cours), tourne son corps depuis la direction du ballon vers l'attaquant qu'il surveille, de max(0, θ − 90°), θ étant l'angle entre ballon et attaquant vus de lui. Attaquant devant (θ ≤ 90°) : il regarde le ballon comme avant ; attaquant pile dans son dos : de côté, ballon et attaquant à 90° chacun ; le ballon reste toujours dans le cône de ± 100°. **Attaquant surveillé** : pour le marqueur, son attaquant désigné ; sinon l'adversaire de champ le plus proche **tel qu'il le perçoit** (mémoire `08b`, position extrapolée) ; un attaquant mal situé oriente le corps au mauvais endroit (pas d'omniscience).

**Seuil de 90°** : choix géométrique, pas une valeur de réglage : la posture ne joue que si l'attaquant sort du demi-plan avant du défenseur (là où, de face, il ne serait vu qu'en périphérie ou pas du tout) ; elle le ramène au bord de ce demi-plan. Aucune constante produit.

**Mise en œuvre** : un cap distinct est passé au seul choix du cap (`movement.desired_facing`) ; le ballon reste la référence du choix « se retourner vers sa course » (`movement.faces_run`). Une couche, le choix du cap ; ligne « orientation sans ballon » ajoutée au registre des couches. Effet de bord assumé, mesuré et non corrigé : la vitesse selon l'angle entre cap et course (`movement.direction_speed_factor`) fait reculer plus vite et monter un peu moins vite un défenseur tourné vers son but.

**Attribut** : aucun nouveau (option a). La qualité de la posture vient de la chaîne existante : Vision (scans, mémoire rafraîchie), Anticipation (extrapolation de la position perçue), Agility (vitesse de rotation), Marking (attaquant désigné). Marking ou Positioning comme probabilité de posture : double comptage (R1), écarté ; Concentration : non branchée (`v2-collectif/21`), hors de ce ticket.

**Critères d'acceptation (déclarés avant la série)** :
1. Sonde `L53a` (40 matchs, graines 0 à 39, PC) : attaquant dans le dos hors du cône 55,4 % → **borne haute de l'IC 95 % sous 40 %** ;
2. attaquant dans le dos non perçu 18,2 % → **14 % au plus** ;
3. attaquant devant hors du cône 19,3 % → **22 % au plus** ;
4. retournements de la dernière ligne (sonde `L53a`, 8,415 par joueur et par minute) : **+ 5 % au plus** ;
5. ligne 2 de la porte A (allers-retours en 2 s, défense replacement) : **+ 5 % au plus** contre la base (`L51b-apres-trace-100.json`, même moteur que la base), manqué si l'écart moyen apparié dépasse + 5 % et que la hausse est significative après Holm (famille des lignes de la sonde, comme au `L51b`). Lecture (précisée avant la sonde des traces) : critère 1 sur l'IC imprimé par la sonde `L53a`, critères 2 et 3 sur les taux poolés, critère 4 en moyenne appariée par graine ; script `mesures/L53b-lecture.py`.
`--criteres` de `bench_series --comparer` : les indicateurs de la série portant sur la dernière ligne ; témoins (jamais cibles) : buts, tirs, face-à-face, hors-jeu (4,17), avec dispersion.

**Critère d'arrêt** : un seul critère manqué, ou face-à-face en baisse de plus de 15 % (ligne trop clairvoyante, à diagnostiquer) : arrêt et retour au propriétaire, sans seconde version.

**Classification** : systémique (perception de la dernière ligne, lue par le plafond et le marquage) ; fusion après la porte 1.

## Réalisation (16/12/2026)

- `v2engine/posture.py` (nouveau) : `defender_facing` (qui, quand), `watched_attacker` (désigné du marqueur ou adversaire de champ le plus proche à sa position perçue), `posture_direction` (rotation max(0, θ − 90°)), `in_last_line` (bande la plus basse de la forme de départ, gardien exclu), `without_ball` (porteur adverse ou passe adverse en vol, ni remise ni coup de pied arrêté).
- `v2engine/movement.py` : `desired_facing` et `step` reçoivent `posture`, lue seulement hors course rapide et hors geste ; `faces_run` inchangé (garde `look_at`).
- `v2engine/match.py` : `_step_player` calcule la posture pour tout joueur qui n'est ni porteur, ni receveur visé, ni en geste, et reçoit la mémoire de perception de la boucle.
- `tests/test_v2engine_posture.py` (12 tests) ; registre des couches : ligne « Orientation du corps sans ballon (cap) ».

## Résultats (PC, base `6e55164`, moteur identique à `134a5f2`)

Relevés dans `mesures/` : banc `L53b-apres-100.json` (14 processus) contre `L51b-apres-100.json`, comparaison `L53b-comparaison.log` (`--criteres` « buts par match;tirs par équipe;face-à-face;hors-jeu ») ; sonde `L53b-diag-40.log` contre `L53a-diag-40.log` (mêmes graines 0 à 39, 0 écart de décomposition) ; traces `L53b-apres-trace-100.json` contre `L51b-apres-trace-100.json` ; lecture `L53b-lecture.log` (`L53b-lecture.py`).

| Critère | Avant | Après | Verdict |
|---|---|---|---|
| 1. attaquant dans le dos hors du cône (IC 95 %) | 55,4 % [52,5 ; 58,0] | **15,3 % [13,8 ; 16,8]** | tenu (borne haute sous 40 %) |
| 2. attaquant dans le dos non perçu | 18,2 % | **4,4 %** | tenu (≤ 14 %) |
| 3. attaquant devant hors du cône | 19,3 % | **11,4 %** | tenu (≤ 22 %) |
| 4. retournements de la dernière ligne, par joueur et par minute (apparié) | 8,441 | 8,455 (+ 0,2 %, IC [− 0,8 ; + 1,2]) | tenu |
| 5. ligne 2 de la porte A, par minute (apparié) | 2,517 | 2,546 (+ 1,1 %, IC [− 0,6 ; + 2,9], Holm non) | tenu |
| Arrêt : face-à-face du gardien par match | 22,98 | 21,05 (− 8,4 %, significatif brut, pas après contrôle des fausses découvertes) | sous le seuil de − 15 % |

Témoins (jamais cibles) : buts par match 6,27 -> 5,87 (− 6,4 %, dans le bruit) ; tirs par équipe 18,43 -> 18,28 ; tirs en face-à-face 3,82 -> 3,76 ; **hors-jeu par match 4,26 -> 4,88 (+ 14,6 %, significatif)** : la ligne voit l'attaquant dans son dos et le laisse plus souvent hors-jeu (cohérent avec la cause ; à relire à la porte 1 avec le `L53c` et le `L54`).

Écarts significatifs après contrôle des fausses découvertes (20 sur 3 590) : tous dans le sens de la cause, sauf ce qui est noté :
- marquage : attaquant non vu par son marqueur 22,3 % -> 18,6 % ; erreurs de place du marqué en baisse ;
- ligne perçue plus proche de la vraie (écart absolu − 0,10 m, 95e centile − 0,76 m ; changements de sens − 30,8 par match) ;
- défenseurs à reculons : distance − 21 m par joueur et par 90 min (1 165 -> 1 143), part du temps 13,9 % -> 13,5 % : effet de vitesse de trois-quarts (`direction_speed_factor`), assumé au contrat ;
- traces : arrêts en défense replacement − 1,6 % (Holm), cibles à 10 m/s ou plus − 3,4 % (Holm) ;
- deux écarts sans lien évident (gardien en placement, sauts de cible de plus de 1 m, part − 0,03 point ; buts encaissés par tranche Stamina 0-40, n = 11) : bruit probable, non poursuivis.

Contrôles de clôture (16/12/2026, PC, arbre `456bd08` + code du `L53b`) :
- contrôle « attribut 99 contre 11 » (`-m integration`, en série) : **2 passés en 23 min 25** (`mesures/L53b2-attribut-99-11.txt`) ; rouge avant le `L53b2` sur le même moteur (`mesures/L53b-attribut-99-11.txt`), quatre paires écartées par les sondes du `L53b2` ;
- suite complète (`-n 14`) : **4 502 passés, 5 ignorés** (4 485 au `L51b` ; + 12 tests de la posture, + 5 tests des sondes du `L53b2`) ;
- déterminisme : deux exécutions de deux matchs de 15 min (graines d'audit 0 et 1), empreintes des positions, caps et ballon identiques (`615c686c5cfb771a`, `c29f5be0a8c34044`) ;
- registre des couches : ligne « Orientation du corps sans ballon (cap) », test du registre vert ;
- fins de ligne : `posture.py` et `test_v2engine_posture.py` en CRLF comme le reste du dépôt.

## Acceptance criteria

- [x] Critères chiffrés posés avant le code, avec la base d'entrée du `L53a` ((a) 55,4 %, (c) 18,2 %, attaquant dans le dos)
- [x] Une série avant/après de 100 matchs, même machine
- [x] Registre des couches mis à jour ; test « attribut 99 contre 11 » vert
- [x] Suite complète passée, compte comparé à l'attendu

## Durée réelle

Environ 3 h 50 de travail effectif contre 3 h 30 estimées (+ 10 %), hors diagnostic `L53b1` et correction `L53b2` (tickets à part) : contrat et Fred 50 min, code et tests 1 h, registre 15 min, lecture des séries 50 min, clôture (deux passages, le premier bloqué par le contrôle « attribut 99 contre 11 ») 55 min. Temps machine à part : environ 1 h 30 (séries, sonde, deux contrôles complets de 23 min, suite).

## Comments

- 16/12/2026, clôture : expert **APPROVED** (rapport `L53b-expert-1.md`, scratch) ; QC **VALIDÉ** ; décision de clôture **VALIDÉ**. Aucune réserve. Points facultatifs de l'expert, non repris : A1, bascule d'épaule quand l'attaquant passe pile dans le dos (pivot par le ballon, réaliste ; à relire à l'écran) ; A2, `--criteres` de la comparaison sur les témoins plutôt que sur les indicateurs de ligne (critères lus par sondes appariées) ; A3, définition de la dernière ligne recopiée de `bloc.py` au lieu d'être partagée. À surveiller à la porte 1 : hors-jeu + 14,6 %, face-à-face du gardien − 8,4 %, buts − 6,4 % (témoins). Systémique : fusion dans `main` après la porte 1 (`L142`), sur GO du propriétaire.
