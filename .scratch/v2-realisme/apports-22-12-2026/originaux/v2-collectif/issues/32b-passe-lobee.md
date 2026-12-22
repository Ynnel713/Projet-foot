# 32b: Passe lobée

**Découpé du ticket 32 le 04/11/2026** (audit de granularité). Détail : `32-types-de-passes.md`, point 1.

**What to build:** une passe par-dessus la défense vers un joueur lancé ou un espace. Elle passe au-dessus des joueurs selon la vraie hauteur du ballon (`v2-hauteur-ballon/03`) : un joueur ne l'intercepte que là où elle est dans sa portée, en pratique près du point de chute. Plus difficile qu'une passe au sol sur la même distance. C'est une option de plus dans la décision du porteur (ticket 33), à côté des passes du 32a.

**Ajout du 22/12/2026 (diagnostic jeu long) :** couvre aussi la passe longue aérienne vers un coéquipier, pas seulement le ballon derrière la défense. Dans son évaluation, les adversaires survolés ne comptent pas dans le couloir et la perte est comptée au point de chute, non à mi-trajet. La portée de Vision limite aujourd'hui un joueur moyen à 30 m : sans portée propre au ballon aérien, l'option ne serait presque jamais envisagée.

**Attributs :** Passing (exécution), Vision, Decisions, Flair ; Technique si la carte le prévoit. Rayons à fixer dans `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage.

**Blocked by:** 32a (même cadre de choix), `v2-hauteur-ballon/03`.

**Bloque :** 15, 22a.

**Status:** à faire (constantes à proposer avant le code)

**Chiffres réels :** part de passes lobées : **non trouvée, à sourcer**. Passes longues (32 m et plus, tous types) : 10,5 % en Premier League 2024-25, de 6,0 à 16,3 % selon l'équipe (Opta Analyst).

**Constantes (22/12/2026) :**
- **Validé par le propriétaire (22/12/2026)** : portée de Vision pour une passe aérienne : 30 m à Vision 11, 50 m à 55, 70 m à 99 (au sol, inchangée : 10, 30, 50 m). Ordre de grandeur, chiffre réel non trouvé.
- Repérage des passes qui gagnent au moins 15 m (`_KEY_PASS_SPOT`) : inchangé au départ, effet à mesurer.
- Surcoût de difficulté de la passe aérienne : à proposer avec `v2-hauteur-ballon/03`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 30 min |
| Développement | 60 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **2 h 35** |

Confiance : faible. Hypothèses : hauteur du ballon et cadre du 32a disponibles ; au-delà de 2 h, découpage à examiner avant le code (portée de Vision à part).
Temps machine, non compté : séries de 50 matchs, suite complète (environ 40 min).

## Acceptance criteria

- [ ] Constantes et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Test de cohérence (scène fixe) : la lobée est plus fréquente quand la ligne de passe au sol est fermée et qu'il y a de l'espace derrière la défense
- [ ] Une passe lobée n'est pas interceptée par un joueur hors de portée sur son trajet (test)
- [ ] Scène fixe : à Vision 55, un coéquipier libre à 45 m est envisagé pour une passe aérienne, pas pour une passe au sol
- [ ] Tracée avec sa hauteur et affichée à l'écran
- [ ] Rayon des attributs conforme à la carte, sans double comptage (repris du ticket 32)
- [ ] En match (50 matchs, graine d'audit) : part et réussite des lobées, comparées avant et après
- [ ] Déterminisme à graine fixée ; suite V2 verte ; V1 inchangée

## Comments

- 22/12/2026 : périmètre et constantes proposées complétés après `.scratch/v2-collectif/diagnostic-jeu-long-22-12-2026.md`. Portée de Vision aérienne validée par le propriétaire (« Oui, je valide tout », 22/12/2026) ; surcoût de difficulté encore à proposer.
