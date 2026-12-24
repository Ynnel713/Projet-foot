# Reprise du ticket `v2-realisme/L186` (prompt pour une nouvelle session, 20/12/2026)

Tu reprends le ticket `v2-realisme/L186` (« Déclenchement du pressing collectif sur la difficulté du receveur »), sur le
PC Windows du propriétaire (`C:\simulafoot`), branche `claude/v2-realisme-staging`. Réponds au propriétaire en français.
Lis d'abord `CLAUDE.md` (règles permanentes : pas de rustine, verrou de commit, 18 processus au plus, jamais de merge sur
`main` sans « GO »), puis le ticket `.scratch/v2-realisme/issues/L186-declenchement-du-pressing-sur-la-difficulte-du-receveur.md`
(sections « Lancement », « Contrat exécutable (DEC-188) », « Validation de la sonde », « Base », « Seuils, puissance et
prédictions »), puis `docs/DECISION_LOG.md` (DEC-188 et DEC-189, en fin de fichier).

## Où on en est

Toutes les séries sont faites. Le moteur contient encore le correctif (non commité). **Rien n'est commité ni poussé.**

### Ce que fait le correctif (encore dans l'arbre de travail)
Le pressing collectif ne se lance plus sur une passe en retrait ou une réception en reculant que si le receveur est en
difficulté : (a) reçu dos au jeu (type gardé au contact, `ball.received`) ou (b) un défenseur peut l'atteindre (point à
`TACKLE_RADIUS_M` = 1,5 m) avant sa prochaine décision (`arrival_time_s + reaction_delay_s` ≤ `next_decision_s - now`).
Fichiers : `v2engine/defense.py` (`in_difficulty`, filtre dans `DefensiveRoles._watch_triggers`), `v2engine/ball_state.py`
(champ `received`), `v2engine/match.py` (pose de `received` au contrôle, remise à `None` à 4 endroits, `TACKLE_RADIUS_M`
importé), `v2engine/duel.py` (`TACKLE_RADIUS_M` déplacé ici). Tests liés : `tests/test_v2engine_pressing.py` (scènes
adaptées + 2 tests), `tests/test_v2engine_reception_gardee.py` (nouveau). Registre : `docs/REGISTRE_COUCHES_V2.md`
(ligne « Lancer le pressing d'équipe », mention de `defense.in_difficulty`).

### Verdict de la série unique (sonde, 100 matchs, graines 0 à 99, PC, appariée contre `L186-base-100.json`)
Instrument valide après correctif : champ gardé concordant 100 %, lancements hors difficulté 0.

| Indicateur (déclaré avant la série) | Base | Après | Écart apparié [IC 95 %] | Bande / règle | Verdict |
|---|---|---|---|---|---|
| 1a P = temps en pressing / temps défense de face | 75,80 % | 53,90 % | − 21,90 pt [− 22,43 ; − 21,37] | IC sous 0, baisse ≥ 10,5 pt | tenu |
| 1b joueurs-secondes de suivi (équipe-match) | 12 309 | 8 037 | − 4 272 [− 4 424 ; − 4 119] | IC sous 0, baisse ≥ 2 013 | tenu |
| 2 récupération par lancement (fenêtre) | 14,79 % | 15,48 % | + 0,69 pt [+ 0,23 ; + 1,15] | sans baisse, bande ± 0,74 | tenu |
| **Garde : récupérations totales (équipe-match)** | **108,73** | **100,73** | **− 8,01 [− 9,98 ; − 6,03]** | **bande ± 5,44** | **échec** |
| PPDA (information, sens attendu : hausse) | 5,93 | 6,66 | — | hausse vers 11–12 attendue | conforme |
| Témoins buts / tirs par match | 6,26 / 35,65 | 5,72 / 34,92 | — | témoins, jamais cible | — |

Calcul : `C:\Users\olivi\AppData\Local\Temp\claude\s\725436998175\scratchpad\l186_cmp.py` (peut avoir disparu ; il lit
`L186-base-100.json` et `L186-apres-sonde-100.json`, écarts appariés par graine, SE = é.-t. des différences / √100).
Lecture : les lancements refusés récupéraient autant que les gardés (base : 14,9 % contre 14,7 %, 27,8 récupérations par
équipe et par match) ; ce risque était nommé avant la série.

**Règle déclarée avant la série (propriétaire, Q2 : « retrait si l'un manque ») : le correctif est retiré, une seule
série, pas de seconde version.** Ce n'est pas une décision à reprendre au propriétaire ; on l'en informe.

### Banc (`scripts.bench_series`, 100 matchs, PC) — fait, comparaison pas encore lue
`.scratch/v2-realisme/mesures/L186-avant-100.json` (avant tout code) et `L186-apres-100.json` (correctif). Premiers
chiffres relevés : appels dans le dos 83,28 → 77,47 par match ; couverture du presseur 0,6076 → 0,601 ; compacité autour
du ballon 11,82 → 12,04 m ; buts 6,26 → 5,72. Prédictions écrites avant la série (ticket, DEC-188, Q3 et Q4) :
distance à haute vitesse et hauteur du bloc en baisse, compacité incertaine ; espace dans le dos et courses adverses dans
le dos sans dégradation ; seuils inchangés ; sortie de bande = alerte, rejeu sur graines 100 à 199, décision du
propriétaire, jamais réinterprétée après coup. **La baisse des appels dans le dos (− 7 %) est à lire contre ces
prédictions et la bande DEC-155** ; elle est sans conséquence sur le retrait (déjà acquis) mais doit figurer au rapport
et dans la leçon.

### Paire Anticipation + Teamwork (test « attribut 99 contre 11 ») — fait, à garder
Décision du propriétaire du 20/12/2026 (citée dans DEC-189). Inscrite dans `docs/CARTE_ATTRIBUTS_V2.md` (table « Paires
déclarées », fichier en CRLF), pour `tenir sa place` seulement. Dans `tests/test_attribut_99_contre_11.py` : scène rare
déterministe `_lane_read_on_reception` (`_LANE_SCENE`, graine 12, 0,5 s) dans `RARE_SCENES`, mutation Anticipation
(`contextes`) et Teamwork (`bloc`), et test `test_anticipation_et_teamwork_gardent_chacun_leur_role_sur_la_place`. Le
fichier passe (25 passés, avec le correctif). **Réserve à écrire au ticket** : la scène a été écrite pendant la série de
la sonde, pas avant ; elle n'en dépend pas (cas préexistant, vu au `L138a`, mesure M1 : 100 % de l'effet d'Anticipation
par la ligne de passe lue). Cette paire est indépendante du correctif : elle reste après le retrait.

## Tâches, dans l'ordre

1. **Lire le banc** : `.venv\Scripts\python.exe -m scripts.bench_series --comparer .scratch\v2-realisme\mesures\L186-avant-100.json .scratch\v2-realisme\mesures\L186-apres-100.json --criteres "couverture du presseur" "appels dans le dos" "PPDA" "buts par match" "tirs par match" "face-à-face"`
   (vérifier la syntaxe exacte de `--criteres` dans `scripts/bench_series.py`) ; batterie de 12 indicateurs et gardes des
   dettes : `docs/agents/portes.md`, section « Batterie de non-dégradation et gardes des dettes ». Enregistrer la sortie
   dans `.scratch/v2-realisme/mesures/L186-comparaison.log`.
2. **Retirer le correctif** sans perdre la trace : archiver d'abord le diff du code retiré
   (`git diff -- v2engine tests/test_v2engine_pressing.py > .scratch/v2-realisme/mesures/L186-correctif-retire.patch`, plus
   le contenu de `tests/test_v2engine_reception_gardee.py`), puis `git checkout -- v2engine/ tests/test_v2engine_pressing.py`,
   supprimer `tests/test_v2engine_reception_gardee.py`, retirer du registre `docs/REGISTRE_COUCHES_V2.md` la ligne et la
   mention ajoutées par le L186 (comparer avec `git diff`). **Ne pas** toucher à `.claude/qc/empreintes.json` (modifié
   avant cette session, pas par le L186 ; vérifier avec le propriétaire si besoin avant toute clôture). Garder : la paire
   et la scène rare, DEC-188, DEC-189, la sonde `l186_sonde_difficulte.py`, toutes les mesures.
3. **Vérifier après retrait** : `git diff --stat -- v2engine` vide ; `test_attribut_99_contre_11.py` (≈ 6 min avec
   `-n 6`) vert, la scène rare montre encore la paire ; `test_gardes_dettes.py` vert sans toucher
   `docs/agents/gardes-dettes.json` (l'empreinte moteur revient à la base) ; puis suite complète
   (`$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider -n 18`, ≈ 6 min 30) ; attendu
   **4 546 passés, 5 ignorés** + les tests ajoutés au fichier 99 contre 11 (la scène rare paramétrée et le test des rôles :
   environ 4 548). Annoncer la durée avant de lancer.
4. **Documenter** (sans here-string PowerShell pour le Markdown ; garder les fins de ligne de chaque fichier) :
   - ticket L186 : section « Résultat de la série » (tableau ci-dessus, banc, réserve sur l'ordre de la scène rare),
     section « Décision : correctif retiré », statut `implémenté (JJ/MM/AAAA) — en attente de /valider-ticket-simulafoot`,
     temps réel contre l'estimation (2 h 40), cause si écart > 30 % ;
   - `docs/DETTES.md` : D-37 (et D-35, à vérifier dans le ticket) reviennent à la porte 2 (`L54`) avec la cause mesurée :
     filtrer les lancements coupe autant de récupérations qu'il retire de pressing ; question ouverte à nommer (pressing
     qui récupère hors difficulté du receveur : par quoi ?) ;
   - leçon en section 9 de `docs/agents/revision-feuille-de-route.md` (correctif retiré) ;
   - `docs/PLAN_V2.md` (statut du L186) ; `docs/agents/suivi-estimations.md`.
5. **Clôture** : le diff final ne contient plus aucun fichier de `v2engine/` → clôture allégée possible (mesure seule,
   `CLAUDE.md`, « Clôture allégée »). Lancer `/valider-ticket-simulafoot` (expert + QC). Réserves FOND : une par une au
   propriétaire (aucune délégation en cours) ; RÉDACTION : corriger sans le solliciter.
6. **Après VALIDÉ** : commit (message en français au format des commits récents, `git log -5`, avec la ligne
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`), push sur `claude/v2-realisme-staging`, **pas de merge sur
   `main`** sans « GO ». Mettre à jour `tickets-restants-2026.xlsx` (onglets Lots restants, livrés, Synthèse, Fait ; si
   le fichier est ouvert dans Excel, demander de le fermer). Supprimer le worktree de série :
   `git worktree remove C:\simulafoot-series\L186-moteur-L185`.
7. **Rapport au propriétaire** : ce qui a été fait, chiffres, ce qui reste incertain, ticket suivant suggéré.

## Point encore sans réponse du propriétaire (à lui rappeler, ne rien changer)
`L20b2` : le propriétaire pense que « temporiser » est une dette, pas un lot (« option A de Fred »). Le classeur du jour
(`tickets-restants-2026.xlsx`) et DEC-180 (validée le 20/12) en font un lot (« Temporiser en un contre un », porteur de
D-46, mesure aux situations comparables d'abord) ; la Synthèse dit « Prochain lot : L20b2, puis L23 ». L'« option A »
dont il se souvient est DEC-182 (mesure du L20b1). Divergence signalée, en attente de sa décision ; l'ordre ne reprend
pas avant.

## Pièges connus
- Python : toujours `.venv\Scripts\python.exe -m ...` ; jamais `uv run` ni `pytest.exe` ; `$env:PYTHONHASHSEED=0`.
- Un seul travail lourd à la fois ; code figé pendant une suite ou une série.
- Verrou de commit : la dernière entrée de `.claude/qc/journal.jsonl` doit être une clôture VALIDÉ dont l'empreinte
  correspond aux fichiers indexés ; n'indexer que les hunks du ticket (beaucoup de fichiers de mesures anciens non suivis
  traînent : ne pas les ajouter, sauf ceux du L186 si la pratique du dépôt les commite — vérifier dans `git log --stat`
  d'un ticket récent, par ex. `8e929a38`).
- Les questions au propriétaire décrivent l'effet à l'écran, l'avis de Fred et ce qui se passe s'il se trompe.
