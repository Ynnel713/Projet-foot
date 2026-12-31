# 03i: Le match défile un peu plus vite

**Status:** livré (31/12/2026), validé expert + QC

**Origine :** propriétaire, 31/12/2026, après un match vu à l'écran : « Accélére encore un peu le jeu de 10% ».

**Ce que voit le spectateur :** à vitesse normale, tout le match, joueurs et ballon ensemble, défile à 1,2 fois la réalité au lieu de 1,1. Les périodes durent toujours 12 minutes à l'écran : on voit 9 % de jeu en plus. Personne ne court plus vite que ses attributs ; les ralentis ne changent pas.

**Classification :** réglage de présentation, avec un effet mécanique sur les volumes par match. **Critère d'arrêt :** un volume par minute de jeu (buts, tirs, tacles, fautes) hors de sa bande de bruit contre le `03c` ; énergie finale des avant-centres hors de 0,60 à 0,65 (reformulé après lecture, voir la série : écart de plus de 0,02 à matchs égaux) ; retour du propriétaire (« ça fait arcade »).

## Test de légitimité

(a) Types : `horloge.PLAYBACK_SPEED`, produit (propriétaire) ; `movement.EFFORT_SCALE`, paramètre de loi, déduit : 3 × 26,4 / 28,8 = 2,75, pour que la fatigue suive toujours le chrono (« Oui, comme sur 90 min »). (b) Aucun volume visé : les volumes par match montent de 9 % parce qu'on joue 9 % de plus. (c) Attributs : aucun touché. (d) Sans l'ajustement de l'effort, les joueurs finiraient plus fatigués qu'avant.

## Contenu

1. `horloge.PLAYBACK_SPEED` 1,1 → 1,2 ; `useMatchPlayback.PLAYBACK_SPEED` de même (un test compare les deux). Le match simulé passe de 26,4 à 28,8 minutes.
2. `movement.EFFORT_SCALE` 3 → 2,75.
3. Durée par défaut des outils de mesure : 26,4 → 28,8 minutes.

## Série `f36` : attendus écrits avant lecture (31/12/2026)

200 matchs, mêmes graines que `f34`, et 192 autres, GitHub. Par match : + 9 % : buts 2,31 → 2,5 (± 0,16 sur 392 matchs) ; tacles 9,5 → 10,3 ; fautes 6,5 → 7,1 ; tirs par équipe 5,9 → 6,4. Par minute : inchangé. Grappes 17 % ± 1. Une hausse de 0,2 but est vue environ une fois sur deux seulement : l'absence d'écart établi ne prouvera rien.

La première série (`f35`) a échoué : deux outils gardaient l'ancienne durée ; corrigés, rejouée sous le nom `f36`. Critère de fatigue reformulé **après** lecture : il demandait 0,60 à 0,65 pour les avant-centres, relevé 0,584 sur 4 matchs ; mais ces 4 mêmes matchs donnent 0,577 au `03c` (le 0,64 du `01` était lu hors temps additionnel ; avec lui, le `01` donnait déjà 0,59 sur 9 matchs, `energie-fin.log`). Le critère juste est l'écart à matchs égaux, + 0,007.

## Résultat (`mesures/FC3i-serie.log`, `f36-par-minute.log`, `f36-identite.log`, `03i-energie.log`)

| 200 mêmes graines (buts : 392) | `03c` | `03i` | Par match | Par minute jouée |
|---|---|---|---|---|
| Buts | 2,31 | 2,52 | + 8,9 % | − 0,1 % ± 9,4 |
| Tirs par équipe | 5,89 | 6,63 | + 12,5 % | + 3,1 % ± 6,6 |
| Passes | 546 | 597 | + 9,3 % | + 0,2 % ± 0,6 |
| Tacles | 9,46 | 10,54 | + 11,5 % | + 2,2 % ± 6,6 |
| Fautes | 6,49 | 7,33 | + 13,0 % | + 3,6 % ± 8,2 |
| Ballons libres disputés | 39,9 | 43,7 | + 9,5 % | + 0,3 % ± 3,8 |

Rien ne change par minute : on voit seulement plus de jeu. Les buts quittent le bas de la bande (2,3 à 3,3 ; D-158), sans atteindre l'objectif de 2,7 à 3. Grappes 17,3 → 17,8 % (96 matchs), 17,2 → 17,5 (192 autres ; `f36-grappes.log`). Énergie finale, 4 mêmes matchs : avant-centres 0,577 → 0,584, ailiers 0,66 → 0,665, défenseurs centraux 0,775 → 0,779.

**Reconnu sur un match** (36 matchs par joueur) : milieux 95 %, buteurs 94 %, ailiers 68 % (91, 94 et 79 % au `03c`). La baisse des ailiers n'est pas établie (écart 11 points, erreur type 6) et rien dans ce lot ne les touche ; à surveiller au `03b` (D-153).

**À l'œil** : l'impression d'arcade reste au jugement du propriétaire.

## Contrôles

- Moteur et écran comparés par un test (`test_v2engine_horloge`) ; facteur de fatigue lié à la durée jouée par un test.
- `test_simulation` (ancien moteur) : un test comparait deux tirages au sort indépendants et échouait parfois ; même tirage des deux côtés désormais. Sans rapport avec ce lot, corrigé parce qu'il a échoué dans sa suite.
- Contrôle « 99 contre 11 » de la suite : passé. Contrôle complet au dernier lot de l'étape (DEC-374).

## Relecture (31/12/2026)

- **Passage 1** (empreinte b78901df). Contrôle qualité : VALIDÉ. Expert : APPROVED_WITH_RESERVATIONS. A1 (fond) : plafond de la garde des défenseurs centraux relevé au-delà de la durée (147,2) : correctif de l'expert suivi, 140,5. A2 à A4 (rédaction) : relevé des grappes déposé, deux phrases reformulées, références mises à jour. A5 (facultative) : notée pour les prochaines séries.
- **Passage 2** : expert APPROVED, aucune réserve restante.

## Estimation

Prévu 1 h. Réel : 1 h 30 hors attente, une série rejouée.
