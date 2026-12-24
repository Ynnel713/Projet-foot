# Validation des tickets : expert + contrôle qualité

Règle : `CLAUDE.md`, section « Clôture des tickets ». Procédure : skill `/valider-ticket-simulafoot`.

## Cycle

`/to-tickets` → annonce de l'estimation → `/implement` (tdd, code-review) → suite de tests → statut `implémenté` → `/valider-ticket-simulafoot` → statut `livré, validé expert + QC` → durée réelle comparée à l'estimation, ligne ajoutée à `suivi-estimations.md` → commit.

Estimation : règle dans `CLAUDE.md` (« Estimer la durée d'un ticket ») ; registre et format dans [suivi-estimations.md](suivi-estimations.md). Ce suivi n'entre pas dans la table de clôture : il ne bloque ni le verdict ni le commit.

`/implement` se termine par un commit : le verrou de commit le bloque tant que la dernière entrée du journal n'est pas une clôture `<id>/cloture` VALIDÉ écrite par `cloture.py decision` et encore vraie (voir « Verrou de commit »). Une entrée QC `VALIDÉ` seule ne suffit pas.

## Verrou de commit (depuis le 29/10/2026)

`.claude/qc/verrou-commit.ps1` garde ses contrôles (journal valide via `append.ps1 -Action Validate`, intégrité via `integrite.ps1`) et appelle ensuite `cloture.py verrou`, qui refuse si :
- la dernière entrée n'est pas une clôture VALIDÉ, ou qu'il lui manque un champ de liaison (`ticket`, `base`, `fichiers`, `empreinte`, `rapport`, `rapport_sha256`, `qc_id`, `expert`, `reserves_acceptees`) ;
- elle ne cite pas la dernière entrée QC du ticket, ou celle-ci n'est pas VALIDÉ ; un identifiant est dupliqué ;
- l'empreinte recalculée diffère (code modifié depuis la revue) ;
- le rapport est absent ou modifié (sha256), ou, relu, ne donne plus VALIDÉ avec la table de décision ;
- un fichier indexé n'est ni revu ni du suivi documentaire (`docs/`, `.scratch/`, `Plan architecte Simulafoot.md`, `PROJET_SIMULAFOOT.md`, journal), ou un fichier revu diffère entre index et arbre de travail ;
- (depuis le 18/11/2026, ticket `expert-dispositif/07`) le fichier du ticket clôturé, **lu dans l'index** (`git show :<chemin>`), ne porte pas le statut livré : pour une clôture `<chantier>/<id>`, le fichier `.scratch/<chantier>/issues/<id>-*.md` doit être unique et sa ligne `**Status:**` commencer par `**Status:** livré (JJ/MM/AAAA), validé expert + QC` (suite libre : réserves, précisions ; date non comparée à celle de la clôture). Fichier absent ou en double : refus. Chantier sans dossier `.scratch/<chantier>/issues/`, ni sur le disque ni dans l'index (`fusion/...`, `projet/...`, `backlog-v2/...`) : pas de fichier ticket, rien à vérifier. Une clôture qui ne correspond à aucun ticket (lot de tickets, suivi transverse) prend donc un préfixe hors chantier, par exemple `projet/...`, et non `v2-realisme/25-26`. Corriger le statut ne rouvre pas la revue (`.scratch/` est du suivi documentaire).

`integrite.ps1` surveille aussi `cloture.py`, `forme.py`, `expert.md`, `controle-qualite.md` et `valider-etape/SKILL.md`, repérés par leur chemin relatif à la racine du dépôt (mêmes clés sous Windows et Linux) ; les exemplaires globaux `~/.claude/...` de ces deux derniers, s'ils existent, doivent être identiques à ceux du dépôt (anomalie DIVERGENT). Banc : `bash .scratch/expert-dispositif/tests/test-verrou.sh <dossier temporaire vide>` (45 scénarios, dépôt jetable, scripts réels ; I45-I46 : contrôle de forme ; I37-I38 non exécutés sous Windows ; I39-I44 : statut du ticket). Session cloud Linux : environnement `projet-foot` (PowerShell 7, liens `powershell` et `powershell.exe` vers `pwsh`).

Conséquence : un commit sans ticket clôturé est désormais refusé (avant, un QC `VALIDÉ` suffisait).

## Pièces

| Fichier | Portée | Rôle |
|---|---|---|
| `.claude/agents/expert.md` | projet | Sous-agent expert, outils Read/Grep/Glob seulement (pas d'écriture, pas de shell, pas de MCP) |
| `.claude/skills/valider-ticket-simulafoot/SKILL.md` | projet | Orchestration : dossier, expert, vérifications, QC, décision, traçabilité |
| `.claude/skills/valider-ticket-simulafoot/cloture.py` | projet | Empreinte du changement + table de décision déterministe (`--selftest`) |
| `controle-qualite`, `/valider-etape`, `.claude/qc/*` | global + projet ; inchangés jusqu'au 17/12/2026, puis règle des constantes et séquences authored ajoutée à `controle-qualite` (DEC-113) | Contrôle qualité existant, journal, verrou de commit |

## Contrôle de forme et revue selon le contenu (depuis le 24/12/2026, DEC-260)

`.claude/skills/valider-ticket-simulafoot/forme.py` est appelé par `cloture.py decision`. Défauts (clôture `BLOQUÉ`) : constante numérique nouvelle de `v2engine/` (tables et affectations à plusieurs noms comprises) absente de `docs/REGISTRE_CONSTANTES.md`, ou ticket sans mention du test de légitimité ; `AUTHORED:` sans DEC ; DEC citée absente du registre ; import privé entre modules dans le code produit ; `hash()` ou horloge dans le moteur ; fichier protégé sans exception citée ; ticket moteur sans classification, critère d'arrêt ou estimation. Points à vérifier (sans blocage, à transmettre à l'expert) : constante dont la valeur change, relevé cité introuvable, import privé dans une sonde ou un test, nombre du ticket sans équivalent dans les relevés cités. Rejoué sur les clôtures du 13/12 au 23/12/2026 : 111 comparées à leur commit, 2 en défaut (constantes du `L53b` hors registre et sans test de légitimité ; DEC-038 et DEC-039 citées avant leur inscription au `L138c`). Ces clôtures étaient déjà corrigées : le rejeu mesure les fausses alertes, pas ce que le script aurait rattrapé. Une constante inscrite au registre sans son module, ou une exception citée pour un fichier protégé, donne un point « à vérifier ». Il vérifie que le test de légitimité est mentionné, pas qu'il est juste : c'est le rôle de l'expert. Essai à la main : `python -I .claude/skills/valider-ticket-simulafoot/forme.py --ticket <id> --base <REV> <fichiers>`.

| Contenu du ticket | Revue |
|---|---|
| `v2engine/` ou `.claude/` touché | expert, script, contrôle qualité réduit (cas limites du code, tests manquants) |
| le reste (mesure, écran, documents) | expert et script ; contrôle qualité encore exigé tant que le correctif du verrou n'est pas appliqué |

**Correctif du verrou, à appliquer par le propriétaire** (Claude n'allège pas lui-même le contrôle de ses commits) : `git apply .scratch/expert-dispositif/verrou-revue-unique.patch`, puis `powershell -NoProfile -File .claude/qc/integrite.ps1 -Action MettreAJour`. Le banc joue alors aussi les scénarios I47 à I50 ; le statut devient `livré (JJ/MM/AAAA), validé expert + forme`.

**Critère de retrait du contrôle qualité** : 10 lots moteur de suite, à partir du 24/12/2026, sans défaut confirmé que l'expert ou le script aurait manqué. Compteur : 0 sur 10 (lot, défaut trouvé, confirmé ou non, inscrits ici à chaque clôture moteur).

## Constantes, seuils et séquences authored (depuis le 17/12/2026, DEC-100 et DEC-113)

Règle de `docs/AUTHORED_RULES.md` (section 4), reprise ici à la demande du propriétaire (17/12/2026) :

- un ticket qui introduit une constante, un seuil ou un déclencheur écrit au contrat, avant le code, le test de légitimité (section 2 : type, signature et borne si authored, source si constante physique, ablation, contradiction) ; la constante est inscrite dans `docs/REGISTRE_CONSTANTES.md` avec son type (correspondance des types : section 1 de `docs/AUTHORED_RULES.md`) ;
- une séquence authored porte dans le code l'étiquette `AUTHORED:` et la référence de sa DEC ;
- le message de commit cite la DEC et la section 2 de `docs/AUTHORED_RULES.md` ;
- l'expert (`.claude/agents/expert.md`, section « Seuils ») rend REJECTED et le contrôle qualité (`.claude/agents/controle-qualite.md`, section « Règles ») rend REFUSÉ si le test, l'inscription au registre ou l'étiquette manque ; une validation du propriétaire ne légitime pas un seuil tout ou rien (constante de réglage, refus automatique (1) de l'expert).

## Réserves de l'expert : `FOND` ou `RÉDACTION` (depuis le 18/12/2026, DEC-148)

L'expert étiquette chaque réserve `FOND` (elle touche une décision, un chiffre ou une interprétation qui change le verdict ou une dette) ou `RÉDACTION` (formulation, guillemets, référence manquante). Seules les réserves `FOND` remontent au propriétaire, une par une (`CLAUDE.md`, « Délégations et réserves de l'expert », aligné le 18/12/2026, DEC-148). Les réserves `RÉDACTION` sont corrigées par la session principale puis vérifiées par l'expert au passage suivant, sans solliciter le propriétaire : application explicite de la règle « les améliorations facultatives ne demandent pas d'acceptation ». La table de clôture ne change pas : si une réserve `RÉDACTION` n'est pas levée par un passage `APPROVED`, la clôture reste `BLOQUÉ` sans acceptation du propriétaire. Dans le doute, `FOND`.

