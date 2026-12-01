# 43a: Relevé de départ : zone de centre et présence dans la surface

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31a` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05a` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud ; § 82 et § 83 de la branche) ; relevé de la base (PC) : `docs/INDICATEURS_V2.md` § 90.

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026 : « il n'y a pas beaucoup de centres pour le moment dans le moteur et j'aimerais corriger ça avant de continuer le chantier des têtes »). **Priorité :** P1. **Catégorie :** mesure.

**What to build:** relevé, sans changer le moteur, sur 10 matchs du banc (graines d'audit), à chaque instant où un porteur entre dans la zone de centre (`decision.in_cross_zone`) ou s'en approche (à 15 m ou moins, en conduite vers elle) :
- nombre d'entrées dans la zone par équipe et par match, et durée passée dedans ;
- coéquipiers de champ dans la surface adverse à ce moment (distribution 0 / 1 / 2 / 3 et plus), à la lisière (16 à 22 m du but, dans l'axe), et ce qu'ils font (rôle du cerveau : appel, tenir, soutien) ;
- distance du meilleur attaquant à la surface, et position de la ligne du hors-jeu ;
- ce que fait le porteur (centre, passe au sol, conduite, perte) et pourquoi (option de centre absente faute de cible, ou présente mais moins bien valorisée) ;
- centres joués, centres réussis, tirs dans les 5 s après un centre.

**Livrable :** chiffres de départ dans le ticket et `docs/INDICATEURS_V2.md`, script de mesure réutilisable par le `43f` (`scripts/`). Chiffres réels cherchés (centres par équipe, joueurs dans la surface au moment du centre) ; « non trouvé » sinon.

**Attributs :** aucun.

**Blocked by:** rien. **Bloque :** `43b`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05a`) ; sur la branche : livré (30/11/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 25 min |
| Tests unitaires et comportementaux | 10 min |
| Intégration et vérifications | 10 min |
| **Total (travail effectif)** | **1 h** |

Confiance : moyenne. Temps machine, non compté : 10 matchs instrumentés (environ 15 min à 4 processus).

## Acceptance criteria

- [x] Moteur inchangé (mêmes empreintes à graine fixée avant et après) : aucun fichier de `v2engine/` modifié ; empreinte (score, tirs, fautes, remises en jeu, hors-jeu) identique avec et sans relevé (`tests/test_mesure_centres.py`)
- [x] Chiffres de départ relevés et rapportés ; raison du non-centre ventilée (pas de cible / cible moins bien valorisée)
- [x] Script de mesure réutilisable (`scripts/mesure_centres.py`) ; durée réelle relevée

## Comments

**Relevé du 30/11/2026** (10 matchs du banc, graines `AUDIT_SEED + 0..9`, 4 processus, 7,3 min ; sortie brute `.scratch/v2-realisme/mesures/31a-releve.txt`, compteurs complets de la même série `43a-releve.json`, détail `docs/INDICATEURS_V2.md` § 82) :
- Zone de centre : 34,1 entrées par équipe et par match (27 % en conduite, 73 % reçues dans la zone), 52 s de possession dedans. Approches à 15 m ou moins en conduite : comptées par porteur, 6 % suivies d'une entrée (indicateur large : la zone commence à 35 m de la ligne).
- Coéquipiers de champ dans la surface à l'entrée : 0 dans 81,8 % des cas, 1 dans 13,9 %, 2 dans 4,0 %, 3 et plus dans 0,3 % (moyenne 0,23). À la lisière (16,5 à 22 m, dans l'axe) : moyenne 0,33. Rôles dans la surface : appel 76 %, tenir sa place 14 %, replacement 9 % ; postes : BU 57 %, AD 25 %, AG 12 %, MOC 6 %.
- Meilleur attaquant à 7,6 m de la surface en moyenne (BU 57 %, AG/AD 32 %, MOC 11 % ; en appel 78 %). **Ligne du hors-jeu à 20,4 m de la ligne de but** (avant-dernier défenseur à 20,4 m), porteur à 28,6 m : en moyenne, la défense tient sa ligne à la lisière quand le ballon est dans la zone de centre, si bien qu'un attaquant en jeu reste le plus souvent hors de la surface avant le départ du centre.
- Porteur (décisions hors première intention, 763) : pas de cible 77,7 %, cible présente mais autre option préférée 18,3 % (écart moyen de valeur + 0,011, options voisines), centre choisi 3,9 %. Par passage dans la zone : passe au sol 57,2 %, sortie de zone en conduite 36,4 %, centre 4,4 %, perte 1,8 %, tir 0,3 % ; sans centre, aucune cible pendant tout le passage dans 88 % des cas.
- Centres : 1,5 par équipe et par match (identique au § 81), 23 % réussis, 3 % suivis d'un tir en 5 s, aucun but sur centre (0 des 47 buts, pour 30 centres).
- Repères réels (recherche du 30/11/2026) : 22 à 24 centres par match en Premier League récente, soit 11 à 12 par équipe, environ 22 % réussis (premierleague.com, « Talking Tactics ») ; 3,3 joueurs dans la surface à l'arrivée d'un ballon venu d'un côté (FIFA, Coupe du monde 2022), 2,4 attaquants dans la surface au moment du centre (The FA, Coupe du monde féminine 2023) ; 2,1 % des centres en jeu donnent un but (Coupe du monde 2018, 949 centres, Mitrotasios et al. 2022).

**Lecture pour le `43b`.** La cause principale est confirmée et précisée : le centre n'a pas de cible (78 % des décisions), et ce n'est pas seulement un manque d'appels (les attaquants sont en appel, à 7,6 m), c'est aussi que la ligne défensive à 20 m les tient hors de la surface. Le `43b` doit donc prévoir l'appel qui franchit la ligne au départ du centre (cible envisagée à l'endroit où l'appel mène, pas à la position actuelle), ou constater que la défense recule vers sa surface quand le ballon entre dans la zone (`10h`, `10f`), sans quoi faire monter des joueurs les mettra hors-jeu. À arbitrer par le propriétaire avant le `43b`.

**Revue de clôture, passage 1 (30/11/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 (chiffres secondaires absents de la sortie conservée) : corrigé, compteurs complets de la même série conservés (`43a-releve.json`). A2 (« 0 sur 47 » ambigu) : corrigé dans le ticket et le § 82. A3 (facultatif, pour le `43f`) : relever les joueurs dans la surface au départ de chaque centre (pas seulement à l'entrée dans la zone) et compter les têtes sur centre ; au `43b`, confirmer l'hypothèse « ligne à 20 m » par la distance de chaque attaquant à la ligne du hors-jeu.

**Revue de clôture, passages 2 et 3 (30/11/2026)** : expert APPROVED (passage 2, sur le code et la documentation ; passage 3, même verdict réémis sur l'empreinte des seuls fichiers de code `7755c14e`) ; QC VALIDÉ (réserve mineure : « pas de cible » couvre aussi les cibles écartées par hors-jeu évident, déjà dit dans l'intitulé) ; clôture VALIDÉ. Points facultatifs pour la suite : au `43b`, la ligne du hors-jeu à 20 m est une moyenne d'une distribution large (environ 1 à 34 m) : relever médiane, quartiles et écart de chaque attaquant à la ligne avant de choisir entre appel qui franchit la ligne et recul de la défense (`10h`) ; au `43f`, joueurs dans la surface au départ de chaque centre et têtes sur centre.

## Clôture

Durée réelle : 1 h 05 de travail effectif (analyse 20 min, développement 25, tests 10, vérifications et documentation 10), pour 1 h estimée (+ 8 %). Temps machine hors total : série de 10 matchs (7,3 min), suite complète.
