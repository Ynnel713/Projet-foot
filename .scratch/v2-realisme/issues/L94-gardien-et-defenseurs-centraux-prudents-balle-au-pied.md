# L94: Gardien et défenseurs centraux prudents balle au pied

**Lot créé le 08/12/2026** (remarques du propriétaire au visionnage d'un match, classées parmi les plus urgentes). Constat à l'écran (FC Porto - AS Roma, 2e minute) : le gardien de la Roma (Svilar) sort de sa surface balle au pied, conduit jusqu'au milieu de terrain, au contact de l'avant-centre et du meneur adverses, puis perd le ballon. Plus largement : gardiens et défenseurs centraux portent beaucoup trop le ballon et tentent des dribbles suicidaires au lieu de jouer la solution sûre.

**Cause probable, lue dans le code (08/12/2026), à confirmer par le diagnostic :**

- Toutes les conduites se jugent avec la même formule (`decision.option_value`, `dribble_options`), quel que soit le poste. Sans adversaire à 5 m, le risque de perte ne vaut qu'un dixième du risque au contact (`FREE_TOUCH_SHARE = 0.1`) : la chance de garder le ballon reste proche de 1, même pour un gardien à Dribbling faible. Chaque pas vers l'avant fait gagner un peu de danger, et rien ne rend la passe courte vers un coéquipier plus intéressante.
- La décision se reprend à chaque intervalle, sans mémoire : tant que le pas suivant est libre, le gardien continue. Quand l'adversaire arrive, il est déjà loin de son but. Le coût de la perte est compté là où il se trouve (`lost_at = holder.position`), pas là où il risque d'arriver.
- Aucune règle propre au gardien en conduite : `cerveau.py` traite à part son placement sans ballon (ticket 03a), pas ses choix balle au pied. Contournement et crochet (`take_on_options`, `hook_options`) lui sont ouverts comme à un attaquant.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : par poste (GK, DC, latéraux, milieux), sur 100 matchs : mètres conduits par possession, part des conduites qui sortent de sa zone (gardien hors de sa surface, central au-delà de la ligne médiane), dribbles tentés (contournement, crochet), pertes en conduite et buts encaissés dans les 15 s qui suivent. Repères réels à rechercher (conduites et dribbles des gardiens et des centraux par match).
2. **Prudence du dernier défenseur** : pour le gardien et les défenseurs centraux, la conduite et le dribble pèsent le coût d'une perte là où elle menacerait le but (la case où l'adversaire récupérerait, pas seulement la place actuelle), et la passe sûre vers un coéquipier libre passe devant dès qu'elle existe. Le gardien ne tente ni contournement ni crochet hors d'un face-à-face subi (adversaire déjà sur lui dans sa surface). Formule et constantes à proposer au propriétaire avant le code, si possible sans constante nouvelle (réutiliser le poids de perte de la conservation, `_TRANSITION_WEIGHTS`).
3. **Garde de zone** : un gardien ne conduit pas au-delà d'une distance de sa surface ; un central ne conduit pas en avant quand un adversaire peut lui couper la route avant le point visé. Bornes à proposer.
4. **Le profil reste visible** : un central à Dribbling, Composure et Flair élevés peut encore remonter le ballon dans l'espace libre (un central relanceur). La prudence dépend des notes (Decisions, Composure) et de l'espace, pas d'une interdiction. Style « relanceur » : lien avec `v2-styles-joueurs/05`.
5. **Sortie sous pression** : sans solution sûre et pressé, le ballon part loin (relance longue du `15a`, dégagement du pied du `L93`) plutôt qu'un dribble.

**Attributs :** Decisions (choisir la solution sûre), Composure (sang-froid sous pression), Dribbling et Flair (oser conduire), Kicking pour le gardien (relance longue). Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L93` (dégagement du pied, solution de secours sous pression), `L43` (jeu long des défenseurs après une récupération, `15c`), `v2-styles-joueurs/05` (central relanceur).

**Bloque :** `L80` (tout ce qui change le jeu passe avant la calibration, règle du propriétaire du 22/11/2026).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 30 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 10** |

Confiance : moyenne. Hypothèse : la cause est la formule commune de la conduite, sans prudence liée au poste. Temps machine à part : série diagnostic de 100 matchs, puis série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic par poste rapporté (100 matchs, PC), repères réels sourcés ou « non trouvé »
- [ ] Formule et constantes validées par le propriétaire avant le code
- [ ] Scène : gardien avec ballon, central libre à 12 m, aucun adversaire à 20 m : il joue le central, il ne conduit pas hors de sa surface
- [ ] Scène : central pressé, sans solution courte sûre : relance longue ou dégagement, jamais un contournement dans son tiers
- [ ] Scène : central à Dribbling, Composure et Flair élevés, espace libre devant lui : il peut encore conduire (profil visible)
- [ ] En match (100 matchs, PC) : conduites du gardien hors de sa surface et dribbles des gardiens et des centraux en forte baisse (seuils posés au lancement, après le diagnostic) ; buts encaissés après une perte du dernier défenseur en baisse ; possession et buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