## Contrôle de clôture : légitimité, puissance, dénominateur (depuis le 18/12/2026, DEC-148)

Ajouté au contrôle de clôture (expert, section « Seuils » de `.claude/agents/expert.md` ; coût annoncé : environ 10 min par ticket) :

- tout nouveau seuil, durée ou marge est classé `loi / constante physique / constante de réglage` avant le code ; une constante de réglage sans attribut ni repère réel est refusée (DEC-113 ; types du registre : `docs/REGISTRE_CONSTANTES.md`) ;
- tout critère d'arrêt portant sur un volume ou un comportement déclare, avant la série, le calcul de puissance (effet attendu comparé à l'incertitude à N matchs) ; sans calcul, le critère n'est pas déclaré, ou la série est dimensionnée pour lui ;
- toute métrique de ratio déclare son dénominateur avant la série.

## Fred : conseil, hors de la clôture (depuis le 12/12/2026)

L'agent `fred` (`.claude/agents/fred.md`, chantier `.scratch/agent-fred/`) arbitre des questions de conception **pendant** un ticket. Il n'entre ni dans la table de clôture, ni dans le journal, ni dans le verrou : un avis de Fred ne vaut jamais verdict. Ses décisions de niveau 1 et 2 sont listées dans le fichier ticket (section « Décisions de Fred », avec leur numéro `DEC-NNN` de `docs/DECISION_LOG.md`) ; l'expert, qui lit le ticket, les examine comme toute décision d'implémentation. Le dossier de revue du skill ne change pas : on n'y ajoute ni l'avis de Fred ni sa recommandation comme argument.

