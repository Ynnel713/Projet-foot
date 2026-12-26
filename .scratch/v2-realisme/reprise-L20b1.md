# Prompt de reprise — `v2-realisme/L20b`, étape 2 (L20b1, fermer l'intérieur)

À coller dans une nouvelle session Claude Code ouverte sur `C:\simulafoot`, branche `claude/v2-realisme-staging`.

---

Tu reprends le ticket `v2-realisme/L20b` (phase 2, défense), étape 2 = correctif **L20b1** (« fermer l'intérieur »), là où la session précédente s'est arrêtée le 20/12/2026. Réponds toujours en français. Applique `CLAUDE.md`, en particulier : aucune rustine ; Fred d'abord pour toute question technique, puis le propriétaire ; contrat écrit avant chaque série ; 18 processus au plus ; un seul travail lourd à la fois ; clôture par `/valider-ticket-simulafoot` ; commit puis push sur la branche, jamais de merge sur `main` sans GO. **L20a1 (commit `f3c0d672`) ne fusionne pas avant la porte 2** : ne propose aucun merge de la branche.

## À lire d'abord
- Ticket : `.scratch/v2-realisme/issues/L20b-cadrage-en-un-contre-un.md`. Il contient le lancement, l'inventaire, l'étape 1 (contrat amendé par Fred, DEC-179, et résultat), DEC-180 avec les décisions du propriétaire, l'étape 0 du L20b1, DEC-181 et le contrat du correctif L20b1 (critères 1 à 5, critère d'arrêt ; critère 2 amendé avant la série).
- Décisions : `docs/DECISION_LOG.md`, DEC-179, DEC-180 et DEC-181.
- Dettes : `docs/DETTES.md`, D-46 (temporiser, porteur `L20b2`) et D-17 (mise à jour).
- Sonde : `.scratch/v2-realisme/mesures/l20b_sonde_cadrage.py`. Elle hérite de `l20a3_sonde_conduite.py`, qui hérite de `l20a2`, et fonctionne avec l'ancien comme avec le nouveau moteur (import optionnel de `SHOT_LANE_RANGE_M`).

## État du code (rien n'est commité depuis `cc01e79d`)
Fichiers modifiés, non indexés :
- `v2engine/defense.py` — correctif L20b1 :
  - `carry_point` : point atteint par une conduite de `DRIBBLE_REACH_M` (10 m, importé de `decision.py`, paramètre partagé avec le porteur) vers le centre du but défendu, borné au but.
  - Dans `DefensiveRoles.update` : si aucun receveur n'est lu, ou si `danger(carry_point) > danger(receveur lu)`, alors `press_point(..., aim=but)` ; sinon, arc vers le receveur lu.
  - Retirés : `SHOT_LANE_RANGE_M` (25 m), `_reads_shot` et `shot_lanes`.
- `tests/test_v2engine_pressing.py` : les deux tests de la ligne de tir sont remplacés par quatre tests de la nouvelle loi. Les 16 tests du fichier passent. **La suite complète n'a pas été passée.**
- `docs/REGISTRE_CONSTANTES.md` (`SHOT_LANE_RANGE_M` retiré, `SHADOW_M` à requalifier), `docs/REGISTRE_COUCHES_V2.md` (ligne Presser), `docs/DETTES.md` (D-17, D-46), `docs/DECISION_LOG.md` (DEC-179 à DEC-181), le ticket.
- `.claude/qc/empreintes.json` était déjà modifié avant ces sessions : n'y touche pas et ne le commite pas.
- Le tableau `tickets-restants-2026.xlsx` n'est pas encore mis à jour pour L20b.

## Mesures déjà faites (PC, dossier `.scratch/v2-realisme/mesures/`)

**Étape 1** (`L20b-sonde-200`, 200 matchs) :
- H1 −20,3 points, « fermer l'intérieur absent ». **Cette conclusion est maintenant non établie** : voir plus bas.
- H2 +0,0 point : temporiser absent.
- H3 −0,107 : sortir fort absent.
- H4 37,6 % : un autre défenseur presse le point de réception.

