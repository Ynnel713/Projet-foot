# L191b: Le défenseur resté devant le ballon sprinte pour repasser derrière lui

**Status:** correctif retiré par son critère d'arrêt (22/12/2026 : C2' et C6 non tenus ; ligne de code et tests retirés ; retour au propriétaire) ; sous-ticket du `L191`, qui l'attend (règle 2 du `L136` : il bloque le ticket en cours) ; phase 2 (défense) ; DEC-235.

**Origine :** diagnostic du suivi du `L191` (22/12/2026, PC, 100 matchs, `.scratch/v2-realisme/mesures/L191-suivi-100.log`) : ballon adverse à moins de 25 m, 2,31 défenseurs devant le ballon par instant, dont 1,04 en replacement ; chez eux, la première cause est le chemin qui reste à faire vers leur place (R4, 54,5 % [52,6 ; 56,5]) : à 5 m de leur cible, ils avancent à 3,5 m/s (atteignable 8,9), à l'allure demandée médiane de 0,59 de leur vitesse max.

**Ce que verra le spectateur :** un arrière central ou latéral resté devant le porteur, à 20 m de son but, se retourne et sprinte pour repasser derrière le ballon, au lieu de trottiner à côté de l'attaquant ; une fois revenu, il reprend son allure normale.

**Cause (code lu, vérifiée) :** en replacement (`cerveau.decide`, rôle `REPLACEMENT`), l'urgence (`defense.retreat_urgent`, L108b ; presque toujours vraie ballon à moins de 35 m du but, `threat_time_s` vaut 0) n'élève l'allure qu'à la course (`replacement_intensity`, `_REPLACE_INTENSITY` 0,45 à 0,65, `defense.py:301`) ; en repli (transition défensive, devant le ballon), la même urgence donne le sprint (`retreat_intensity`, `_PRESS_INTENSITY` 0,55 à 1,0, `defense.py:292`).

## Contrat (22/12/2026, avant le code ; DEC-235, Fred niveau 3, validé par le propriétaire)

**Modèle :** en replacement, quand `retreat_urgent` est vrai, que le joueur est plus loin de son but que le ballon et que sa place est côté but du ballon (ou à sa hauteur), il prend l'allure du repli urgent (`retreat_intensity(player, True)`, Work Rate), multipliée comme aujourd'hui par `bloc.return_share` (continuité à l'arrivée). Sortie par le mécanisme existant : `read.sprinting` cesse une fois revenu derrière le ballon ou à sa place (`defense.py:357-360`). La cible ne change pas (différence avec R10, `L140c`, qui déplaçait la place de 3 m). Aucune constante ni distance nouvelle ; aucune règle par poste (un milieu dont la place est devant le ballon n'est pas concerné par construction).

**Couche :** « Revenir à sa place, sans ballon » (`docs/REGISTRE_COUCHES_V2.md`) : même site (`cerveau.decide`), même référence ; l'allure du replacement urgent derrière le ballon prend la loi du repli urgent : une seule loi d'urgence pour « devant le ballon, place derrière ». **Attributs :** Work Rate (allure), Pace (vitesse), Anticipation et Decisions (lecture de la menace), comme aujourd'hui ; aucune lecture nouvelle ; effet cumulé : un Work Rate haut ne gagne rien de plus qu'en repli.

**Test de légitimité (`docs/AUTHORED_RULES.md`) :** aucune constante ni séquence nouvelle ; réutilisation d'une allure validée (`_PRESS_INTENSITY`, repli urgent, `v2-collectif/10`, L108b) pour la même situation de jeu.

**Classification :** systémique (cause : allure de retour de toute la défense près du but). Fusion après la porte de la phase 2 (`L54`), avec le `L191`.

**Critères, déclarés avant la série** (100 matchs, graines 0 à 99, PC, 18 processus ; référence : moteur du `L191`, banc `L191-apres-100.json`, sondes `L191-suivi-100.json` et `L191-sonde-apres-100.json`) :
- **C2'** : défenseurs en replacement devant le ballon ≤ 0,5 par instant (base 1,04) ; seuil validé par le propriétaire le 22/12/2026 (« Oui, critère de Fred ») ;
- **C6** : part de R4 parmi les causes des défenseurs en replacement devant divisée par deux au moins (base 54,5 %, cible ≤ 27,3 %) ;
- **C1** : ligne prévue devant le ballon toujours à 0 % (contrôle contre le ballon) ;
- **C4** : hors-jeu par match dans 3 à 5 ;
- **C5** : batterie des 12 indicateurs sans alerte non prédite, gardes des dettes dans leur bande ; prédiction : hausse de la course au-dessus de 19,8 km/h et de la course rapide des DC (garde D-41), dans leur bande ;
- **témoins** : C2 (joueurs de champ derrière le ballon, base 2,48), C3 (tirs à 0 ou 1 défenseur, base 49,7 %, porté par le `L192`), buts, tirs, face-à-face.

