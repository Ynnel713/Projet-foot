# L08d: Suiveurs du pressing par décision individuelle, sans rayon fixe

**Lot :** découpage du `L08` (décision du propriétaire du 09/12/2026). Reprend une part du ticket `v2-realisme/13b`.

**Constat (09/12/2026) :** les coéquipiers suivent le pressing dans un rayon fixe (`defense.FOLLOW_M`, 15 m), selon un tirage Teamwork, et deux défenseurs restent toujours derrière (`REST_DEFENDERS`).

**What to build :** chaque coéquipier décide de suivre par une condition par attribut, jamais une somme pondérée : arrive-t-il à temps (temps d'arrivée, `L08a`), lit-il la passe (Anticipation), sa place reste-t-elle tenue (Positioning), accepte-t-il de la quitter (Teamwork). Le style Pressing pèse sur ces conditions (`L08b`).

**Constantes produit :** à proposer au propriétaire avant le code.

**Blocked by :** `L08a`.

**Bloque :** `L08b` (DEC-073, 17/12/2026), `L12`, `L13`, `L80`, `L81`.

**Status:** fusionné dans `L08b-d` (17/12/2026, `.scratch/v2-realisme/issues/L08b-d-style-pressing-et-suiveurs-du-pressing.md`, DEC-083) ; statut précédent : à faire

## Estimation

2 h 30 de travail effectif (analyse 30 min, développement 60 min, tests 35 min, intégration 25 min). Confiance : faible. Temps machine à part : une série de 100 matchs avant/après.

## Acceptance criteria

- [ ] Conditions proposées et validées avant le code, règle anti double comptage respectée
- [ ] Joueurs engagés dans le pressing qui dépendent des attributs (banc de profils) ; buts, tirs et récupérations dans le bruit ou dans le sens attendu
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
