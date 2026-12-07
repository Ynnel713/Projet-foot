# 15c4: Remise et passe de la tête

**Chantier :** `v2-realisme` (découpe du `15c`, validée par le propriétaire le 24/11/2026). **Priorité :** P2. **Catégorie :** exécution.

**Constat vérifié :** un ballon joué de la tête est un contrôle (`possession.attempt_control`) posé au pied, puis une décision au sol ; Heading n'est lu nulle part (24/11/2026).

**What to build:** passe de la tête vers un coéquipier : dosage et direction avec la physique du `15c2` (remise en retrait, déviation dans la course, prolongation) ; réussite mesurée.

**Attributs :** contexte « remise de la tête » (exécution) : Heading 0,6 ; Passing 0,4 (proposé au lot `v2-attributs-contextes/L14`, 07/12/2026 ; poids à valider à l'ouverture du ticket, règle anti double comptage de `docs/CARTE_ATTRIBUTS_V2.md`). Ligne précédente : « contexte « remise de la tête » (Heading, Passing ; poids à proposer). ».

**Blocked by:** `15c2`. **Bloque :** `15f`. → lots : `L58`

**Status:** fusionné dans `L55` (04/12/2026, `.scratch/v2-realisme/issues/L55-physique-de-la-tete-et-remise-de-la-tete.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Estimation

**Total (travail effectif) : 1 h 45**, détail posé au lancement. Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 45 min), suite complète (environ 23 min).

## Acceptance criteria

- [ ] Constantes validées par le propriétaire avant le code
- [ ] Effet mesuré en scène et en série de 50 matchs, indicateurs globaux dans le bruit
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; durée réelle relevée

## Comments
