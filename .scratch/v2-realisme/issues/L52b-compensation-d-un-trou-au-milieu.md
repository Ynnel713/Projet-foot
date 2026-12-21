# L52b: Compensation d'un trou au milieu (base mesurée d'abord)

**Status:** à faire (21/12/2026) ; phase 2 (défense), rang du `L52`, après `L52a`.

**Origine :** découpage du `L52` au lancement, DEC-217 (décision du propriétaire du 21/12/2026 : « Oui, découper ») : `L52a` (défense du centre en retrait, `v2-realisme/10h`) → `L52b` (ce ticket, ticket fusionné `v2-realisme/10i`). Base mesurée d'abord, correctif à la cause seulement si le défaut est confirmé ; clôture propre.

**Blocked by :** `L52a` (ordre seulement, pas de dépendance de code). **Bloque :** la porte 2 (`L54`).

**Ce que le ticket doit changer à l'écran (si la base confirme le défaut) :** le milieu défensif sort presser loin de sa place et un attaquant adverse entre dans l'axe devant la surface : un relayeur ou, à défaut, un défenseur central (si un autre central couvre) vient combler la place, au lieu de laisser l'axe vide.

**Constat du code (21/12/2026) :** la détection des trous du ticket `v2-collectif/09` ne surveille que les places des postes `DC`, `LB`, `RB` (`defense._HOLE_POSTES`, `v2engine/defense.py:215` ; boucle de `_compensate`, `:901`) ; la place du milieu défensif (`MDC`) n'est jamais un trou. Mécanique à reprendre si le défaut est confirmé : temps d'arrivée, Teamwork, un tirage par trou (ticket 09).

## Contrat (écrit avant la série)

À écrire au lancement (avis de Fred), avant toute série.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (avis de Fred) | 30 min |
| Sonde de base et validation (DEC-185) | 50 min |
| Lecture de la base, documentation | 30 min |
| Correctif à la cause, tests, série avant/après (si la base confirme) | 1 h 30 |
| **Total (travail effectif)** | **3 h 20** |

Confiance : moyenne. Hypothèses : sonde reprise de celle du `L52a` ; cascade limitée à deux niveaux, comme au ticket 09.
Temps machine, non compté : série de base 100 matchs (environ 10 min), série après (environ 10 min), suite complète (environ 7 min).

## Acceptance criteria

- [ ] Contrat écrit avant la série : classification, critère d'arrêt, hypothèses et issues (DEC-108)
- [ ] Sonde validée avant la série (DEC-185)
- [ ] Base mesurée sur 100 matchs (PC, graines 0 à 99)
- [ ] Si correctif : constantes et poids d'attributs proposés au propriétaire avant le code (règle anti double comptage de `docs/CARTE_ATTRIBUTS_V2.md`) ; série avant/après ; batterie des 12 indicateurs ; témoins buts, tirs, face-à-face ; registre des couches à jour
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
