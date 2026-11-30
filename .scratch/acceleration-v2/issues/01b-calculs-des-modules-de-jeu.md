# 01b: Accélérer les calculs des modules de jeu V2, résultat identique

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat vérifié (30/11/2026) :** profil d'un match de 15 min : `freinage` (`_air_steps`, `_air_time` : 4 M d'appels), `bloc.reference`, `defense.update` et `_leaves_uncovered`, `occasion.situation_danger` et `shooting._flight_shares`, `min`/`max` avec fonction de clé.

**What to build :** sur le profil refait après le `01a`, réduire les calculs redondants des modules de jeu (calculs refaits dans un même pas, boucles de vol recalculées) sans changer aucun résultat.

**Blocked by:** 01a.

**Status:** à faire

## Estimation

À poser au lancement, sur le profil d'après le `01a`.

## Acceptance criteria

- [ ] Empreintes identiques avant / après (`k = 0, 1, 2, 3`)
- [ ] Temps moyen d'un match de 90 min réduit d'au moins 15 % de plus par rapport à l'état après le `01a`
- [ ] Aucune constante, règle ni tirage modifié ; suite complète verte
