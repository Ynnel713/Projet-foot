# L148a: Diagnostic de la prudence du porteur selon le coût de la perte (mesure seule)

**Status:** livré (22/12/2026), validé expert + QC ; verdict ambigu tranché par le propriétaire (DEC-239), `L148b` ouvert ; réserves A1 et A2 de l'expert acceptées par le propriétaire (« J'accepte ») ; phase 2 (défense), en tête de la phase après `L191`, par la dérogation du `L148` (DEC-233, règle 3 du `L136`) ; mesure seule (aucun fichier de `v2engine/` dans le diff), clôture allégée.

**Parent :** `L148` (découpage au lancement, DEC-142 ; `L148b`, correctif, créé seulement si le verdict est positif).

**Ce qui est mesuré, sans changer le jeu :** pour chaque poste et chaque tiers du terrain, la part des décisions risquées du porteur (conduite, contournement, crochet), et ce qui la fait choisir. Chaque décision en jeu est rejouée avec une seule cause corrigée, pour savoir laquelle rend compte de l'audace près de son but.

## Contrat de mesure (Fred, niveau 2 ; seuils validés par le propriétaire le 22/12/2026 : « Seuils de Fred, je valide », DEC-237)

Classification : mesure seule (diagnostic) ; critère d'arrêt : réplique qui ne retrouve pas le vrai choix, ou rejeu qui change le match → arrêt, retour au propriétaire (niveau 3).

**Indicateurs** (100 matchs PC, graines 0 à 99, `scripts/diagnostic_prudence_porteur.py`) :
- I1 : part des décisions risquées par famille (GK, DC, LAT, MIL, ATT) et par tiers (défensif, médian, offensif).
- I2 : part des décisions risquées où une passe évaluée valait au moins l'option choisie (valeurs réelles du moteur).
- I3 (cause 1) : perte prévue (1 - garde de `decision.keep_ball_probability`) contre perte réalisée en conduite (règle `Track.carry`, tacles compris), par tranche de gêne et par tiers.
- I4 (cause 2) : `danger.loss_cost` à l'endroit de la perte contre le coût réalisé (but et tir encaissés dans les 15 s), par tiers, gardien dans sa surface ou non, défenseurs de champ derrière le ballon (0, 1, 2 ou plus).
- Témoins : retraits de 10 m ou plus sans gêne alors qu'une passe vers l'avant valait au moins autant (`L95`) ; buts encaissés dans les 15 s après une perte en conduite ou sur un geste.

**Attribution** : contrefactuels c1 (garde de la conduite ramenée à la perte réalisée, table I3), c2 (coût de la perte remplacé par le coût réalisé, table I4), c3a (erreur de perception proportionnelle à chaque option), c3b (sans erreur), c4 (sans goût du risque), c12 et tout (c1 + c2 + c3a + c4). Part d'une cause = baisse relative d'I1 dans le tiers défensif qu'elle produit, rapportée à celle de « tout » ; intervalles à 95 % par rééchantillonnage des matchs.

**Écart de méthode au contrat de Fred (plus strict, même intention) :** au lieu d'une réplique approchée avec un générateur propre à la sonde (tolérance ± 10 %), la sonde relève l'état de tous les flux aléatoires avant chaque décision, le rétablit pour chaque rejeu, puis remet l'état d'après la vraie décision : rejeu exact, à tirages égaux d'une variante à l'autre ; la réplique sans correction doit retrouver le vrai choix à chaque décision (essai : 200 sur 200 ; test `tests/test_diagnostic_prudence_porteur.py`, empreintes inchangées). Deux passes : la première mesure les tables I3 et I4, la seconde rejoue avec elles.

