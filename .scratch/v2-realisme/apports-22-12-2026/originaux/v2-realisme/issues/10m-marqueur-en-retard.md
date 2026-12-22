# 10m: Le marqueur en retard rattrape son attaquant

**Chantier :** `v2-realisme`. **Priorité :** P1 (le marqueur est désigné, mais souvent trop loin pour servir). **Catégorie :** mouvement.

**Origine :** constat du propriétaire (22/12/2026) : placements incohérents, trous dans la défense, attaquants seuls, passivité, même avec des défenseurs de haut niveau.

**Constat vérifié :** `follow_intensity` (`defense.py`) fait courir le marqueur à l'allure de son attaquant plus `FOLLOW_CATCH_UP` = 10 % de sa vitesse max, sans lire la distance qui les sépare. Un marqueur en retard ne rattrape donc que d'environ 3 km/h. Règle provisoire du 18d, posée pour réduire les sprints des milieux.

**Mesures, attaquants à moins de 25 m du but :** 79 % ont un marqueur, à 4,6 m (médiane) et à 5 m ou plus dans 47 % des cas ; intensité médiane 0,57. Équipe à 99 : 7,0 m et 65 % (146 instants seulement). Mesures du 22/12/2026, moteur à `fc8b8e7`, 6 extraits de 20 min (affiches 7 à 12) : `mesures/10k-resultats.txt`. Limites : petits échantillons, instants voisins corrélés, pas d'intervalle de confiance ; effet sur les buts non établi.

**What to build:** L'intensité du marqueur dépend aussi de son retard : loin de sa place de marquage, il sprinte ; arrivé, il reprend l'allure de son attaquant. Montée progressive, sans seuil brutal.

**Point de vigilance :** le 18d avait constaté qu'une marge de 20 % n'avait pas d'effet mesurable sur les défenseurs, et que le sprint permanent gonflait les courses rapides des milieux (38 % venaient du marquage). Mesurer les distances de course par poste avant et après. Vérifier aussi si le retard vient d'un changement fréquent de marqueur, qui n'a pas de mémoire.

**Hors de ce ticket :** qui marque (10l, 10g) ; vitesse de replacement sans rôle ; duel au contact (11a à 11e).

**Attributs :** Pace et Acceleration (capacité), Work Rate (plancher actuel), Marking (distance finale) ; aucun nouveau rôle.

**Blocked by:** 10l.

**Bloque :** 10g, 10j.

**Status:** à faire (constantes à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 25 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Hypothèses : `follow_intensity` reçoit la distance à la place visée ; aucun changement d'attribution.
Temps machine, non compté : séries de 50 matchs avant et après, suite complète (environ 40 min).

## Acceptance criteria

Seuils proposés le 22/12/2026, **à valider par le propriétaire avant le code**.

- [ ] Constantes validées par le propriétaire avant le code
- [ ] À moins de 25 m du but : marqueur à 5 m ou plus dans au plus 25 % des instants, mesurés juste avant ce ticket et après
- [ ] Course à plus de 19,8 km/h des milieux et des défenseurs : hausse d'au plus 10 %
- [ ] Scène fixe : marqueur à 10 m de son attaquant qui trotte : il sprinte, puis ralentit à son contact
- [ ] Scène fixe : marqueur plus lent que l'attaquant lancé : il reste battu
- [ ] Tirs, xG et buts par match rapportés avant et après sur 50 matchs, sans calage dans ce ticket
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
