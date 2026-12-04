# 11u: Tacle gagné : possession propre ou ballon dévié

**Chantier :** `v2-realisme` (audit duels, protection de balle, jeu dos au but, 26/11/2026). **Priorité :** P1 (beaucoup de duels finissent en ballon qui traîne, pas en possession propre). **Catégorie :** exécution.

**Constat vérifié (26/11/2026) :** un tacle gagné donne toujours le ballon au tacleur, arrêté à ses pieds (`match.py`, branche `result.won` : `ball.holder = challenger.name`, `ball.velocity = Vec2(0, 0)`). Le 04b a déjà rendu la perte en conduite variable (dépossession ou ballon libre), pas le tacle. Le tacle glissé (04j) annonce une issue distincte sans dire où part le ballon.

**What to build:** l'issue d'un tacle gagné se partage entre **possession propre** (comme aujourd'hui) et **ballon touché, pas maîtrisé** : il part selon la déviation au contact (05d), à une vitesse et dans une direction qui dépendent de l'angle d'approche (11d) et du type de tacle (debout, glissé du 04j). Le ballon libre se dispute normalement (chasseur du 11l, duel au sol du 11t). Tackling relève la part de possession propre (« récupère proprement » selon la carte), sans changer la chance de gagner le ballon.

**Attributs :** Tackling (part de possession propre, à placer dans un contexte du registre `v2engine/contextes.py` : la réussite du tacle et sa propreté sont deux effets, à justifier contre R1).

**Repris du `fusion-sur-main/04a1` (29/11/2026, réserve A2 de l'expert)** : aucune touche ne naît aujourd'hui d'un tacle gagné ni d'une perte au contact (0 sur 149 touches, 12 matchs du banc ; le duel d'épaule en produit 8 ; touches 12,4 par match contre environ 42 en réalité) ; avant le code, fixer le gain attendu en touches par match (chiffre réel de la part des touches nées d'un duel : à chercher, sinon « non trouvé ») et le vérifier avec `.scratch/fusion-sur-main/mesures/04a1-touches.py`.

**Constantes à proposer avant le code :** part de possession propre à Tackling 11, 55, 99 ; par type de tacle (le glissé déviant plus souvent). Chiffre réel : non trouvé à ce jour (part des tacles réussis où l'équipe du tacleur garde le ballon).

**Blocked by:** 05d, 11d (livrés) ; 04j pour le volet glissé. → lots : `L19`

**Bloque :** 04q (validation) ; `11t` (issues communes), `04s` (retournement raté : ballon contré), `04o` (issue du retournement raté), `15e`, `v2-collectif/22a` (ajouté le 29/11/2026, fusion). → lots : `L26`, `L23`, `L24`, `L57`, `L80`

**Status:** fusionné dans `L22` (04/12/2026, `.scratch/v2-realisme/issues/L22-chasseur-de-ballon-libre-et-tacle-gagne.md`, décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)) ; statut précédent : à faire (constantes à proposer avant le code)

## Ajout (fusion du 29/11/2026)

Élargi au contenu du `11w` (branche, 24/11/2026, éléments du propriétaire sur les duels, point 3 « les issues possibles d'un duel ») : une **seule résolution des issues** pour le tacle, le duel d'épaule (`11c`) et le ballon disputé (`11t`) : **gain net** (le gagnant maîtrise et enchaîne ; la part de possession propre selon Tackling, ci-dessus, en est le cas du tacle) ; **ballon contré** (le contact touche le ballon sans le maîtriser ; il part libre selon la déviation du `05d` et devient un second ballon, `15e`) ; **perte** (le porteur garde le ballon mais recule ou perd sa course, contact perdu du `12c`) ; **faute** (règles existantes, `match._foul`, gravité `21b`). La part de chaque issue vient de l'écart de qualité déjà calculé par chaque duel (net pour un écart large, contré pour un écart serré), sans changer la chance de gagner le duel. Le ballon qui échappe au porteur sans duel (`11n`, Balance) reste distinct : pas de double comptage. Facultatif A4 de la clôture `projet/tickets-duels` : le critère « même graine, même gagnant » ne vaut que duel par duel, en scène ; tirer l'issue sur un flux séparé pour le tenir sur un match. Mot « perte » : « duel perdu, le porteur conserve » (facultatif A3). Texte complet : `11w-issues-du-duel.md` (clos).

**Estimation révisée (29/11/2026, fusion)** : 1 h 40 + 40 min (trois duels au lieu du tacle seul, issue « perte », flux séparé) = 2 h 20 ; au-delà du seuil de 2 h : découpage à examiner au lancement (tacle d'abord, puis duel d'épaule et ballon disputé).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 35 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications (50 matchs appariés) | 25 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Hypothèses : seule la branche `result.won` du tacle change ; la déviation du 05d s'applique telle quelle.
Temps machine, non compté : suite complète ; série appariée de 50 matchs.

## Acceptance criteria

- [ ] Constantes validées par le propriétaire avant le code
- [ ] Scène : Tackling 90 contre 40, même tacle gagné : possession propre plus fréquente à 90, jamais 100 %
- [ ] Ballon dévié tracé ; part des tacles gagnés suivis d'une possession de l'équipe du tacleur à 3 s rapportée sur 50 matchs
- [ ] Rayon des attributs conforme à la carte ; test de rayon à jour
- [ ] Déterminisme à graine fixée ; durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 %
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`
