# L139: Audit 2 : porteur, duels, passe, tir et gardien (diagnostic, moteur inchangé)

**Status:** découpé (14/12/2026) en `L139a` (porteur et passe, R6) et `L139b` (duels, tir, gardien), sur décision du propriétaire du 14/12/2026 (« Découper en L139a/L139b ») ; phase 0, ordre 7 (`L136`).

**Origine :** `L136` : les audits `L112` et `L112b` ne couvrent que le déplacement sans ballon ; la rustine R6 (tables de coupe des passes, `46` à `48`) n'a jamais été relue (`L115`, section 1.2).

**Classification :** systémique (méthode) ; mesure seule, aucun fichier de `v2engine/` (clôture allégée). **Critère d'arrêt :** tout correctif moteur : hors de ce ticket, un ticket par correctif, en phase 0.

**What to build :** sur le modèle du `L112` : inventaire par comportement (fichier, fonction, ticket d'origine, attribut lu, constante, ce qu'elle corrigeait à l'époque) pour la décision du porteur, les duels, la passe (R6 comprise), le tir et le gardien ; doublons, contradictions, doubles comptages (règles R1 à R5), rustines au sens du `L115` ; rapport classé par poids, propositions au propriétaire (garder, retirer après essai mesuré, réécrire). Les correctifs retenus deviennent des tickets de la phase 0 (règle 2 du `L136`).

**Blocked by :** `L137` (le registre sert de grille). **Bloque :** porte 0 (`L141`).

## Estimation

Inventaire 2 h ; mesure en match 45 min ; rapport 1 h ; clôture allégée 40 min. **Total 4 h 25**, confiance faible. Découpage possible au lancement (porteur et passe, puis duels, tir et gardien).

## Comments
- 14/12/2026 : estimation revue au lancement à 6 h 10 (environ 5 300 lignes de moteur dans le périmètre), au-delà du seuil de 4 h ; découpé en `L139a` et `L139b` (3 h 05 chacun).
