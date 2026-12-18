# L08b-d: Style pressing et suiveurs du pressing (lot fusionné)

**Status:** à faire ; phase 1, avant la porte 1 (`L142`) ; ticket unique du lot, fusion des `L08b` et `L08d` le 17/12/2026 (DEC-083 : « Fusion des tickets par lot le 17/12/2026 : L08b-d, L54, L59, L60, L62, L64. Un lot livré = un ticket. »).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L08b-d` ») :

- **`v2-realisme/L08b`** : style Pressing sur les comparaisons existantes, test anti-buff. Fichier : `.scratch/v2-realisme/issues/L08b-style-pressing-sur-les-comparaisons-existantes.md` (principe, pressing de base, constantes produit).
- **`v2-realisme/L08d`** : suiveurs du pressing par décision individuelle, sans rayon fixe. Fichier : `.scratch/v2-realisme/issues/L08d-suiveurs-du-pressing-par-decision-individuelle.md`.

**Ordre interne :** `L08d` (change le pressing de base pour toutes les équipes) puis `L08b` (le style Pressing pèse sur ces conditions), comme le fixait DEC-073.

**Mesure :** deux séries appariées, une par changement de comportement du moteur, comme aux tickets d'origine : `L08d` (100 matchs appariés, PC), figé, puis `L08b` (200 matchs appariés, PC) ; un dérapage reste attribuable à l'un ou à l'autre (règle de la révision de la feuille de route, leçon du `52b` ; décision du propriétaire du 17/12/2026, DEC-083 : « L08b-d reste à deux séries appariées (L08b puis L08d), comme prévu au ticket initial »). Ordre : `L08d` d'abord, puisque `L08b` pèse sur ses conditions (DEC-073) ; réserve A1 de l'expert, réponse du propriétaire du 17/12/2026 : « L08d puis L08b (Recommandé) ».

**Classification :** à poser au lancement. **Critère d'arrêt :** à poser au lancement, avant le code.

**Blocked by :** `L169` (diagnostic des contre-pressings longs, après la clôture sans correction du `L08c`) : rempli (`L169` livré le 18/12/2026). Ni D-35, ni D-34, ni une sortie du pressing par condition ne sont des prérequis (DEC-127, 18/12/2026). **Bloque :** porte 1 (`L142`), `L12`, `L13`, `L80`, `L81`.

## Estimation

**Total 3 h 50** : 2 h (`L08b`) + 2 h 30 (`L08d`) = 4 h 30, moins la clôture évitée (40 min) ; réserve A2 de l'expert, réponse du propriétaire du 17/12/2026 : « 3 h 50 (Recommandé) » (le tableau affichait 1 h 10). Confiance : faible. Temps machine à part : deux séries appariées, 100 matchs pour le `L08d` puis 200 pour le `L08b` (environ 20 min puis 40 min, PC).

## Acceptance criteria

Depuis le `L08d` :
- [ ] Conditions proposées et validées avant le code, règle anti double comptage respectée
- [ ] Joueurs engagés dans le pressing qui dépendent des attributs (banc de profils) ; buts, tirs et récupérations dans le bruit ou dans le sens attendu
- [ ] Déterminisme, suite complète, durée réelle relevée

Depuis le `L08b` (sa propre série de 200 matchs appariés, après celle du `L08d`) :
- [ ] Poids proposés et validés par le propriétaire avant le code
- [ ] Récupérations dans le tiers adverse, passes laissées par action défensive, distance à haute intensité et occasions concédées dans le dos dans le sens attendu (200 matchs appariés, IC95)
- [ ] Test anti-buff tenu
- [ ] Équipes sans le style Pressing : pressing de base inchangé (pressings d'équipe et contre-pressings par match non nuls et dans le bruit), écart entre équipes Pressing et non Pressing mesuré
- [ ] Combiné à Défensif : style actif seulement dans la zone déclencheur
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

- 17/12/2026, Claude : lot fusionné en un ticket sur décision du propriétaire (revue de la feuille de route, partie 1, DEC-083).
- 18/12/2026, Claude : diagnostic de la chaîne de blocage `L08b` / DEC-073 ; avis de Fred (niveau 3) ; décision du propriétaire (DEC-127, « Option 1 comme Fred ») : le style Pressing multiplie la cote du tirage d'engagement Teamwork existant (`v2engine/defense.py:523`), jamais `TRIGGER_S`, `FOLLOW_M` ni `REST_DEFENDERS` ; prérequis restant : `L08d`, dans ce lot ; le rapport du `L08b` dit que son effet est mesuré sous la fenêtre fixe de 5 s (série à rejouer si une sortie par condition est adoptée plus tard).
