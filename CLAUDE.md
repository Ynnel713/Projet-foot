# Simulafoot — instructions permanentes

Simulation de football, deux moteurs :
- **V1** : moteur statistique (Poisson, `src/ligue1sim/`) qui décide le résultat, puis rendu animé 2D qui le rejoue (`src/ligue1sim/animation/`, `engine/`, `render/canvas.html`).
- **V2** : moteur physique piloté par les attributs des joueurs, le résultat émerge du jeu (`v2engine/`).

Interface : PWA React (`ui/`) + API FastAPI (`api/`) ; Streamlit (`app.py`) historique.

## Références
- Le **code réel** prime sur toute description : vérifier avant de supposer qu'une fonctionnalité existe.
- V1 : `docs/TRD_SIMULAFOOT.pdf` (+ `docs/TRD_MAJ.md` pour les mises à jour), PRD `docs/PRD – Simulafoot.pdf`, chantier en cours `Plan architecte Simulafoot.md`, tickets `docs/known_issues.md`, état du projet `PROJET_SIMULAFOOT.md`.
- V2 : `docs/TRD_V2.md` (décisions D-V..), `docs/PLAN_V2.md`, `docs/CARTE_ATTRIBUTS_V2.md` (rôle de chaque attribut, règle anti double comptage), `docs/INDICATEURS_V2.md`.
- Tickets de chantier : `.scratch/<chantier>/issues/NN-*.md` (format : `docs/agents/issue-tracker.md`). Domaine : `GLOSSARY.md`, `docs/adr/` (`docs/agents/domain.md`).

