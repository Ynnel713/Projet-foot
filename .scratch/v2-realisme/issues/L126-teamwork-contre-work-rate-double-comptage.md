# L126: Teamwork contre Work Rate : double comptage ? (diagnostic seul)

**Origine :** réserve A2 de l'expert du `L119` (Teamwork lu dans la distance parcourue : environ + 1,2 km par joueur et par match entre Teamwork 99 et 11 après le `L119`, contre + 1,5 km pour Work Rate) ; non mesurée à la porte A (réserve A2 de l'expert du `L121b`) ; décision du propriétaire du 12/12/2026 : ticket dédié (dette n° 6 du tableau des dettes, `docs/agents/portes.md`).

**Objet :** vérifier s'il s'agit d'un **double comptage** au sens du `L114` et de `docs/CARTE_ATTRIBUTS_V2.md` (un attribut lu par plusieurs couches pour le même effet visible) : la distance parcourue est historiquement l'effet de Work Rate ; depuis le `L119`, Teamwork règle la tolérance d'écart à la place, donc quand le joueur revient, et indirectement combien il court.

**What to build :** mesure seule. Profils Teamwork 99 / 11 et Work Rate 99 / 11 (`bench_series --profil`, `--niveaux`), 100 matchs par profil, PC : distance, course rapide (au-dessus de 19,8 km/h), allure de repli, vitesse de replacement, temps de pressing. Décomposer ce qui est **décision** (Teamwork : quand revenir, quelle tolérance) et **allure** (Work Rate : à quelle vitesse).

**Blocked by :** porte A (`L121b`, verte). **Bloque :** rien avant la porte D ; à placer avant `L80`, idéalement avant la porte D (`L124`).

**Status:** à faire

## Estimation

**2 h 40** = travail 2 h (profils et critères déclarés 20 min, lecture des quatre séries 40, décomposition décision / allure 40, rapport 20) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 50 min (quatre profils de 100 matchs, PC, environ 10 min chacun, plus la base).

## Acceptance criteria

- **Classification** : diagnostic, mesure seule (aucun fichier de `v2engine/`) ; un correctif éventuel est un autre ticket.
- **Critère d'arrêt (sortie)** : **double comptage confirmé** -> ticket correctif dérivé d'un attribut, sans constante nouvelle, proposé au propriétaire ; **effet indirect** (Teamwork décide, Work Rate règle l'allure, sans recouvrement du même effet) -> mise à jour de `docs/CARTE_ATTRIBUTS_V2.md` et clôture. Double comptage confirmé avant la porte D -> la porte D porte une réserve écrite tant que le correctif n'est pas cadré.
- [ ] Profils et indicateurs déclarés avant les séries (`--criteres`)
- [ ] Quatre profils (Teamwork 99 / 11, Work Rate 99 / 11), 100 matchs chacun, PC
- [ ] Décomposition décision / allure par indicateur
- [ ] Conclusion et suite (correctif cadré ou carte des attributs mise à jour)

## Comments
