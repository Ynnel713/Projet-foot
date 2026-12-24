# 10l: Prendre en charge les attaquants avant la surface

**Chantier :** `v2-realisme`. **Priorité :** P1 (des attaquants restent seuls entre 25 et 40 m du but). **Catégorie :** décision.

**Origine :** constat du propriétaire (22/12/2026) : placements incohérents, trous dans la défense, attaquants seuls, passivité, même avec des défenseurs de haut niveau.

**Constat vérifié :** dans `DefensiveRoles.update` (`defense.py`), un marqueur n'est attribué qu'aux attaquants à `DANGER_M` = 25 m ou moins du but. Au-delà, hors pressing d'équipe, les défenseurs sans rôle rejoignent une place qui dépend du ballon, jamais des attaquants proches.

**Mesures, attaquants sans ballon entre 25 et 40 m du but :**

| | Actuel | Équipe à 99 | Essai : marquage à 40 m |
|---|---|---|---|
| Ont un marqueur | 19 % | 19 % | 88 % |
| Libres à 5 m ou plus | 61 % | 60 % | 34 % |

Mesures du 22/12/2026, moteur à `fc8b8e7`, 6 extraits de 20 min (affiches 7 à 12) : `mesures/10k-resultats.txt`. Limites : petits échantillons, instants voisins corrélés, pas d'intervalle de confiance ; effet sur les buts non établi.

**What to build:** Entre 25 et 40 m (bornes à proposer), chaque attaquant est pris en charge par le défenseur dont la zone le contient. Ce défenseur se décale vers lui, côté but, sans quitter sa zone ni casser la ligne ; quand l'attaquant en sort, il le laisse au suivant. Un attaquant dans aucune zone revient au défenseur libre le plus proche si sa place reste couverte.

Ce n'est pas du marquage individuel étendu à 40 m : l'essai réduit les attaquants libres, mais la ligne cassée passe de 47 à 55 % près du but.

**Hors de ce ticket :** marquage dans la surface (10f, 10g) ; choix du presseur (10a). La notion de zone est commune avec 10a : ce ticket la crée, 10a la réutilise.

**Attributs :** Marking (distance), Positioning (précision de la place) ; rayons inchangés.

**Blocked by:** 10k.

**Bloque :** 10a, 10g, 10m, 10j.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 30 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h 25** |

Confiance : faible. Hypothèses : zone tirée de la place de référence du bloc. Au-delà de 2 h : découpage à examiner avant le code (zones ; passage de relais).
Temps machine, non compté : séries de 50 matchs avant et après, suite complète (environ 40 min).

## Acceptance criteria

Seuils proposés le 22/12/2026, **à valider par le propriétaire avant le code**.

- [ ] Constantes validées par le propriétaire avant le code
- [ ] Attaquants libres à 5 m ou plus, entre 25 et 40 m : au plus 40 %, mesurés juste avant ce ticket et après
- [ ] Ligne cassée de 10 m ou plus : pas de hausse par rapport au 10k
- [ ] Scène fixe : l'attaquant passe d'une zone à l'autre : un seul défenseur le prend à chaque instant, et la ligne tient
- [ ] Marking 99 contre 11 : le défenseur bien noté est plus près de son attaquant
- [ ] Tirs, xG et buts par match rapportés avant et après sur 50 matchs, sans calage dans ce ticket
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
