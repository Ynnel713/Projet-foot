# L141: Porte 0 : moteur sain (clôture allégée)

**Status:** à faire (13/12/2026) ; phase 0, dernier lot (`L136`).

**Origine :** `L136` : la phase 1 (structure d'équipe) ne démarre qu'avec la porte 0 verte.

**Classification :** mesure seule. **Critère d'arrêt :** contrat (métriques, seuils) écrit dans `docs/agents/portes.md` et validé par le propriétaire avant la série.

**What to build :** contrat proposé (à valider) : (1) zéro rustine active au sens du `L115`, hors calibrations précoces renvoyées à `L80` (R3, R4, R7, R8) ; (2) tests de `L137` et `L138` verts ; (3) porte A rejouée sur le moteur de la phase 0, lignes 1 à 15 ; (4) tableau des dettes relu, chaque dette avec ticket ou porte ; (5) buts, tirs et face-à-face rapportés (témoins, sans verdict).

**Blocked by :** `L130`, `L127`, `L134`, `L135`, `L137`, `L138`, `L138a`, `L138b`, `L138c`, `L139`, `L140` et tout ticket ajouté à la phase 0. **Bloque :** toute la phase 1.

## Estimation

Contrat 30 min ; lecture 40 min ; clôture allégée 40 min. **Total 1 h 50**, confiance moyenne. Temps machine : porte A (environ 45 min).

## Comments
- 13/12/2026, `L135` (DEC-032, propriétaire) : relire la **dette n° 13** (virages lents, tous rôles) sur le moteur après le `L134` : diagnostic en fin de phase 0, avant la porte, si une cause marquée au `L134` porte la moitié des virages lents et que les virages en fenêtres consécutives au-dessus de 0,5 m/s dépassent 204 par joueur et par 90 min, ou si 3 des 5 cas regardés à l'écran montrent un à-coup visible ; sinon, la dette passe à la porte D. Relire aussi la dette n° 3 (suivie par `L51`).
- 13/12/2026, `L134` (livré sur sa branche `claude/v2-realisme-L134`, systémique, fusion après cette porte) : réserve A1 de l'expert acceptée par le propriétaire (« Reporter au L141 (Recommandé) ») : le contrôle à l'écran des 5 virages lents tirés (`.scratch/v2-realisme/mesures/L134-tirage.log`) se fait ici, avant la porte ; résultat à inscrire ici et à la ligne 13 de `portes.md`. À surveiller aussi (expert du `L134`) : tacles gagnés, fautes, hors-jeu, conduite du porteur ; contrôle complet du test « attribut 99 contre 11 » sur `main` + `L134`.