**Critère d'arrêt :** échec de C2', C6, C4 ou C5 (alerte rejouée sur les graines 100 à 199) : retrait de la ligne de code et retour au propriétaire ; pas de seconde version. Défense qui s'affaisse ou sprinte trop (leçon `10m1`) : retrait.

## Série après et retrait (22/12/2026, PC, graines 0 à 99, 18 processus)

**Code essayé** (retiré) : dans `cerveau.decide`, rôle `REPLACEMENT` : `chase = urgent and devant le ballon and place côté but du ballon` ; allure `retreat_intensity(player, True)` × `return_share` si `chase` ; tests `tests/test_v2engine_sprint_retour.py` (4 tests ; le principal échouait sans le correctif). Registre des couches et carte des attributs mis à jour puis remis en l'état.

**Relevés** : banc `L191b-apres-100.json` / `.log` ; batterie `L191b-batterie.log` (contre `L191-apres-100.json`) ; sonde `L191b-suivi-100.json` / `.log` ; contrôle hors série (4 matchs de 45 min, script du bloc-notes de session, non versionné).

| Critère | Base (`L191`) | Après | Verdict |
|---|---|---|---|
| C2' défenseurs en replacement devant le ballon (≤ 0,5 par instant) | 1,04 | **1,02** | **non tenu** |
| C6 part de R4 (≤ 27,3 %) | 54,5 % | **51,3 % [49,2 ; 53,2]** | **non tenu** |
| C4 hors-jeu (3 à 5) | 4,38 | 4,64 | tenu |
| C5 batterie | — | **1 alerte** : distance au-dessus de 19,8 km/h + 6,1 % (bande ± 5 %) ; non rejouée (ticket arrêté par C2' et C6) | alerte |

Témoins : buts 5,34 → 5,74 (+ 7,5 %, bande ± 12,5 %), tirs par équipe + 2,6 %, face-à-face + 1,5 %. Allure demandée médiane des défenseurs R4 : 0,59 → 0,62.

**Pourquoi** (contrôle sur 4 matchs, 660 instants de défenseurs en replacement devant le ballon, ballon adverse à moins de 25 m) : urgents dans 85,8 % des instants, mais leur **place visée est devant le ballon dans 76,1 %** ; le sprint (urgent et place derrière ou à hauteur) ne s'est déclenché que dans 23,0 %. Avec la borne à écart nul du `L191`, la place prévue de la dernière ligne est à hauteur du ballon ; la place visée par chaque défenseur y ajoute le retard de Teamwork (ligne vue d'il y a jusqu'à 1,5 s, alors que le ballon avance), l'erreur de Positioning et le décalage de son rôle : elle passe devant le ballon. La condition du sprint était donc rarement vraie, et le sprint rare a surtout ajouté de la course rapide.

**Retrait** (critère d'arrêt) : `v2engine/cerveau.py` remis à l'état de `3eefd3f3`, `tests/test_v2engine_sprint_retour.py` supprimé, mentions du `L191b` retirées du registre des couches et de la carte des attributs ; leçon ajoutée (`docs/agents/revision-feuille-de-route.md`, section 9). Retour au propriétaire (22/12/2026).

## Estimation (annoncée le 22/12/2026)

Contrat 15 min (fait avec le `L191`) ; développement 30 min ; tests 40 min ; mesures et lecture 30 min ; clôture 45 min. **Total 2 h 40**, confiance moyenne. Temps machine à part : banc de 100 matchs (environ 19 min), deux sondes (environ 13 min chacune), suite complète.

**Blocked by :** rien. **Bloque :** `L191`.

## Acceptance criteria

- [ ] Contrat et critères posés avant le code (DEC-235)
- [ ] C2' ≤ 0,5 ; C6 tenu
- [ ] C1, C4, C5 tenus ; témoins rapportés
- [ ] Tests : défenseur devant un porteur à 20 m (sprint, puis allure normale derrière le ballon) ; milieu dont la place est devant le ballon (inchangé) ; registre des couches à jour
- [ ] Déterminisme à graine fixée ; suite complète passée
