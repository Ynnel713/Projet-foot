# L157: Redécision après la rotation sur ce qu'il voit, clés de jugement continues

**Status:** à faire (15/12/2026) ; phase 4 (attaque), ajouté à la fin, avant la porte `L144` (règle 2) ; systémique.

**Origine :** `L156` (retrait de la rustine P3, 15/12/2026). L'option (A) (redécision unique à la fin de la rotation, avec l'erreur de jugement de la décision) a manqué sa garde de témoins (tirs par équipe + 10,9 %) ; décision du propriétaire : « B » (DEC-056), puis lecture des témoins du repli (B) : « Oui j'accepte » (DEC-057). Relevés de (A) : `.scratch/v2-realisme/mesures/L156-apres-100.json`, `L156-apres-sonde-100.json` ; code de (A) : historique de la session du `L156` (ticket, section « Diagnostic » et « Conception »).

**Ce que verra le spectateur (aujourd'hui) :** un joueur qui pivote pour passer donne toujours le ballon au partenaire visé, même si un adversaire est entré dans la ligne pendant son pivot : passes jouées dans une ligne fermée, interceptées (dette n° 20 de `docs/agents/portes.md`).

**What to build :**
- Diagnostic d'abord (sans code moteur) : d'où venaient les tirs en plus de (A) (changements d'avis sans baisse de chance, 18,3 % ; options absentes de la première décision et conduites repérées par leur rang dans la clé de jugement, qui reçoivent un tirage neuf ; chaîne conduite puis tir).
- Puis la redécision sur ce qu'il voit, sans seuil ni marge, avec des clés de jugement continues d'une décision à la suivante (avis de Fred, `L156`).

**Critères (à déclarer au contrat, avant la série) :** repris du `L156` (changements d'avis sans baisse, croissance avec la baisse), garde des témoins contre la base de la phase où il se joue.

**Découpage au lancement (décision du propriétaire du 17/12/2026, DEC-101) :** découpé en `L157a` (diagnostic) et `L157b` (correctif) à son lancement ; ni l'un ni l'autre n'est créé avant. Total inchangé : 6 h 15.
- **`L157a` — diagnostic (2 h)** : mesurer les passes jouées dans une ligne fermée pendant un pivot (environ 42 par match, dette n° 20 de `docs/agents/portes.md`), dire si la cause est le pivot ou la fermeture, rendre un verdict actionnable. **Critère d'arrêt :** si le volume mesuré est inférieur à 10 % des passes sous pression, clore en dette nommée (`docs/DETTES.md`) sans créer `L157b`.
- **`L157b` — correctif (4 h 15)** : redécision après le pivot, clés de jugement continues (Vision, Decisions, Composure, Passing). Créé seulement sur le verdict de `L157a`.

**Hypothèse actionnable (règle du juste-à-temps, DEC-108) :** les passes perdues viennent de la décision figée au début du pivot. Diagnostic négatif (moins de 10 % des passes sous pression, ou cause hors du pivot) : clore en dette, retirer la partie correctif. Positif : créer `L157b`. Ambigu : étendre la série (graines 100 à 199) avant de trancher.

**Classification :** systémique. **Critère d'arrêt :** voir `L157a` ; celui de `L157b` à poser à sa création.

**Blocked by :** porte 3 (`L106`). **Bloque :** `L144`.

## Estimation

Diagnostic 1 h 30 ; conception (Fred, propriétaire) 45 min ; code et tests 1 h 30 ; mesures et rapport 1 h ; clôture 1 h 20. **Total 6 h 15**, confiance faible (à découper au lancement : diagnostic, puis correctif). Temps machine, hors total : sondes et séries avant/après (environ 1 h 30, 12 processus).

## Comments
- 15/12/2026, création (session du `L156`) sur décisions du propriétaire : « B » (DEC-056) et « Oui j'accepte » (DEC-057).
- 19/12/2026, Claude (porte 1, DEC-154) : porteur de D-26 (Vision classée dans le mauvais sens par ATT-01) ; l'écart d'ATT-01 devient une ligne de `L157a`, à vérifier à son lancement.
- 28/12/2026 (DEC-321, demande du propriétaire : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ») : D-58 (26,6 % des joueurs de côté libres et non servis ne sont pas vus), D-51, D-52 et D-26 (Vision dans le mauvais sens) à lire au `L157a`.
