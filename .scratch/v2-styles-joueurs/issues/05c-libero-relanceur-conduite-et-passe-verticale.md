# 05c: Libéro relanceur : conduite vers l'avant et passe verticale

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** comportement (change le jeu).

**Status:** ouvert (06/12/2026, découpé du ticket 05 sur décision du propriétaire : « On decoupe »)

**En clair :** le libéro relanceur avance balle au pied quand le terrain devant lui est libre et cherche la passe
verticale ; la réussite reste à Dribbling, Passing et Vision (R1).

**Acquis du ticket 05 :** rôle `libéro relanceur` (`roles.LIBERO_RELANCEUR`, `STYLE_ROLE`) ; essai de code dans
`mesures/05c-essai-libero.patch` (`decision.libero_preference` : valeur PERÇUE seulement, + 15 % de la meilleure valeur
réelle fois l'intensité pour une conduite d'au moins 5 m vers l'avant ou une passe qui gagne au moins 10 m, cône de 30°,
dans sa moitié ; aucun tirage ajouté).

**Mesures du premier essai (06/12/2026, PC) :** conduites + passes verticales des libéros dans leur moitié 16,2 -> 17,4
par 90 min (+ 7 %, critère + 15 % non atteint) : passes verticales + 17 %, conduites inchangées (8,9 -> 8,8). Sonde
(8 matchs de 30 min) : une conduite d'au moins 5 m libres vers l'avant ne s'offre que dans 22 directions évaluées sur
1 164 (2 %), la passe verticale dans 164 sur 1 336. Série : buts + 0,03 [− 0,38 ; + 0,44].

**What to build :** reprendre `libero_preference` avec des constantes revues, à proposer au propriétaire avant le code
(A2 de l'expert, ticket 05) : `LIBERO_CARRY_FREE_M` abaissé (proposition : 3 m), `LIBERO_PREFERENCE` relevé
(proposition : 0,25) ; ou critère révisé par le propriétaire, motivé par la rareté de l'espace devant un central.
Documenter que la préférence abaisse le taux de meilleur choix des libéros (indicateur de la courbe de Decisions, A7).

## Acceptance criteria
- [ ] Conduites + passes verticales des libéros dans leur moitié ≥ 18,6 par 90 min (relevé de 38 matchs ; avant 16,2)
- [ ] Réussite des conduites et des passes inchangée à note égale (R1)
- [ ] Série de 100 matchs : buts et tirs dans le bruit, ou écart expliqué ; déterminisme, suite complète

## Estimation
Analyse 15 min, développement 30 min, tests 20 min, mesures et vérifications 35 min. **Total 1 h 40.** Confiance
moyenne. Temps machine : une série de 100 matchs (≈ 19 min), un relevé (≈ 4 min).

**Blocked by :** 05 (rôles des centraux).

## Comments