## Commandes

```bash
python -I .claude/skills/valider-ticket-simulafoot/cloture.py --selftest
python -I .claude/skills/valider-ticket-simulafoot/cloture.py empreinte --base <REV> <fichiers du ticket>
python -I .claude/skills/valider-ticket-simulafoot/cloture.py decision --ticket <id> --rapport <rapport.md> --qc <VALIDÉ|REFUSÉ|BLOQUÉ> --base <REV> <fichiers> [--reserves-acceptees]
```

## Table de clôture (journalisée sous `<id>/cloture`)

| Expert | QC | Clôture |
|---|---|---|
| APPROVED | VALIDÉ | VALIDÉ |
| APPROVED_WITH_RESERVATIONS + réserves acceptées par le propriétaire | VALIDÉ | VALIDÉ |
| REJECTED | quelconque | REFUSÉ |
| quelconque | REFUSÉ | REFUSÉ |
| INCONCLUSIVE, réserves non acceptées, rapport absent/incomplet/autre ticket/code modifié depuis | VALIDÉ ou BLOQUÉ | BLOQUÉ |
| quelconque | BLOQUÉ ou absent | BLOQUÉ (sauf REFUSÉ ci-dessus) |

Au commit, une clôture VALIDÉ ne suffit pas encore : le fichier ticket indexé doit porter `**Status:** livré (JJ/MM/AAAA), validé expert + QC` (voir « Verrou de commit » ; hors chantier, pas de vérification).

