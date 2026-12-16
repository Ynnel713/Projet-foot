# L51b: Défense centrale : la ligne garde sa référence pendant la passe adverse

**Status:** à faire (créé le 16/12/2026 par le diagnostic `L51a`) ; phase 1, lot `L51`, avant la porte `L142` ; non ouvert (demande du propriétaire du 16/12/2026 : « Arrête toi après ce ticket »).

**Origine :** `L51a` (Q3, Q4) : 63 % des sauts francs de la hauteur de ligne (> 2 m en 0,1 s) naissent quand le porteur adverse lâche le ballon ou le reçoit : le terme de pression (± `PRESSURE_STEP_M`, 5 m) n'existe que s'il y a un porteur ; le retard de ligne rejoue ce saut (57 % des sauts de plus de 2 m de la place d'un DC). Le couvreur de la profondeur, lui aussi lié au porteur, disparaît pendant 100 % des passes adverses en profondeur (épisodes de 0,5 s en médiane).

**Ce que verra le spectateur :** quand l'adversaire passe le ballon, la dernière ligne ne fait plus un bond de plusieurs mètres pendant le vol ; le défenseur qui couvre la profondeur reste en couverture quand la passe en profondeur part, au lieu de remonter.

**Piste (Fred, DEC-060, à reprendre au contrat)** : pression et couverture lisent la dernière possession adverse et le receveur visé (`BallState.receiver`, déjà exposé), une seule couche (registre des couches) ; leur durée vient de la passe (temps de vol), sans hystérésis, sans maintien minimal, sans marge. Le retard de ligne (`line_lag_s`, Teamwork, `L114`) n'est pas une cible : il transmet les sauts de la hauteur de ligne sans les dupliquer (réserve A1 de l'expert du `L51a`) ; les sauts qui lui sont attribués doivent baisser dans la même proportion que ceux de la hauteur. Après correction, rejouer `L51a-retournements-place.py` : si les retournements de la dernière ligne ne reviennent pas vers 6,3 par joueur et par minute, réexaminer l'interaction avec le `L128` (retour à pleine allure vers une cible qui bouge). Interdit : lisser la place, retarder un changement par une durée sans attribut, rechiffrer `DEPTH_DROP_M` sans proposition au propriétaire.

**Classification :** systémique (toute la dernière ligne, plusieurs couches) ; fusion après la porte 1. **Critère d'arrêt :** à poser au contrat ; garde : retournements de la dernière ligne ≤ 8,88 par joueur et par minute + 5 % (contre `df572f6`), ligne 2 de la porte A ≤ + 5 % (Holm), buts, tirs et face-à-face témoins (± 5 %). Le `L51b` ne fait pas baisser la ligne 2 : retour au propriétaire sans seconde version.

**Mesures attendues :** sauts francs de la ligne par cause (`scripts.sonde_hauteur_ligne`), sauts de la place des DC (`mesures/L51a-termes.py`), épisodes du couvreur (`mesures/L51a-couverture.py`), série `bench_series` avant/après de 100 matchs (`--criteres` déclarés avant).

**Blocked by :** `L51a`.

## Comments
- 16/12/2026, Claude : créé par le diagnostic `L51a`.
