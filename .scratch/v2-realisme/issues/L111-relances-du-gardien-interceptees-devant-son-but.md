# L111: Relances du gardien interceptées devant son but

**Origine :** diagnostic `L110` (09/12/2026, 100 matchs par état, PC, sonde `scripts/sonde_transitions.py`). Cause principale des buts « en transition » : les ballons perdus devant son propre but, et d'abord les **passes du gardien interceptées** : 3,8 par match, dont **11,7 % finissent en but**, en 2 s environ (0,44 but par match, environ 7 % de tous les buts). C'était déjà le cas avant le `L108a` (3,3 par match, 10,5 % en but). Toutes pertes du gardien confondues : 5,9 par match, 28 % suivies d'un tir en 15 s, 9,3 % d'un but. Repère Opta (ticket `57e`) : 0,3 but par match après toutes les récupérations hautes réunies (0,6 au plus large) ; le moteur en fait 1,53.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :** `L94` (livré) a rendu le gardien prudent balle au pied hors de sa surface (conduites hors de sa surface 9,8 → 0,7 par match) ; `15a` (court ou long selon le pressing) et `15e1` (remise du gardien jugée comme en jeu) règlent le choix de la relance ; `L43b` (livré) donne le dégagement au pied aux seuls joueurs de champ ; `L102` (à faire) traite le gardien hors de sa surface qui attend le contact.

**What to build :**

1. **Diagnostic d'abord (moteur inchangé)** : pour chaque passe du gardien interceptée, la passe choisie (longueur, receveur, chance de réussite évaluée au départ), la pression sur le gardien et sur le receveur, ce que le gardien aurait pu jouer d'autre (passe longue, dégagement, garder le ballon en main), dans sa surface ou non, en jeu ou sur une remise (sortie de but). Comparer la chance évaluée à la réussite réelle (étalonnage) : la passe est-elle mal jugée, mal exécutée ou choisie sans autre option ?
2. **Correction ciblée, proposée au propriétaire après le diagnostic** : par exemple une chance de réussite qui lit le presseur qui ferme la ligne, une relance longue ou un dégagement quand aucune passe courte n'est sûre (option à ouvrir au gardien, en lien avec le `L102`), ou une réception mieux préparée par les défenseurs. Aucune constante sans accord.
3. **Banc** : buts en transition comptés par famille (second ballon à moins de 20 m, récupération haute 20-40 m, contre à 40 m ou plus) et pertes du gardien suivies d'un but, pour suivre ce ticket et les suivants.

**Attributs :** Passing, Kicking, Decisions, Composure du gardien ; Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** `L110`.

**Lien :** `L102`, `L97` (pertes des défenseurs centraux devant leur but : 0,43 but par match), `15a`, `15e1`, `L94`.

**Status:** retiré (09/12/2026) : diagnostic fait (sonde `scripts/sonde_relances_gardien.py`), correction A essayée, mesurée et retirée sur décision du propriétaire (« Retirer, passer au L105 ») ; suite au `L98` puis au `L105`

## Estimation

| Étape | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (sonde et lecture des cas) | 1 h |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 45 min |
| **Total** | **3 h 30** |

