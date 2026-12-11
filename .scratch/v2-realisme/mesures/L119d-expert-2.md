Ticket : v2-realisme/L119d
Empreinte : 1dc5368f04e12a83b3671e734a1db200605f0b43e952740fb21b04092dda3d10
Verdict : APPROVED
Résumé : Passage 2 : la règle en ligne de sonde_bloc a maintenant un test direct, et le test de cohérence entre les deux sondes porte sur des comptes non nuls ; mes trois points facultatifs du passage 1 et la réserve du QC sont traités, sans code moteur ni changement de la règle mesurée.

## Identification
- **Diff examiné** : C:\Users\olivi\AppData\Local\Temp\claude\s\918383094427\scratchpad\L119d-diff-2.patch. Il touche `docs/PLAN_V2.md`, `scripts/sonde_bloc.py`, `scripts/sonde_figes.py`, `tests/test_sonde_figes.py` et les tickets L119d, L105, L119 et L121. `v2engine/` n'y figure pas.
- **Code de la sonde** : la logique des figés dans `scripts/sonde_bloc.py` (lignes 139-152) est identique au passage 1. Seule la docstring a changé (lignes 10-13). Les mesures du rejeu et de la série officielle restent donc valables.
- **Fichiers relus** :
  - C:\simulafoot\.scratch\v2-realisme\mesures\L119d-ecart.py
  - C:\simulafoot\.scratch\v2-realisme\mesures\L119d-ecart.log
  - C:\simulafoot\scripts\sonde_bloc.py, lignes 66-190 (constructeur, `_place`, `_sample`)
- **Tests (PC)** : 4 416 passés, 5 ignorés (NLG), en 3 min 36. C'est un test de plus qu'au passage 1, ce qui correspond au nouveau test unitaire.

## Analyse du réalisme
Le moteur est inchangé : rien à analyser sur la dynamique. La métrique ne compte plus le défenseur qui réagit dans la seconde. Elle compte celui qui traîne derrière une place qui s'éloigne. Le rouge du L119 reste visible : 8,0 -> 14,0 figés par match au rejeu, + 75 %.

## Vérifications
- **Nouveau test de la règle en ligne** (`_block_probe_count`) : je l'ai rejoué à la main sur les relevés toutes les 0,5 s. Avant 3,5 s, le joueur est à 0,5 m de sa place ; à 3,5 s, la place part à 6,5 m. L'écart grandit donc de 6 m, au-delà des seuils de 2 m et de 5 m, et le départ est noté à 3,5 s.
  - Joueur qui ne bouge pas : compté à 4,5 s (3,5 s + 1 s ; au moins 3 s d'immobilité). Le test attend 1 : correct.
  - Il bouge à 4,5 s : son dernier relevé immobile est à 4,0 s, soit 0,5 s après le départ, moins que la seconde requise. Le test attend 0 : correct.
  - Il bouge à 5,0 s : il est encore immobile à 4,5 s. Le test attend 1 : correct.
  - La place revient à 4,5 s : l'écart retombe à 0 à 4,5 s, et la règle ne compte plus rien ensuite. Le test attend 0 : correct.
- **Le montage du test est valide** :
  - `_sample` ne lit que `intent`, `_place` (remplacé sur l'instance, avec la même signature), `velocity`, `position`, `poste` et `holder_team`.
  - `holder_team` vaut None, donc la branche du coulissement est sautée.
  - `bloc = object()` ne sert à rien puisque `_place` est remplacé, mais ce n'est pas gênant.
- **Test de cohérence** : il tourne maintenant sur 20 min de match et vérifie d'abord qu'au moins un figé est compté. Le dossier en annonce 4, ce qui lève l'objection du QC (« 0 = 0 »). La préservation de l'empreinte du moteur est aussi vérifiée sur 20 min.
- **Mon A1 (décomposition de l'écart du critère d'arrêt)** : le script `L119d-ecart.py` applique bien l'explication annoncée. Il prend chaque vrai figé du L119c (classé hors « démarrage ») que la nouvelle règle ne compte pas. Puis il vérifie si l'écart reste sous 5 m sur tous les relevés pris 1 s ou plus après le départ de la place. Le log donne :
  - moteur L119 : 0,88 par match dans ce cas, 0,01 autre, soit 0,89 au total, ce qui correspond à l'écart observé ;
  - moteur d'avant : 0,39, ce qui correspond aussi.
  L'explication est désormais tracée.
- **Mon A2** : la ligne du plan distingue maintenant le rejeu (8,0 -> 14,0) de la série officielle (14,1).
- **Mon A3** : la docstring est reformulée (« l'ancienne définition comptait 80 % de démarrages normaux »).

## Anomalies
- A1 [FACULTATIF] — La ligne « Suite complète (PC) : 4 415 passés » du ticket n'est plus à jour : il y en a 4 416 après l'ajout du test (fichier ticket, section Résultat). Correctif : mettre le compte à jour au moment de passer le ticket en livré. Cela ne change aucun résultat.

## Recommandation finale
APPROVED.
- Les critères du ticket sont tenus : métrique corrigée et testée directement, rejeu, série officielle servant de base à la porte A, réserve et conditions écrites, moteur inchangé.
- L'écart au critère d'arrêt est maintenant expliqué et chiffré dans un log.
- Aucune action n'est obligatoire. Mettre le compte des tests à jour dans le ticket reste facultatif.
- **À surveiller** :
  - au L105, mesurer avant et après les figés des DC avec cette définition ;
  - à la porte A, la base de comparaison est 14,1 figés par match, dont 3,81 pour les DC.
