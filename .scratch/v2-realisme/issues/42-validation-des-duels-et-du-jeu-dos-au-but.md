# 42: Validation des duels et du jeu dos au but : profils, niveaux et pièges

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 4 « distinguer profils et niveaux » et point 5 « pièges à éviter »). **Priorité :** P2. **Catégorie :** validation.

**Constat vérifié (24/11/2026) :** le banc mesure les contacts (`11e`), les duels d'épaule par écart de Strength, la conservation après contact (`11i`) et le risque de conduite par Dribbling (`04c`) ; aucune mesure ne suit les réceptions dos au but et leurs issues, ni ne vérifie les trois pièges nommés par le propriétaire : pertes « par aimant » (le ballon change de pied à l'approche d'un adversaire sans duel tracé : le tirage de perte du `04a` est aujourd'hui une dépossession sans geste défensif), retournement systématique, invincibilité physique.

**What to build:** une validation sans réglage, en scènes fixes et en série :
- **Profils** (définis par des notes) : pivot costaud (Strength, Balance, Heading, First Touch hauts), joueur technique entre les lignes (First Touch, Technique, Agility, Off the Ball hauts, Strength basse), défenseur ou milieu dur sur l'homme (Strength, Aggression, Marking, Bravery hauts), joueur vif (Acceleration, Agility, Anticipation hauts) : chacun montre sa signature (pivot : remises propres et ballons gardés sous charge ; technique : réceptions entre les lignes et retournements sur appui vif ; dur : retournements empêchés, seconds ballons, fautes ; vif : ballons disputés gagnés à l'arrivée) et sa contrepartie.
- **Niveaux** : bon contre moyen sur les mêmes séquences : pertes sur simple contact, remises justes sous pression, retournements forcés collé à un défenseur.
- **Pièges** : pertes sans duel ni contact tracé à moins de 1,5 m (`DISPOSSESSION_RADIUS_M`), signalées si elles dépassent un seuil validé ; part des retournements tentés collé à un défenseur solide ; pertes d'un porteur très fort entouré de trois adversaires (jamais nulles).
- **Issues des duels** : gain net, ballon contré, perte, faute (`11w`), par type de duel et par zone.

**Attributs :** aucun (mesure).

**Blocked by:** `04s`, `04t`, `11v`, `11w` ; `04i`, `10p` (volets correspondants seulement si livrés ; la validation peut tourner avant sur ce qui existe). **Bloque :** rien (écarts signalés en tickets séparés).

**Status:** fusionné dans `04q` (29/11/2026, décision du propriétaire du 29/11/2026, `fusion-sur-main/01b`) : ne pas implémenter ; même validation que le `04q` (audit du 26/11/2026) ; ses mesures en plus sont reversées dans sa section « Ajout (fusion) ».

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Hypothèses : indicateurs tirés du journal des événements (`19b`) et des traces de réception et de duel ; scènes par `tests/scenes.py`. Temps machine, non compté : séries de profils (environ 1 h 30, en tranches de moins de 1 h), suite complète (environ 20 min).

## Tests

- **Scènes :** les quatre profils sur trois séquences (réception dos au but avec un marqueur collé, ballon disputé à l'arrivée, protection face à un puis trois adversaires) ; un garde par piège.

## Acceptance criteria

- [ ] Scènes, profils (jeux de notes), seuils des pièges et repères réels (sourcés ou « non trouvé ») proposés au propriétaire avant le code
- [ ] Rapport par profil, par niveau et par piège, sans réglage ; écarts signalés au propriétaire en tickets séparés
- [ ] Tests de garde : un porteur très fort perd encore le ballon entouré de trois adversaires ; un joueur collé à un défenseur solide ne se retourne pas à chaque réception ; aucune perte sans duel ni contact au-delà du seuil validé
- [ ] Indicateurs ajoutés au banc et définis dans `docs/INDICATEURS_V2.md`
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme ; suite complète au compte attendu

## Comments
