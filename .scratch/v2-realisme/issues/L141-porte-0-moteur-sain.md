# L141: Porte 0 : moteur sain (clôture allégée)

**Status:** à faire (13/12/2026) ; phase 0, dernier lot (`L136`).

**Origine :** `L136` : la phase 1 (structure d'équipe) ne démarre qu'avec la porte 0 verte.

**Classification :** mesure seule. **Critère d'arrêt :** contrat (métriques, seuils) écrit dans `docs/agents/portes.md` et validé par le propriétaire avant la série.

**What to build :** contrat proposé (à valider) : (1) zéro rustine active au sens du `L115`, hors calibrations précoces renvoyées à `L80` (R3, R4, R7, R8) ; (2) tests de `L137` et `L138` verts ; (3) porte A rejouée sur le moteur de la phase 0, lignes 1 à 15 ; (4) tableau des dettes relu, chaque dette avec ticket ou porte ; (5) buts, tirs et face-à-face rapportés (témoins, sans verdict) ; (6) garde du risque de passe (`docs/agents/portes.md`, règle commune ; P1 du `L139a`, décision du propriétaire du 14/12/2026).

**Blocked by :** `L130`, `L127`, `L134`, `L135`, `L137`, `L138`, `L138a`, `L138b`, `L138c`, `L138d`, `L138e`, `L139` (`L139a`, `L139b`), `L140` et tout ticket ajouté à la phase 0. **Bloque :** toute la phase 1.

## Estimation

Contrat 30 min ; lecture 40 min ; clôture allégée 40 min. **Total 1 h 50**, confiance moyenne. Temps machine : porte A (environ 45 min).

## Comments
- 13/12/2026, `L135` (DEC-032, propriétaire) : relire la **dette n° 13** (virages lents, tous rôles) sur le moteur après le `L134` : diagnostic en fin de phase 0, avant la porte, si une cause marquée au `L134` porte la moitié des virages lents et que les virages en fenêtres consécutives au-dessus de 0,5 m/s dépassent 204 par joueur et par 90 min, ou si 3 des 5 cas regardés à l'écran montrent un à-coup visible ; sinon, la dette passe à la porte D. Relire aussi la dette n° 3 (suivie par `L51`).
- 14/12/2026, Décisions du propriétaire du 14/12/2026 sur les propositions du `L139a` (citées dans le `L139a`) : **P1** devient le critère (6) du contrat (garde du risque de passe, une ligne de contrôle, pas un ticket). **Inscrits, non ouverts** (« pas de nouvelle ouverture tant que la phase 0 / porte 0 n'est pas tranchée ») : **P2** diagnostic des deux lois d'arrivée des adversaires (`arrival_s` sans accélération, `race_arrival_s` avec), mesure seule, en gardant la projection selon Anticipation et en réexaminant `DRIBBLE_MARGIN_S` (A2 de l'expert) ; **P3** renoncement après la rotation (`LANE_CLOSED_DROP`, rustine de volume, 45,2 passes abandonnées par match) : diagnostic comportemental puis correctif « redécider sur ce qu'il voit », pas de seuil nouveau sans attribut, stabilité des redécisions mesurée (A3) ; **P4** mesure seule de `PRESSURE_KEEP_SHARE` contre le moteur, pas de correctif avant chiffre ; **P5** diagnostic de définition de `LONG_BALL_WON` (16 % de centres gardés contre environ 49 % supposés), mesure tête comprise. Point à trancher à la porte : P3 est une rustine active au sens du critère (1) (« zéro rustine active »). **P6** va au `L140`, **P7** et **P8** (dette n° 14) à la calibration.
