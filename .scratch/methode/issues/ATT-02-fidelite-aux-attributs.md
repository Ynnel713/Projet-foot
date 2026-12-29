# ATT-02: Fidélité aux attributs, lecture unique entre 60 et 85

**Status:** en cours (25/12/2026), cinq sous-lots (DEC-278, DEC-282) : `ATT-02a` défense (**livré** le 25/12/2026), `ATT-02b` gardien (**livré** le 25/12/2026, Throwing suspendu, D-94), `ATT-02e` Throwing seul (**livré** le 25/12/2026, suspension levée de justesse, D-97), `ATT-02c` attaque et physique (**déplacé au début de la phase 4**, DEC-280 ; découpé, DEC-328 : `ATT-02c1` gestes rejoués, 29/12/2026, cinq attributs visibles sur neuf ; `ATT-02c2` choix, courses et endurance en match, 29/12/2026, trois visibles sur onze ; **`ATT-02c` clos**), `ATT-02d` D-85 (**livré** le 25/12/2026, aucune ligne ne tombe) ; section « Outillage et méthode ».

**What to build :** un seul tableau pour les 35 attributs branchés (34 au 24/12/2026 ; Heading, branché au `L55a`, ajouté à la liste de la porte 4 par DEC-278) : attribut, effet visible à l'écran, mesure entre 60 et 85, cause, lot correcteur. Il réunit les dettes D-25 (18 attributs jamais mesurés), D-27 (8 attributs sans effet établi) et D-28 (4 attributs peu visibles entre 60 et 85). Aucun code moteur.

**Classification :** mesure seule. **Critère d'arrêt :** un attribut dont la cause reste inconnue après sa mesure : retour au propriétaire ; pas de série supplémentaire sans son accord.

## Contrat (repris et complété au lancement, avant toute série ; les règles chiffrées en vigueur sont celles de DEC-278)

