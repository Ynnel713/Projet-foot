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
Poste de développement : **session cloud, environnement `projet-foot`, depuis le 27/12/2026** (voir « Poste de développement » ; commandes équivalentes : `docs/agents/poste-cloud.md`, soit `uv run python -m <module>` et `PYTHONHASHSEED=0 uv run pytest tests -q -p no:cacheprovider`). Les commandes ci-dessous sont celles du PC Windows du propriétaire : Python s'y lance **toujours** par `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` (bloqués par le Contrôle intelligent des applications) ; scripts lancés comme modules (`-m scripts.bench_series`).
- Application : `simulafoot.bat` (double-clic, à la racine) lance l'API (port 8000) et l'UI (Vite :5173) et ouvre le navigateur. À la main : `.venv\Scripts\python.exe -m uvicorn api.main:app --port 8000` et `npm run dev --prefix ui`.
- Tests (PowerShell) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider`, répartis sur tous les cœurs par défaut (`-n auto` dans `addopts`, `acceleration-v2/01c`) ; `-n 0` pour la série. En parallèle, le résumé n'affiche pas les désélectionnés (`-n 0` les montre). `pytest` nu échoue (ticket 9). Marqueur `integration` exclu par défaut (`-m integration`, ~30 min en série). Session cloud Linux : `PYTHONHASHSEED=0 uv run pytest tests -q -p no:cacheprovider` (23 min 37 le 27/12/2026).
- Attendu : **6 428 passés, 5 ignorés** (tests NLG, venv absent des machines de GitHub) (`format-court/01`, 31/12/2026, GitHub, 24 machines, environ 15 min) ; 6 397 avant lui (`v2-realisme/L27c`, cloud, 39 min). Un historique plus ancien est dans Git. Comptes à citer avec la machine. Des tests NLG ignorés signalent un venv `simulafoot_nlg/.venv` absent.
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

## Projet : matchs courts (décision du propriétaire du 31/12/2026, DEC-366)
- **But** : deux périodes de 12 min à l'écran, chrono 0 à 90, 2,7 à 3 buts par match par plus d'occasions, attributs fidèles, jeu riche et crédible, jamais d'arcade. Ni résumé, ni temps forts. Feuille de route, étapes et lots retirés : **`docs/FEUILLE_DE_ROUTE.md`** (remplace les six phases, les portes 4 et 5, `docs/NEXT_ACTIONS.md`).
- **Aucun résultat imposé** : la fréquence des surprises sort du jeu ; elle se compare au réel selon l'écart de niveau (`scripts/v2_resultats.py`, cotes), et se corrige à la cause.
- **Comparer au réel** : par minute de jeu, en parts, distances et durées ; jamais par match (24 min contre 90). Seuls les buts et les tirs ont une cible par match.
- **Délégation** (propriétaire, 31/12/2026 : « Continue sans moi jusqu'à nouvel ordre ») : couvre les étapes de cette feuille de route, constantes et réserves d'expert comprises ; jamais `main`. Chaque choix est écrit dans la fiche du lot.

## Méthode allégée (décision du propriétaire du 31/12/2026, DEC-366 : « Oui, l'alléger »)
- **Lots gros**, sans sous-ticket ni porte ; une fiche courte par lot (`.scratch/format-court/issues/`) : but, classification, critère d'arrêt, critères chiffrés, résultat.
- **Essayer avant d'écrire** : un levier dans le processus de mesure, 100 à 200 matchs sur GitHub, avant tout code gardé. Un essai sans effet : une ligne dans la fiche.
- **Par lot** : une série de 200 matchs contre la référence (même machine), la suite de tests, une clôture (les deux verdicts tant que le verrou les exige). Suite et séries sur GitHub (`scripts/suite_github.py`, `scripts/serie_github.py`).
- **On garde** ce qui rapproche du but, gain prouvé (intervalle excluant 0), sans défaut choquant à l'écran ; ce qui se dégrade est cité dans la fiche, en dette si c'est durable.
- **Aucune rustine** (propriétaire, 14/12/2026 : « c'est le moteur final qui m'importe ») : corriger là où le défaut naît, jamais une marge ou une exception posée là où il se voit. Une règle qui modélise le vrai métier d'un poste n'en est pas une.
- **Fidélité** : aucun attribut à l'envers ou qui perd son effet (`tests/test_attribut_99_contre_11.py`) ; un comportement, une seule couche (`docs/REGISTRE_COUCHES_V2.md`) ; rôle de chaque attribut dans `docs/CARTE_ATTRIBUTS_V2.md`.
- **Dette** : tout défaut connu non corrigé va dans `docs/DETTES.md`, avec l'étape qui le portera. Après trois essais sans résultat sur une même question : dette, et on avance.
- **Questions au propriétaire** : l'effet concret à l'écran, jamais en termes de code.

## Poste de développement (décision du 27/12/2026, DEC-301)
- **Développement en session cloud** : environnement `projet-foot` (Linux, PowerShell 7 en novembre 2026, à revérifier à la première session), branche `claude/v2-realisme-staging`. **Lire `docs/agents/poste-cloud.md` au début de chaque session** : contrôle de départ, commandes, durées, ce qui n'est pas sur GitHub, consignes du propriétaire. Le PC Windows (`docs/agents/poste-pc.md`, poste du 01/12 au 27/12/2026) ne sert plus au développement.
- **Références Linux et Windows** : à graine égale, un match n'est pas identique entre les deux machines (les moyennes concordent, vérification du 30/11/2026). Comparaison avant/après : **les deux séries sur la même machine** ; un relevé du PC ne sert jamais d'« avant » à une série du cloud. Déterminisme : deux exécutions dans la même session, mêmes empreintes. Toute référence est citée avec sa machine (« PC » ou « cloud »). Référence fixe de la porte 1 : à rejouer dans le cloud avant la porte 3 (DEC datée avant la série).
- Le verrou de commit et `valider-etape` passent par `powershell` (lien vers PowerShell 7 dans `projet-foot`). Dans un autre environnement, ils bloquent toute commande : changer d'environnement, jamais contourner.

## Délégations et réserves de l'expert (décision du 12/12/2026, ticket `v2-realisme/L129`)
- Une délégation du propriétaire (« je valide les avis d'expert », « je valide tes recommandations », « enchaîne ») **ne vaut que pour les tickets qu'elle nomme**. Elle cesse avec eux, ou dès qu'il dit d'arrêter ; elle ne s'étend jamais à un ticket suivant.
- Hors d'une délégation explicite et datée qui couvre le ticket, chaque réserve `FOND` de l'expert est soumise au propriétaire **une par une** (texte, position de Claude) ; sa réponse datée est citée dans le ticket. Une réserve `RÉDACTION` (formulation, guillemets, référence manquante) est corrigée, puis vérifiée par l'expert au passage suivant, sans solliciter le propriétaire (DEC-148). Une réserve dont la prémisse est démentie se signale comme telle : le propriétaire peut la refuser ou la reformuler. Les améliorations facultatives ne demandent pas d'acceptation.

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
- **Écrire peu, juste l'essentiel** (décision du propriétaire du 30/12/2026 : « Inscris également comme regle automatique d'écrire peu et juste l'essentiel »), dans chaque message du fil : ce qui est fait, le résultat en quelques chiffres, ce qui reste incertain, la suite. Phrases courtes, français simple, pas de détail technique ni de récit des étapes. Une erreur, un échec ou un risque se dit toujours, même brièvement. Les points ci-dessous s'appliquent dans ce format court ; le détail va dans le ticket.
- Avant d'attaquer un ticket : expliquer simplement en quoi il consiste et ce qu'il va changer concrètement dans le moteur (ce que fera le joueur ou le ballon autrement, quels calculs sont touchés), sans jargon de code.
- Pendant le ticket : annoncer la durée d'attente prévue de chaque travail machine (suite de tests, série de matchs, mesure, revue d'un sous-agent) au lancement, et signaler un dépassement notable.
- À la fin d'un ticket : expliquer ce qui a été fait, dire si c'est concluant (chiffres à l'appui, ce qui reste incertain) et suggérer le ticket logique suivant, avec la raison.

## Travail machine (décision du 23/11/2026, après les séries perdues du `v2-hauteur-ballon/02a1`)
- Avant de lancer : calculer la durée, l'annoncer, et fixer le `timeout` de la tâche de fond à environ deux fois cette durée (2 h au plus) ; sans `timeout`, la limite par défaut (30 min) arrête la tâche sans résultat. Au-delà d'environ 1 h, découper en tranches successives avec `--debut` (une tâche par tranche, chacune sous 1 h). Repères sur le PC (20 processeurs logiques) : `bench_series` 50 matchs ≈ 9 à 10 min, 100 matchs ≈ 10 min à `--processus 19` ; suite complète : à mesurer. Repères en session cloud (4 cœurs, 27/12/2026) : un match ≈ 260 s sur un processus, 100 matchs ≈ 1 h 50 ; suite complète ≈ 24 min. **Séries dans le cloud : sur GitHub** (DEC-305, `docs/agents/poste-cloud.md`, « Séries sur GitHub »), 300 matchs ≈ 35 min.
- **Nombre de processus** (règle du 17/12/2026, `L53c` et `L159`) : dans le cloud, le nombre de cœurs (`nproc`), séries par lots de 25 matchs (`docs/agents/poste-cloud.md`) ; sur le PC, le plafond du propriétaire (18), sans dépasser le nombre de matchs ; la mémoire vive (15,4 Go) ne limite plus depuis le `L159` (environ 0,26 Go par processus) si le script de mesure importe `scripts.processus` en premier (sinon environ 610 Mo de plus par processus) ; contrôle des cœurs effectifs 5 min après le lancement. Détails et pics mesurés : `docs/agents/poste-pc.md`, section « Vitesse des séries et des sondes ».
- Séries de matchs : `uv run python -m scripts.bench_series --processus N` dans le cloud, `.venv\Scripts\python.exe -m scripts.bench_series --processus N` sur le PC (N selon la règle ci-dessus ; comparaison `--comparer avant.json apres.json`) ; série « avant » dans un worktree de la révision de base ; jamais `measure_v2` seul au-delà de 10 matchs (un seul processus).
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
7. **Tableau des tickets restants** (`tickets-restants-2026.xlsx`, à la racine, suivi par Git et public depuis le 27/12/2026, DEC-302), systématiquement à la fin de chaque ticket, **avant la revue de clôture**, et inscrit dans `FICHIERS` : retirer le lot ou ticket livré de l'onglet « Lots restants » (et des colonnes « Attend » qui le citent), y ajouter les tickets créés en cours de route, l'inscrire dans l'onglet des livrés, mettre à jour la Synthèse (date, totaux du texte, urgents, commit source : le dernier commit **avant** celui du ticket, suivi de « + <ticket> », car le commit du ticket n'existe pas encore). Onglet « Fait » : état du football simulé, **football seulement** (ni interface ni outillage), sans liste de tickets ; à chaque fin de ticket, ajouter un élément ou remplacer un ancien (domaine, niveau, « encore absent », attributs branchés, chiffres du match moyen si une série a été mesurée). Si le fichier est ouvert dans Excel, demander au propriétaire de le fermer. Mode d'emploi dans le cloud : `docs/agents/poste-cloud.md`, section « Tableau des tickets restants ».

## Clôture des tickets et verrou de commit
- Un ticket devient `livré (JJ/MM/AAAA), validé expert + QC` seulement avec **deux verdicts** : `APPROVED` du sous-agent `expert` (ou `APPROVED_WITH_RESERVATIONS`, chaque réserve acceptée par le propriétaire) **et** `VALIDÉ` du contrôle qualité. Avant : `implémenté (JJ/MM/AAAA) — en attente de /valider-ticket-simulafoot`. Les anciens statuts (« livré, validé QC ») restent tels quels.
- **Contrôle de forme** (`forme.py`, DEC-260), lancé à chaque clôture par `cloture.py decision` : constantes au registre, DEC existantes, étiquettes `AUTHORED:`, imports privés, `hash()` et horloge, fichiers protégés, lignes du contrat. Un défaut donne `BLOQUÉ` ; un point « à vérifier » se transmet à l'expert.
- **Revue selon le contenu** (DEC-260) : ticket qui touche `v2engine/` ou `.claude/` : expert, script et contrôle qualité réduit aux cas limites et aux tests manquants. Autre ticket : expert et script, **mais seulement une fois que le propriétaire aura appliqué** `.scratch/expert-dispositif/verrou-revue-unique.patch` ; d'ici là, les deux verdicts restent exigés partout. Claude n'applique jamais ce correctif lui-même.
- Le verdict de l'expert fait foi ; `REJECTED`, `INCONCLUSIVE`, rapport absent ou désaccord laissent le ticket non validé. Les améliorations facultatives ne bloquent pas.
- **Verrou** (`.claude/qc/verrou-commit.ps1`) : tout commit, même purement documentaire, exige que la dernière entrée de `.claude/qc/journal.jsonl` soit une clôture `VALIDÉ` dont l'empreinte correspond aux fichiers indexés, et que le fichier ticket indexé porte `livré (JJ/MM/AAAA), validé expert + QC` (clôture hors chantier, `fusion/…` ou `projet/…` : pas de fichier ticket). Commiter juste après la clôture ; toute modification d'un fichier revu rouvre la revue.
- Détails et table de décision : `docs/agents/validation-tickets.md`.

## Sous-agents (`.claude/agents/`)
- `simulafoot-test-advisor` : contrôleur de sonde, avant chaque série (DEC-260). `simulafoot-architect` et `simulafoot-reviewer` retirés le 24/12/2026.
- `expert` : uniquement via `/valider-ticket-simulafoot`, à chaque clôture ; contexte neuf, avec les seuls documents du ticket (ticket, diff, relevés bruts, règles citées), sans résumé de la session.
- `fred` (chantier `.scratch/agent-fred/`, conception validée et chantier clos le 12/12/2026) : conseiller et arbitre de conception, évalué à l'aveugle au `agent-fred/02` (12/12/2026, `.scratch/agent-fred/evaluation/rapport.md` ; niveau 2 pas encore éprouvé). **Restriction transitoire levée** (décision du propriétaire du 21/12/2026, clôture du `L164b` : « Lever la restriction » ; historique dans `docs/DECISION_LOG.md`, DEC-020) : ses décisions de niveau 2 ne sont plus soumises avant application. Point de vigilance non résolu : face à un double comptage signalé, Fred tend à le réfuter par la lettre de R1 ; relire alors sa réponse en partant de l'effet cumulé sur le joueur. Appelé pendant un ticket quand une question de conception n'est tranchée par aucune règle écrite et que plusieurs options défendables changent le jeu ou le moteur ; jamais pour une question triviale ou déjà tranchée (citer la règle). Dossier : ticket, question en une phrase, options envisagées, fichiers et lignes, mesures faites, contraintes. Suite selon son niveau : **1** appliqué sans prévenir ; **2** appliqué avec son critère d'arrêt, arrêt et retour au propriétaire s'il échoue ; **3** si la question bloque le ticket en cours, le ticket s'arrête et elle part au propriétaire (pas de saut au ticket suivant) ; sinon elle est inscrite au point « décisions de niveau 3 en attente » de la prochaine porte (`docs/agents/portes.md`) et soumise en une seule séance (DEC-148). Toute constante produit reste au propriétaire. Ses décisions de niveau 1 et 2 sont listées dans le ticket (« Décisions de Fred ») et au rapport de fin de ticket ; l'expert les examine comme des décisions, jamais comme une autorité. Fred ne valide rien (ni ticket, ni décision structurante) et ne conclut pas sur un contrat qu'il a écrit (DEC-260). Registre : `docs/DECISION_LOG.md` (Fred propose l'entrée, la session principale l'écrit ; « validée par le propriétaire » seulement avec sa citation datée).
- Lancés un par un, avec le contexte TRD utile dans le prompt ; ils lisent, le code est modifié par la session principale.

## Documentation après chaque sous-étape
- Mettre à jour `Plan architecte Simulafoot.md` (statut, commits), `docs/known_issues.md` et `docs/TRD_MAJ.md` (V1), ou `docs/PLAN_V2.md` et le ticket `.scratch/` (V2). Le PDF du TRD reste tel quel.

## Décisions
- Registre des décisions : `docs/DECISION_LOG.md`. Revue de la feuille de route du 17/12/2026 : partie 1, DEC-080 à DEC-089 (retraits, reports après la calibration, fusions, staging, bande de sanity `docs/SANITY_BAND.md`) ; partie 2, DEC-090 à DEC-098 (instruments de méthode CON-01, CAL-01, PER-01, ATT-01, SCE-01, VIS-01, POOL-01, chantier `.scratch/methode/` ; huit lots retirés) ; partie 3, DEC-099 à DEC-108 (coups de pied arrêtés avant la calibration, `docs/AUTHORED_RULES.md`, `docs/DETTES.md`, `L157` découpé au lancement, arbitrages 30 m/s, 90°, 1 m, 5 m, juste-à-temps). Suite du même jour : DEC-109 à DEC-111 (leviers par volume de CAL-01, VIS-07 en porte dure (reformulée le 24/12/2026, DEC-259), réserve « correctifs post-VIS-xx » de 25 h). Enchaînement : `docs/NEXT_ACTIONS.md`. Audit de la méthode du 24/12/2026 : DEC-256 à DEC-261.
