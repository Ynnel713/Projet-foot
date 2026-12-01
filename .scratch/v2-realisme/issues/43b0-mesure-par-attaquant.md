# 43b0: Mesure par attaquant avant le déclenchement

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31b0` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05a` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud ; § 82 et § 83 de la branche) ; relevé de la base (PC) : `docs/INDICATEURS_V2.md` § 90.

**Chantier :** `v2-realisme` (découpé du `43b` le 30/11/2026, décision du propriétaire : « lance le 43b avec la mesure par attaquant d'abord », puis rattachement à un ticket à part). **Priorité :** P1. **Catégorie :** mesure.

**What to build:** sans changer le moteur, enrichir `scripts/mesure_centres.py` (ticket `43a`) pour trancher entre « la défense n'a pas encore reculé » et « la défense tient à la lisière » (point A1 de l'expert, passage 2 du `43a`) :
- écart de chaque attaquant (coéquipier de champ à 40 m ou moins de la ligne de but) à la ligne du hors-jeu, avec son rôle ; part des attaquants au-delà de la ligne, bloqués à la ligne (en appel, 2 m ou moins), en retrait ;
- ligne du hors-jeu et coéquipiers dans la surface à l'entrée, 1, 2 et 3 s après (porteur toujours dans la zone) et au départ de chaque centre ;
- médiane et quartiles, pas seulement la moyenne.

**Attributs :** aucun.

