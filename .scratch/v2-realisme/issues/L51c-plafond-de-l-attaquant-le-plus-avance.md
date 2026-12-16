# L51c: Défense centrale : la ligne suit l'attaquant le plus avancé sans à-coup

**Status:** à faire (créé le 16/12/2026 par le diagnostic `L51a`) ; phase 1, lot `L51`, après `L51b`, avant la porte `L142` ; non ouvert (demande du propriétaire du 16/12/2026 : « Arrête toi après ce ticket »).

**Origine :** `L51a` (Q3) : 37 % des sauts francs de la hauteur de ligne (> 2 m en 0,1 s) viennent du plafond de l'attaquant adverse le plus avancé (`TRAP_DEPTH_M`, gain `CUSHION_RUN_M`) : plafond qui s'applique ou cesse 3,51 par minute d'équipe sans ballon, même attaquant déplacé 1,29, autre attaquant 0,61 (`L141-cand-ligne-100.log`, `df572f6`).

**Ce que verra le spectateur :** la dernière ligne ne recule plus d'un bond quand un autre attaquant devient le plus avancé, ou quand le plafond se met à jouer ; elle le suit comme un défenseur qui le voit venir.

**Piste (Fred, DEC-060)** : le changement d'attaquant de référence est perçu avec le délai de réaction existant (attribut), pas avec un seuil ; mesurer d'abord à `L51b` livré (le plafond peut changer de part).

**Classification :** systémique ; fusion après la porte 1. **Critère d'arrêt et gardes :** ceux du `L51b`.

**Blocked by :** `L51b`.

## Comments
- 16/12/2026, Claude : créé par le diagnostic `L51a`.
