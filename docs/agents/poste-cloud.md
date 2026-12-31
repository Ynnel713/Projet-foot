# Poste cloud : développement depuis le 27/12/2026

**Décision du propriétaire du 27/12/2026** : « Fais en sorte que je puisse continuer tous les chantiers après ce ticket dans le cloud. Je ne pourrais plus utiliser le pc pour ca ». Le développement passe en session cloud (Claude Code sur le web ou l'application, dépôt `Ynnel713/Projet-foot`). `poste-pc.md` garde les règles de méthode des séries.

## Ouvrir une session

1. **Environnement : `projet-foot`**, jamais `Default`. Le verrou de commit s'exécute avant chaque commande par `powershell.exe` ; `projet-foot` a été préparé en novembre 2026 pour installer PowerShell 7 et les liens `powershell` / `powershell.exe` (`expert-dispositif/04`) ; à revérifier à la première session. Sans eux, toute commande est bloquée. Ne pas désactiver ni contourner le verrou : changer d'environnement.
2. **Branche : `claude/v2-realisme-staging`** (tout le travail de la phase 3, pas encore dans `main`). Une session ouverte sur `main` n'a ni le `L101`, ni le `L201`.
   Si l'application crée sa propre branche pour la session, vérifier qu'elle part du dernier commit de `claude/v2-realisme-staging` (sinon la remettre dessus avant tout travail), pousser dessus et donner son nom au propriétaire : la session suivante part alors de celle-là.
3. **Premier message de la toute première session** (à copier) :

   > Lis `docs/agents/poste-cloud.md`. Fais le contrôle de départ, puis la vérification complète de la section « Première session », sans rien modifier d'autre. Dis-moi simplement ce qui marche et ce qui manque.

4. Sessions suivantes : « Lis `docs/agents/poste-cloud.md`, puis reprends le ticket suivant de `docs/NEXT_ACTIONS.md` ».

## Contrôle de départ de chaque session neuve

```bash
git branch --show-current && git log --oneline -1
command -v powershell powershell.exe pwsh python python3 uv node   # tous attendus ; le verrou appelle `python`
powershell -NoProfile -File .claude/qc/integrite.ps1 -Action Verifier   # CONFORME attendu
uv sync && (cd simulafoot_nlg && uv sync)                               # si .venv manque
nproc && free -g | head -2
git rev-parse --is-shallow-repository                                   # si true : git fetch --unshallow (les séries « avant » lisent d'anciennes révisions)
```

Un point manquant se dit au propriétaire avant tout ticket. Puis la mise à niveau habituelle sur `main` (`CLAUDE.md`, « Branches et sessions »).

## Première session : ce qui reste à vérifier

Écrit depuis le PC le 27/12/2026, **sans avoir pu ouvrir de session cloud** : tout ce que ce guide dit de `projet-foot` (outils installés, verrou, durées, mémoire) vient de novembre 2026.

Déjà vérifié, sur le PC (27/12/2026) : une copie neuve de la branche prise sur GitHub (`55e01912`), sans aucun fichier local, passe la suite complète : 5 294 passés, 5 ignorés (`.scratch/v2-realisme/mesures/reprise-cloud-copie-neuve.txt`). Le dépôt est donc complet pour les tests ; cela ne prouve rien sur Linux.

1. Banc du verrou : `bash .scratch/expert-dispositif/tests/test-verrou.sh <dossier vide>` et `python -I .claude/skills/valider-ticket-simulafoot/cloture.py --selftest`.
2. Suite complète, durée notée. Attendu : aucun échec ; 5 294 passés et 5 ignorés sur le PC, soit 5 299 passés si `simulafoot_nlg/.venv` est installé. Un test qui échoue seulement sous Linux (valeur exacte, seuil) se diagnostique ; il ne se retire pas.
3. `bench_series 8 --processus <nproc>`, deux fois : valeurs identiques (déterminisme), durée par match, mémoire. Reporter les chiffres dans « Travail machine » et dans `CLAUDE.md`, au premier ticket clos.

## Commandes (équivalents de celles du PC)

| PC | Cloud |
|---|---|
| `.venv\Scripts\python.exe -m <module>` | `uv run python -m <module>` |
| `$env:PYTHONHASHSEED=0; … -m pytest tests -q -p no:cacheprovider -n 18` | `PYTHONHASHSEED=0 uv run pytest tests -q -p no:cacheprovider` |
| `powershell -File .claude/qc/append.ps1 …` | identique (lien vers `pwsh`) |
| `C:\simulafoot-series\<nom>` (worktree « avant ») | `/tmp/series/<nom>`, retiré à la clôture |
| `python -I …/cloture.py` | identique ; le verrou appelle `python` lui aussi : s'il manque, commit et push sont bloqués, le dire au propriétaire |

Les fiches et les scripts citent les commandes du PC : les traduire avec ce tableau, sans les réécrire.

## Travail machine

- **Processus** : `nproc`, sans dépasser le nombre de matchs. La limite de 18 vaut pour le PC seulement.
- **Séries de plus de 10 matchs : sur GitHub** (section « Séries sur GitHub »), jamais sur le poste seul. Sur le poste : lots de 25 matchs avec `--debut` (le processus principal garde toutes les valeurs : `bench_series 100` d'un bloc a été tué par manque de mémoire le 30/11/2026), puis réunion des listes « par match ».
- **Durée** : la mesurer sur 4 matchs avant d'annoncer une série, et l'annoncer. Repère du 30/11/2026, avec un moteur plus léger : 54 min les 100 matchs sur 4 cœurs (4 lots de 25), contre 10 min sur le PC. **Mesuré le 27/12/2026** (4 cœurs) : un match, 260 s de calcul, moteur et trois relevés ensemble ; 100 matchs, environ 1 h 50 ; 8 matchs du banc, 482 et 445 s, valeurs identiques, 1,63 Go ; suite complète 23 min 37 ; contrôle « 99 contre 11 » sur 32 graines, 14 min 26. Une tâche de fond s'arrête à 2 h : au-delà, reprise ou GitHub.
- **Dossier de lancement** : toujours la racine du moteur. Lancé d'ailleurs, le moteur ne trouve ni les entraîneurs ni les compositions, ne le dit pas, et joue un autre match.
- Un seul travail lourd à la fois ; code figé pendant qu'il tourne ; critères, tailles de série et contrôles inchangés. Une série trop longue se découpe, elle ne se raccourcit pas.

## Séries sur GitHub

**Suite de tests sur GitHub** (`format-court/01`) : `scripts/suite_github.py` (mode d'emploi en tête du fichier), 24 machines, 15 à 40 min selon la file ; `--avec docs api ui/src ui/package.json CLAUDE.md .scratch/v2-realisme/issues .scratch/format-court`. Un match court : environ 155 s par processus ; 200 matchs avec toutes les sondes : 25 lots de 8.

Décision du propriétaire du 27/12/2026 (« Plus de 7h par ticket n'est juste plus possible » ; « Oui, mets en place les séries sur GitHub Actions » ; « Oui, applique l'exception et envoie l'essai »). Dépôt public : machines standard gratuites, 20 travaux à la fois. **Mesuré** : 300 matchs (trois moteurs) en 34 min, contre environ 5 h ici.

1. Écrire `serie.json` (hors du dépôt ; format et exemple de champs : `scripts/serie_github.py`). `ref` vide : le code présent ; sinon une ancienne révision, jouée avec les outils présents.
2. `uv run python scripts/serie_github.py preparer NOM serie.json --avec <sondes>` : liste les fichiers, puis affiche la commande d'envoi. **Relire la liste : tout y devient public.** Le script fabrique un commit à part (`git commit-tree`), sans toucher à la branche ni à l'index.
3. Lancer la commande affichée, seule, telle quelle. C'est la seule forme d'envoi que le verrou laisse passer sans clôture (`refs/heads/mesure/…`, un commit désigné) ; `main`, la branche de travail et tout `git commit` restent fermés.
4. `… etat NOM`, puis `… recuperer NOM DOSSIER`. Un lot dont la machine s'est bloquée avant de jouer se relance seul (`gh api -X POST repos/Ynnel713/Projet-foot/actions/runs/<id>/rerun-failed-jobs`), mêmes graines, même code. Au-delà d'environ 200 lots relancés, GitHub peut refuser les listes de 100 travaux (erreur 502, 28/12/2026) : les demander par 30 (fait dans `jobs_of` au `L106`). Le résultat revient par le journal du travail « reunir », avec empreinte ; un journal coupé, un fichier manquant, ou deux contenus différents sous un même nom, est refusé : le réseau du poste n'atteint pas l'hébergeur des fichiers de GitHub.

- **Égalité vérifiée** : 8 matchs du même moteur (`L100a1`, graines 0 à 7), trois relevés identiques sur GitHub et sur le poste. À refaire si l'image `ubuntu-24.04`, Python ou une dépendance change : joindre 8 matchs déjà joués à la série.
- Règles inchangées : critères et contrôle de sonde avant l'envoi, tailles de série, rejeu 100 à 199, avant et après sur les mêmes graines. Une branche `mesure/…` ne se fusionne jamais ; elle garde le code exact d'une série.
- Moins de séries, à mesure égale : tous les relevés d'un ticket sur les mêmes matchs ; l'« après » d'un ticket sert d'« avant » au suivant si le moteur n'a pas changé (empreinte vérifiée).

## Références : Linux contre Windows

À graine égale, un match joué dans le cloud n'est pas celui du PC (détail : `poste-pc.md`). En conséquence :
- toute comparaison avant/après joue **les deux** séries dans le cloud ;
- le premier ticket moteur rejoue donc sa base dans le cloud : ne pas apparier un « après » du cloud à un relevé du PC (`L101-*`, `L201-*`) ;
- **fait au `L106` (28/12/2026, DEC-322)** : relevés `L106-porte1-0-99-banc.json`, `L106-porte1-100-199-banc.json`, `L188-cloud-100.json`, `L106-l188-100-199-banc.json`, `L106-avant-0-99-trace.json` et `L106-avant-100-199-trace.json` (`d26dc1aa`), dans `.scratch/v2-realisme/mesures/`. Consigne d'origine : avant la porte 3 (`L106`), rejouer dans le cloud, mêmes révisions et mêmes graines, par une DEC datée avant la série, les références mesurées sur le PC que cite la règle commune de `portes.md` :

| Référence | Relevés du PC | À rejouer |
|---|---|---|
| Porte 1, 12 lignes de la batterie | `L142-cand-banc-100.json`, `L142-cand-banc-g100-199.json` (`236986c`) | graines 0 à 99, puis 100 à 199 |
| Ballons libres (n° 18), courses rapides (ligne 9) | `L188-apres-100.json`, `L188-apres-rejeu-100-199.json` | idem, si la DEC à prendre avant la porte 3 garde ce déplacement provisoire |
| Référence propre de la porte (révision d'avant la phase) et `ECRAN-01` | relevés cités par le contrat de la porte | les deux moteurs dans le cloud |
| Fidélité aux attributs (`ATT-02`) | séries `ATT-02a`, `b`, `d`, `e` | le candidat seul est rejoué ; ses effets se lisent en eux-mêmes, sans apparier au PC |

- chaque relevé porte sa machine : « cloud » ou « PC ».

## Ce qui n'est pas sur GitHub

| Contenu | Où | Pour s'en passer |
|---|---|---|
| Gros relevés de séries (environ 22 Go, `.scratch/*/mesures/`) | PC seulement | les conclusions sont dans les fiches et les journaux suivis ; un relevé brut se rejoue depuis son commit et ses graines ; un fichier de `mesures/` cité par une fiche peut donc manquer : le vérifier par `git ls-files`, ne pas conclure à une erreur. Ajoutés à Git avec ce guide : 16 sondes `.py` anciennes et 8 petits relevés (`ATT-02d-avant`, `ATT-02d-apres`, `ATT-02e-serie`, `L134-tirage`, `L134-zone-morte`, `L146-faute-100`, `L148a-km-passe1-100`, `L23b-essai2`). `L54b2b-reel.json` (tiré de SkillCorner, lu par `scripts/sonde_largeur.py`) reste sur le PC : à recalculer après téléchargement |
| `data/externe/skillcorner`, `metrica` (données réelles) | PC, ignoré par Git | `uv run python -m scripts.suivi_reel telecharger` |
| `data/externe/statsbomb` | PC, ignoré par Git | archive du dépôt public `statsbomb/open-data` |
| `data/externe/fifa` (32 rapports PDF) | PC, ignoré par Git | page des rapports de la phase finale 2026, fifatrainingcentre.com |
| 58 logos du pack TCM27 | PC seulement | un écusson manque à l'écran, sans effet sur le moteur |

Règle inchangée : **ne jamais commiter `data/externe` ni ces logos** (dépôt public, licences sans redistribution). Un téléchargement se demande au propriétaire, avec source et taille.

## Tableau des tickets restants

`tickets-restants-2026.xlsx`, à la racine, est suivi par Git depuis le 27/12/2026 (DEC-302, décision du propriétaire). **Il est public** : aucune donnée personnelle, ni dans les cellules ni dans les propriétés du fichier. Contenu à jour au 31/12/2026, après le `format-court/01`.
- Ce qu'il faut y changer à la fin de chaque ticket : `CLAUDE.md`, « Terminer une tâche », point 7.
- Le modifier avec `openpyxl` (`uv run python`), sans toucher aux formules ni aux styles, puis le rouvrir pour contrôler les cellules changées. S'il a été ouvert dans Excel, vider `wb.properties.lastModifiedBy` : Excel y écrit le nom de l'utilisateur.
- **Avant la revue de clôture**, et l'inscrire dans `FICHIERS` : sinon le verrou refuse le commit (« fichiers indexés non revus »). Une modification après la revue la rouvre.
- « Commit source » de la Synthèse : le dernier commit avant celui du ticket, suivi du ticket livré (exemple : « eb8a7961 + `L100a1` »).
- Git ne montre pas les cellules d'un classeur : joindre au dossier de l'expert et du contrôle qualité la liste des cellules changées, obtenue par la commande ci-dessous.
- Fichier binaire : Git ne fusionne pas deux versions. Une seule session à la fois le modifie ; en cas de conflit, garder une version et y reporter les lignes de l'autre.
- Si le propriétaire veut le lire : le lui envoyer dans la session, ou il le télécharge depuis GitHub (branche de travail) et l'ouvre dans Excel, qui recalcule les totaux ; un simple aperçu peut les montrer vides.

```bash
git show HEAD:tickets-restants-2026.xlsx > /tmp/avant.xlsx
uv run python - /tmp/avant.xlsx tickets-restants-2026.xlsx <<'EOF'
import sys, openpyxl
a, b = ({(w.title, c.coordinate): c.value for w in openpyxl.load_workbook(p) for r in w for c in r} for p in sys.argv[1:])
for k in sorted(a.keys() | b.keys()):
    if a.get(k) != b.get(k):
        print(k, "|", a.get(k), "->", b.get(k))
EOF
```

## Verrou et sauvegarde

- `git add` et `git commit` dans deux appels séparés ; commit juste après la clôture `VALIDÉ`, push juste après.
- Le verrou bloque aussi `git push` tant que la dernière clôture n'est pas prouvée, et le rapport de l'expert vit dans le dossier temporaire de la session qui l'a produit. Une session neuve ne peut donc pousser qu'après sa propre clôture. Une fusion dans `main` (toujours sur GO) se fait dans la session de la clôture, ou après la suivante.
- Un travail non poussé n'existe que dans la session cloud (le code envoyé sur `mesure/…` en est une copie partielle) : reprendre **la même session** jusqu'à la clôture du ticket, préférer des tickets courts, ne pas supprimer une session qui a un ticket en cours.
- `FICHIERS` d'une clôture = code (`v2engine`, `tests`, `scripts`, `api`, `ui`), `.claude/` (hors journal) et `CLAUDE.md` s'ils changent, et `tickets-restants-2026.xlsx`, mis à jour à chaque ticket ; jamais `docs/` ni `.scratch/`.

## Consignes du propriétaire (reprises de la mémoire locale du PC)

- **Tout en français**, messages, questions, boutons et récapitulatifs, en mots simples : l'effet à l'écran d'abord. Les questions tiennent dans le message final.
- **Questions techniques** : avis de Fred d'abord, puis question au propriétaire avec cet avis et ce qui se passe s'il se trompe. Aucune rustine.
- **Délégations** : valables pour les tickets nommés seulement. **En cours depuis le 27/12/2026** (DEC-312), pour le `L100e` et les tickets suivants, jusqu'à indication contraire : « Finis ce ticket puis enchaîne automatiquement avec les tickets suivant. Je valide automatiquement les recommandations des experts donc enchaine sans me solliciter jusqu'à indication contraire ». Les recommandations de l'expert et de Fred (réserves `FOND`, niveau 3) s'appliquent sans solliciter, chacune citée dans le ticket et au rapport. Inchangé : verdicts, critères d'arrêt, portes, verrou. Fusion dans `main` sur « GO » explicite seulement.
- **Prudence du porteur** : plus la perte coûte, plus il joue sûr, à tous les postes ; jamais une règle par poste (`L97`).
- **Passing** : un grand passeur se voit au timing, à la précision et au dosage.
- **Entente collective** : une passe sans appel non lue est une mésentente ; les grandes équipes sont coordonnées. La lecture du receveur se modélise.
- **Style d'un joueur** : qui il est (points forts), jamais une consigne d'équipe ni un rôle tactique (`.scratch/v2-styles-joueurs/spec.md`).
- **Sondes** : ne jamais rappeler une fonction du moteur qui tire au sort (`offside.perceived_defence_line`, flux de `v2engine/flux.py`) ; relever la valeur que le moteur a tirée, et vérifier la neutralité sur un match court.
