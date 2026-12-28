# 01: Cadrage du modèle de frappe (tirs et passes)

**Chantier :** `v2-modele-de-frappe` (`spec.md`). **Phase :** 4, après `L25`, avant `L30` (DEC-309). **Classification :** systémique ; ce ticket est de mesure et de conception, sans code moteur.

**Status:** à faire

**Blocked by:** porte 3 (`L106`), `L25`. **Bloque :** `L30`, `L31`, `L32`, `L83` (pied), `L84`.

**What to build :** la description commune de la frappe, et la preuve de ce qui manque le plus aujourd'hui.
1. Relevé sur matchs, jeu inchangé : pour chaque tir et chaque passe, vitesse et direction du joueur, angle entre sa course ou son corps et la cible, vitesse et côté d'arrivée du ballon, pression. Combien de frappes le corps du joueur rendrait difficiles, alors que le moteur les joue comme les autres ?
2. Repères réels cherchés, avec leur source ou « non trouvé » : vitesse de frappe selon l'élan, précision selon l'angle et le pied.
3. Table situation → pied → geste → résultat, avec l'attribut unique de chaque effet et les cumuls à éviter. Avis de Fred.
4. Pied fort inconnu (61 % des joueurs) : options et effet de chacune, question au propriétaire.
5. Ce que `L30`, `L31`, `L32`, `L83` et `L84` doivent lire de cette table ; ordre confirmé ou corrigé.
6. Dette D-117 (petit saut du ballon à l'écran quand il quitte le pied) : part de chaque cause (place du porteur affichée, écart au pied, départ du ballon dans le moteur), et lot qui la corrige.
7. Tir du pied qui rebondit avant la ligne (dette D-124, demande du propriétaire du 28/12/2026, DEC-319 : « Les poteaux, barres, rebonds, le fait que le gardien soit surpris (repousse plutôt que bloque par exemple) doivent avoir des fréquences réaliste ») : colonne « hauteur et rebond » de la table, cause de l'excès de montants touchés (environ 2,5 % des tirs, non rentrés, pour 1,8 au réel), lot qui les traite. Ne pas retirer seule la borne de `shooting.line_height_m`.

**Hypothèse et suites (écrites avant le lancement) :** une part notable des tirs et des passes est jouée dans une position où l'élan, l'angle ou le pied changerait nettement la frappe.
- **Positif** : contrat du premier lot, sur l'effet le plus fréquent.
- **Négatif** : question ramenée aux seuls effets visibles (pied, enroulé), le reste en dette.
- **Ambigu** : série étendue une fois.
Seuils chiffrés à fixer au lancement, avant la série, puis contrôle de sonde.

**Critère d'arrêt :** trois lots de suite sans code gardé : la question devient une dette (DEC-256).

**Constantes :** aucune ici ; toute valeur du modèle est soumise au propriétaire avant code.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et lecture du code | 45 min |
| Sonde et critères | 60 min |
| Repères réels, table, avis de Fred | 60 min |
| Vérifications et clôture | 40 min |
| **Total (travail effectif)** | **3 h 25** |

Confiance : faible (périmètre large). Temps machine à part : une série de 300 matchs, environ 35 min.
