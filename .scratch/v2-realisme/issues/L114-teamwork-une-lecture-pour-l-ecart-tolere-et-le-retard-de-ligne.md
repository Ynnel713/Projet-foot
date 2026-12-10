# L114: Teamwork, une seule lecture pour l'écart toléré et le retard de ligne

**Origine :** `L112b` (10/12/2026) : Teamwork est lu deux fois pour le même effet visible, l'écart du joueur à sa place : la tolérance avant de se replacer (`bloc.teamwork_tolerance_m`, `_TEAMWORK_TOLERANCE_M`, 2 à 9 m) et le retard à suivre la ligne (`bloc.line_lag_s`, `LINE_LAG_MAX_S`, 0 à 1,5 s), chacun avec sa courbe.

**Décision du propriétaire (10/12/2026) :** « Pour A2 : une seule lecture de Teamwork pour l’écart toléré ; le retard à suivre la ligne dérive de ce paramètre, pas de seconde constante indépendante. Mesure avant/après. »

**What to build :** Teamwork n'est lu qu'une fois, pour l'écart toléré ; le retard de ligne en est une fonction (par exemple proportionnelle à l'écart toléré rapporté à son maximum), sans courbe ni constante indépendante de Teamwork. Modèle et éventuelle constante de conversion proposés au propriétaire avant le code ; mise à jour de `docs/CARTE_ATTRIBUTS_V2.md` (ligne Teamwork, interaction Teamwork + Positioning).

**Mesure avant/après** (100 matchs par état, mêmes graines, PC) : invariants du `L112b` (défense et possession, paliers de 5 et 10 m/s), hauteur et compacité du bloc, hors-jeu, buts en transition, écart 99 / 11 de Teamwork.

**Blocked by :** `L113` (une correction par ticket, dans l'ordre décidé).

**Lien :** `L112b`, `v2-collectif/04` (tolérance), `v2-collectif/23` (retard de ligne).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse et modèle proposé | 30 min |
| Développement | 30 min |
| Tests | 30 min |
| Mesures et lecture | 45 min |
| Intégration (carte des attributs comprise) | 30 min |
| **Total** | **2 h 45** |

Confiance : moyenne. Temps machine à part : banc et sonde avant/après (environ 30 min par état, PC), suite complète.

## Acceptance criteria

- [ ] Teamwork lu une seule fois (écart toléré) ; le retard de ligne en dérive, sans constante indépendante
- [ ] Carte des attributs à jour
- [ ] Mesure avant/après : invariants du `L112b` non dégradés ; hors-jeu, buts en transition, compacité dans le bruit
- [ ] Tests ; déterminisme ; suite complète passée

## Comments