Confiance : faible (la correction dépend du diagnostic). Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 15 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : passes du gardien interceptées par contexte, chance évaluée contre réussite, options disponibles ; repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : gardien avec le ballon dans sa surface, presseur qui ferme la passe courte : il ne joue pas la passe interceptable
- [ ] En match (100 matchs, PC) : buts après une passe du gardien interceptée nettement en baisse (0,44 par match aujourd'hui) ; buts en transition et part dans les repères ou écart expliqué ; buts dans le bruit ou écart expliqué
- [ ] Banc : buts en transition par famille
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

**09/12/2026, diagnostic (sonde `scripts/sonde_relances_gardien.py`, moteur inchangé, empreinte identique avec et sans sonde, 100 matchs, PC, état `5e83a68`) :** relevé `mesures/L111-relances-100.json`, `.log`.

- **Volumes réalistes.** 45,6 passes de gardien par match (22,8 par gardien) ; 75 % gardées. Au sol : 28,8 par match, 92 % gardées en jeu, 93 % sur remise en jeu. En l'air : 16,8 par match, 38 % gardées en jeu, 51 % sur remise en jeu.
- **La réussite des passes courtes est bien évaluée.** Au sol en jeu : 0,900 évaluée au départ, 0,920 réelle (écart − 0,020 [− 0,031 ; − 0,008]) ; par tranche, 0,61 → 0,64, 0,76 → 0,78, 0,91 → 0,94, 0,98 → 0,97. Ce n'est pas un défaut de jugement de la passe.
- **Ce qui coûte : le prix d'une perte.** Passes perdues au sol : 2,2 par match, **16 % suivies d'un but adverse en 15 s** (0,36 but par match), que le gardien soit dans sa surface ou non (0,160 et 0,162). La décision compte cette perte au milieu de la passe, sur la grille de danger (`danger.loss_cost`) : 0,04 à 0,07 à 15-20 m de son but. Le moteur la paie donc trois à quatre fois plus qu'il ne la compte : le gardien accepte des passes à 10-25 % de risque. Passes au sol évaluées sous 0,85 : 4,7 par match, 0,25 but par match à elles seules.
- **Lignes de passe occupées.** 71 % des passes au sol partent avec un adversaire à 3 m ou moins de la ligne ; 68 % avec un adversaire à 3 m ou moins du gardien. Le pressing ferme bien les lignes ; le gardien joue quand même.
- **Relances en l'air.** 8,2 perdues par match, 3,7 % suivies d'un but (0,30 but par match) : perdues vers 50 m de son but, c'est le terrain des contres (`L105`).
- **Buts après une passe du gardien perdue : 0,66 par match** [0,50 ; 0,82]. Repère réel : les gardiens les plus fautifs de Premier League font 5 ou 6 erreurs menant à un but par saison (Opta, saison record 6) ; l'ordre de grandeur d'une équipe est bien en dessous de 0,1 par match. Dans les 66 buts : meilleure option prise 52 % (Decisions), relance longue envisagée 68 %.

**09/12/2026, essai du choix A (propriétaire : « A : perte devant le but ») :** `decision.pass_loss_point`, la perte d'une passe au sol du gardien dans ses 35 m se compte devant son but (règle du `L94` étendue). Tests de scène verts (passe courte à 0,89 sous pressing : 97 % → 0 % ; passe sûre à 0,97 : toujours jouée). Mesures, 100 matchs, PC, mêmes graines : banc `mesures/L111-apres-100.json` contre `mesures/L08a-2-apres-100.json` (même moteur que la base), comparaison `mesures/L111-comparaison.log` ; sonde `mesures/L111-relances-apres-100.json` contre `mesures/L111-relances-100.json`.

- **L'effet visé est atteint** : passes du gardien au sol 28,8 → 19,4 par match, perdues 2,2 → 0,9, buts qui suivent 0,36 → 0,16 par match.
- **Mais les relances longues explosent** : en l'air en jeu 6,1 → 16,0 par match (banc : relances longues + 9,6 par match, significatif), perdues 3,5 → 9,2, et **les buts qui suivent une relance longue perdue passent de 0,20 à 0,90 par match** (10 % de ces pertes, vers 46 m de son but, finissent en but en 15 s).
- **Bilan : buts après une passe du gardien perdue 0,66 → 1,11 par match** ; buts + 0,18 ± 0,72, buts en transition + 0,28 ± 0,35 (dans le bruit, dans le mauvais sens) ; possession − 0,6 s, pertes de balle + 5,9 par match (significatifs). Critère « buts après une passe du gardien perdue nettement en baisse » **non tenu**.
- **Lecture.** Le défaut n'est pas propre à la passe courte : toute perte coûte au moteur bien plus que la grille de danger ne le dit. Un long ballon perdu à 46 m de son but (grille : 0,016) finit en but 6 à 10 % du temps. Corriger le prix d'une seule option déplace le risque vers l'option voisine, encore plus mal payée. La cause est la défense après la perte (`L105`, `L98`), comme pour les contres du `L110`.

**09/12/2026, décision du propriétaire :** « Retirer, passer au L105 ». Code du choix A retiré (`decision.py` rendu identique à la base, test de scène supprimé). Reste du ticket : la sonde des passes du gardien, versée au dépôt avec le lot suivant. Durée : environ 2 h 20 de travail effectif (diagnostic 1 h 05, essai A 45 min, mesures et documentation 30 min) pour 3 h 30 estimées, ticket arrêté avant la clôture. Temps machine : sonde avant, banc après, sonde après (15, 19, 15 min). Le `L105` est bloqué par le `L98` (ordre impératif) et le `L70` : ordre à confirmer par le propriétaire.
