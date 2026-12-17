# L155: Gardien qui hésite au face-à-face et gardien en mouvement au tir (diagnostic)

**Status:** fusionné dans `L100a1` (17/12/2026, `.scratch/v2-realisme/issues/L100a1-face-a-face-engagement-et-plongeon-dans-les-pieds.md`, DEC-085) ; statut précédent : à faire (15/12/2026) ; phase 3 (gardien), ajouté à la fin, avant la porte `L106` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** `L153` (correctif du face-à-face, 15/12/2026) : décision du propriétaire du 15/12/2026 sur Q-L153 : « A » (option a de Fred, DEC-052).

**Ce que verra le spectateur (aujourd'hui) :** environ 4 fois par match, le gardien fait un pas vers l'attaquant puis revient aussitôt, parce qu'un défenseur entre et sort de la zone où il gêne la frappe ; et un gardien en mouvement au moment du tir couvre nettement moins son but (chance de but vue par le tireur 0,179 contre 0,110 avec le même gardien immobile à son point de placement, sonde du `L153`).

**What to build :** diagnostic sans code moteur, deux questions traitées ensemble (elles se cumulent : un gardien qui part puis revient est en mouvement au tir) :
- **Bascule d'état** : épisodes FACE_A_FACE d'une seule décision (10,7 % avant le `L153`, 17,2 % après ; médiane 0,7 s puis 0,4 s ; en nombre, environ 6,6 puis 3,75 par match : plus fréquents en proportion, moins nombreux en absolu, réserve facultative A1 de l'expert du `L153`) : cause (défenseur qui franchit le rayon ou un palier de `shooting.shot_pressure`, `gardien.face_to_face` relu à chaque décision), part par cause, effet sur la position du gardien au tir.
- **Couverture du gardien en mouvement** (`shooting._keeper_cover` avec sa vitesse) : ampleur de la perte de couverture selon la vitesse et le sens de course, repère réel (gardien pris à contre-pied pendant sa sortie) ; décider s'il y a un défaut.
- Proposition de correctif sans marge ni constante sans attribut ou repère (avis de Fred, puis le propriétaire).

**Critères (à déclarer au contrat, avant la série ; sonde `.scratch/v2-realisme/mesures/L153-sonde-diagnostic.py` rejouée, graines 0 à 99, PC) :**
- Part des épisodes FACE_A_FACE d'une seule décision et durée médiane, par cause.
- Cible du correctif qui en sortirait (DEC-052) : épisodes d'une seule décision revenus sous le niveau d'avant le `L153` (10,7 %), sans constante nouvelle.

**Classification :** diagnostic (aucun fichier de `v2engine/`), clôture allégée.

**Blocked by :** `L153`. **Bloque :** `L106`.

## Estimation

Contrat 20 min ; sonde (reprise de celle du `L153`, causes de bascule, vitesse du gardien au tir) 50 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 30**, confiance moyenne. Temps machine, hors total : sonde avant (environ 30 min, 12 processus).

## Comments
- 15/12/2026, création (session du `L153`) sur décision du propriétaire : « A ».
