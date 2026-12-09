# L37b: Gardien : temps au sol après un plongeon

**Créé le 06/12/2026** au lancement du lot `L37` (découpage du `03d`, prévu par son estimation : « découpage à faire au lancement (portée et vitesse / temps au sol) » ; décision prise par délégation du propriétaire du 03/12/2026). Origine : ajout du 24/11/2026 au `03d` (demande du propriétaire, éléments sur le gardien, point 3). **Chantier :** `v2-attributs-restants`. **Catégorie :** exécution (arrêt, second ballon).

**Constat (06/12/2026, code de `main` après le `L37`) :** le gardien qui vient de plonger est aussitôt disponible pour le second ballon : aucun temps au sol dans `match` ni `gardien`. Agility règle depuis le `L37` la vitesse de son plongeon (`shooting.keeper_profile`), pas encore le temps pour se relever.

**What to build:**
- Après un plongeon (`ShotEvent.keeper_reaction == "plongeon"`, ou contre-pied), le gardien reste au sol un court instant, puis se relève, d'autant plus vite que son Agility est haute (carte : « gardien qui plonge et se relève vite »). Pendant ce temps, il ne se déplace pas et ne peut pas jouer le ballon (second ballon, reprise).
- Effet attendu : le second ballon après un arrêt repoussé devient une vraie occasion ; le double arrêt reste possible pour un gardien explosif.
- Même loi pour l'évaluation d'un tir sur second ballon (le tireur voit le gardien au sol) et pour la résolution.

**Constantes à proposer avant le code** (ordres de grandeur, chiffres réels à rechercher) : temps au sol d'environ 0,8 s à Agility 65, pente par point d'Agility, bornes.

**Constantes proposées (09/12/2026, à verrouiller avant le code et avant le `L100a1`, qui en hérite ; chiffre réel du temps pour se relever : non trouvé, ordres de grandeur) :**

- Temps au sol `T = 0,8 s` à Agility 65, `- 0,012 s` par point d'Agility, borné `0,5 à 1,3 s` (Agility 25 : 1,28 s ; 45 : 1,04 s ; 85 : 0,56 s ; 99 : 0,5 s). `T` comprend le temps pour se relever ; ensuite, il repart de l'arrêt avec son accélération habituelle.
- **Déclencheurs** : plongeon sur un tir (`keeper_reaction` « plongeon » ou « contre-pied ») ; **plongeon dans les pieds du `L100a1`**, gagné (ballon repoussé ou dévié) ou raté, même loi ; pas de temps au sol pour un pas, un gardien figé ou un ballon capté.
- **Pendant `T`** : il ne se déplace pas et ne peut ni toucher ni jouer le ballon ; son corps reste un obstacle physique (collisions inchangées).
- **Même loi à l'évaluation et à la résolution** : sur un second tir, le temps au sol restant s'ajoute au temps de réaction du gardien (`shooting.keeper_profile`), pour le tireur qui juge sa chance comme pour l'arrêt.
- **Attribut** : Agility seule, second rôle (après la vitesse du plongeon, `L37`) ; deux effets distincts (pendant et après le plongeon), inscrits à `docs/CARTE_ATTRIBUTS_V2.md`.

**Mesures :** série avant / après de 100 matchs ; indicateurs du `L37` : buts sur second ballon (10 s après un arrêt repoussé), arrêts relâchés ; scène : tir repoussé puis reprise immédiate, gardien à Agility 25 contre 85.

**Hors périmètre :** portée en hauteur (`v2-realisme/05f`), sorties sur centres (`03a`), taille du gardien (reportée au ticket de la hauteur du tir, `L34`).

**Attributs :** Agility (second rôle du gardien, même attribut que la vitesse du plongeon : deux effets distincts, à inscrire à la carte).

**Blocked by :** `L37` (livré).

**Bloque :** `L80` (tout ce qui change le jeu passe avant la calibration, règle du 22/11/2026).

**Status:** livré (09/12/2026), validé expert + QC

**Constantes verrouillées le 09/12/2026** (propriétaire : « Oui, verrouille »).

## Réalisation (09/12/2026)

