# 31b2: Indicateurs et série de l'attaque de la surface

**Chantier :** `v2-realisme` (découpé du `31b` le 30/11/2026, décision du propriétaire). **Priorité :** P1. **Catégorie :** mesure.

**What to build:** compte du rôle « attaque de la surface » dans `scripts/v2_indicators.py` (simultanés par situation, épisodes, fins en moins de 1,5 s : sinon « appelants simultanés » baisse sans explication) et dans `scripts/mesure_centres.py` (traité comme un appel) ; série de 50 matchs avant / après (`bench_series --processus 4`) et `mesure_centres` sur 10 matchs avant / après, relevé apparié du recul de la défense compris.

**Attributs :** aucun.

**Blocked by:** `31b1`. **Bloque :** `31c`, `31d`, `31e`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 10 min |
| Développement | 20 min |
| Tests unitaires et comportementaux | 10 min |
| Intégration et vérifications (lecture de la série, rapport) | 25 min |
| **Total (travail effectif)** | **1 h 05** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 40 min ; série « avant » reprise si le moteur n'a pas changé), 10 matchs `mesure_centres` (environ 7 min), suite complète (environ 17 min).

## Acceptance criteria

- [ ] Coéquipiers dans la surface à l'entrée, à 1, 2, 3 s et au départ du centre, avant / après (départ : 0,23 / 0,28 / 0,33 / 0,51 ; 1,33) ; part des décisions sans cible (77,7 %) ; centres par équipe (1,5)
- [ ] Hors-jeu par équipe sans hausse notable ; tirs de contre et buts encaissés en transition rapportés (garde `31e` absente)
- [ ] Fins du rôle en moins de 1,5 s mesurées (va-et-vient)
- [ ] Suite complète passée ; durée réelle relevée

## Comments