**Blocked by:** `43a`. **Bloque :** `43b`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05a`) ; sur la branche : livré (30/11/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 5 min |
| Développement | 15 min |
| Tests unitaires et comportementaux | 5 min |
| Intégration et vérifications | 10 min |
| **Total (travail effectif)** | **35 min** |

Confiance : élevée (script du `43a` réutilisé). Temps machine, non compté : 10 matchs (environ 8 min), suite complète (environ 17 min).

## Acceptance criteria

- [x] Moteur inchangé : aucun fichier de `v2engine/` modifié ; empreintes identiques avec et sans relevé (`tests/test_mesure_centres.py`)
- [x] Écart par attaquant à la ligne relevé, distribution (quartiles) et ligne dans le temps rapportées, avec l'avant-dernier défenseur et le porteur à part
- [x] Conclusion utilisable pour le choix de la piste du `43b` ; durée réelle relevée

## Comments

**Mesure par attaquant (30/11/2026, demande du propriétaire, avant le choix de la piste ; moteur inchangé)** : `scripts/mesure_centres.py` enrichi (écart de chaque attaquant à la ligne du hors-jeu, ligne relevée 1, 2 et 3 s après l'entrée et au départ du centre, médiane et quartiles) ; 10 matchs du banc, 7,3 min ; sortie `.scratch/v2-realisme/mesures/31b-mesure-par-attaquant.txt` et `.json`. Quartiles notés Q1 / médiane / Q3.
- **La défense recule, elle ne tient pas la lisière.** Ligne du hors-jeu à l'entrée dans la zone : 13,4 / 21,5 / 27,1 m de la ligne de but ; 1 s après : 11,5 / 16,7 / 22,5 ; 2 s : 10,5 / 12,2 / 15,9 ; 3 s : 8,5 / 10,9 / 11,9 ; au départ du centre : 6,2 / 10,0 / 10,9. La moyenne de 20,4 m du `43a` mesurait surtout l'instant de l'entrée, avant le recul. Mesures après l'entrée : porteur encore dans la zone seulement (682 → 410 → 207 → 86 cas), il décide vite faute de cible.
- **Les attaquants ne sont pas bloqués par la ligne.** À l'entrée, 3,5 coéquipiers à 40 m ou moins de la ligne de but ; écart à la ligne par attaquant 3,1 / 7,7 / 15,7 m (en appel : 1,6 / 3,8 / 7,3) ; au-delà de la ligne 8,3 %, bloqués à la ligne (en appel, 2 m ou moins) 8,6 %, en jeu et en retrait 81,5 %. Rôles : tenir sa place 46,6 %, appel 47,8 %. Au départ du centre : 1,33 coéquipier dans la surface, 91 attaquants sur 143 en « tenir sa place » (63,6 %), écart des appelants à la ligne 2,4 / 4,7 / 8,1 m.
- **Ligne tenue par la défense, pas par le ballon** (relevé ajouté après la réserve A1 de l'expert, série refaite sur les mêmes matchs, 6,8 min, mêmes chiffres par ailleurs) : ligne tenue par l'avant-dernier défenseur (et non par le ballon) dans 96,5 % des cas à l'entrée, 95,9 / 96,6 / 95,3 % à 1 / 2 / 3 s, 86,7 % au départ du centre ; avant-dernier défenseur 13,5 / 21,5 / 27,2 m à l'entrée, 11,5 / 16,8 / 22,6 m à 1 s, 10,5 / 12,2 / 15,9 m à 2 s, 8,5 / 10,9 / 11,9 m à 3 s ; porteur 25,5 / 31,1 / 34,7 m à l'entrée, 24,1 / 29,4 / 32,0 m à 1 s, 22,0 / 26,8 / 29,3 m à 2 s, 20,8 / 25,1 / 27,0 m à 3 s. **Recul apparié** (relevé ajouté après la réserve A1 du passage 2, série refaite, 7,0 min), sur les mêmes passages (pas d'effet de sélection : ces passages partaient d'une ligne à 20,8 / 21,2 / 20,4 m en médiane, comme l'ensemble à 21,5 m) : l'avant-dernier défenseur recule de 1,2 / 3,0 / 5,0 m en 1 s, 3,3 / 8,3 / 11,0 m en 2 s, 3,3 / 9,5 / 15,0 m en 3 s, quand le porteur avance de 1,0, 2,8 et 4,8 m (médianes). C'est la défense qui recule, le porteur reste loin derrière la ligne.
- **Coéquipiers dans la surface** : 0,23 à l'entrée, 0,28 à 1 s, 0,33 à 2 s, 0,51 à 3 s, alors que la ligne est déjà dans la surface à 2 s (médiane 12,2 m). L'espace s'ouvre, personne n'y entre.

**Lecture.** Le frein n'est ni le hors-jeu ni une défense figée à la lisière : la moitié des attaquants tient sa place, et les appelants restent à quelques mètres en retrait de la ligne au lieu d'attaquer la surface qui s'ouvre. La piste « défense qui recule » (`10h`) n'est pas nécessaire pour débloquer les centres ; la piste « appel qui franchit la ligne au départ du centre » ne concerne que 8,6 % des attaquants. Le cœur du `43b` est le déclenchement : des attaquants désignés quittent « tenir » / l'appel ordinaire pour courir vers la surface dès que le porteur entre (ou va entrer) dans la zone, en restant en jeu (la ligne recule devant eux).

## Clôture

Durée réelle : 1 h 05 de travail effectif (analyse 5 min, développement 30, tests 10, vérifications et documentation 20), pour 35 min estimées (+ 86 %). Écart > 30 % : deux réserves de l'expert (ligne non séparée entre défense et ballon, puis recul déduit d'échantillons différents) corrigées dans le script plutôt que par une nuance du texte, d'où deux relevés, deux tests, deux séries et deux suites de plus. Temps machine hors total : trois séries de 10 matchs (7,3, 6,8 et 7,0 min), trois suites complètes (environ 17 min chacune).

**Revue de clôture, passage 1 (30/11/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 (« la défense recule » non démontré : la ligne peut être le ballon) : corrigé, avant-dernier défenseur et porteur relevés à part, part « ligne tenue par la défense / le ballon » ; la mesure confirme le recul de la défense. A2 (facultatif, parts de rôles absentes de la sortie agrégée) : corrigé.

**Revue de clôture, passage 2 (30/11/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 (recul de la défense déduit d'échantillons différents, 682 → 410 → 207 → 86 passages, effet de sélection possible) : corrigé, recul apparié relevé sur les mêmes passages ; il confirme le recul (médiane 8,3 m en 2 s). A2 (facultatif, compte de tests de `CLAUDE.md` périmé : 3 628 contre 3 681) : hors périmètre, signalé au propriétaire.

**Revue de clôture, passage 3 (30/11/2026)** : expert APPROVED (contrôle arithmétique de l'appariement, effet de sélection écarté, recul de 4 à 5,5 m/s plausible) ; QC VALIDÉ ; clôture VALIDÉ. Facultatif : deux fautes de frappe corrigées ; au `43b`, garder le relevé apparié dans le protocole avant / après (les attaques de la surface restent-elles en jeu quand la ligne recule devant elles ?).
