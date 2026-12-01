# 44: Diagnostic des pertes près de son but : risque du porteur, solutions offertes, jeu long

**Chantier :** `v2-realisme` (demande du propriétaire du 01/12/2026, après le `43i` : « les défenseurs (et le gardien aussi) ont un côté kamikaze avec le ballon, des relances très dangereuses, des dribbles tentés qui peuvent coûter extrêmement cher » ; « vérifie également les mouvements des joueurs (exemple latéraux ou milieux) qui doivent chercher à se déplacer de manière à offrir des solutions au porteur de balle » ; « étudie aussi la possibilité de jouer long si pas de solution courte safe »). **Priorité :** P1. **Catégorie :** mesure.

**Constat vérifié (01/12/2026, PC) :**
- Le moteur marque environ 5,4 buts par match (repère réel environ 2,7).
- Origine des buts sur 100 matchs (`43i`, `.scratch/v2-realisme/mesures/43i-origine-buts-apres.txt`) : 1,36 but par match suit, dans les 15 s, une passe au pied interceptée de l'équipe qui encaisse ; 0,49 une relance longue interceptée ; 0,17 une sortie de but interceptée. Le `43i` a ajouté + 0,35 but par match sur passe au pied interceptée (réserve A1 acceptée par le propriétaire, à suivre ici).
- Aucun ticket ouvert ne traite la prise de risque du porteur près de son but. Tickets proches, à faire : `v2-realisme/25a` (espaces candidats lus dans le jeu), `25c` (soutien en angle), `25d` (décrochage), `25i` (dédoublement du latéral), `25h` (validation du jeu sans ballon), `v2-collectif/27` (pressing et solutions de passe), `v2-collectif/15c` (jeu long des défenseurs en match), `15e` (choix court ou long des remises du gardien), `15d` (renversement du jeu). Déjà livré : `v2-collectif/15a` (court ou long selon le pressing, depuis la zone de construction), `v2-realisme/04a` à `04c` (risque de conduite).

**What to build :** relevé en lecture seule, sur 100 matchs (graines d'audit, PC), à chaque perte du porteur dans son tiers défensif (défenseurs, milieux défensifs, gardien) :
1. **Le risque pris :** type de perte (passe au sol interceptée, relance longue interceptée, dribble ou conduite perdue, contrôle raté), poste du porteur, zone, pression au moment de la décision, valeur de l'option choisie et chance de réussite annoncée contre l'issue réelle (calibration près de son but), but encaissé dans les 15 s.
2. **Les solutions offertes :** au moment de la décision, nombre de coéquipiers à qui une passe courte était sûre (seuil de réussite à proposer), leur poste (latéraux, milieux, centraux, gardien) et leur position par rapport au porteur (devant, à hauteur, derrière, en angle) ; part des pertes sans aucune solution sûre.
3. **Le jeu long :** part des pertes où une passe longue (relance longue, `v2-collectif/15a`) était possible et mieux valorisée que l'option choisie, ou ignorée ; part où aucune solution courte sûre n'existait et le porteur n'a pas joué long.
4. Repères réels sourcés ou « non trouvé » : pertes dans son tiers défensif par match, buts après une récupération haute, dribbles des défenseurs centraux.
5. Conclusion chiffrée : part de chaque cause dans les buts encaissés après une perte près de son but, et ordre de priorité proposé au propriétaire parmi les tickets existants (`25c`, `25d`, `25a`, `25i`, `15c`, `15e`, `27`) ou un ticket nouveau (prudence du porteur près de son but), sans réglage ici.

**Attributs :** aucun (mesure).

**Blocked by :** rien (`43i` livré). **Bloque :** rien. **À articuler avec :** les tickets listés au constat.

**Status:** à faire (seuils de mesure à proposer avant le code)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code (décision du porteur, passes, conduite, relance longue) | 30 min |
| Développement (relevé) | 45 min |
| Tests unitaires du relevé | 20 min |
| Intégration et vérifications (repères réels, rapport, priorités) | 35 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Hypothèses : relevé branché sur la décision du porteur et la trace, sans changer le moteur ; seuils de mesure (passe « sûre », tiers défensif) proposés au propriétaire avant le code. Temps machine, non compté : relevé de 100 matchs (environ 10 min), suite complète (environ 2 min), PC. Au-dessus du seuil indicatif de 2 h : découpage possible en `44a` (risque pris et calibration) et `44b` (solutions offertes et jeu long), à décider au lancement.

## Acceptance criteria

- [ ] Seuils de mesure validés par le propriétaire avant le code
- [ ] Moteur inchangé (mêmes empreintes avec et sans relevé)
- [ ] Relevé de 100 matchs (PC) : pertes dans son tiers par type, poste et zone ; buts encaissés dans les 15 s ; solutions sûres disponibles et qui les offre ; passe longue possible ou non
- [ ] Repères réels sourcés ou « non trouvé »
- [ ] Rapport : part de chaque cause, ordre de priorité des tickets de correction proposé au propriétaire
- [ ] Suite complète au compte attendu ; durée réelle relevée

## Comments
