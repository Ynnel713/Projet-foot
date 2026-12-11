Ticket : v2-realisme/L121b
Empreinte : 1772987c7a41b83320073542f6d8b7cbf0736fa27fe3c0c51b6e4babdac869e2
Verdict : APPROVED_WITH_RESERVATIONS
Résumé : la porte A a été jouée selon le contrat écrit avant les séries (25 tests, Holm, exceptions, rejeu des graines 100 à 199) et le tableau comme le rejeu correspondent aux sorties ; deux réserves : la hausse de course rapide des DC (environ + 3,9 % sur 200 matchs) est réelle et n'est couverte par aucune réserve nommée, et la ligne Teamwork / Work Rate n'a pas été mesurée.

## Identification
- Périmètre : ticket de mesure seule (clôture allégée). Le diff ne touche aucun fichier de `v2engine/`. Il ajoute `.scratch/v2-realisme/mesures/L121b-rejeu.py` (lecture de JSON, tests appariés par `scripts.porte`) et 4 lignes de trace dans `docs/agents/portes.md`.
- J'ai lu le contrat de la porte A dans `C:\simulafoot\docs\agents\portes.md` (lignes 16 à 61), la section « Résultat » du ticket `C:\simulafoot\.scratch\v2-realisme\issues\L121b-porte-a-jouee.md`, `C:\simulafoot\scripts\porte.py` (`values`, `paired`, `holm`) et les fichiers suivants de `C:\simulafoot\.scratch\v2-realisme\mesures\` : `L121b-porte-a.log`, `L121b-rejeu-g100-199.log`, `L121b-cand-ligne-100.log`, `L105-apres-100.log` (dimensions du bloc). J'ai aussi relu `L117-marge-du-titulaire-sans-constante-de-temps.md` pour vérifier l'affirmation sur les DC.
- Tests : aucune suite rejouée, ce qui est acceptable puisque le code est inchangé depuis `c217dec` (4 426 passés, 5 ignorés, PC).

## Analyse du réalisme
- Ce que le thème A apporte, mesuré : moins d'arrêts en défense replacement (− 30 %) et en « tenir sa place » (− 53 %), moins de cibles qui sautent à 10 m/s ou plus (− 18 %), moins de changements de rôle (− 3,7 %), couverture du presseur + 1,1 %. Rien ne bouge de façon significative sur la structure du bloc (compacité, distances entre lignes, coulissement). Le bloc gagne en stabilité de décision sans perdre sa forme.
- Dimensions du bloc (32,8 x 39,2 m sans ballon, 34,5 x 44,4 m avec) : dans le repère réel 31-46 x 35-48 m. La largeur sans ballon est proche du bas de la fourchette, ce qui était déjà connu.
- Ce qui reste ouvert : le coulissement est vert, mais cela veut seulement dire qu'il ne se dégrade pas (0,25 contre 0,39 pour la place). Les sauts francs de la ligne restent à 14,5 par minute (dette connue). Les figés restent au niveau accepté au `L119d`. Les arrêts en défense replacement sont à 6,01 pour un plafond surveillé de 6,0. Le ticket rapporte honnêtement tous ces points.
- La charge des DC monte de façon durable avec le thème A (voir A1). Physiologiquement c'est modeste (environ 15 m de plus par joueur au-dessus de 19,8 km/h), mais un défenseur central qui court plus vite dans un bloc plus stable doit avoir une explication footballistique, et cette explication n'a pas été établie.

## Vérifications
- **Tableau** (fait observé) : chaque ligne du ticket correspond à `L121b-porte-a.log`. On y trouve 25 tests et 2 lignes « info ». Les exceptions sont appliquées comme le contrat le prévoit : figés contre le `L119d`, MDC et MC contre le `L117`. Les verdicts suivent la règle commune.
  - Hors-jeu − 7,4 %, buts en transition − 5,0 % et buts sur second ballon + 0,05 sont hors de la bande ou au seuil, mais non significatifs : ils sont donc verts, conformément à la règle.
  - DC + 5,8 % (p = 1,07e-4, significatif après Holm, hors de la bande) : rouge, correctement classé.
- **Rejeu** : le script lu produit exactement le log fourni. Les tests appariés sont faits à 95 % sans correction, ce qui est l'option la plus sévère pour « confirmer ». Les cinq écarts du `L105` suivent la règle déclarée (vert si non significatif ou de sens opposé) :
  - face-à-face du gardien : + 1,49 ± 2,3, p = 0,20 ;
  - repli, hauteur du bloc après la 90e et passes longues du gardien : non significatifs (p de 0,10 à 0,31) ;
  - contrôles ratés Stamina 0-40 : p = 0,33, sur seulement 10 matchs.

  Note : pour le repli et la hauteur du bloc, le ticket écrit « sens opposé » ; c'est exact par rapport aux écarts du `L105` sur les graines 0 à 99, mais l'argument décisif reste p non significatif.
