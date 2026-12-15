# L140: Rustines restantes R5, R9, R10 : diagnostic, puis retrait ou réécriture (une par une)

**Status:** découpé (14/12/2026) en `L140a` (R5 et exception du dernier défenseur `carry_mode`), `L140b` (R9) et `L140c` (R10), dans cet ordre, sur décision du propriétaire du 14/12/2026 (« GO, découpe et lance le L140a ») ; `L140a` livré le 14/12/2026 (R5 et dernier défenseur retirés, `L148` créé) ; phase 0, ordre 8 (`L136`).

**Origine :** `L136`, constat du 13/12/2026 : trois rustines de l'audit du `L115` sont encore dans le code : R5 `carry_loss_point` (prix de la conduite du gardien, `L94`), R9 `pass_anchor` (marge pendant le vol de la passe, `L113`), R10 `RETURN_BEHIND_M` (repasser 3 m derrière le ballon après une perte dans son camp, `10m3` ; le `L105` ne l'a pas réabsorbée).

**Classification :** systémique (chacune masque une cause d'une autre couche). **Critère d'arrêt :** pour chaque rustine, si son retrait dégrade la porte A hors de sa bande avec écart significatif, ou déplace le défaut ailleurs (leçon `L111`), arrêt et retour au propriétaire.

**What to build :** pour chaque rustine, dans cet ordre : diagnostic sans code (la cause existe-t-elle encore, et où) ; proposition au propriétaire (retrait, réécriture à la cause, ou maintien motivé) ; puis le correctif choisi, avec sa série avant/après (une par rustine) et les gardes de la porte A. Si une rustine demande plus d'un correctif, ticket enfant en phase 0.

**Blocked by :** `L139` (l'audit 2 peut changer le diagnostic de R5 et R9). **Bloque :** porte 0 (`L141`).

## Estimation

Trois diagnostics 2 h ; correctifs et tests 2 h ; lecture et rapport 1 h ; clôture 1 h 20. **Total 6 h 20**, confiance faible : **à découper au lancement** (un ticket par rustine, `L140a` à `L140c`). Temps machine : trois paires de séries de 100 matchs (environ 1 h), porte A.

## Comments
- 14/12/2026, P6 du `L139a` (décision du propriétaire : « GO — rattacher au L140, pas de ticket séparé ») : l'exception du dernier défenseur `carry_mode` (`L94` : le défenseur central, dernier joueur de champ dans sa moitié, juge ses conduites en conservation) est rattachée ici, avec l'autre règle du même lot (exception par poste, R5 de la carte). À diagnostiquer comme les rustines R5, R9 et R10.
