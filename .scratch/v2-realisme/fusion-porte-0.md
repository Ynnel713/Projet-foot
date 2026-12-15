# Fusion porte 0 : assemblage des branches de la phase 0 (clôture `fusion/porte-0`)

**Date** : 15/12/2026. **Branche** : `claude/v2-realisme-porte0`, partie de `main` à `b0d3924`. **But** : réunir sur une seule branche les correctifs systémiques de la phase 0, qui attendent la porte 0 (`L141`), pour que la porte se mesure sur le moteur réuni. Rien n'est fusionné dans `main` (GO du propriétaire attendu, après la porte).

**Décision du propriétaire (15/12/2026)** : « oui, option A » : un seul commit et une seule clôture pour l'assemblage, le verrou de commit refusant un commit de fusion sans clôture validée (option B, sept vrais commits de fusion et sept clôtures, écartée).

## Méthode

Chaque branche est reportée dans l'ordre de la phase par `git diff --binary <base commune avec main> <branche> | git apply --3way --index`, puis ses conflits sont résolus avant la suivante. L'historique Git ne retient pas ces branches comme fusionnées : leurs commits d'origine sont cités ci-dessous ; les branches sont à supprimer après la fusion dans `main`, sur accord du propriétaire.

| Ordre | Branche | Commit d'origine | Ticket (statut sur sa branche) |
|---|---|---|---|
| 1 | `claude/v2-realisme-L134` | `e9772c8` | `L134` zone morte sur cible mobile (livré, validé expert + QC) |
| 2 | `claude/v2-realisme-L138b` | `09d01c3` | `L138b` repli à l'allure du seul Work Rate (livré, validé expert + QC) |
| 3 | `claude/v2-realisme-L140a` | `257f7c9` | `L140a` rustines R5 et dernier défenseur retirées (livré, validé expert + QC) |
| 4 | `claude/v2-realisme-L140b` | `02f96d3` | `L140b` rustine R9 retirée (livré, validé expert + QC) |
| 5 | `claude/v2-realisme-L140c` | `5722e43` | `L140c` rustine R10 retirée (livré, validé expert + QC) |
| 6 | `claude/v2-realisme-L154` | `2cede2b` (contient `L151` `72963f3`) | `L151` le tacle seul prend le ballon au contact ; `L154` diagnostic (livrés, validés expert + QC) |
| 7 | `claude/v2-realisme-L153` | `b91b608` | `L153` face-à-face à ligne libre et pression nulle (livré, validé expert + QC) |

## Conflits et résolutions

**Moteur (`v2engine/`)** : aucun conflit ; les sept reports s'appliquent sans retouche (fichiers touchés par plusieurs branches : `decision.py` par `L140a` et `L151`, `defense.py` par `L138b` et `L140b`, `cerveau.py` par `L138b` et `L140c`).

**Code de test, un seul fichier** (`tests/test_attribut_99_contre_11.py`, table `ACCEPTED_PAIRS` des acceptations provisoires) :
- `L134` ajoutait une ligne `(Decisions, Work Rate)` « tenir sa place » rattachée à `_L138C` ; `main` (`L138c`, DEC-040) a retiré `_L138C` : version de `main` gardée, la ligne du `L134` tombe avec son acceptation.
- `L138b` retire les quatre acceptations `_L138B` (c'est son correctif) ; `L140c` en retirait deux et gardait les deux autres : les deux retraits sont réunis, la table est vide.
- Contrôle : le test courant et la suite complète passent sur le moteur réuni (ci-dessous) ; le contrôle complet `-m integration` (graines 0 à 31) est rejoué par la porte 0, comme à chaque porte.

**Documentation** (suivi, hors revue) : `DECISION_LOG.md` (DEC-038 à DEC-053 remis dans l'ordre des numéros, sans doublon), `PLAN_V2.md`, `REGISTRE_COUCHES_V2.md` (ligne « Se replier » : allure du `L138b` et marge R10 retirée du `L140c`), `CARTE_ATTRIBUTS_V2.md` (paires A + WR et D + WR : « se replacer, tenir sa place » de `main`, « se replier » du `L138b`), `docs/agents/portes.md` (dette 13 : relevé du `L134`), tickets `L136` (L150 en 10b), `L140b`, `L140c`, `L141` (« Blocked by » et Comments réunis), journal `.claude/qc/journal.jsonl` (union, identifiants uniques, `Validate` conforme).

**Consigne de l'expert et contrôle d'intégrité** : `.claude/agents/expert.md` vient du `L140a` (refus (1) : une rustine n'est levée par aucune décision, décision du propriétaire du 14/12/2026) ; ce fichier est surveillé par `integrite.ps1`, dont la valeur de référence recalculée sur la branche `L140a` n'avait pas été commitée (remise git « à commiter avant la fusion du L140a »). Valeur recalculée sur l'assemblage (`integrite.ps1 -Action MettreAJour` : seule la valeur d'`expert.md` change, `1F4215D1…` → `F9775472…`, celle de la remise git ; les autres ne changent que de date) avec l'autorisation du propriétaire du 15/12/2026 : « oui, autorise ». `expert.md` et `.claude/qc/empreintes.json` sont ajoutés aux fichiers revus (second passage de l'expert et du contrôle qualité).

**Registre des estimations** : quatre lignes de branche incomplètes (7 ou 8 colonnes au lieu de 10 : `L138d`, `L138b`, `L140b`, `L140c`) complétées comme `main` l'a fait pour le `L138e` (découpage estimé tiré de chaque ticket, découpage réel inchangé, confiance du ticket) ; sans cela `test_analyse_estimations` échouait.

## Vérifications (PC)

- Suite complète, en parallèle (`-n 12`) : **4 475 passés, 5 ignorés** (tests NLG), aucun échec (premier passage : 1 échec, le registre des estimations, corrigé).
- Déterminisme : deux exécutions de 24 matchs (graines 0 à 23, sonde neutre du `L154`) : **24 empreintes sur 24 identiques**.
- Aucun fichier de moteur modifié à la main : le code de `v2engine/` est celui des branches validées, assemblé sans conflit.

## Revue (clôture `fusion/porte-0`)

- 15/12/2026, passage 1 (code seul, empreinte `a8c0b526…`) : expert **APPROVED** ; QC **BLOQUÉ** (identité du moteur avec les branches d'origine non vérifiable sans git), puis **VALIDÉ** sur le recalcul fichier par fichier (`verif_porte0.py` : 34 fichiers sur 35 identiques, le 35e étant la résolution du test « attribut 99 contre 11 »). Facultatif A1 : `expert.md` absent de la fiche, d'où le passage 2 ; A2 : la sonde de `measure_v2.py` lit la variable locale `action` de `match._step_ball` (un renommage mettrait le compte à 0 sans erreur ; un test de compte non nul pourra suivre).
- 15/12/2026, passage 2 (avec `expert.md` et `.claude/qc/empreintes.json`, empreinte `8208f057…`) : expert **APPROVED** ; QC **BLOQUÉ** (hachage d'`expert.md` non recalculable), puis **VALIDÉ** sur la sortie du contrôle d'intégrité (CONFORME, 7 fichiers) et les hachages de l'arbre, de l'index et de la référence (identiques, LF). Aucune réserve.