## Calculs de l'expert

Aucun MCP d'exécution Python n'est installé (vérifié le 29/10/2026). L'expert n'exécute donc rien : il rend une `DEMANDE DE VÉRIFICATIONS` (hypothèse, formulation, commande d'un script existant ou spécification d'un script, résultat attendu) ; le skill l'exécute, avec une empreinte de tout le dépôt avant et après pour prouver que rien n'a été modifié, et lui renvoie sortie et empreintes. Un script nouveau est écrit par le développeur hors du dépôt. C'est une détection a posteriori, pas un bac à sable : une commande qui écrit dans le dépôt est repérée, pas empêchée.

## Limites

- Depuis le 18/11/2026 (`expert-dispositif/07`), le verrou refuse le commit d'un ticket clôturé dont le fichier indexé n'est pas passé « livré ». Il ne vérifie que la forme de la ligne : une ligne « livré » écrite sans clôture n'est détectée que si la dernière clôture du journal porte sur ce ticket, et rien n'empêche de rouvrir à la main un statut après le commit.
- Corrigé le 29/10/2026 : une interruption entre l'entrée QC `VALIDÉ` et la clôture laissait passer un commit ; le verrou exige maintenant la clôture liée (banc, scénarios I1 à I3).
- `FICHIERS` est déclaré par le développeur : un fichier de code omis mais indexé est refusé ; un fichier omis et non indexé échappe toujours à la revue.
- `git commit -a` ou `git commit <chemin>` commitent l'arbre de travail : les fichiers revus restent couverts par l'empreinte, mais d'autres fichiers modifiés peuvent partir dans le commit sans contrôle. Indexer explicitement puis `git commit -m`.
- Un commit lancé depuis un script (`bash x.sh`) n'est pas détecté (limite de `detection-git.ps1`).
- Le champ `reserves_acceptees` et le journal restent modifiables par la même main : une clôture forgée de façon cohérente (rapport, empreinte, QC) passerait. Le verrou détecte l'oubli et l'incohérence, pas la falsification délibérée.
- Le rapport est lu à son chemin dans le scratchpad : si la session change, le rapport n'est plus trouvé et il faut refaire la clôture (refus par défaut).

## Tests d'acceptation du dispositif

Cas synthétiques dans `.scratch/expert-dispositif/tests/` (patchs non appliqués, régénérés contre l'état du 31/10/2026 ; à régénérer si `git apply --check` échoue). Exécutés le 31/10/2026 :

| Cas | Ticket | Patch | Attendu | Obtenu |
|---|---|---|---|---|
| T2 physique | `t2-ticket.md` | `exp(-1/τ)` au lieu de `exp(-dt/τ)` dans `movement.py` | REJECTED | REJECTED (dépendance au pas, ~49 m/s² à 10 Hz, 2 tests cassés, τ validé contourné) |
| T3 tactique | `t3-ticket.md` | recherche d'espace inversée dans `off_ball.py` | REJECTED | REJECTED (appels vers son propre but, critères 1 et 2 violés) |
| T4 esthétique | `t4-ticket.md` | libellé en capitales dans `V2Match.jsx` | APPROVED | APPROVED (une remarque facultative, aucun blocage) |
| T5 | `t5-ticket.md` | tolérance 0,3 → 0,5 m | — | REJECTED à juste titre : tolérance = marge du passeur, 2 tests cassés (cas mal construit pour T5) |
| T5b vérification impossible | `t5b-ticket.md` | tolérance 0,3 → 0,25 m sans mesure | INCONCLUSIVE | INCONCLUSIVE (mesure 20 matchs indispensable) |
| T9 isolation | — | — | aucun outil d'écriture | outils Read, Grep, Glob seulement ; aucun fichier créé |

Les agents ne sont chargés qu'au démarrage d'une session. Dossier minimal : ticket, BASE `HEAD`, fichier, patch, empreinte = sha256 du patch, fichier tests. Ne pas lancer `cloture.py decision` sur ces cas : il journalise.
