# 11w: Issues d'un duel : gain net, ballon contré, perte ou faute

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 3 « les issues possibles d'un duel »). **Priorité :** P1. **Catégorie :** exécution.

**Constat vérifié (24/11/2026) :** un tacle gagné donne le ballon au tacleur, arrêté à ses pieds (`match`, `resolve_tackle` : `ball.holder = challenger`, vitesse nulle) ; perdu, le porteur garde le ballon et subit le contact perdu (`12c`) ; faute, coup franc ou avantage. Le duel d'épaule (`11c`) n'a que gagnant, perdant et faute. Il n'existe aucune issue « ballon contré » : un duel au sol ne produit jamais de ballon qui rebondit dans une zone disputée, alors que c'est l'issue la plus courante d'un tacle en réel ; le ballon qui échappe au porteur après un contact perdu est au `11n` (à faire).

**What to build:** une seule résolution des issues pour le tacle, le duel d'épaule et le ballon disputé (`11v`) :
- **gain net** : le gagnant maîtrise le ballon et enchaîne (comme aujourd'hui pour le tacle) ;
- **ballon contré** : le contact touche le ballon sans le maîtriser ; il part libre, dans une direction et à une vitesse tirées selon le contact (déviation physique du `05d`), et devient un second ballon (`15e`) ;
- **perte** : le porteur garde le ballon mais recule ou perd sa course (contact perdu, `12c`) ;
- **faute** : règles existantes (`match._foul`, gravité `21b`).
La part de chaque issue est tirée de l'écart de qualité (le gagnant net d'un écart large, contré d'un écart serré), sans changer la chance de gagner le duel. Le ballon qui échappe au porteur sans duel (`11n`, Balance) reste distinct : pas de double comptage.

**Attributs (ADR 0002) :** aucun nouveau : les issues découlent de l'écart déjà calculé par chaque duel (Tackling et Strength, Strength, contexte du `11v`).

**Blocked by:** `05d`, `11c`, `11d` (livrés).

**Bloque :** `11v`, `04s` (retournement raté), `15e`, `42`, `v2-collectif/22a`.

**Status:** fusionné dans `11u` (29/11/2026, décision du propriétaire du 29/11/2026, `fusion-sur-main/01b`) : ne pas implémenter ; même sujet que le `11u` (audit du 26/11/2026), plus large : le `11u` est élargi aux trois duels dans sa section « Ajout (fusion) ».

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Hypothèses : la déviation du ballon réutilise `possession.deflect` (`05d`) ; le tirage de l'issue suit celui du gagnant (flux `DUEL`). Temps machine, non compté : série de 50 matchs (environ 40 min), suite complète (environ 20 min).

## Tests

- **Scènes :** tacle de face entre deux joueurs égaux : une part des tacles « gagnés » donne un ballon libre entre eux ; tacleur Tackling 99 contre porteur Strength 11 : gain net plus fréquent ; la chance de gagner le duel est inchangée (même graine, même gagnant).
- **Statistiques (50 matchs, avant / après) :** issues des tacles et des duels, ballons libres après duel par match, possession, pertes, buts (dans le bruit).

## Acceptance criteria

- [ ] Constantes produit (parts des issues selon l'écart) et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Issue tracée pour chaque duel (gain net, contré, perte, faute)
- [ ] Scènes ci-dessus ; chance de gagner chaque duel inchangée
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments
