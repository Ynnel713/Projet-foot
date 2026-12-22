# 10k: La ligne défensive reste derrière le ballon

**Chantier :** `v2-realisme`. **Priorité :** P0 (la place prévue est fausse près du but, quels que soient les défenseurs). **Catégorie :** placement.

**Origine :** constat du propriétaire (22/12/2026) : placements incohérents, trous dans la défense, attaquants seuls, passivité, même avec des défenseurs de haut niveau.

**Constat vérifié :** `Bloc.update` (`bloc.py`) place la dernière ligne à `LINE_HEIGHT_M` = 35 m ballon au centre, et ne la recule que de 0,5 m quand le ballon avance de 1 m (`BLOCK_SHIFT`), plus 5 m si le porteur est pressé. Par calcul, porteur pressé, la ligne prévue passe devant le ballon dès qu'il est à moins de 27,5 m du but (17,5 m sans correction de pression). Le plafond de l'attaquant le plus avancé ne l'empêche pas : il autorise 5 m au-dessus de lui (`TRAP_DEPTH_M`).

**Mesures, ballon à moins de 25 m de la ligne de but :**

| | Actuel | Essai « ligne derrière le ballon » |
|---|---|---|
| Ligne prévue devant le ballon | 89 % | 4 % |
| Joueurs de champ derrière le ballon (moyenne) | 1,9 | 3,6 |
| Ligne cassée de 10 m ou plus | 47 % | 24 % |
| Tirs à moins de 30 m avec au plus un défenseur plus près du but | 62 % | 27 % |

Une équipe à 99 en Positioning, Marking, Tackling, Anticipation, Teamwork, Work Rate et Concentration garde le défaut (ligne prévue devant le ballon : 92 %). Un replacement plus rapide seul ne le corrige pas (86 %). L'essai limitait la ligne à 8 m derrière le ballon **et** à la hauteur de l'attaquant le plus avancé : les deux effets ne sont pas séparés. Mesures du 22/12/2026, moteur à `fc8b8e7`, 6 extraits de 20 min (affiches 7 à 12) : `mesures/10k-resultats.txt`. Limites : petits échantillons, instants voisins corrélés, pas d'intervalle de confiance ; effet sur les buts non établi.

**What to build:** La hauteur prévue de la dernière ligne ne passe jamais devant le ballon : elle garde une marge derrière lui (8 m dans l'essai, à proposer), jusqu'au plancher actuel de 5 m de son but. Près du but, la ligne ne se tient plus au-dessus de l'attaquant le plus avancé.

**Question ouverte pour le propriétaire :** le piège du hors-jeu (ticket `v2-collectif/23`, validé le 28/10/2026). Proposition : le garder tel quel loin du but, et le supprimer seulement près du but (distance à proposer).

**Hors de ce ticket :** marquage (10l, 10m) ; vitesse de replacement ; coulissement (10e) ; couverture de la profondeur (10c).

**Attributs :** aucun nouveau. Positioning (erreur de placement), Teamwork (retard de ligne) et Pace gardent leur rôle.

**Blocked by:** 02e (livré).

**Bloque :** 24a, 10b, 10c, 10f, 10j, 10l, 18e.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 25 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Hypothèses : changement localisé dans `Bloc.update` ; des tests du bloc et du hors-jeu sont à adapter.
Temps machine, non compté : séries de 50 matchs avant et après, suite complète (environ 40 min).

## Acceptance criteria

Seuils proposés le 22/12/2026, **à valider par le propriétaire avant le code**.

- [ ] Constantes validées par le propriétaire avant le code
- [ ] Ballon à moins de 25 m : ligne prévue devant le ballon dans au plus 5 % des instants, hors ballon plus bas que le plancher de 5 m
- [ ] Joueurs de champ derrière le ballon, ballon à moins de 25 m : au moins 3,5 en moyenne
- [ ] Tirs avec au plus un défenseur devant le but : au plus 35 %
- [ ] Scène fixe : le porteur avance de 40 à 15 m du but : la ligne prévue recule avec lui et reste derrière le ballon
- [ ] Hors-jeu par match rapportés avant et après
- [ ] Tirs, xG et buts par match rapportés avant et après sur 50 matchs, sans calage dans ce ticket
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