- **Calcul des DC sur 200 matchs** (mon calcul) :
  - Écart moyen : (22,52 + 8,29) / 2 = 15,4 m. Référence : (387,5 + 392,7) / 2 = 390,1 m. Soit + 3,95 %, ce qui confirme l'« environ + 3,9 % » du ticket.
  - Erreur type : graines 0 à 99, ±11 / 1,96 ≈ 5,6 ; graines 100 à 199, ±12 / 1,96 ≈ 6,1 ; combinée sqrt(5,6² + 6,1²) / 2 ≈ 4,1.
  - Donc z ≈ 3,7 (p ≈ 2e-4) et intervalle à 95 % ≈ [+ 1,9 % ; + 6,0 %].

  La hausse est significative. Son estimation reste dans la bande, mais l'intervalle la dépasse. Selon la règle (rouge = significatif et hors de la bande), la ligne est verte sur 200 matchs.
- **Origine de la hausse** : le `L117` mesurait déjà DC ≈ + 3,9 % sur 200 matchs (`L117-...md:84`), ce qui confirme l'affirmation du ticket. Sur 100 à 199, `16bdc2d` est à + 5,3 % contre `main` (413,5 / 392,7), et le `L105` réduit cet écart (− 3,0 %, p = 0,017). Le `L105` n'est donc pas en cause.
- **Lecture seule** : les sauts francs, 9,41 + 3,44 + 1,08 + 0,54 = 14,47 par minute, correspondent au log. Les retournements en profondeur sont à 6,343 contre 6,348 avant le `L120` : pas de régression, mais ce chiffre n'apparaît pas dans le ticket. Les dimensions du bloc correspondent à `L105-apres-100.log:1809-1813`.
- **Limites** : je n'ai pas pu vérifier que les traces et le suivi du candidat viennent bien de `eeded09`. Je me fie à la trace de `portes.md` (worktree). Les sous-groupes de 10 et 11 matchs ont trop peu de puissance pour conclure dans un sens ou dans l'autre.

## Anomalies
- **A1 [RÉSERVE]** — Course rapide des DC : hausse réelle d'environ + 3,9 % sur 200 matchs (p ≈ 2e-4, intervalle supérieur ≈ + 6 %). Elle est créée par la chaîne `L117`-`L119` et ne figure dans aucune réserve nommée : celle du `L117` ne cite que MDC et MC.
  - Pourquoi ce n'est pas bloquant : la ligne est verte selon la règle sur 200 matchs, le rejeu ne la confirme pas hors de la bande, et le contrat laisse la décision au propriétaire.
  - Condition : le propriétaire, en tranchant, accepte explicitement cette hausse comme dette, au même titre que MDC et MC, et la porte D (`L124`) la surveille dans la bande à partir de la base `eeded09`. Si elle n'est pas acceptée, un diagnostic ciblé de la source (quelles situations de DC passent au-dessus de 19,8 km/h) est préférable à un réglage.
- **A2 [RÉSERVE]** — La lecture seule « Teamwork contre Work Rate » (réserve A2 du `L119`), inscrite au contrat, n'a pas été mesurée (`L121b...md:58`).
  - Pourquoi ce n'est pas bloquant : c'est une ligne sans verdict et le rapport le dit clairement.
  - Condition : le propriétaire décide s'il ouvre un ticket dédié (séries par profil d'attribut). Sinon, une leçon doit noter qu'elle est reportée, pour qu'elle ne disparaisse pas.
- **A3 [FACULTATIF]** — `docs/agents/portes.md:57` garde « traces et suivi : `L121b-*` (à jouer) » juste au-dessus de la ligne qui les cite (ligne 58). Il suffit de supprimer cette mention obsolète.
- **A4 [FACULTATIF]** — Les retournements en profondeur de la dernière ligne (6,34 contre 6,35, inscrits en lecture seule au contrat) ne sont pas rapportés dans le ticket. Il faut ajouter le chiffre.
- **A5 [FACULTATIF]** — Les arrêts en défense replacement sont à 6,01 pour un plafond surveillé de 6,0. Le ticket indique 5,99 au `L119`, alors que le contrat indique 5,98. C'est sans conséquence, mais la référence doit être harmonisée et la valeur surveillée à la porte D.

## Recommandation finale
L'exécution de la porte respecte le contrat : seuils écrits avant les séries, Holm, exceptions, rejeu dans l'ordre de priorité, face-à-face d'abord. Les chiffres sont cohérents avec les sorties et aucun code moteur n'est touché. Le verdict proposé (« porte A verte après rejeu ») est défendable. Il reste une décision du propriétaire : ni le contrat ni le ticket ne définissent ce qu'est une « confirmation » au rejeu. Avant la fusion du thème A :
1. accepter A1 nommément, avec le chiffre de 200 matchs et son intervalle ;
2. trancher A2 (ticket dédié ou report écrit).

A3 et A4 sont des corrections de texte à faire lors du prochain passage. Points à surveiller à la porte D : la charge des DC, les arrêts en défense replacement au plafond, les figés des DC (3,42, + 9 %, non significatif) et le coulissement, qui n'est toujours pas réglé.
