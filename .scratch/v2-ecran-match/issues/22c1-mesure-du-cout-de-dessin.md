# 22c1: Mesure du coût de dessin de l'écran de match et proposition

**Découpé du ticket 22c le 29/11/2026** (accord du propriétaire : « Vas y »). Reprend du `22c-cout-de-dessin-de-l-ecran-de-match.md` les points 1 (mesure poste par poste) et 2 (proposition chiffrée).

**What to build:**
1. Une variante jetable par élément (worktree hors dépôt, état `99343df`), un seul élément neutralisé à la fois : relief des joueurs (`sans-relief`), vignette et profondeur du gazon (`sans-vignette`), motif du filet remplacé par un aplat (`filet-uni`), ballon réduit au cercle d'avant le 21a (`ballon-simple`), bancs retirés (`sans-bancs`), frise de momentum retirée (`sans-frise`), pointeur déplacé hors du terrain après le clic (`souris-hors`, banc seul), et tous ces éléments ensemble (`tout-retire`, borne du gain possible).
2. Mesure : 3 passages alternés avec `443e8c9` (référence) et l'état courant ; compteurs Chrome et contrôle d'animation archivés.
3. Proposition chiffrée au propriétaire : gain de chaque élément, ce que coûterait sa simplification à l'écran (captures), et ce qu'il faut retenir pour atteindre 90 % de `443e8c9`.

**Blocked by:** aucun.

**Bloque :** `22c2-correction-du-cout-de-dessin.md`.

**Estimation** (29/11/2026) : analyse (variantes) 30 min, mesures (pilotage, lecture) 25 min, proposition et captures 25 min ; total 1 h 20 ; confiance moyenne. Temps machine à part : 10 états × 3 passages × 1 min 50, environ 55 min.

**Status:** livré (29/11/2026), validé expert + QC

## Acceptance criteria

- [x] Gain de chaque élément mesuré en 3 passages alternés, page animée contrôlée à chaque passage (8 177 à 15 065 mutations du terrain par seconde), compteurs archivés (`mesures/22-fps-resultats.jsonl`, série `22c1-variantes`)
- [x] Borne du gain possible (`tout-retire`) mesurée : 57,4 images/s, 100 % de `443e8c9` (cible 90 % : 51,8)
- [x] Proposition chiffrée remise au propriétaire, avec captures des simplifications envisagées (`mesures/22c1/relief-avant-apres.png`, `bancs-avant-apres.png`) ; décision du propriétaire : « 1+2 »
- [x] Aucun fichier de l'interface modifié (mesure seule ; le banc `22-fps.js` gagne l'option « souris-hors ») ; suite complète 3 668 passés, 0 ignoré, 14 désélectionnés sur le même code (`99343df`, fusion du 29/11/2026)

## Comments

**29/11/2026, implémentation.** Variantes jetables (worktrees hors dépôt, état `99343df`), une par élément, plus `tout-retire` ; banc `22-banc.sh`, ralenti × 6, 3 passages alternés avec `443e8c9` et l'état courant (série `22c1-variantes` de `mesures/22-fps-resultats.jsonl`). Machine plus rapide qu'aux séries du 22b (état courant à 85 % de la référence ici, 76 % au 22b) : rapports valables à l'intérieur de la série seulement.

| État | Images/s (3 passages) | Moyenne | Écart à l'état courant | % de `443e8c9` |
|---|---|---|---|---|
| `443e8c9` | 58,4 / 56,1 / 58,1 | 57,6 | | 100 % (cible 51,8) |
| état courant | 47,6 / 50,3 / 48,1 | 48,7 | | 85 % |
| sans relief des joueurs | 53,6 / 53,0 / 55,3 | 54,0 | + 5,3 | 94 % |
| sans bancs | 53,6 / 51,5 / 53,0 | 52,7 | + 4,0 | 92 % |
| sans frise | 53,2 / 48,8 / 47,6 | 49,9 | + 1,2 | 87 % |
| filet en aplat | 50,8 / 45,0 / 50,8 | 48,9 | + 0,2 | 85 % |
| pointeur hors du terrain | 50,9 / 46,2 / 47,9 | 48,3 | − 0,3 | 84 % |
| ballon simple | 49,6 / 48,3 / 44,9 | 47,6 | − 1,1 | 83 % |
| sans vignette | 44,4 / 44,4 / 46,1 | 45,0 | − 3,7 | 78 % |
| tout retiré | 58,1 / 56,3 / 57,9 | 57,4 | + 8,8 | 100 % |

- Deux éléments portent le coût : le relief des joueurs (cercle masqué par `v2-relief-ring`, environ 5 erreurs-types) et les bancs (environ 4, mais 91,5 % seulement, un passage sous la cible) ; ensemble, ils expliquent l'essentiel du gain de `tout-retire`. Le relief seul franchit 90 % sur cette machine ; les bancs seuls, de justesse et pas à chaque passage. Les autres écarts sont dans le bruit (même état : jusqu'à 5 images/s d'un passage à l'autre ; « sans vignette » plus lent n'a pas d'explication mécanique). Tout le terrain étant un seul SVG redessiné à chaque image, les éléments statiques (bancs) sont repeints à chaque image.
- À l'écran : le relief (éclaircissement de 10 % en haut à gauche des ronds) se remarque à peine ; les bancs sont une bande visible sous le terrain (captures `mesures/22c1/`).
- **Proposition** : (1) relief sans masque, même rendu (trait circulaire de largeur 0,25 R rempli d'un dégradé recalé ; bords anticrénelés une fois au lieu de deux, ≤ 7/255 au 22b) ; (2) fond statique (gazon, lignes, bancs) dans un SVG séparé sous le terrain animé, même rendu ; (3) repli : supprimer le relief (+ 5,3, changement visuel discret).
- **Décision du propriétaire du 29/11/2026** : « 1+2 » (22c2 ; repli (3) seulement sur nouvelle décision).
- Durée : estimée 1 h 20 (30/25/25) ; réelle environ 1 h 05 (25/20/20), − 19 %.

**29/11/2026, clôture, passage 1.** Expert : APPROVED_WITH_RESERVATIONS. QC : VALIDÉ. Clôture : VALIDÉ (réserves acceptées).
- A1 [réserve] : fourchette de mutations du critère 1 fausse (13 585 au lieu de 15 065) ; corrigée.
- A2 [réserve] : « chacun suffirait seul à franchir 90 % » trop affirmatif pour les bancs (91,5 %, un passage sous la cible) ; nuancé ; condition reportée au 22c2 : cible mesurée directement, 3 passages alternés avec la référence.
- A3 [facultatif] : ordre des états identique d'un passage à l'autre (confusion position / variante, cas « sans vignette ») ; au 22c2, ordre permuté d'un passage à l'autre.
- Réserves acceptées par le propriétaire : « J'accepte les 2 ».