- `gardien.ground_time_s` (loi ci-dessus) et `gardien.on_the_ground` : copie du gardien qui porte son temps au sol restant (`PlayerState.down_s`, 0 sur le joueur du match) ; `shooting.keeper_profile` l'ajoute à sa réaction, hors bornes.
- `match._keeper_down` : au sol (`BallState.down_until_s`, déjà lu par le déplacement, comme le glissé raté du `04j`) et sans toucher le ballon (`unsettled_until_s`, déjà lu par les contacts et les duels aériens). Posé dans `match._keeper_reaches` quand la réaction est « plongeon » ou « contre-pied » : tir hors de portée, ou arrêt sauf ballon capté. Un temps plus long en cours n'est pas raccourci.
- Même loi pour le tireur (`read_keeper`, lu à la décision) et pour la frappe (`shot_probability`, `flight.keeper_profile`).
- Limite : de près (8 m), le tir arrive avant la fin de la réaction ; seule la portée debout joue, au sol ou non (constante verrouillée, pas de portée réduite au sol). Le plongeon dans les pieds viendra avec le `L100a1`, qui appellera `_keeper_down`.
- Carte des attributs : second rôle d'Agility inscrit.

## Mesures (PC, 09/12/2026)

Séries de 100 matchs avant (`d48e6a3`, copie dans `C:\simulafoot-series\L37b-avant`) et après (`.scratch/v2-attributs-restants/mesures/L37b-*-100.json`, comparaison `L37b-comparaison.log`) :

| Indicateur | Avant | Après |
|---|---|---|
| Buts sur second ballon (10 s après un arrêt repoussé), par match | 0,06 | 0,05 |
| Arrêts relâchés (part des arrêts) | 2,05 % | 2,42 % |
| Arrêts claqués (part) | 13,6 % | 14,6 % (écart significatif, limite) |
| Buts par match | 5,68 | 5,80 (non significatif) |

Peu concluant en match : le second ballon jouable après un arrêt est rare (95 % des claqués partent en corner), d'où 5 à 6 buts sur 100 matchs. L'effet se lit dans la scène : reprise à 12 m, 0,6 s après le plongeon, chance de but 0,36 contre un gardien à Agility 25, encore au sol, et 0,24 contre un gardien à Agility 85, relevé (même chance que debout : double arrêt possible). Déterminisme : deux séries de 4 matchs identiques (seule la durée de calcul diffère).

Tests : `tests/test_v2engine_gardien_au_sol.py` (15, dont 4 sur le déclenchement dans `_keeper_reaches`, réserve A1 du passage 1). Suite complète PC, en parallèle : 4 364 passés, 5 ignorés (NLG).

**Durée réelle :** 1 h 30 de travail effectif pour 1 h 45 estimées (écart sous 30 %). Temps machine : 2 séries de 100 matchs (≈ 10 min chacune), suite complète (4 min 12).

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 35 min |
| Tests | 25 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 45** |

Confiance : moyenne (état du gardien au sol à ajouter dans `match`, sans équivalent actuel). Temps machine hors total : série de 100 matchs avant et après (≈ 20 min chacune), suite complète (≈ 4 min).

## Acceptance criteria

- [x] Constantes proposées au propriétaire avant le code
- [x] Scène : gardien à terre après un plongeon, reprise immédiate : marquée contre Agility 25, arrêtée (double arrêt) contre Agility 85
- [x] Série avant / après sur la même machine ; buts sur second ballon mesurés
- [x] Suite complète passée, compte comparé à l'attendu

## Comments

- **09/12/2026, passage 1** : expert `APPROVED_WITH_RESERVATIONS` ; réserve A1 : déclenchement dans `match._keeper_reaches` non testé (A2, A3 facultatives). Réserve levée par 4 tests plutôt qu'acceptée.
- **09/12/2026, passage 2** : expert `APPROVED` (facultatifs : test du contre-pied ; temps compté depuis le début du pas ; gardien au sol ne se couche pas sur un ballon relâché). QC `VALIDÉ` (mineur : compte de tests du ticket, corrigé). Clôture journalisée `VALIDÉ`.
- À surveiller : le `L100a1` appellera `match._keeper_down` pour le plongeon dans les pieds, avec la même exception « ballon capté » ; effet sur le second ballon à revoir à la calibration (`L80`).