**Étape 0 du L20b1** (`L20b1-etape0-100`) : 99,7 % des pas viennent de la ligne de passe lue.
- Base des changements de côté fermé : 0,706 ± 0,013 par épisode.
- Base du critère 2 : −1,8 [−2,7 ; −0,9].

**Candidat L20b1** :
- Sonde (`L20b1-apres-sonde-100`) :
  - critère 1 en **échec**, H1 −17,1 [−18,2 ; −16,0] contre un seuil de +5 ;
  - critère 2 en **échec**, +3,1 [+2,1 ; +4,0], sens inverse ;
  - pas « conduite fermée » : 36,9 % ;
  - bascule tenue : 0,640.
- Gardes (`L20b1-apres-100.json` contre `L20a1-v4-apres-100.json`, même moteur de base ; `L20b1-comparaison.log`) :
  - critère 4 tenu, pas de retrait : passes en profondeur 17,94 → 15,37 par match, tirs en face-à-face 3,90 → 2,59, face-à-face du gardien 20,69 → 17,73 ;
  - batterie des 12 indicateurs dans sa bande. Deux sont au bord : récupérations après pressing en 5 s −4,7 %, distance au-dessus de 19,8 km/h −4,8 %.
  - Témoins en forte baisse : buts 6,26 → 4,70 par match, tirs 17,67 → 13,21 par équipe (baisse rapportée sans alerte, règle 4). Passes réussies 83,3 → 84,9 %, pertes de balle 240,5 → 229.
- **Ces séries échouées restent au dossier, non effacées** (condition du propriétaire).

## Diagnostic de Fred (niveau 3) : instrument démenti
- `h1_sign` (sonde, environ lignes 96-99) mesure la **rotation** de la cible par rapport à l'approche directe, pas sa **position finale** par rapport à la ligne porteur → centre du but.
- Un presseur venu de l'axe qui rejoint la ligne porteur → but (il ferme alors l'intérieur au sens football) est compté « extérieur ». Les critères 1 et 2 ne disent donc rien de « fermer l'intérieur ».
- Conséquences :
  - la conclusion H1 de l'étape 1 devient « non établi » ;
  - le classement de l'étape 0 reste valide, mais pas la phrase « le côté vers la touche vient de la ligne de passe » ;
  - les critères 3 et 4 et la garde de bascule restent valides.
- Leçon pour la section 9 : un instrument de rotation ne mesure pas une position ; il faut tester l'instrument sur le cas qui doit passer avant la série.

## Décision du propriétaire (20/12/2026), à citer mot pour mot dans le ticket et dans une DEC-182
> « A, sous condition : la mesure corrigée est pré-enregistrée avant de tourner (situations, dénominateur, définition « entre le porteur et le but », comparaison ancien/nouveau moteur) ; la série échouée reste au dossier, non effacée. Le seuil « moins d'une fois sur deux » de Fred n'est pas une loi : soit il est justifié avant la mesure comme fréquence minimale d'intérêt, soit la mesure reste descriptive sans seuil binaire. Le correctif reste sur la branche, non fusionné. Si la mesure corrigée ne confirme pas le défaut, retrait ; si elle le confirme, clôture sur cette mesure, sans nouvelle version. »

## Ce qu'il reste à faire, dans l'ordre
1. Écrire dans le ticket :
   - l'échec des critères 1 et 2, avec les chiffres ci-dessus ;
   - le diagnostic de Fred ;
   - la décision du propriétaire citée.
   Ajouter DEC-182 (Fred niveau 3, validée par le propriétaire avec sa citation) et la leçon en section 9 de `docs/agents/revision-feuille-de-route.md`.
