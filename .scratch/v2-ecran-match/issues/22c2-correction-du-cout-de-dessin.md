# 22c2: Correction du coût de dessin de l'écran de match

**Découpé du ticket 22c le 29/11/2026** (accord du propriétaire : « Vas y »). Reprend du `22c-cout-de-dessin-de-l-ecran-de-match.md` le point 3 (correction).

**What to build:** coder les simplifications retenues par le propriétaire sur la proposition du `22c1` ; à rendu identique, sans changement visible ; tout changement visible seulement sur décision du propriétaire, captures avant / après.

**Blocked by:** `22c1-mesure-du-cout-de-dessin.md` (proposition et décisions du propriétaire).

**Décision du propriétaire (29/11/2026, sur la proposition du 22c1)** : « 1+2 » : (1) relief des joueurs sans masque, même rendu ; (2) fond statique (gazon, lignes, bancs) dans un SVG séparé sous le terrain animé, même rendu. Repli (suppression du relief) seulement sur nouvelle décision.

**Conditions héritées du 22c1** : cible de 90 % mesurée directement (pas de report des gains du 22c1), 3 passages alternés avec `443e8c9`, ordre des états permuté d'un passage à l'autre.

**Bloque :** aucun.

**Estimation** (29/11/2026, annoncée avant le code) : analyse 15 min, développement 45 min, tests et équivalence pixel 30 min, mesures 20 min, intégration et clôture 25 min ; total 2 h 15 ; confiance moyenne ; pas de découpage (deux changements petits, mesurés ensemble). Temps machine à part : environ 1 h de mesures et captures, plus suite complète.

**Status:** livré (29/11/2026), validé expert + QC (réserve A1 acceptée : superposition des couches assurée par l'appelant, suite au ticket `22d`)

## Acceptance criteria

- [x] Fluidité finale ≥ 90 % de celle de `443e8c9`, mesurée directement, 3 passages alternés à ordre permuté : 95 % (série 1) et 99 % (série 2)
- [x] Affichage : écarts d'anticrénelage des bords seulement (au-delà de la tolérance de 8/255 posée avant le code : jusqu'à 21/255 à 1280 × 801, 58/255 à 1920 × 1080), acceptés par le propriétaire (« J'accepte ») ; clic sur un joueur et infobulles des bancs inchangés (`mesures/22c2-captures.json`)
- [x] `npm run build` OK, `npm run lint` 0 erreur (5 avertissements, inchangé), `npm test` 97 passés ; suite complète 3 668 passés, 0 ignoré, 14 désélectionnés (compte attendu) ; V1 inchangée

## Comments

**29/11/2026, implémentation.**
- **Relief sans masque** (`ui/src/components/match/PlayerMarker.jsx`) : le cercle masqué par `v2-relief-ring` devient un trait circulaire au milieu de l'anneau (rayon 0,875 R, largeur 0,25 R, mêmes constantes `RELIEF` et `RELIEF_INNER`) ; le dégradé est en unités de la boîte du cercle tracé, ses arrêts recalés pour tomber aux mêmes points de l'écran (0,15 → 0,10 ; 0,5 → 0,5 ; t' = t × R / R' + (R' − R) / 2R') ; masque supprimé.
- **Fond statique séparé** (`ui/src/components/match/V2Pitch.jsx`) : deux SVG superposés, même boîte et même viewBox ; dessous (`data-pitch-layer="fond"`) la pelouse, les lignes et la partie assise des bancs ; dessus (`data-pitch-layer="jeu"`, `will-change: transform`, `pointer-events: none`) tout ce qui bouge, dans le même ordre de dessin qu'avant, joueurs et remplaçants à l'échauffement reprenant le pointeur. `Bench` est découpé en `BenchSeats` (fond, ne dépend que de l'entrée dans l'échauffement) et `BenchWarmers` (jeu), sur un calcul commun (`benchLayout`).
- **Mesures** (ralenti × 6, ordre des états permuté d'un passage à l'autre, réserve A3 du 22c1 ; séries `22c2-1-ordre-permute` et `22c2-2-will-change` de `mesures/22-fps-resultats.jsonl`, nouvelle machine après la reprise de la session) :

| Série | `443e8c9` | État courant | Correctif | Correctif sans `will-change` |
|---|---|---|---|---|
| 1 (55,7 / 54,7 / 52,9 ; 48,2 / 44,2 / 37,4 ; 52,6 / 54,3 / 48,7) | 54,4 | 43,2 (79 %) | **51,9 (95 %)** | |
| 2 (53,3 / 54,5 / 47,0 ; 55,5 / 52,5 / 45,9 ; 44,2 / 49,1 / 39,0) | 51,6 | | **51,3 (99 %)** | 44,1 (86 %) |

Le correctif bat l'état courant à chaque passage de la série 1 ; sans `will-change`, il retombe sous la cible.
- **Affichage** (`mesures/22c2-captures.json`, images `mesures/22c2/`) : écarts sur les bords seulement. Relief en trait : 1 534 pixels à 1280 × 801 (≤ 7/255 ; ≤ 12 à 1920 × 1080), anticrénelage simple au lieu de double ; deux SVG sans `will-change` : aucun écart de plus ; couche propre du jeu : le reste (3 870 pixels au total à 1280 × 801, ≤ 21/255 ; ≤ 58 à 1920 × 1080), bords composés sur le fond au lieu d'être dessinés dessus. Indiscernable au zoom × 3.
- **Fonctionnel** : clic sur un joueur (sélection, invite « Touchez un joueur » 1 → 0) et survol d'un banc (infobulle « Entraîneur ») identiques à l'état courant.
- **Capture 1280 × 800** (réserve facultative A2) : 48/255 au plus pour le correctif, 32/255 pour le relief seul ; c'est la première capture, prise juste après le figement de la lecture, avant stabilisation de l'affichage (même constat au 22b) ; la capture de fin de série à 1280 × 801 donne 21/255.
- **Non vérifié à l'écran** : remplaçants à l'échauffement (2e période, hors de l'image figée de ce banc) ; à vérifier par le propriétaire sur un match joué jusqu'en 2e période.
- **Décision du propriétaire du 29/11/2026**, à la question « tu acceptes ces différences d'anticrénelage sur les bords, en échange des 90 % atteints ? » : « J'accepte ».

**29/11/2026, clôture, passage 1.** Expert : APPROVED_WITH_RESERVATIONS. QC : VALIDÉ. Clôture : VALIDÉ (réserve acceptée).
- A1 [réserve] : `V2Pitch` renvoie deux SVG frères de même `className` ; leur superposition dépend de l'appelant (`MatchScreen` les place en absolu) ; avec la valeur par défaut (`w-full max-w-4xl rounded-lg`), un futur appelant les empilerait. Condition : tout appelant de `V2Pitch` fournit un `className` qui place les deux couches au même endroit. Correction (conteneur positionné interne, commentaire du contrat, test de structure) au ticket `22d-couches-du-terrain-autonomes.md`.
- A2 [facultatif] : écart de la capture 1280 × 800 expliqué ci-dessus.
- A3 [facultatif] : pas de test de la structure en deux couches ; repris au 22d.
- À vérifier par le propriétaire à l'écran : remplaçants à l'échauffement en 2e période (survol et infobulle comprises) ; coût mémoire de la couche composée sur téléphone.
- Réserve acceptée par le propriétaire, à la question « Tu acceptes A1 avec l'option a ? » (option a : réserve acceptée, condition écrite, correction dans un ticket de suite) : « Jaccepte ».
- Durée : estimée 2 h 15 ; réelle environ 2 h 05 (15/35/45/30), − 7 %.

