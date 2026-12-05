# 07: Milieux : sentinelle, regista, box to box, mezzala, meneur de jeu

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** comportement (réglage).

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** sentinelle, regista, box to box, mezzala et meneur de jeu (styles possibles selon le poste : MDC sentinelle, regista, box to box ; MC les cinq ; MOC meneur de jeu, mezzala, box to box) ont déjà un comportement, réglé quand ils étaient rares (quelques dizaines de joueurs). Après la bascule, ils sont des centaines : certaines équipes auront deux box to box ou trois meneurs. Ce ticket vérifie que les milieux restent équilibrés et règle les cas où deux styles se gênent.

**What to build :**
- Mesure au banc, par paire de milieux : distance entre eux, joueurs derrière le ballon en possession, attaque de la surface (`attaque_surface.HOLDING_ROLES`, `MIDFIELD_ROLES`).
- Règle d'équilibre du milieu, sur le modèle de la règle des latéraux du `13h` : au moins un milieu qui tient (sentinelle, regista) reste derrière le ballon ; sinon, le moins projeté des milieux tient sa place pour ce match (son style reste le même, son intensité baisse). La règle est **à proposer au propriétaire** avant le code.
- Le pressing n'est pas un style (consigne d'équipe, décision du propriétaire du 05/12/2026) : le rôle « récupérateur » du moteur n'est plus attribué ; ses tables sont relues.

## Acceptance criteria
- [ ] Série avant/après 100 matchs ; part des possessions installées sans milieu derrière le ballon (seuil posé au lancement), contre-attaques concédées
- [ ] Aucun style de milieu sans effet visible au banc (chaque style se distingue des autres styles du poste sur au moins un indicateur de placement)
- [ ] Déterminisme, suite complète

## Estimation
Analyse 1 h, développement 1 h, tests 30 min, vérifications 30 min. **Total 3 h.** Confiance faible (dépend de ce que montre la mesure). Temps machine : deux séries de 100 matchs.

**Blocked by :** 02.

## Comments