## Commandes
Poste de développement : le PC Windows du propriétaire (voir « Poste de développement »). Python s'y lance **toujours** par `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` (bloqués par le Contrôle intelligent des applications) ; scripts lancés comme modules (`-m scripts.bench_series`).
- Application : `simulafoot.bat` (double-clic, à la racine) lance l'API (port 8000) et l'UI (Vite :5173) et ouvre le navigateur. À la main : `.venv\Scripts\python.exe -m uvicorn api.main:app --port 8000` et `npm run dev --prefix ui`.
- Tests (PowerShell) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`, répartis sur tous les cœurs par défaut (`-n auto` dans `addopts`, `acceleration-v2/01c`) ; `-n 0` pour la série. En parallèle, le résumé n'affiche pas les désélectionnés (`-n 0` les montre). `pytest` nu échoue (ticket 9). Marqueur `integration` exclu par défaut (`-m integration`, ~30 min en série). Session cloud Linux, si elle sert encore : `PYTHONHASHSEED=0 uv run pytest tests -q -p no:cacheprovider` (environ 17 min).
- Attendu : **3 770 passés, 0 ignoré, 14 désélectionnés** (30/11/2026, session cloud Linux, après le `fusion-sur-main/04b2` ; 3 773 avec le `04b3`, cloud, 01/12/2026). PC (01/12/2026, après le `fusion-sur-main/06`, en parallèle, 2 min 17) : **3 854 passés, 5 ignorés** (tests NLG, venv `simulafoot_nlg/.venv` absent du PC), 14 désélectionnés (non affichés en parallèle) ; 3 828 après le `05e` (en série, 13 min 34), 3 787 après le `05a`. PC (13/12/2026, après le `v2-realisme/L137`, en parallèle, 4 min 02) : **4 450 passés, 5 ignorés**. Comptes à citer avec la machine. Des tests NLG ignorés signalent un venv `simulafoot_nlg/.venv` absent.
- UI, dans `ui/` : `npm run build` (OK) et `npm run lint` (0 erreur, 5 avertissements).
- Mesures : `scripts/measure_geometry.py` (V1, graine d'audit 20260923), `scripts/measure_v2.py` et `scripts/v2_indicators.py` (V2).

## Règles de modification
- Le résultat sportif (score, buts, cartons, remplacements) est fixé par le moteur ; rendu et narration l'habillent sans le changer.
- Déterminisme :
  - V1 (rendu, narration) : toute variabilité dérive de sha256 d'une clé stable (jamais `hash()`, `random` non semé, horloge).
  - V2 : module `random`, déterminisme assoupli (D-V06) ; mesures reproductibles par graine (`random.seed`) ; jamais `hash()` ni horloge.
- **Fichiers protégés**, modifiables seulement sur exception accordée par le propriétaire pour la tâche en cours : moteur Poisson, 3c, `render/canvas.html`, `engine/narrative.py`, `engine/narrative_player.py`, `engine/ball_events.py`, `animation/types.py`, `serialize.py`, `motion.py`, `sequence_generator.py`, `ball.py`, `templates.py`.
- Toute constante produit est proposée au propriétaire avant d'être codée.
- Modifications ciblées sur le ticket traité. Un test qui échoue se corrige ; il n'est ni supprimé ni désélectionné.
- Imports entre modules par leur API publique uniquement (ticket 19).
- Fins de ligne : garder celles du fichier modifié.

## Méthode (décision du 10/12/2026, ticket `v2-realisme/L115`)
- **Diagnostic avant tout correctif systémique.** Est systémique un défaut dont le symptôme vient de plusieurs couches ou réapparaît ailleurs après une correction. Son ticket commence par un diagnostic sans code moteur.
- **Aucune rustine** (décision du propriétaire du 14/12/2026, ticket `v2-realisme/L140a` : « c'est le moteur final qui m'importe, pas celui au moment t »). Une rustine (correctif qui agit là où le défaut se voit et non là où il naît : marge, exception par poste ou par cas, constante sans attribut ni repère réel) n'est jamais posée, **même avec l'accord du propriétaire** ; un défaut visible reste à l'écran jusqu'à sa correction à la cause, rangée dans sa phase. Une rustine existante se retire ; le défaut d'origine qui revient alors n'est pas un échec : il est mesuré et documenté comme point de départ du ticket qui corrige la cause. Une règle propre à un poste qui modélise son métier réel (le gardien prend le ballon à la main, plonge, sort) n'est pas une rustine.
- **Règle d'or : avant `L80`, on mesure des comportements, pas des volumes.** Buts, tirs, centres, corners et distances parcourues ne sont la cible d'aucun ticket avant `L80` à `L82` ; une garde de non-dégradation sur eux reste permise. Elle se lit en bande (par exemple ± 5 %), pas en seuil dur.
- **Contrat d'acceptation** : tout ticket qui change le moteur porte, dans ses critères, deux lignes : classification (local / systémique) et critère d'arrêt. Tout ticket retiré ou correctif annulé ajoute une ligne aux leçons de `docs/agents/revision-feuille-de-route.md` (section 9).
- **Portes** : `docs/agents/portes.md` (règle commune et contrat de chaque porte ; tableau par `scripts/porte.py`, `L121a` ; métriques et seuils figés, graines 0 à 99 ; une alerte est rejouée sur les graines 100 à 199, puis le propriétaire tranche). Depuis le 13/12/2026, une porte par phase (section « Ordre unique des phases ») ; la porte B (`L122`) est remplacée et l'exception `L49` / `L50` levée. Chaque ticket d'une phase lit au moins les métriques de la porte de sa phase. Comparaisons : `bench_series --comparer` avec `--criteres` (indicateurs déclarés avant la série, testés seuls ; les autres passent le contrôle des fausses découvertes, `L115a`).
- **Clôture allégée** (décision du 10/12/2026) : un ticket de **mesure seule** (aucun fichier de `v2engine/` dans le diff : diagnostic, smoke test, porte jouée) garde ses deux verdicts (expert + QC, verrou inchangé) avec une revue réduite : le QC vérifie l'absence de code moteur et les critères déclarés avant la série, l'expert lit le tableau et le rapport ; estimée 40 min au lieu de 80. Jamais pour un ticket avec code moteur.
- **Fusion selon la classification** (décision du 10/12/2026) : un correctif classé **local** au contrat, validé (expert + QC), fusionne dans `main` dès sa validation individuelle, sur GO du propriétaire, sans attendre la porte de son thème ; un changement **systémique** attend la porte verte de son thème (thème A : `L118a`, `L119`, `L120` et `L105` attendent la porte A, `L121` ; `L118b`, s'il est créé, passe après elle et se mesure contre elle). La classification se fait sur la **cause**, jamais sur l'empreinte du code : un correctif local dans son code mais systémique dans sa cause est systémique et attend la porte (`L117` compris) ; pas de classification mixte, pas d'arbitrage au lancement. But : ne pas empiler des branches et pouvoir isoler la responsabilité si une porte échoue.

## Ordre unique des phases (décision du 13/12/2026, ticket `v2-realisme/L136`)
- **Six phases, dans cet ordre** (liste des lots, ordre interne et exceptions : `L136`, section 2) : **0** assainissement (porte `L141`), **1** structure d'équipe et collectif (porte `L142`), **2** défense (porte `L54`), **3** gardien (porte `L106`), **4** attaque, collectif puis technique (porte `L144`), **5** match complet puis calibration (porte `L124`, puis `L80` à `L82`). Écran, mise en scène et outillage hors moteur : hors de cet ordre ; lots d'après la calibration : après `L82`.
- **Règle 1** : un lot appartient à une seule phase (ou à la liste d'après la calibration, `L136`) ; aucun lot ne démarre tant que la porte de la phase précédente n'est pas verte ; un lot rangé nulle part ne démarre pas avant d'avoir été rangé. Dans une phase : dépendances, puis importance (colonne du tableau). Dans les règles de fusion et de portes ci-dessus, « thème » se lit « phase ».
- **Règle 2** : un ticket créé en cours de route (sous-ticket, réserve d'expert, diagnostic) entre dans sa phase, ajouté à la fin de celle-ci, avant sa porte ; jamais en tête, sauf s'il bloque le ticket en cours.
- **Règle 3** : dérogation seulement sur décision écrite et datée du propriétaire, citée dans le ticket, valable pour ce seul ticket.
- **Règle 4** : buts, tirs et face-à-face sont des témoins obligatoires du rapport de chaque ticket des phases 1 et 2 (jamais une cible avant `L80`). S'ils ne baissent pas à la porte 2, diagnostic avant d'ouvrir la phase 3 ; la baisse attendue ne justifie jamais un réglage de volume.
- **Garde-fous** : une seule couche par comportement (registre `docs/REGISTRE_COUCHES_V2.md` et test `tests/test_registre_couches_v2.py`, `L137` ; tout ticket qui change un comportement le met à jour) ; test automatique « attribut 99 contre 11 » contre la carte des attributs (`L138`) ; refus automatiques de l'expert (`.claude/agents/expert.md`), qui relit aussi chaque décision de Fred (crée-t-elle une couche ou une lecture d'attribut de plus ?).
- **Questions au propriétaire** : toujours l'effet concret à l'écran (ce que fera le joueur ou le ballon), l'avis de Fred, et ce qui se passe si Fred se trompe ; jamais formulées en termes de code.

## Poste de développement (décision du 01/12/2026)
- **Développement en local, sur le PC Windows du propriétaire** (`C:\simulafoot`, 20 processeurs logiques), et plus en session cloud. Détails du poste : `docs/agents/poste-pc.md`. L'environnement cloud `projet-foot` (Linux, PowerShell 7) reste décrit pour mémoire.
- **Empreintes et références établies sous Linux** : à graine égale, un match n'est pas identique au bit près entre Linux et Windows (les moyennes concordent, vérification du 30/11/2026). Les empreintes de déterminisme et les valeurs exactes citées avant le 01/12/2026 (tickets, tests, comptes) viennent du cloud : ne pas les comparer à celles du PC. Désormais : déterminisme = deux exécutions sur le PC, mêmes empreintes ; toute nouvelle référence est mesurée sur le PC et citée avec la machine (« PC » ou « cloud »). Comparaison avant/après : les deux séries sur la même machine.
- Le verrou de commit et `valider-etape` passent par `powershell` (Windows PowerShell 5.1 du poste).

## Délégations et réserves de l'expert (décision du 12/12/2026, ticket `v2-realisme/L129`)
- Une délégation du propriétaire (« je valide les avis d'expert », « je valide tes recommandations », « enchaîne ») **ne vaut que pour les tickets qu'elle nomme**. Elle cesse avec eux, ou dès qu'il dit d'arrêter ; elle ne s'étend jamais à un ticket suivant.
- Hors d'une délégation explicite et datée qui couvre le ticket, chaque réserve de l'expert est soumise au propriétaire **une par une** (texte, position de Claude), comme la règle transitoire des niveaux 2 de Fred ; sa réponse datée est citée dans le ticket. Une réserve dont la prémisse est démentie se signale comme telle : le propriétaire peut la refuser ou la reformuler. Les améliorations facultatives ne demandent pas d'acceptation.

## Branches et sessions (décision du 01/12/2026)
- **Une seule branche de référence : `main`.** Toute branche de travail en part, et y revient sur demande du propriétaire (voir « Terminer une tâche » : jamais sur `main` sans demande).
- **Au début de chaque session**, avant tout ticket : `git fetch origin main`, puis fusionner `main` dans la branche de travail. Il ne faut pas attendre une semaine. Conflit sur du code : s'arrêter et prévenir le propriétaire avant de résoudre.
- **Jamais deux sessions sur le même chantier en même temps.** Avant de démarrer, vérifier qu'aucune autre session n'avance sur le même chantier (branches récentes, `git log origin/main`, statut `en cours` des tickets) ; en cas de doute, demander au propriétaire.
- **Pendant tout chantier de fusion** (aucun en cours : `fusion-sur-main` clos le 01/12/2026, fusionné dans `main`) : aucun nouveau ticket hors des tickets du chantier de fusion lui-même, ni sur une autre branche ni dans un autre chantier, pour ne pas allonger la liste à reporter. La branche du chantier de fusion est alors la branche de référence : la remise à niveau sur `main` se fait par ses tickets, pas au début de chaque session.

## Estimer la durée d'un ticket
- Tout ticket porte une estimation en travail effectif : analyse, développement, tests, intégration et vérifications, total, confiance (élevée, moyenne, faible), hypothèses. Le temps machine (suite complète, séries de matchs) est noté à part, hors total.
- Avant de commencer : annoncer l'estimation du ticket. Si le périmètre change en cours de route : annoncer la nouvelle estimation avant de continuer.
- À la clôture : temps réellement passé, comparé à l'estimation ; cause expliquée si l'écart dépasse 30 %. Intégré au rapport de clôture et ajouté au registre `docs/agents/suivi-estimations.md`.
- Un ticket ou un lot estimé au-delà d'environ 4 h de travail effectif est examiné pour découpage avant le code (seuil indicatif, relevé de 2 h à 4 h le 04/12/2026 : sur le PC, les tickets vont plus vite, et regrouper réduit le coût fixe de chaque clôture). Un lot regroupe des tickets du même mécanisme ; il garde une série avant/après par changement de comportement du moteur et vise au plus 300 à 400 lignes de code moteur (`docs/agents/revision-feuille-de-route.md`).

## Informer le propriétaire (décision du 22/11/2026)
- Avant d'attaquer un ticket : expliquer simplement en quoi il consiste et ce qu'il va changer concrètement dans le moteur (ce que fera le joueur ou le ballon autrement, quels calculs sont touchés), sans jargon de code.
- Pendant le ticket : annoncer la durée d'attente prévue de chaque travail machine (suite de tests, série de matchs, mesure, revue d'un sous-agent) au lancement, et signaler un dépassement notable.
- À la fin d'un ticket : expliquer ce qui a été fait, dire si c'est concluant (chiffres à l'appui, ce qui reste incertain) et suggérer le ticket logique suivant, avec la raison.

## Travail machine (décision du 23/11/2026, après les séries perdues du `v2-hauteur-ballon/02a1`)
- Avant de lancer : calculer la durée, l'annoncer, et fixer le `timeout` de la tâche de fond à environ deux fois cette durée (2 h au plus) ; sans `timeout`, la limite par défaut (30 min) arrête la tâche sans résultat. Au-delà d'environ 1 h, découper en tranches successives avec `--debut` (une tâche par tranche, chacune sous 1 h). Repères sur le PC (20 processeurs logiques) : `bench_series` 50 matchs ≈ 9 à 10 min, 100 matchs ≈ 10 min à `--processus 19` ; suite complète : à mesurer. Repères en session cloud (4 cœurs), pour mémoire : un match de 90 min ≈ 75 s sur un processus ; `bench_series` à 4 processus ≈ 0,8 min par match ; suite complète ≈ 17 min.
- Séries de matchs : `.venv\Scripts\python.exe -m scripts.bench_series --processus 19` sur le PC (comparaison `--comparer avant.json apres.json`) ; série « avant » dans un worktree de la révision de base ; jamais `measure_v2` seul au-delà de 10 matchs (un seul processus).
- Un seul travail lourd à la fois (suite complète, série) : en parallèle, ils se ralentissent et dépassent leur délai.
- Code figé pendant un travail machine : relire le diff avant de lancer ; une modification pendant une suite ou une série invalide son résultat, à relancer.
- Une tâche arrêtée par son délai est signalée au propriétaire avec sa cause, puis relancée avec un délai corrigé.

## Terminer une tâche
1. Critères d'acceptation chiffrés posés avant le code.
2. Tests ajoutés ou adaptés ; suite complète passée, compte comparé à l'attendu ci-dessus.
3. Déterminisme : mêmes empreintes sur deux exécutions (V2 : à graine fixée) ; mesure avant/après sur le pipeline réel si le comportement change.
4. Rapport séparant tests réussis, échoués, non exécutés, et points à vérifier à l'écran ; il donne aussi la durée estimée et la durée réelle (voir « Estimer la durée d'un ticket »).
5. Ticket : clôture par `/valider-ticket-simulafoot` (voir ci-dessous).
6. Commit avec les seuls hunks de la tâche, puis push sur la branche de travail juste après (sauvegarde sur GitHub) ; jamais sur `main` sans demande. Dans la documentation, un commit se cite par son préfixe, lu dans `git log`, jamais de mémoire.
7. **Tableau des tickets restants** (`tickets-restants-2026.xlsx`, à la racine, hors git), systématiquement à la fin de chaque ticket : retirer le lot ou ticket livré de l'onglet « Lots restants » (et des colonnes « Attend » qui le citent), y ajouter les tickets créés en cours de route, l'inscrire dans l'onglet des livrés, mettre à jour la Synthèse (date, totaux du texte, urgents, commit source). Onglet « Fait » : état du football simulé, **football seulement** (ni interface ni outillage), sans liste de tickets ; à chaque fin de ticket, ajouter un élément ou remplacer un ancien (domaine, niveau, « encore absent », attributs branchés, chiffres du match moyen si une série a été mesurée). Si le fichier est ouvert dans Excel, demander au propriétaire de le fermer.

## Clôture des tickets et verrou de commit
- Un ticket devient `livré (JJ/MM/AAAA), validé expert + QC` seulement avec **deux verdicts** : `APPROVED` du sous-agent `expert` (ou `APPROVED_WITH_RESERVATIONS`, chaque réserve acceptée par le propriétaire) **et** `VALIDÉ` du contrôle qualité. Avant : `implémenté (JJ/MM/AAAA) — en attente de /valider-ticket-simulafoot`. Les anciens statuts (« livré, validé QC ») restent tels quels.
- Le verdict de l'expert fait foi ; `REJECTED`, `INCONCLUSIVE`, rapport absent ou désaccord laissent le ticket non validé. Les améliorations facultatives ne bloquent pas.
- **Verrou** (`.claude/qc/verrou-commit.ps1`) : tout commit, même purement documentaire, exige que la dernière entrée de `.claude/qc/journal.jsonl` soit une clôture `VALIDÉ` dont l'empreinte correspond aux fichiers indexés, et que le fichier ticket indexé porte `livré (JJ/MM/AAAA), validé expert + QC` (clôture hors chantier, `fusion/…` ou `projet/…` : pas de fichier ticket). Commiter juste après la clôture ; toute modification d'un fichier revu rouvre la revue.
- Détails et table de décision : `docs/agents/validation-tickets.md`.

## Sous-agents (`.claude/agents/`)
- `simulafoot-architect` avant une modification transverse ; `simulafoot-reviewer` après une modification significative ; `simulafoot-test-advisor` quand mouvement, physique ou décisions des joueurs changent. Inutiles pour une petite correction.
- `expert` : uniquement via `/valider-ticket-simulafoot`, à chaque clôture.
- `fred` (chantier `.scratch/agent-fred/`, conception validée et chantier clos le 12/12/2026) : conseiller et arbitre de conception, évalué à l'aveugle au `agent-fred/02` (12/12/2026, `.scratch/agent-fred/evaluation/rapport.md` ; niveau 2 pas encore éprouvé). **Restriction transitoire** (décision du propriétaire du 12/12/2026) : ses trois premières décisions de niveau 2 sont soumises au propriétaire **avant** application, puis la restriction est réévaluée dans le ticket qui produit la troisième (compte tenu dans `docs/DECISION_LOG.md`, DEC-020). Point de vigilance non résolu : face à un double comptage signalé, Fred tend à le réfuter par la lettre de R1 ; relire alors sa réponse en partant de l'effet cumulé sur le joueur. Appelé pendant un ticket quand une question de conception n'est tranchée par aucune règle écrite et que plusieurs options défendables changent le jeu ou le moteur ; jamais pour une question triviale ou déjà tranchée (citer la règle). Dossier : ticket, question en une phrase, options envisagées, fichiers et lignes, mesures faites, contraintes. Suite selon son niveau : **1** appliqué sans prévenir ; **2** appliqué avec son critère d'arrêt, arrêt et retour au propriétaire s'il échoue ; **3** le ticket s'arrête et la question part au propriétaire (pas de saut au ticket suivant). Toute constante produit reste au propriétaire. Ses décisions de niveau 1 et 2 sont listées dans le ticket (« Décisions de Fred ») et au rapport de fin de ticket ; l'expert les examine comme des décisions, jamais comme une autorité. Fred ne valide rien (ni ticket, ni décision structurante). Registre : `docs/DECISION_LOG.md` (Fred propose l'entrée, la session principale l'écrit ; « validée par le propriétaire » seulement avec sa citation datée).
- Lancés un par un, avec le contexte TRD utile dans le prompt ; ils lisent, le code est modifié par la session principale.

## Documentation après chaque sous-étape
- Mettre à jour `Plan architecte Simulafoot.md` (statut, commits), `docs/known_issues.md` et `docs/TRD_MAJ.md` (V1), ou `docs/PLAN_V2.md` et le ticket `.scratch/` (V2). Le PDF du TRD reste tel quel.
