# 15e2: Relances longues du gardien en jeu : où elles se perdent et pourquoi elles coûtent si cher

**Découpé le 03/12/2026** du `15e` (décision du propriétaire : « Découper 15e1 + 15e2 »), élargissement proposé par le diagnostic `v2-realisme/44`. **Chantier :** `v2-collectif`. **Priorité :** P1. **Catégorie :** diagnostic puis décision.

**Constat vérifié (01/12/2026, PC, diagnostic `44`, 100 matchs) :** relance longue interceptée, 15 % des pertes près de son but, dont 14 % suivies d'un but dans les 15 s (25 % quand elle vient du gardien, 175 pertes, 44 buts) ; 0,50 but par match encaissé sur relance longue choisie et perdue ; les relances longues des centraux (164) ne mènent qu'à 7 buts (4 %). Hypothèses à vérifier : gardien hors de son but, bloc étiré, retombée perdue près de la ligne médiane.

**Ajout (03/12/2026, `15e1`, 100 matchs, PC) :** indicateur de la série disponible (`longs ballons du gardien gardés`) : relance longue du gardien en jeu gardée par son équipe dans 23 % des cas (2,5 par match) ; sortie de but jouée long gardée dans 64 % des cas avec le choix actuel (60 % des sorties de but jouées long), 38 % quand le gardien vise un attaquant et juge la passe en l'air (essai du `15e1`, retiré : 23 % de sorties de but longues seulement, buts inchangés au bruit près). Le jugement d'une remise longue (court ou long) reste à reprendre ici avec le reste : placement de l'adversaire sur les sorties de but, `LONG_BALL_WON` (0,5 contre environ 0,9 pour une passe courte au sol). Repris du `15e1` (réserves A1 et A2 acceptées par le propriétaire) : l'indicateur garde sa définition livrée (gardé si la première action qui tranche la possession revient à son équipe, sans fenêtre de 3 s) ; critère à reprendre : part des sorties de but jouées long au-delà de 25 m entre 35 et 55 % (repère Premier League environ 47 à 50 %), avec les buts par match et leur intervalle.

**What to build :** d'abord un relevé en lecture seule (où retombe la relance longue du gardien en jeu, qui gagne la retombée, position du gardien et du bloc au moment de la perte, tir et but dans les 15 s), puis une correction ciblée, proposée au propriétaire avec ses constantes avant le code. Périmètre à préciser au lancement, après le `15e1`.

**Attributs :** à préciser (Kicking, Decisions déjà lus).

**Blocked by :** `15e1` (indicateur des longs ballons gardés). **Bloque :** rien.

**Status:** découpé (03/12/2026, décision du propriétaire : « Je valide ») en `15e2a` (relevé, seuils validés) et `15e2b` (correction)

## Estimation (provisoire)

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement (relevé, correction) | 45 min |
| Tests | 20 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **2 h** |

Confiance : faible (la correction dépend du relevé). Découpage en `15e2a` (relevé) et `15e2b` (correction) probable. Temps machine, non compté : relevé de 100 matchs (environ 15 min), séries appariées, suite complète.

## Acceptance criteria

- [ ] Relevé : lieu de retombée, retombée gagnée ou perdue, position du gardien et du bloc, buts dans les 15 s
- [ ] Correction et constantes validées par le propriétaire avant le code
- [ ] Buts encaissés après une relance longue du gardien en baisse, avec intervalle
- [ ] Déterminisme ; suite complète au compte attendu ; V1 inchangée

## Comments
