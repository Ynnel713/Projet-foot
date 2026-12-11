# L121a: Outillage des portes (fichier des seuils, script du tableau)

**Origine :** découpage du `L121` (décision du propriétaire du 11/12/2026 : « Découpage L121a / L121b : accepté ») ; contrat de la porte A validé le 11/12/2026 après deux corrections bloquantes du propriétaire (charge MDC et MC contre la base d'après le `L117` ; seuil absolu des buts sur second ballon).

**What to build :**
1. `docs/agents/portes.md` : règle commune (appariement par graine, Holm dans la famille, bande de 5 % ou seuil absolu, alerte rejouée sur les graines 100 à 199, lecture seule, exceptions pour les dettes acceptées) et contrat de la porte A (25 tests, exceptions figés et charge MDC/MC, lecture seule, écarts du `L105`).
2. `scripts/porte.py` : lit les relevés JSON du banc et des sondes (traces, suivi, bloc), apparie par graine, applique Holm et les bandes, rend le tableau (vert, alerte, rouge) ; réutilisable par les portes B et D (une liste de lignes par porte). Généralise `mesures/L119b-appariement.py`.
3. Sonde du bloc : **part des replacements jugés urgents** (A3 de l'expert du `L105`), lecture directe de l'effet du `L105`.
4. `CLAUDE.md`, puce « Portes » : renvoi à `docs/agents/portes.md` confirmé (le fichier existe).

**Blocked by :** `L105`. **Débloque :** `L121b`.

**Status:** livré (11/12/2026), validé expert + QC

## Estimation

**3 h 40** = travail 2 h 20 (`portes.md` 30 min, script 50, tests 30, part des urgents 20, `CLAUDE.md` 10) + clôture complète 80. Confiance : moyenne. Temps machine à part : suite complète.

## Acceptance criteria

- **Classification** : local (outillage, aucun fichier de `v2engine/`).
- **Critère d'arrêt** : une métrique de la porte A impossible à produire sans toucher au moteur : retour au propriétaire.
- [x] `docs/agents/portes.md` commité, seuils et bandes posés avant la série
- [x] `scripts/porte.py` testé (Holm, bande, seuil absolu, sens, appariement, exception de référence)
- [x] Sonde du bloc : part des replacements urgents, testée
- [x] `CLAUDE.md`, puce « Portes » : renvoi vérifié
- [x] Suite complète passée

## Comments

**11/12/2026, réalisation (PC)** :
- `docs/agents/portes.md` : règle commune et contrat de la porte A, écrits avant les séries de la porte (corrections bloquantes du propriétaire intégrées : charge MDC et MC contre `L117-apres-100.json` ; buts sur second ballon, seuil absolu 0,05 par match ; figés apparié par graine contre `L119d-bloc-100.json`, dans la famille de Holm ; coulissement « pas de dégradation depuis le `L116` » ; sauts de ligne « dette connue, non-régression » ; écarts du `L105` dans l'ordre de priorité).
- `scripts/porte.py` (porte A : 25 lignes testées + 2 lignes « info » MDC et MC contre `main`) ; `tests/test_porte.py` (Holm, bande et seuil absolu, appariement par graine, verdicts rouge, alerte, vert, info, contrat de la porte A, lancement sur fichiers).
- Sonde du bloc : part des décisions de replacement jugées urgentes (`ThreatRead.sprinting`), par poste ; test (8 min, graine 0 : 22,9 %).
- `CLAUDE.md`, puce « Portes » : renvoi à `portes.md` et `scripts/porte.py`.
- Essai à blanc du script sur les relevés existants (moteur inchangé ; traces et suivi du candidat pas encore joués) : extraction des 27 lignes sur 100 graines (78 pour MDC et MOC, postes absents de certaines formations). **Lu après le gel du contrat, sans le modifier** : la course rapide des DC ressort à + 5,8 % contre `50b077c` (significatif après Holm) ; elle sera rejouée sur les graines 100 à 199 au `L121b`.
- Suite complète PC : 4 424 passés, 5 ignorés (NLG).
- Leçon ajoutée (section 9 de `revision-feuille-de-route.md`) : réserve « à relire à la porte A » sans référence (`L117`).

**11/12/2026, passage 1** : expert `REJECTED` (rapport `mesures/L121a-expert-1.md`). A1 [bloquant] : la ligne 4 (cibles à 10 m/s) divisait les discontinuités des deux camps par le seul temps du camp défense ; A2 [réserve] : la part des urgents comptait les décisions de replacement en possession (jamais urgentes par construction) ; A3 [facultatif] : le dénominateur compte des pas de cerveau (du temps), pas des décisions. **Corrigé** : ligne 4 sur le camp défense seulement (`porte._discontinuities`, libellé et `portes.md` précisés : définition rendue cohérente avec « sans ballon », avant toute série de la porte) ; part des urgents limitée aux situations sans ballon (`sonde_bloc.WITHOUT_BALL`, comme la sonde des traces) et renommée « part du temps de décision » ; tests `test_line_4_reads_the_defending_side_only` et `test_urgent_share_counts_replacements_without_the_ball_only`.

**11/12/2026, passage 2** : expert `APPROVED` (rapport `mesures/L121a-expert-2.md` ; A1 facultatif : garde contre `secondes` nul dans `porte._discontinuities`, sans effet sur un match de 90 min, non appliqué), QC `VALIDÉ` ; décision de clôture VALIDÉ. Suite complète PC : 4 426 passés, 5 ignorés (NLG).
- Temps réel : environ 2 h 40 (contrat et `portes.md` 45 min, script et tests 40, part des urgents 20, corrections du passage 1 20, clôture en deux passages 35) contre 3 h 40 estimées (− 27 %) ; temps machine à part : deux suites complètes (8 min).