- **Cause**, une seule par attribut : mesure absente ; trop peu de matchs ; saturation (la note ne change plus rien au-delà d'un niveau) ; mauvais branchement (l'attribut n'agit pas là où il devrait).
- **Classement** : règle d'ATT-01b (visible : intervalle à 95 % de l'écart apparié hors de 0 dans le bon sens et écart d'au moins 15 % ; « effet établi » : intervalle hors de 0 dans le bon sens).
- **Listes proposées, à confirmer par le propriétaire avant la première série** (réserve A4 de l'expert) :
  - porte 3, défense : Tackling, Marking, Positioning, Anticipation, Work Rate, Teamwork (plus haut : mieux) ; Aggression (tendance) ;
  - porte 3, gardien : Reflexes, One on Ones, Handling, Kicking, Throwing (plus haut : mieux) ; Rushing Out, Eccentricity (tendances) ;
  - porte 4, attaque et physique : tous les autres.
- **Sens** : une tendance change ce que fait le joueur, elle ne le rend pas meilleur ; elle demande un effet visible, sans « bon sens » (« Effet visible suffit (Recommandé) », propriétaire, 24/12/2026).
- **« Trop peu de matchs »** n'est pas un rouge d'office : scène fixe ou rejeu sur les graines 100 à 199, puis propriétaire (« Remesurer, puis tu tranches (Recommandé) », 24/12/2026) ; une absence d'effet démontrée reste rouge ; « démontrée » se définit par un chiffre au lancement, avant la série (proposition de l'expert : l'intervalle à 95 % exclut l'écart que la série devait pouvoir détecter). Raison : avec 12 attributs réellement actifs, chacun détecté 8 fois sur 10, tous passeraient ensemble dans 7 % des cas seulement. La puissance visée par attribut est donc écrite au lancement.
- **Puissance** calculée par attribut avant la série ; gestes rares (gardien) en scènes fixes si le match ne suffit pas.
- **Lots correcteurs déjà nommés** : First Touch `L27` ; Long Shots `L32` ; Vision et Decisions `L157`.
- **À nommer, sinon `ATT-02` est refusé** : Passing (aucun porteur avant la calibration, `L77` étant reporté) ; Marking et Positioning des défenseurs. Un sous-lot de porte ne porte pas de dette (DEC-140) ; chaque porteur écrit l'attribut et l'effet visible qu'il change.
- **Hypothèse actionnable (DEC-108)** : cause « branchement » ou « saturation » : correction inscrite au lot correcteur ; « trop peu de matchs » : série dimensionnée ou scène fixe ; « mesure absente » : métrique écrite ici ; cause commune à plusieurs attributs : un seul lot correcteur proposé au propriétaire.

- **Dettes à lire du `L54c`** (25/12/2026, DEC-277) : **D-90**, lecture du jeu : Anticipation et Positioning chacun seul ; coupes des joueurs présents dans `ball.readers` séparées des autres, ce partage chiffré au lancement ; D-86 non exclue. **D-91**, latéral défensif : Marking et Passing des latéraux. À surveiller : Positioning rapproche le défenseur de sa place demandée, pas de l'adversaire dans l'axe ; tant que D-86 à D-88 sont ouvertes, mieux tenir une place mal choisie peut ne rien apporter à l'écran.

**Sert à :** la porte 3 (`L106`, défense et gardien) et la porte 4 (`L144`, attaque), qui rejouent ce tableau comme critère bloquant.

**Blocked by :** porte 2 verte (`L54a`). **Bloque :** la phase 3, pour `ATT-02a`, `ATT-02b`, `ATT-02d` et Throwing (D-94, tranché par l'`ATT-02e`) ; la phase 4, pour `ATT-02c` (DEC-280).

## Estimation

6 à 8 h (métriques des 18 attributs, estimation de Fred reprise de D-25), environ 7 h avec le tableau et la clôture ; au-delà de 4 h : découpage au lancement (défense et gardien d'abord, attaque ensuite). Confiance : faible. Temps machine : environ 10 min par attribut à 18 processus, soit environ 4 h, en tranches de moins d'une heure.

## Acceptance criteria

- [ ] Les 35 attributs classés, avec une cause unique pour chaque attribut non visible
- [ ] Un lot correcteur et un effet visible écrits pour chacun ; Passing, Marking et Positioning compris
- [ ] Sondes validées (DEC-185) et relues par le contrôleur de sonde (DEC-260) avant chaque série
- [ ] D-25, D-27 et D-28 mises à jour dans `docs/DETTES.md`
- [ ] D-90 et D-91 : cause et lot correcteur nommés, partage des coupes lues et non lues chiffré
- [x] D-85 : lignes de la table « Paires déclarées » employées seulement par des sondes sans conclusion comptées ; sonde corrigée (test seul), cas négatifs conservés

## Comments

- 24/12/2026, Claude : créé (DEC-257).
- 24/12/2026, Claude : dette D-85 ajoutée (sonde du contrôle « attribut 99 contre 11 », DEC-266) ; à prévoir en sous-lot au découpage, estimation à compléter au lancement.
- 25/12/2026, Claude : lancé ; découpage et contrat de Fred (DEC-278), appliqués sous la délégation du propriétaire du même jour ; fiche `ATT-02a` créée. Estimation : 02a 1 h 45, 02b 1 h 45, 02c 2 h 30, 02d 1 h, soit 7 h.
- 25/12/2026, Claude : `ATT-02a` lue : cinq attributs visibles, Anticipation et Work Rate établis mais peu visibles ; Marking et Positioning ont un porteur ; D-92 et D-93 créées ; D-90 : décision du propriétaire, reprise en phase 4 (`L27`).
- 25/12/2026, Claude : `ATT-02b` lue : quatre attributs visibles, Reflexes établi juste sous le seuil (D-95), Kicking non tranché en match (D-96), Throwing suspendu (D-94), décision reportée par le propriétaire : « Gardons cela pour plus tard » (25/12/2026, à la question : « Veux-tu que je rejoue 216 matchs où seul Throwing change ? ») ; à lui reposer avant l'ouverture de la phase 3.
- 25/12/2026, Claude : `ATT-02c` déplacé au début de la phase 4, décision du propriétaire : « Oui, déplace-le » (25/12/2026, à la question : « Veux-tu que je déplace `ATT-02c` au début de la phase 4 et que la phase 3 puisse s'ouvrir sans lui ? ») (DEC-280) ; la phase 3 peut s'ouvrir sans lui.
- 25/12/2026, Claude : `ATT-02d` lue : 16 cas sans conclusion sur 2 792, 0 ligne sur 15 tenue seulement par eux ; sonde corrigée, D-85 soldée (DEC-281). Avant la phase 3, il ne reste que la réponse du propriétaire sur Throwing (D-94).
- 25/12/2026, Claude : `ATT-02e`, lancé par le propriétaire (« Oui, rejoue ») : Throwing seul, 216 matchs, relances gardées − 1,6 % [− 4,3 ; + 1,1] ; suspension levée par la règle de DEC-279, D-94 soldée, D-97 ouverte (DEC-282). `ATT-02a`, `ATT-02b`, `ATT-02d` et Throwing réglés : rien de ce chantier ne bloque plus la phase 3.
