# 15e2c: Choix court ou long des sorties de but

**Créé le 03/12/2026** au lancement du `15e2b` (décision du propriétaire : le critère « part longue des sorties de but » laissé par le `15e1` est déplacé ici). **Chantier :** `v2-collectif`. **Priorité :** P2. **Catégorie :** décision.

**Constat vérifié (03/12/2026, PC, 100 matchs, `15e1`) :** 60 % des sorties de but jouées long au-delà de 25 m avec le choix actuel (`restart.restart_target`, passe jugée au sol) ; essai du `15e1` (remise longue jugée comme la relance en jeu, passe en l'air × `decision.LONG_BALL_WON` = 0,5) : 23 % seulement, parce qu'une passe courte au sol vaut environ 0,9 contre 0,5 pour une longue ; essai retiré. Repère Premier League : environ 47 à 50 % des sorties de but jouées hors de la surface (Opta Analyst, 2024-25), Ligue 1 non trouvé.

**What to build :** juger la sortie de but longue comme la relance en jeu sans faire tomber la part longue sous le réel : estimation de la retombée gagnée (`LONG_BALL_WON`) confrontée aux retombées réellement gagnées du moteur (indicateur du `15e1`, relevé du `15e2a`), placement et pressing de l'adversaire sur les sorties de but. Constantes proposées au propriétaire avant le code.

**Attributs :** à préciser.

**Blocked by :** `15e2b` (les contres changent la valeur réelle des relances longues). **Bloque :** `v2-collectif/22a`. → lots : `L80`

**Status:** fusionné dans `L85` (04/12/2026, `.scratch/v2-attributs-restants/issues/L85-gestes-preferes-apres-calibration-et-sorties-de-but.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (critères et estimation à préciser au lancement)

## Acceptance criteria

- [ ] Constantes et critères validés par le propriétaire avant le code
- [ ] Part des sorties de but jouées long au-delà de 25 m entre 35 et 55 % (repris du `15e1`, réserves A1 et A2 acceptées)
- [ ] Indicateur des longs ballons gardés (définition du `15e1`) avant et après ; buts par match avec intervalle
- [ ] Déterminisme ; suite complète au compte attendu ; V1 inchangée

## Comments