**Seuils (figés avant la série) :**
- Négatif (clore en dette, `L148b` retiré) : (a) gradient déjà réel, rapport I1 déf / off ≤ 0,5 pour chaque famille, borne haute < 0,6 (remonte au propriétaire avant clôture : contredirait l'écran) ; ou (b) aucun contrefactuel ne baisse I1 déf d'au moins 20 % relatif (borne haute).
- Positif (créer `L148b`) : réplique validée ; rapport déf / off > 0,7 chez GK ou DC ; un contrefactuel (ou c12) baisse I1 déf d'au moins 30 % relatif, intervalle au-dessus de 20 % ; I1 off bouge de moins de ± 10 %. Cause dominante : 50 % ou plus de la baisse de « tout ». Si c'est la cause 3, l'hypothèse écrite est réfutée mais `L148b` s'ouvre sur la forme de l'erreur (dette D-52).
- Ambigu : baisse entre 20 et 30 %, ou intervalle à cheval sur un seuil → graines 100 à 199, puis le propriétaire tranche.

**Hypothèse actionnable (DEC-108, point 3)** : les décisions risquées près de son but viennent d'un prix de la perte qui ne grandit pas assez avec son coût (causes 1 et 2). Négatif : dette nommée dans `docs/DETTES.md`, `L148b` retiré. Positif : `L148b` créé avec la proposition soumise à Fred puis au propriétaire. Ambigu : graines 100 à 199.

**Repères réels :** non trouvés par Fred (22/12/2026) ; ordres de grandeur non sourcés : passes en arrière 15 à 25 % des passes dans l'élite, moins d'un dribble tenté par central et par 90 min, gardien qui conduit hors de sa surface rarissime. À sourcer, sinon « non trouvé ».

## Correction d'instrument (Fred, niveau 2, DEC-238 ; déclarée le 22/12/2026 à 19:30, avant le rejeu corrigé)

Première série (passes 1 et 2, graines 0 à 99) : verdict brut ambigu (rapport DC 0,694 [0,582 ; 0,835] à cheval sur 0,7), et deux biais d'instrument confirmés par Fred :
1. **c1** : la perte réalisée (`Track.carry`) s'arrête au premier lâché volontaire, compté comme conservation : mesurée sur moins de 1,5 s, elle sous-estime la perte (hausse paradoxale du risque sous c1). Correction : courbe de survie de Kaplan-Meier par case (gêne × tiers), le lâché volontaire étant une sortie d'observation ; perte réalisée = 1 - survie à 1,5 s. Contrôle : perte Kaplan-Meier au moins égale à la perte brute dans chaque case, sinon arrêt.
2. **c2** : la table en marches remplace la grille lissée (le point de perte d'une passe tombe dans une case à 0,005) ; I4 montre la grille déjà calée gardien dans sa surface. **Variante qui compte : c2 multiplicatif** (grille × réalisé / prévu de la case, même repli que la table brute) ; c2 brut et c2-témoin (tiers × gardien) sont seulement rapportés. c12 = c1 Kaplan-Meier + c2 multiplicatif ; tout = c12 + c3a + c4.

Gardien : le rapport déf / off est sans objet (aucune décision hors de son tiers) ; le critère « > 0,7 » se lit sur les DC seuls ; pour le gardien, deux lignes descriptives sans vote (I1 dans sa surface contre hors de sa surface ; I1 du gardien contre I1 des DC dans le tiers défensif). Seuils de DEC-237 inchangés. Si c2 brut et c2 multiplicatif tombent de part et d'autre d'un seuil, ce désaccord part au propriétaire avec les deux chiffres. Rejeu corrigé sur les graines 0 à 99 puis 100 à 199 (règle de l'ambigu), puis le propriétaire tranche en voyant le brut et le corrigé.

## Résultats (PC, 22/12/2026)

Fichiers : `mesures/L148a-passe1-100` et `L148a-passe2-100` (sonde d'origine), `L148a-km-passe1-100` (tables corrigées), `L148a-km-passe2-100` (graines 0 à 99), `L148a-km-passe2-g100-149` et `-g150-199` (graines 100 à 199, deux tranches de 50, intervalles combinés par variance inverse : la sonde ne garde pas le détail par match).

**Instrument :** réplique 100 % à chaque passe (175 530 décisions sur 0 à 99, 174 297 sur 100 à 199) ; empreintes identiques entre passes et au moteur nu (test) ; contrôle de la survie (Kaplan-Meier ≥ brut) tenu dans les 9 cases. Critère d'arrêt de DEC-237 et DEC-238 non atteint.

**I1, part des décisions risquées (graines 0 à 99)** : tiers défensif / médian / offensif : GK 27,5 % / – / – ; DC 23,1 / 32,3 / 33,3 % ; LAT 26,2 / 40,1 / 36,4 % ; MIL 17,9 / 29,2 / 39,1 % ; ATT 31,3 / 45,5 / 51,7 %. Rapport déf / off : DC 0,694 [0,582 ; 0,835] (100 à 199 : 0,695 [0,572 ; 0,818]) ; LAT 0,721 (0,782) ; MIL 0,457 (0,441) ; ATT 0,606 (0,583) ; GK sans objet. Gardien (descriptif) : I1 dans sa surface 22,5 % (17,8), hors de sa surface 30,0 % (32,2), 27,5 décisions par match hors de sa surface ; I1 GK / I1 DC déf 1,19 (1,15).

**I2** : une passe valait au moins l'option risquée choisie dans 29 % (GK) et 42 % (DC) des décisions risquées de leur tiers.

**I3 (cause 1)** : sous forte gêne, perte prévue / brute / Kaplan-Meier : déf 13,8 / 3,8 / 8,4 % ; méd 12,0 / 5,4 / 10,7 % ; off 9,7 / 7,3 / 11,7 %. Près de son but, la décision surestime la perte en conduite.

**I4 (cause 2)** : coût prévu (grille) contre but encaissé dans les 15 s : tiers défensif, gardien dans sa surface, 0 / 1 / 2+ défenseurs derrière : 0,080 / 0,054 / 0,030 contre 0,076 / 0,053 / 0,033 (calée) ; sans gardien dans sa surface, 0 derrière : 0,050 contre 0,129 (n 93) ; médian : facteur réalisé / prévu 0,34 ; offensif : 0,09 (la grille surestime le coût loin de son but, donc renchérit les passes vers l'avant).

**Attribution, baisse relative d'I1 déf (sonde corrigée) :**

| Variante | GK 0-99 | GK 100-199 | DC 0-99 | DC 100-199 |
|---|---|---|---|---|
| c1 (perte Kaplan-Meier) | - 55 % | - 56 % | - 36 % | - 34 % |
| **c2 multiplicatif (compte)** | **72,8 % [68,6 ; 76,5]** | **76,2 % [73,3 ; 79,0]** | **47,2 % [43,3 ; 51,0]** | **47,4 % [43,9 ; 51,0]** |
| c2 brut | 68,0 % | 72,4 % | 67,5 % | 64,2 % |
| c2 témoin | 54,5 % | 58,5 % | 72,8 % | 71,6 % |
| c3a | 6,2 % | 5,3 % | 5,8 % | 8,5 % |
| c4 | 1,1 % | – | 0,1 % | – |
| c12 | 37,4 % | 45,2 % | 6,2 % | 4,9 % |
| tout (c1 + c2 + c3a + c4) | 43,0 % | – | 7,1 % [3,3 ; 10,7] | – |

Les causes ne s'additionnent pas : c1 annule c2 chez les DC ; la « part » d'une cause rapportée à « tout » (contrat) dégénère (c2 / tout = 665 % pour les DC) et le critère « cause dominante ≥ 50 % de tout » est sans contenu pour eux.

I1 off des DC sous c2 multiplicatif : + 2,5 % [- 5,6 ; 10,1] (0 à 99), + 7,1 % [- 0,1 ; 14,2] (100 à 199).

**Témoins** : passes reculant de 10 m ou plus 27,5 % des passes ; retraits à contre-sens (définition du `L95`) 0,2 % : la définition ne capte pas ce que le propriétaire voit à l'écran ; buts encaissés dans les 15 s après une perte en conduite ou sur un geste : GK 15, DC 8 (0 à 99) ; GK 4, DC 0 (100 à 199 ; rectifié le 22/12/2026 au `L148b` : 3 puis 1 par tranche de 50, « GK 1 » ne citait que la seconde). Rectificatif sur I4, même date : gardien sorti, aucun défenseur derrière, 7 buts sur 110 pertes sur les graines 100 à 199, soit un facteur groupé d'environ 1,9 [1,2 ; 2,8] et non 2,6.

**Lecture des seuils** : négatif non atteint ((a) et (b) faux). Positif : baisse ≥ 30 % tenue chez GK et DC sur c2 multiplicatif et c2 brut (pas de désaccord de part et d'autre d'un seuil), mais rapport DC > 0,7 non tenu (intervalle à cheval) et I1 off des DC dont l'intervalle dépasse + 10 % sur 100 à 199 : **ambigu après les graines 100 à 199**. Hypothèse écrite (causes 1 et 2) : cause 1 réfutée (en sens inverse) ; causes 3 et 4 marginales ; cause 2 **établie seulement pour le gardien sorti sans personne derrière** (coût réel 0,129 contre 0,050, n 93, environ un cas par match). Lecture corrigée après la réserve A1 de l'expert (acceptée par le propriétaire le 22/12/2026 : « J'accepte ») : sous c2 multiplicatif, la perte d'une conduite dans le tiers défensif garde son prix (facteur 0,96 à 1,10) ; la baisse de 47 % des DC vient surtout des passes rendues bon marché (point de perte à mi-chemin, facteur 0,34 au milieu, 0,09 en attaque), et c2 témoin (sans les défenseurs derrière) baisse davantage (72,8 %) : la dimension « défenseurs derrière » ne porte pas l'effet. Le « coût plus faible loin de son but » n'est pas établi : horizon de 15 s du coût réalisé contre la suite de l'action entière pour la grille xT. La part de c2 portée par le tiers défensif et par le gardien sorti n'est pas isolée : première mesure du `L148b`, avant le code.

**Décision du propriétaire (22/12/2026, DEC-239)** : « Ouvre le L148b comme le recommande Fred » : `L148b` ouvert sur la cause 2 (coût de la perte tiré de l'état du jeu : gardien sorti, défenseurs derrière le ballon), partout, sans règle de zone ni de poste ; c1 en dette D-69 ; retraits en témoins.

**Repères réels** : non trouvés (Fred, 22/12/2026).

**Tests** : 4 tests ajoutés (`tests/test_diagnostic_prudence_porteur.py` : tiers et tranches, contexte d'une perte, Kaplan-Meier, sonde sans effet sur le match et réplique exacte) ; suite complète 4 607 passés, 5 ignorés (PC, 22/12/2026, en parallèle à 18 processus, 6 min 05 ; `mesures/L148a-suite.txt`). Mesure seule : aucun fichier de `v2engine/` dans le diff.

## Réserves de l'expert
- A1 (FOND) : la lecture « cause 2 confirmée » et l'ampleur citée ne mesurent pas le levier du `L148b` ; acceptée par le propriétaire le 22/12/2026 (« J'accepte ») : conclusion reformulée ci-dessus, `L148b` corrigé (cause mesurée, mesure des variantes « c2 déf seul » et « c2 gardien sorti seul » sur sa base avant le code, retour au propriétaire sous 20 %).
- A2 (FOND) : aucun calcul de puissance déclaré avant la série (DEC-148) ; avec 4,8 décisions de DC par match dans le tiers offensif, le critère « rapport > 0,7 » était indécidable à 100 comme à 200 matchs ; acceptée par le propriétaire le 22/12/2026 (« J'accepte ») : le contrat du `L148b` déclare la puissance de chaque critère et lit le gradient des DC sur déf / méd.
- A3 (facultatif) : assertion sur le nombre d'arguments positionnels de la sonde ; non appliquée (la réplique à 100 % garde le cas).

## Décisions de Fred
- DEC-237 (niveau 2) : contrat de mesure ; seuils validés par le propriétaire.
- DEC-238 (niveau 2) : correction d'instrument (Kaplan-Meier, c2 multiplicatif, gardien sans vote), déclarée avant le rejeu corrigé.
- DEC-239 (niveau 3) : recommandation d'ouvrir `L148b`, tranchée par le propriétaire.

## Estimation

Annoncée au lancement : analyse 30 min, sonde 45 min, rapport 30 min, clôture allégée 40 min, total 2 h 25, confiance moyenne. Révisée avant la sonde (rejeu exact, deux passes) : 3 h 15. Temps machine à part : deux séries de 100 matchs (environ 10 min chacune, PC).

**Réel :** environ 3 h 30 de travail effectif (contrat et deux consultations de Fred, sonde puis correction d'instrument, analyse, rapport), contre 2 h 25 annoncées puis 3 h 15 révisées : + 45 % sur l'estimation initiale, + 8 % sur la révisée. Cause de l'écart : le rejeu exact (relevé des flux) et la correction d'instrument (Kaplan-Meier, c2 multiplicatif) après la première série, non prévus. Temps machine réel : 2 h 35 hors suite (18 + 47 + 18 + 59 + 26 + 26 min), contre 20 min prévues : rejeu de 9 variantes par décision et graines 100 à 199 (verdict ambigu).

## Comments
- 22/12/2026, Claude : créé au lancement du `L148` (DEC-142) ; contrat de Fred validé par le propriétaire.
