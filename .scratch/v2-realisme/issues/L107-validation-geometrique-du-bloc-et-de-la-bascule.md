# L107: Validation géométrique du bloc et de la bascule

**Lot créé le 09/12/2026** (revue du découpage du `L100` par le propriétaire, option A : l'identifiant `L106`, d'abord donné à ce lot, sert à la validation des face-à-face). Valide conjointement le `L98` et le `L105` (décision du propriétaire du 09/12/2026).

**What to build :** mesure seule, jeu inchangé, 100 matchs avant/après le `L98` et le `L105` (PC) :

- compacité (longueur, largeur, écart entre lignes) en défense et en possession ;
- corrélation entre le déplacement latéral du ballon et celui du bloc ;
- temps de bascule sur transition, et sa dispersion dans l'équipe ;
- joueurs « figés » (écart à leur place au-delà d'un seuil pendant plus de X s, seuils repris du diagnostic du `L98`).

Croisé avec le `L54` : le `L107` mesure la géométrie collective, le `L54` les comportements défensifs individuels.

**Blocked by :** `L98`, `L105` (et `L98a`, `L98b`, `L98c` si le diagnostic du `L98` le découpe).

**Lien :** `L54`.

**Status:** absorbé par `L121` (10/12/2026, roadmap « portes », décision du propriétaire) : ticket redondant avec la porte A ; ses quatre mesures (compacité longueur, largeur et écart entre lignes en défense et en possession ; corrélation entre déplacement latéral du ballon et du bloc ; temps de bascule et sa dispersion ; joueurs figés) passent dans le tronc commun et le thème A du `L121`. Non livré, retiré de la table ; 2 h récupérées.

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 1 h 00 |
| Tests | 20 min |
| Intégration et vérifications | 20 min |
| **Total** | **2 h 00** |

Confiance : moyenne. Temps machine à part : séries de 100 matchs avant/après.

## Acceptance criteria

- [ ] Les quatre mesures rapportées (100 matchs, PC, avant/après), repères réels sourcés ou « non trouvé »
- [ ] Dimensions du bloc dans le repère réel (31-46 x 35-48 m) ; joueurs figés et dispersion de la bascule en baisse

## Comments

