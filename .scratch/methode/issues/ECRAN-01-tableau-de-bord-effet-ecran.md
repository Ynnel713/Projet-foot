# ECRAN-01: Tableau de bord d'effet écran

**Status:** à faire (24/12/2026, DEC-258) ; section « Outillage et méthode » ; **avant le prochain lot systémique** (`L195`).

**What to build :** une commande qui joue une série de matchs et rend un tableau : quatre indicateurs de ce qu'un spectateur verrait, plus une information. Elle compare deux moteurs graine par graine. Aucun code moteur.

| # | Indicateur | Ce que le spectateur verrait | Sonde de départ | Défaut connu à retrouver |
|---|---|---|---|---|
| 1 | Course inutile après une passe | un défenseur court après une passe qu'il ne peut pas couper | `l188_sonde_attribution.py` | moteur du `L164b` (`fee27bc2`) contre celui du `L188` |
| 2 | Porteur orienté ou dévié | l'adversaire oblige le porteur à changer de direction | `l20b_sonde_cadrage.py`, `l20b3_sonde_cause.py` | à écrire au lancement |
| 3 | Attaquant laissé seul | personne à côté de lui, puis il reçoit et tire | `scripts/diagnostic_attaquants_libres.py` (`L192`) | à écrire au lancement |
| 4 | Hésitation | un joueur repart en arrière dans les 2 s | `L141-ecran-virages.py`, ligne 2 de la porte | porte 2 contre porte 1 (+ 25,1 %, DEC-254) |
| info | Délai de réaction (moteur) | retard du départ après un événement, au pas de 0,1 s | à écrire | ne compte à l'écran que si le retard se voit aussi dans la trajectoire affichée |

**Classification :** mesure seule. **Critère d'arrêt :** une sonde qui ne retrouve pas son défaut connu sort du tableau, le propriétaire est informé.

## Contrat (à compléter au lancement, avant toute série)

- Définition de chaque indicateur en une phrase, dénominateur, sens de la dégradation, bande max(± 5 %, ± 1,96·SE appariée), calcul de puissance.
- Validation par sonde (DEC-185) : défaut connu retrouvé sur l'ancien moteur, au moins dix cas relus à la main dans la trace, catégories atteignables, neutralité (mêmes scores avec et sans la sonde) ; puis relecture par le contrôleur de sonde (DEC-260).
- Repère réel cité quand il est comparable, sinon « sans repère ».
- Extraits de 12 s en aveugle seulement si deux indicateurs se contredisent.

**Blocked by :** rien. **Bloque :** `L195`, `VIS-07`.

## Estimation

3 h : indicateurs 1 et 4 une heure, 2 et 3 une heure, information et commande 30 min, documentation et clôture 30 min. Confiance : moyenne. Temps machine : trois à cinq séries de 100 matchs, environ 10 min chacune.

## Acceptance criteria

- [ ] Quatre indicateurs validés, ou retirés avec leur raison
- [ ] Une seule commande, un seul tableau, deux moteurs comparés graine par graine
- [ ] Moteur d'aujourd'hui mesuré sur les graines 0 à 99, référence du `L195`
- [ ] Usage documenté dans `docs/agents/portes.md`

## Comments

- 24/12/2026, Claude : créé (DEC-258).
