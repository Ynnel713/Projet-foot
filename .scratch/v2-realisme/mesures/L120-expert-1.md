Ticket : v2-realisme/L120
Empreinte : 36d5a4e88207b05f3c7037cc8f0b692e3d1858bfc616d89f0b0ba5f23e91ef35
Verdict : APPROVED
Résumé : Ticket de mesure seule. La sonde reproduit fidèlement les termes de `Bloc.update` (0 écart sur 100 matchs) sans modifier le match, les chiffres du ticket correspondent aux relevés, et le correctif retiré ne laisse aucune trace dans `v2engine/bloc.py`.

## Identification
- **Périmètre.** Clôture allégée d'un ticket de mesure seule : `scripts/sonde_hauteur_ligne.py` et `tests/test_sonde_hauteur_ligne.py`, deux fichiers nouveaux.
- **Lu.** Le ticket `C:\simulafoot\.scratch\v2-realisme\issues\L120-hauteur-de-ligne-continue.md`, le diff, `v2engine/bloc.py:571-610` (`Bloc.update`), `v2engine/perception_memory.py:97-105` et `v2engine/movement.py:241-246`.
- **Relevés lus.** `L120-avant-ligne-100.log`, `L120-v1-apres-ligne-100.log`, `L120-apres-ligne-100.log` et un extrait de `L120-comparaison.log`.
- **Tests.** `L120-tests.txt` : 4 412 passés, 5 ignorés, 3 min 35, sur le PC en parallèle.

## Analyse du réalisme
Le moteur n'est pas modifié, donc rien ne change dans le jeu. Le diagnostic est solide sur le plan du football :
- La première source de sauts francs (plus de 2 m en un pas) est le terme de pression. Il retombe à 0 au départ de chaque passe adverse et revient à la réception : 9,48 sauts francs par minute sur 14,6, de 4,08 m en moyenne.
- Le changement d'attaquant le plus avancé pèse peu : 0,53 par minute.

La lecture des deux essais est pertinente. Une ligne qui réagit à chaque passe fait se retourner davantage la dernière ligne (+ 4 % de retournements). Le défaut ne tient donc pas seulement au saut de la référence : il tient aussi à la façon dont les défenseurs suivent une référence qui bouge. C'est le bon argument pour renvoyer le sujet à la porte A plutôt que de forcer un correctif local. La remarque sur le coulissement (le retard est celui du joueur sur sa place, pas celui de la place) est cohérente : la profondeur de ligne n'agit pas sur la largeur.

## Vérifications
- **Fidélité de la décomposition (fait observé).** Ligne par ligne, `components` reproduit `bloc.py:588-609` : terme du ballon `LINE_HEIGHT_M + (progress − _CENTER.x)·BLOCK_SHIFT[0]`, pression `PRESSURE_STEP_M·(1 − 2·free)` avec `free` borné entre `PRESSED_M` et `FREE_M` et seulement si le porteur est adverse, plafond perçu par le défenseur le plus bas, gain `CUSHION_RUN_M`, plancher `_DEPTH_MARGIN_M` (contrôle à la ligne 154 du script). Les trois relevés affichent « écarts de décomposition (pas) : 0 ».
- **Lecture seule.** `perceived_position` et `reachable_speed_mps` sont des fonctions pures : aucun tirage, aucun état modifié. L'enveloppe appelle d'abord le vrai `Bloc.update` et le remet en place dans un `finally`. La sonde ne perturbe donc pas le match.
- **Unités.** Le pas vaut `TICK_SECONDS = 0.1` (`match.py:140`), ce qui donne les minutes par `pas·0,1/60`. Un saut de 2 m en un pas correspond bien à 20 m/s.
- **Recalcul des sauts francs (somme des causes) :**
  - avant : 9,48 + 3,46 + 1,12 + 0,53 = 14,59 ;
  - v1 : 4,83 + 2,98 + 1,11 + 0,64 + 0,53 = 10,09, soit − 31 % ;
  - v2 : 7,02 + 3,58 + 1,10 + 0,51 + 0,03 = 12,24, soit − 16 %.

  Ces chiffres concordent avec le tableau du ticket. Il en va de même des retournements (6,348, 6,606 et 6,62) et des sauts de plus de 0,5 m (81,43, 97,94 et 81,48).
- **Correctif retiré.** Je n'ai pas pu lancer `git diff 9256208 -- v2engine` faute de shell. Je l'ai vérifié autrement : `bloc.py` ne contient plus ni `pressure` ni `receiving_point`, et son `update` est identique au modèle décrit dans le ticket.
- **Critère d'arrêt et décision du propriétaire.** Ils sont respectés : aucune version n'a été retenue, et le NO GO puis le GO sur l'option 2 sont consignés dans le ticket.

## Anomalies
- **A1 [FACULTATIF]** — Le script garde une branche pour la variante retirée (`hasattr(bloc, "pressure")`, ligne 78 du script), qui ne sert plus avec le moteur actuel. Elle reste utile pour relire les relevés d'essai et est commentée comme telle. Il suffira de la retirer si le sujet est repris à la porte A sous une autre forme.
- **A2 [FACULTATIF]** — Le test unitaire ne couvre que l'attribution des causes, pas la fidélité de la décomposition. Celle-ci est prouvée par le compteur d'écarts sur 100 matchs, ce qui suffit pour une sonde. Une petite scène qui vérifie qu'il y a 0 écart sur quelques secondes de match protégerait la sonde contre une évolution future de `Bloc.update`.

## Recommandation finale
APPROVED. Il n'y a aucun code moteur dans le périmètre, la sonde est fidèle et n'agit pas sur le match, et les chiffres du ticket sont exacts et cohérents avec les relevés. La décision de clore sans correction suit le contrat : critère principal manqué par la v2, écart au modèle pour la v1. Aucune action n'est obligatoire.

À surveiller à la porte A (`L121`) :
- le terme de pression qui retombe à la passe, 9,48 sauts francs par minute ;
- le constat que chaque réaction de la ligne à une passe coûte des retournements de la dernière ligne ;
- le fait que la v2 avance la réaction de la ligne au départ de la passe, et que cela s'accompagne de plus de grosses occasions et de face-à-face (+ 6,5 % et + 7,7 %).

La leçon de la section 9 de `docs/agents/revision-feuille-de-route.md` doit reprendre ce dernier point.

Fichiers utiles :
- C:\simulafoot\scripts\sonde_hauteur_ligne.py
- C:\simulafoot\tests\test_sonde_hauteur_ligne.py
- C:\simulafoot\v2engine\bloc.py
- C:\simulafoot\.scratch\v2-realisme\mesures\L120-avant-ligne-100.log
