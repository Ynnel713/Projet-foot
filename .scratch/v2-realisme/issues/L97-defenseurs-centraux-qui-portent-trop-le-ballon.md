# L97: Défenseurs centraux qui portent trop le ballon dans l'espace libre

**Lot créé le 08/12/2026** (suite du `L94`, choix du propriétaire du 08/12/2026 : ticket dédié). Constat du propriétaire au visionnage : les défenseurs centraux portent beaucoup trop le ballon. Diagnostic du `L94` (100 matchs, PC, `scripts/diagnostic_prudence_defenseurs.py`, `.scratch/v2-realisme/mesures/L94-diagnostic-100.log`) : les centraux conduisent autant que les milieux (27 % de leurs décisions en jeu, contre 29 % pour les milieux et 31 % pour les latéraux ; 6,0 m conduits par possession, contre 5,4 m), environ 1,2 geste du duel (contournement, crochet) par central et par match, 32 décisions de conduite par match qui visent au-delà de la ligne médiane. Leurs gestes dans leur tiers sont rares (0,74 par match, les deux équipes) et leurs pertes coûtent peu de buts (3 buts encaissés dans les 15 s après une perte en 100 matchs).

**Ce que le `L94` a déjà fait :** le central dernier joueur de champ de son équipe, dans sa moitié, juge ses conduites et ses gestes avec les poids `CONSERVATION` (`decision.carry_mode`). Effet en match presque nul (27,1 % → 26,7 % de conduites) : ces poids pèsent surtout la perte, or ses conduites ont lieu dans l'espace libre, où la perte paraît presque impossible.

**Cause probable, commune à tous les postes (à confirmer) :**

- Conduite libre presque sans risque : sans adversaire à 5 m, le risque ne vaut qu'un dixième du risque au contact (`FREE_TOUCH_SHARE = 0.1`), garde 0,97 sur 1,5 s même à Dribbling faible ; une passe courte porte plus de risque.
- Erreur de perception (Decisions, Composure) plus grande que l'écart de valeur entre passe et conduite (analyse du `L94`, scènes à la main).
- Rien ne lie la conduite au rôle du central (relancer, pas porter), hors du style « relanceur » (`v2-styles-joueurs/05`).

**What to build :**

1. **Diagnostic** : pour les conduites des centraux, la valeur de la meilleure passe et celle de la conduite choisie, la part choisie par erreur de perception, la part où une passe sûre existait ; même relevé pour les milieux, pour séparer la cause commune de ce qui est propre au central. Repère réel à rechercher (conduites et conduites progressives des centraux par match).
2. **Correction** proposée au propriétaire avant le code, après le diagnostic : par exemple le coût de la conduite libre qui ne suppose plus un risque presque nul, ou la passe sûre vers un coéquipier libre préférée par le central quand l'écart de valeur est dans le bruit de sa perception.
3. **Le profil reste visible** : un central à Dribbling, Composure et Flair élevés peut encore remonter le ballon dans l'espace libre (scène du `L94`, `tests/test_v2engine_gardien_prudent.py`).

**Attributs :** Decisions, Composure, Dribbling, Flair. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L94` (gardien et règle du dernier défenseur), `v2-styles-joueurs/05` (central relanceur), `L95` (passe en retrait : même monnaie de valeur, à ne pas déséquilibrer).

**Bloque :** `L80`.

**Status:** fusionné dans `L148` (17/12/2026, `.scratch/v2-realisme/issues/L148-prudence-du-porteur-selon-le-cout-de-la-perte.md`, DEC-085) ; statut précédent : à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 45 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 25** |

Confiance : faible (cause commune à tous les postes possible : l'effet sur les milieux et les latéraux sera à mesurer). Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 15 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : part des conduites de centraux avec une passe sûre disponible, part due à l'erreur de perception, repère réel sourcé ou « non trouvé »
- [ ] Correction et constantes validées par le propriétaire avant le code
- [ ] Scène : central libre, coéquipier libre à 10-15 m, aucun adversaire à 15 m : il passe plus souvent qu'il ne conduit
- [ ] Scène : central à Dribbling, Composure et Flair élevés, espace libre devant lui : il peut encore conduire
- [ ] En match (100 matchs, PC) : part de conduite des centraux nettement sous celle des milieux (seuil posé après le diagnostic) ; possession et buts dans le bruit ou écart expliqué
- [ ] (réserve A1 du `L94`) Buts encaissés dans les 15 s après une perte d'un central en conduite ou sur un geste : de 14 (après le `L94`) vers 3 à 7 sur 100 matchs (PC), relevé `.scratch/v2-realisme/mesures/L94-pertes-centraux.py`
- [ ] (réserve A2 du `L94`) Scène : central pressé, gardien marqué ou retiré, aucune solution courte sûre : relance longue ou dégagement (part de passes en l'air ou de dégagements vérifiée), jamais un contournement dans son tiers
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

**09/12/2026 — mesure après le `L94` (100 matchs, PC) :** buts encaissés dans les 15 s après une perte d'un central en conduite ou sur un geste : 3 → 14 (pertes stables, 11,1 → 10,7 par match). Pertes au contact dans leur tiers devenues plus coûteuses (1 → 7 buts) : le gardien ne conduit plus, le ballon va au central sous pression (`.scratch/v2-realisme/mesures/L94-pertes-centraux-*.log`). À traiter ici : sortie du central pressé dans son tiers (relance longue, dégagement du `L93`) plutôt qu'une conduite au contact.

**09/12/2026 — reports du `v2-collectif/L43b` (réserves A1 et A3 de l'expert) :** (1) scène du `15c` : central à 18 m de son but, cerné, axe et solutions courtes marqués (`tests/test_v2engine_degagement_au_pied.py`, `_pressed_in_front_of_box`) : la conduite d'un pas l'emporte 400 fois sur 400 sur le dégagement au pied, qui vaut pourtant plus que toute passe ; ce lot doit y faire choisir le dégagement, jamais à 100 %. (2) Le dégagement au pied part sans rotation ni risque d'être contré : lui appliquer `rotation_delay_s` (ou le dégagement vers l'extérieur du `15d`), scène défenseur dos au jeu. À surveiller : la part de dégagements au pied quand la conduite sera corrigée.

**09/12/2026, chiffres du diagnostic `L110` (100 matchs, PC, état `ebb79b9`) :** les défenseurs centraux perdent 34,1 ballons par match ; 8,6 % sont suivis d'un tir adverse en 15 s et 1,26 % d'un but (0,43 but par match, contre 0,34 sur `main` avant le `L108a`). Deuxième source des buts « en transition » après les passes du gardien interceptées (`L111`). Relevés : `mesures/L110-actuel-100.json`, `mesures/L110-comparaison.log`.