2. **Pré-enregistrer la mesure corrigée** dans le ticket, avant tout code de sonde. À fixer :
   - **situations** : porteur dans un couloir latéral, presseur à 3 m ou moins, pas où la conduite menace plus que la passe lue. Cette condition, `danger(carry_point) > danger(receveur lu)`, est recalculée dans la sonde pour pouvoir la lire aussi sur la base ;
   - **dénominateur** : les pas, avec intervalle par grappes de matchs ;
   - **définition de « entre le porteur et le but »** : cible du presseur sur la ligne porteur → centre du but ou côté axe (`inner_angle(cible) ≥ 0`, avec une tolérance à justifier ou sans tolérance) = intérieur fermé ; côté touche = ouvert ;
   - **comparaison** : ancien moteur (base, révision `cc01e79d`, série dans un worktree sparse sous `C:\simulafoot-series\`, sans `.scratch/` ; le JSON s'écrit dans le dossier principal) contre nouveau moteur (candidat), graines 0 à 99, appariées par graine ;
   - **critère 2'** : effet sur le porteur, pas séparés selon la nouvelle définition, écart à la base apparié ;
   - **seuil** : soit Fred justifie avant la mesure une fréquence minimale d'intérêt, sourcée ou argumentée (à soumettre au propriétaire), soit la mesure reste descriptive, sans seuil binaire. Dans ce second cas, écrire avant la série comment « confirme / ne confirme pas le défaut » se lira : par exemple, la part « ouvert » de la base comparée à celle du candidat, dont l'intervalle de l'écart apparié est entièrement sous 0. Faire relire ce contrat par Fred (niveau 1 ou 2) avant la série.
   - **autotest obligatoire** : un presseur venu de l'axe qui rejoint la ligne doit être compté « fermé » ; un presseur côté touche qui reste côté touche doit être compté « ouvert ».
3. Adapter la sonde, puis vérifier :
   - autotests verts ;
   - sur la base : empreintes identiques à `L20a3-sonde-100.json` (neutralité) ;
   - essai de 2 matchs, puis les deux séries (environ 13 min chacune, timeout d'environ 30 min, `--processus 18`).
4. Appliquer la règle telle qu'écrite :
   - si le défaut n'est pas confirmé : **retirer le correctif**. Restaurer `defense.py`, les tests et les registres comme à `cc01e79d`, sans perdre la doc du ticket. Le défaut d'origine est documenté comme point de départ, avec la dette et le porteur selon DEC-108 ;
   - si le défaut est confirmé : **clôture sur cette mesure, sans nouvelle version**. Le correctif reste systémique et attend la porte 2.
5. Passer la suite complète :
   `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider -n 18`
   L'attendu de la dernière fois (PC) est 4 546 passés et 5 ignorés ; il bouge avec les tests remplacés. Vérifier aussi le déterminisme : deux exécutions, mêmes empreintes.
6. Mettre à jour `docs/PLAN_V2.md`, `docs/NEXT_ACTIONS.md`, `docs/agents/suivi-estimations.md` (estimation de l'étape 1 environ 2 h 30 ; étape 2 à estimer et à annoncer au démarrage) et `tickets-restants-2026.xlsx` : créer L20b2 et L20b3 seulement à la reprise, DEC-108 ; ajouter des onglets « livrés » et « Fait ».
7. Clôture : `/valider-ticket-simulafoot` (expert + QC ; ticket avec code moteur, donc clôture complète, jamais allégée). Puis commit et push sur `claude/v2-realisme-staging`, sans merge.

## Suites prévues (ne pas créer de ticket avant leur reprise, DEC-108)
- `L20b2`, temporiser : principe accepté (« Oui, mesurer d'abord »). Mesure à situations comparables d'abord. La distance gardée et la définition du soutien sont à proposer au propriétaire. Le risque R1 Aggression / Decisions est à examiner. Il passe après L20b1.
- `L20b3`, sortir fort et coller : diagnostic de cause, mesure seule, en fin de phase 2, avant `L54`.
- Ordre de la phase 2 : L20b → L23 → L99 → L152 → L164 → L52 → L93 → L65 → L55 → L57 → L186 → L54 (porte 2).
