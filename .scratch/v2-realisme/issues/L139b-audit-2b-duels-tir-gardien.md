# L139b: Audit 2b : duels, tir et gardien (diagnostic, moteur inchangé)

**Status:** à faire (14/12/2026) ; phase 0, ordre 7 (`L136`), seconde moitié du `L139` découpé, après le `L139a`.

**Origine :** `L139`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« Découper en L139a/L139b »). Ce ticket couvre les duels (tacle, faute, duel aérien), le tir (probabilité, issue) et le gardien (placement, face-à-face, arrêt).

**Classification :** systémique (méthode) ; mesure seule, aucun fichier de `v2engine/` (clôture allégée). **Critère d'arrêt :** tout correctif moteur est hors de ce ticket : un ticket par correctif, en phase 0 (règle 2 du `L136`).

**What to build :** sur le modèle du `L112` et du `L139a` : inventaire par comportement (fichier, fonction, ticket d'origine, attribut lu, constante, ce qu'elle corrigeait à l'époque) pour `duel.py`, `duel_aerien.py`, `shooting.py`, `gardien.py`, `cerveau._keeper` ; doublons, contradictions, doubles comptages (R1 à R5) ; rustines au sens du `L115` ; mesure en match si une couche le demande (critères déclarés avant la série) ; rapport classé par poids, propositions au propriétaire.

**Blocked by :** `L139a` (même méthode, même sonde si utile). **Bloque :** `L141`.

## Estimation

Inventaire 1 h 15 ; mesure 30 min ; rapport 40 min ; clôture allégée 40 min. **Total 3 h 05**, confiance moyenne. Temps machine à part : une série de 100 matchs (environ 10 à 20 min, PC), suite complète.

## Comments
- 14/12/2026, création par découpage du `L139` (décision du propriétaire du 14/12/2026).
