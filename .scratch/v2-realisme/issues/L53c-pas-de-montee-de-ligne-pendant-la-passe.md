# L53c: Pas de montée de la dernière ligne pendant le vol d'une passe adverse

**Status:** à faire ; phase 1, lot `L53` (ancien `09k`, réduit), créé par le diagnostic `L53a` (DEC-064, décision du propriétaire du 16/12/2026 : « Oui, je suis Fred »).

**Origine :** `L53a`, M1 : pendant le vol des passes adverses, la ligne monte encore 34,6 % [33,4 ; 35,8] de son mouvement (0,87 m/s de montée contre 1,65 m/s de descente), par le terme du ballon (0,40 m/s) et par le plafond (0,43 m/s) ; la pression est déjà tenue pendant le vol (`L51b`). Les signaux de montée de l'ancien `09k` (passe en retrait, dos au but) ne sont pas repris : la ligne qui ne monte pas y est, dans environ 80 % des cas, déjà à une limite validée (piège de `TRAP_DEPTH_M`, ligne plus lente que l'attaquant, pression maximale).

**Ce que verra le spectateur :** si la mesure d'entrée confirme le défaut, une fois une passe adverse vers l'avant partie, la dernière ligne ne monte plus (le hors-jeu se juge au départ) ; elle peut reculer ; sur une passe en retrait, elle continue de pousser.

**Questions d'entrée (mesure avant le périmètre, sans code moteur) :**
1. Passes vers l'avant et passes en retrait séparées : une ligne qui pousse pendant une passe en retrait (le ballon recule) est le comportement juste et n'est pas visée. La mesure d'entrée porte sur les montées en vol des **passes vers l'avant seules** (terme du ballon et plafond compris), avec un seuil déclaré avant la série ; **si ces montées sont marginales sous ce seuil, le `L53c` est clos sans correction** (réserve A1 de l'expert du `L53a`, acceptée par le propriétaire le 16/12/2026 : « j'accepte »).
2. Défenseurs qui traînent sous la ligne au départ des passes en profondeur au-delà de ce que leur retard Teamwork explique (71,7 % des cas « retard », `L53a`, M2) : cause à attribuer (piste : sauts francs du plafond, DEC-063).

**Périmètre :** les termes de la hauteur de ligne (`bloc.py`, `Bloc.update`) pendant le vol : enrichir les termes existants, sans terme à côté (une seule couche). Toute amplitude, durée ou distance nouvelle : tirée d'un attribut, sinon constante produit au propriétaire.

**Classification :** systémique. **Critère d'arrêt :** à poser au lancement, avant le code ; gardes : hors-jeu sifflés (4,17 par match au `L53a`), retournements de la dernière ligne (8,415), ligne 2 de la porte A ; buts, tirs, face-à-face en témoins.

**Blocked by :** `L53b` (mesuré contre sa série « après »). **Bloque :** porte 1 (`L142`).

## Estimation

À reprendre au lancement ; repère : `09k` 2 h 05 pour un périmètre plus large. Temps machine : série `bench_series` avant/après de 100 matchs.

## Acceptance criteria

- [ ] Mesure d'entrée (questions 1 et 2) avant le code ; critères chiffrés posés avant le code
- [ ] Une série avant/après de 100 matchs, même machine
- [ ] Registre des couches mis à jour si un comportement change
- [ ] Suite complète passée, compte comparé à l'attendu

## Comments
