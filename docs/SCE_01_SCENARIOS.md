# SCE-01 — Batterie de scénarios canoniques

Créé le 17/12/2026 (DEC-092), lot `methode/SCE-01` (5 h), section « Outillage et méthode ». **Statut : spécification ; runner à écrire par le lot, aucun scénario lancé.**

**Pourquoi :** le propriétaire a posé comme cible des matchs à scénarios réalistes (fin de match, score, fatigue, infériorité numérique, coups de pied arrêtés). `L73` (limites connues et adaptation au score) et `L78` (gestion du score) en dépendent sans la spécifier. La batterie rend « fin de match réaliste » mesurable.

## Protocole commun

- **État initial figé** : score, minute, personnel, fatigue (réserve d'énergie de chaque joueur), possession et position du ballon quand le scénario le précise.
- **Série** : 10 matchs (ou 10 rejeux de la scène) par scénario, **graines 201 à 210**, PC, machine seule ; jeu jusqu'à la fin du temps réglementaire et du temps additionnel.
- **Référence** : le même scénario joué sans l'élément déclencheur quand il existe (S3 et S4 contre 11 contre 11 à la même minute ; S1 et S2 contre 0-0 à la 85e).
- **Sortie** : `.scratch/v2-realisme/mesures/sce-01-S<n>-<date>.md` (mesures, référence, écart) et ce qui doit se voir à l'œil, relu au visionnage suivant (`docs/GRILLE_VISIONNAGE.md`, item f).

## Runner

Aucun runner d'état initial n'existe au 17/12/2026 : `scripts/bench_series.py` part toujours du coup d'envoi à 0-0, 11 contre 11 ; aucun script de `scripts/` n'injecte score, minute ou personnel (vérifié le 17/12/2026). Le lot écrit `scripts/scenarios.py` (outillage, hors moteur) : construction du match par l'API publique de `v2engine`, état initial appliqué avant la première action, mêmes indicateurs que `bench_series`. **Si une injection demande un changement de `v2engine/`** (par exemple démarrer à la 85e avec un score, ou retirer un joueur), le lot s'arrête et la question part au propriétaire : ce serait du code moteur, hors de ce lot.

## Les huit scénarios

| | Scénario | État initial | Mesures | À l'œil | Dépend de |
|---|---|---|---|---|---|
| S1 | **Mène 1-0 à la 85e** (vu du côté de l'équipe qui mène) | 1-0, 85e, 11 contre 11, fatigue de fin de match | temps de possession de l'équipe qui mène ; joueurs dans ses 30 m ; fautes tactiques ; temps de jeu effectif | bloc bas, gardien dans sa surface, gestion du temps additionnel | rien (baseline possible dès le runner) |
| S2 | **Mené 0-1 à la 85e** | 0-1, 85e | pressing haut (joueurs à plus de 40 m de leur but) ; centres par minute ; gardien hors de sa surface (fréquence, durée) | pressing haut, gardien qui monte au corner | `L78` (gardien qui monte : absent avant lui, mesuré à 0) |
| S3 | **Supériorité numérique 20 min** | 0-0, 70e, adversaire à dix | largeur du bloc ; surnombre dans le dernier tiers ; tirs par minute (contre 11 contre 11) | domination, largeur | jeu à dix : `L91` (après la calibration) ; à vérifier : le moteur joue-t-il un match à dix sans code nouveau ? |
| S4 | **Infériorité numérique 20 min** | miroir de S3 | compacité ; hauteur de ligne ; temps de possession subie | bloc resserré, axe protégé | idem S3 |
| S5 | **Corner à la 90e** | corner pour l'équipe menée, 90e, temps additionnel | placement offensif ; placement défensif ; issue (tir, dégagement, faute) | surface chargée, marquage | `L60`, `L61` (corners travaillés) |
| S6 | **Centre en retrait** | attaque sur un côté, ballon en retrait à 10 m du but | position du milieu axial et du central du côté faible ; issue | défense du centre en retrait | `L52` |
| S7 | **Gardien qui relance sous pressing** | gardien ballon en main ou au pied, deux attaquants pressent | type de relance ; issue (perte, dégagement, passe réussie) ; temps de décision | relance sûre, pas de « gardien kamikaze » | `L148` |
| S8 | **Contre après une perte au milieu** | perte au rond central, transition adverse | joueurs qui reviennent derrière le ballon ; délai du premier sprint ; issue (tir, faute, dégagement) | repli, faute tactique | `L150` (après la calibration) |

Les scénarios dont la dépendance n'est pas livrée se mesurent quand même : la valeur nulle ou fausse est la baseline, pas un échec.

## Calendrier

- S1 : baseline au premier lancement du runner (10 rejeux, environ 15 min).
- S2 à S8 : à la fin de la partie 3 ou au prochain CAL-01, sur décision du propriétaire.
