# 12: Validation : chaque style se voit, aucun ne fabrique de la qualité

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** validation (aucun code moteur).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (CAL-01 et VIS-01 ; DEC-098) ; statut précédent : ouvert (05/12/2026, chantier validé par le propriétaire) ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** on vérifie deux choses. D'abord que chaque style se reconnaît sur le terrain (le pivot touche des ballons dos au but, l'attaquant de profondeur fait des appels dans le dos, le regista joue bas). Ensuite qu'un style ne rend personne meilleur : un joueur moyen avec un style marqué reste un joueur moyen.

**What to build :**
- Section de `docs/INDICATEURS_V2.md` : pour chaque style, deux ou trois indicateurs signature (positions moyennes, appels, passes, duels, pressings) comparés aux autres styles du poste ; effet de l'intensité (un style à 0,5 s'exprime moins qu'à 1,5).
- Banc « même joueur, deux styles » : un même joueur forcé dans deux styles de son poste ; seul le comportement change, la réussite (passes, tirs, duels) reste celle de ses attributs.
- Banc « même style, deux niveaux » : un pivot à 80 et un pivot à 50 ; l'écart de réussite vient des attributs, sur le modèle du `v2-realisme/13l`.
- Contrôle à l'écran par le propriétaire sur un match choisi (une équipe avec pivot et une avec attaquant de profondeur).

## Acceptance criteria
- [ ] Chaque style se distingue des autres styles du poste sur au moins un indicateur signature, au-delà du bruit (intervalle de 100 matchs)
- [ ] Banc « même joueur, deux styles » : réussite des gestes inchangée dans l'intervalle
- [ ] Rapport au propriétaire, points à vérifier à l'écran listés

## Estimation
Analyse 45 min, développement des bancs 1 h 15, mesures et rapport 1 h. **Total 3 h.** Confiance moyenne. Temps machine : trois séries de 100 matchs.

**Blocked by :** 11.

## Comments
