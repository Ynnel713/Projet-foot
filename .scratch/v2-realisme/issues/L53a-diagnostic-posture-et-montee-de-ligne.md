# L53a: Posture du défenseur et montée de la ligne : ce que font aujourd'hui les défenseurs (diagnostic)

**Status:** livré (16/12/2026), validé expert + QC ; phase 1, premier ticket du lot `L53` (il le bloque : règle 2 du `L136`, en tête parce qu'il bloque le ticket en cours) ; diagnostic, aucun code moteur.

**Origine :** lot `L53` (anciens `08g`, posture de trois-quarts, et `09k`, montée de ligne au signal). Méthode (`CLAUDE.md`) : la posture touche la perception (angle mort dans le dos 28,3 %, DEC-063) et la montée touche la hauteur de ligne, déjà décidée par un terme de pression (`bloc.py`, `Bloc.update`, `PRESSURE_STEP_M`) ; défauts systémiques, diagnostic sans code moteur avant tout correctif, sans seconde couche.

**Ce que verra le spectateur :** rien ne change à l'écran ; le diagnostic dit combien de fois un défenseur de la dernière ligne ne voit pas l'attaquant au départ d'une passe en profondeur, quand la ligne monte aujourd'hui et dans quelles situations, et pourquoi un défenseur reste en retrait au départ de la passe (il « couvre » l'attaquant).

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/`). **Critère d'arrêt :** voir le contrat.

**Blocked by :** `L51` (livré : `L51a`, `L51b`, `L51c`). **Bloque :** les correctifs du `L53` (`L53b`, `L53c`, créés selon le diagnostic).

## Estimation

Contrat et ticket 20 min ; sondes Q1 à Q3 (écriture et essais) 50 min ; lecture et rapport 35 min ; clôture allégée 40 min. **Total 2 h 25**, confiance moyenne (annoncé 1 h 45 avant le contrat, sans la clôture). Temps machine à part : environ 10 min (40 matchs, 14 processus, plus un essai de 2 matchs).

## Contrat (16/12/2026, déclaré avant la série ; avis de Fred, niveau 3, DEC-064, **validé par le propriétaire le 16/12/2026 : « Oui, je valide le contrat »**)

Moteur `134ad37` (branche `claude/v2-realisme-L53`, contient `L51b`), PC, 40 matchs (graines 0 à 39), `--processus 14`. Sonde `.scratch/v2-realisme/mesures/L53a-diag.py`, en boucle ouverte (enveloppes de `Bloc.update` et de `match.think`, observateur du match), aucun fichier de `v2engine/` modifié ; empreintes du match 0 identiques au banc.

- **Q1, posture (`08g`)** : au départ de chaque passe adverse en profondeur (étiquette du moteur « passe en profondeur », ou passe vers l'avant de plus de 20 m, comme au `L51a`), pour chaque défenseur de la dernière ligne et son attaquant direct (adversaire de champ le plus proche, passeur exclu) : (a) attaquant hors du cône (`vision.sees`) ; (b) parmi (a), un cap de trois-quarts mettrait ballon et attaquant dans le cône (écart angulaire au plus deux fois `FIELD_OF_VIEW_HALF_DEG`) ; (c) attaquant non perçu (mémoire `08e` : pas vu à cet instant, et erreur de position perçue de plus de 2 m). Lecture : `L53b` créé si (b) fait au moins 20 % de (a) ; sinon `08g` clos sans correction.
- **Q2, montées actuelles (`09k`)** : hausses de la hauteur de ligne avec un porteur adverse (seuil de mesure : plus de 0,05 m en un pas, cumulées en une montée d'au moins 1 m), attribuées au terme qui les produit (ballon, pression, plafond, comme `scripts/sonde_hauteur_ligne.py`) et classées par contexte du porteur au début de la montée : passe en retrait reçue (étiquette du moteur), dos au but (`reception.reception_type`), pressé (écart sous `PRESSED_M`), libre face au jeu avec appel en cours (écart au-delà de `FREE_M`, de face, un coéquipier de champ du porteur à plus de 4 m/s vers le but adverse : seuil de mesure), autre. Lecture : `L53c` créé si les montées « suicidaires » (libre face au jeu avec appel) font au moins 20 % des montées, ou si au moins 50 % des situations de signal (retrait, dos au but) n'ont pas de montée d'au moins 1 m dans le plus grand `line_lag_s` des défenseurs de la dernière ligne.
- **Q3, après le départ du ballon** : variation de la hauteur de ligne pendant le vol des passes adverses, par terme ; défenseurs qui « couvrent l'attaquant » au départ de la passe (à plus de 1 m sous la ligne avec un attaquant entre lui et la ligne), avec leur cause : retard (`line_lag_s`, place à la ligne mais défenseur derrière), couverture de la profondeur (`Bloc.depth_cover`), marquage (rôle « marquage » de `defense.py`), autre. Si plus de 50 % viennent du marquage : renvoyés à la phase 2 (`L54`), pas au `L53`. Hors-jeu signalés par match relevés.
- **Q4, origine des constantes** (lecture seule) : `PRESSED_M`, `FREE_M`, `PRESSURE_STEP_M`, `TRAP_DEPTH_M` ; une constante sans origine (attribut, repère réel, décision du propriétaire) est signalée ; `L53c` ne peut pas s'appuyer dessus.

**Gardes (base d'entrée, relevées)** : buts, tirs, face-à-face en témoins, jamais une cible ; retournements de la dernière ligne et ligne 2 de la porte A (dette n° 21) relevés comme base d'entrée.

**Critère d'arrêt** (retour au propriétaire avant de créer un ticket) : causes retenues expliquant moins de 50 % des cas mesurés ; ou correctif qui exigerait une amplitude, une durée ou une distance nouvelle sans grandeur tirée d'un attribut (le « pas » de la montée franche : distance couverte pendant le délai de réaction, Acceleration ; sinon constante produit, au propriétaire).

**Découpage** : `L53b` (posture), puis `L53c` (montée au signal), mesuré contre la série « après » du `L53b` ; systémiques, une série `bench_series` avant/après de 100 matchs chacun (`--criteres` déclarés avant), fusion après la porte 1. Pour le `L53b`, l'attribut qui déclenche la posture se diagnostique contre la carte des attributs (R1) ; aucun effet nouveau par attribut.

## Remarque avant la série (16/12/2026, Claude)

Le cône de vision fait ± 100° (`vision.FIELD_OF_VIEW_HALF_DEG`, 200° au total) : deux directions vues depuis un même point sont séparées de 180° au plus, donc un cap de trois-quarts (bissectrice) met toujours le ballon et l'attaquant dans le cône. La condition (b) de Q1 est vraie par construction et son seuil de 20 % ne tranche rien. La sonde la mesure telle que déclarée ; le rapport lit en plus la fréquence de (a) et de (c), qui disent ce que la posture changerait réellement. Signalé au propriétaire.

## Résultats (16/12/2026, PC, mesure seule)

Moteur inchangé : aucun fichier de `v2engine/` touché (`git diff 134ad37 -- v2engine` vide) ; sonde `mesures/L53a-diag.py`, relevé `mesures/L53a-diag-40.json`, lecture `mesures/L53a-diag-40.log` (6,3 min, 14 processus). Neutralité : empreintes des matchs 0 à 2 identiques à celles de `mesures/L51c-diag-20.log` (même moteur, même graine) ; décomposition de la hauteur de ligne exacte (0 écart de plus de 1e-6 m).

**Base d'entrée (gardes)** : buts 5,95, tirs 36,48, hors-jeu sifflés 4,17 par match (40 matchs) ; retournements de la dernière ligne 8,415 par joueur et par minute (`df572f6` : 8,88 ; le `L51b` les a baissés) ; face-à-face et ligne 2 de la porte A : série « après » du `L51b` (`mesures/L51b-apres-100.json`, même moteur).

| Question | Mesure | Lecture déclarée | Résultat |
| --- | --- | --- | --- |
| Q1, posture | 1 802 passes adverses en profondeur (45 par match), 6 879 couples défenseur-attaquant | `L53b` si (b) ≥ 20 % de (a) | attaquant **dans le dos** : (a) hors du cône **55,4 %** [52,5 ; 58,0] ; (c) non perçu **18,2 %** ; attaquant devant : (a) 19,3 %, (c) 4,9 % ; tous : (a) 34,4 %, (c) 10,5 %. (b) = 100 % de (a), par construction (remarque ci-dessus) : **`L53b` créé** à la lettre ; sur le fond, l'attaquant dans le dos est hors du champ du défenseur plus d'une fois sur deux au départ de la passe |
| Q2, montées « suicidaires » | 36 863 montées d'au moins 1 m avec porteur adverse (20 par minute) | `L53c` si ≥ 20 % | libre face au jeu avec appel : **14 montées, 0,04 %** (ce contexte : 0,3 % du temps) : condition non remplie |
| Q2, signaux sans montée | réception d'une passe en retrait : 17 110 ; porteur qui passe dos au but : 7 277 | `L53c` si ≥ 50 % sans montée d'au moins 1 m dans le plus grand `line_lag_s` | retrait : **83,2 %** sans montée ; dos au but : **71,0 %** : condition remplie à la lettre. Cause au signal : retrait, plafond appliqué 74,8 %, pression déjà au maximum (porteur pressé) 5,5 % de plus, **ligne libre de monter et pression sous le maximum 19,6 %** (16,3 % des signaux) ; dos au but, pression déjà au maximum 70,8 % (plafond appliqué ou non), plafond appliqué 14,5 % de plus, **ligne libre et pression sous le maximum 14,6 %** (10,4 % des signaux) |
| Q2, terme et contexte des montées | — | lecture | retrait 30,1 % des montées (plafond 59 %, pression 37 %) ; pressé 27,0 % (plafond 50 %, pression 34 %) ; dos au but 7,6 % ; autre 34,8 % (pression 78 %) |
| Q3, vol | 1 463 s de vol de passe adverse par match | lecture | hauteur 2,52 m/s en valeur absolue : ballon 1,19, plafond 1,26, plafond qui s'applique ou cesse 0,11, **pression 0,00** (tenue par le `L51b`) ; sens (montée ou descente) non séparé par la sonde |
| Q3, défenseurs qui couvrent l'attaquant | au départ des passes en profondeur : 1 470, 0,82 par passe, écart médian 4,2 m sous la ligne (quartile haut 6,0 m) | > 50 % marquage : phase 2 | place à la ligne, défenseur derrière (retard) **35,8 %** ; rôle replacement, place elle-même sous la ligne **32,8 %** ; marquage **27,0 %** (sous 50 % : reste au `L53`) ; autres 3,9 %. Toutes passes : 0,55 par passe, retard 31,2 %, marquage 27,7 %, replacement 20,3 %, rôle « couverture » de `defense.py` 11,1 % (pas le couvreur de la profondeur `Bloc.depth_cover` : 0,0 %) |
| Q4, constantes | lecture du code et des tickets d'origine | sans origine : signalée | `PRESSED_M` 3 m, `FREE_M` 9 m, `PRESSURE_STEP_M` 5 m : `v2-collectif/05` (`48c11cb`, 27/10/2026), validées par le propriétaire avant le code ; `TRAP_DEPTH_M` 5 m : `v2-collectif/23` (`e64780b`, 28/10/2026), validée par le propriétaire (« profondeur de piège 5 m »). Aucune n'est tirée d'un attribut ni d'un repère réel sourcé ; aucune n'est sans origine |

**Lecture** : Q1 justifie le `L53b` à la lettre et sur le fond. Q2 remplit la condition du `L53c` à la lettre, mais la cause mesurée dit que la plupart des signaux « sans montée » trouvent une ligne déjà tenue par le plafond (au plus `TRAP_DEPTH_M` au-dessus de l'attaquant le plus avancé perçu, moins le gain de vitesse) ou une pression déjà au maximum ; seuls 16,3 % (retrait) et 10,4 % (dos au but) des signaux trouvent une ligne libre de monter qui ne monte pas. Question soumise à Fred puis au propriétaire avant de créer le `L53c`.

## Décision sur Q2 et mesure complémentaire (16/12/2026, déclarée avant la série)

Fred (niveau 3, DEC-064) : pas de `L53c` pour les signaux (la ligne qui ne monte pas est, dans environ 80 % des cas, déjà à une limite validée : piège de `TRAP_DEPTH_M`, ligne plus lente que l'attaquant, pression maximale ; monter au-delà demanderait une distance sans attribut). Réserve de Claude : le critère d'arrêt « causes sous 50 % » qu'il cite ne s'applique pas (causes trouvées au-delà de 90 %) ; la raison retenue est que ces causes sont des limites correctes. **Décision du propriétaire du 16/12/2026 : « Oui, je suis Fred »** (dérogation à la lecture de la condition 2 du contrat, pour ce ticket).

Mesure complémentaire, même sonde étendue, moteur `134ad37`, 40 matchs (graines 0 à 39) :
- **M1, vol** : mouvement de la ligne pendant le vol des passes adverses, séparé en montée et descente, par terme (ballon, plafond). Lecture : `L53c` créé, limité à « plus de montée après le départ du ballon », si les montées font au moins 20 % du mouvement de la ligne en vol.
- **M2, défenseur qui traîne** (départ des passes en profondeur) : cause « retard » : écart sous la ligne au plus égal à `line_lag_s` × vitesse atteignable du défenseur (discipline Teamwork voulue) ; cause « place sous la ligne » : place du bloc sans erreur de Positioning (`Bloc.reference`) elle-même sous la ligne (forme ; le coulissement ne déplace que la largeur) ou non (écart propre au joueur : erreur de Positioning, cerveau). Lecture : au moins 50 % des retards dans ce que le retard explique : comportement voulu, rien à créer ; au moins 50 % des places sous la ligne dues à la forme : cause rangée en phase 1 (structure d'équipe), sans correctif au `L53` ; marquage (27,0 %) relevé pour la phase 2 (`L54`). Sinon : `09k` clos comme couvert par le plafond, la pression et le `L51b`, leçon en section 9.

### Résultats de la mesure complémentaire (16/12/2026, PC)

Relevé `mesures/L53a-diag-m-40.json`, lecture `mesures/L53a-diag-m-40.log` (6,0 min) ; Q1 à Q3 identiques au premier relevé, empreintes des matchs 0 à 2 inchangées.

| Mesure | Résultat | Lecture déclarée |
| --- | --- | --- |
| M1, vol des passes adverses | montée 0,87 m/s, descente 1,65 m/s : **montées 34,6 %** [33,4 ; 35,8] du mouvement de la ligne en vol ; montées par le ballon 0,40 m/s, par le plafond 0,43 m/s, plafond qui s'applique ou cesse 0,04 m/s, pression 0 | ≥ 20 % : **`L53c` créé**, limité à « plus de montée après le départ du ballon » |
| M2, retard (526 cas) | écart sous la ligne dans ce que `line_lag_s` × vitesse atteignable explique : **28,3 %** ; au-delà : 71,7 % | < 50 % : le retard voulu (Teamwork) n'explique pas la majorité ; cause des 71,7 % non attribuée (piste : sauts francs du plafond, plus rapides qu'un joueur, DEC-063), reprise à l'entrée du `L53c` |
| M2, place sous la ligne (482 cas) | place du bloc elle-même sous la ligne (forme) **49,6 %** ; écart propre au joueur (erreur de Positioning, cerveau) 50,4 % | < 50 % de forme (de justesse) : pas de reclassement en structure d'équipe ; l'écart propre vient d'abord de l'erreur de Positioning (attribut, faille réaliste) |
| Marquage (397 cas, 27,0 %) | relevé pour la phase 2 (`L54`) | — |

**Conclusion du diagnostic** : `L53b` (posture, ancien `08g`) et `L53c` (pas de montée de la ligne pendant le vol d'une passe adverse, ancien `09k` réduit) créés ; les signaux de montée de l'ancien `09k` ne sont pas repris (limites validées, décision du propriétaire du 16/12/2026). Deux points à l'entrée du `L53c`, sans valeur ici : (1) une montée pendant le vol d'une passe adverse **en retrait** (le ballon recule, la ligne pousse) peut être juste : la mesure d'entrée du `L53c` sépare les passes vers l'avant et en retrait avant de fixer le périmètre ; (2) cause des retards au-delà de `line_lag_s` (71,7 %). Classification des deux correctifs : systémiques, fusion après la porte 1.

## Durée réelle

Environ 2 h 40 de travail effectif (contrat et Fred 25 min ; sonde et essai 50 min ; lecture, seconde consultation de Fred et question 30 min ; mesure complémentaire 20 min ; rapport, tickets créés et clôture allégée 35 min) contre 2 h 25 estimées : + 10 %. Temps machine à part : environ 14 min (essai de 2 matchs, deux séries de 40 matchs).

## Comments
- 16/12/2026, clôture allégée : expert APPROVED_WITH_RESERVATIONS (A1 réserve : le seuil M1 ne sépare pas montée juste et montée fautive, mesure d'entrée du `L53c` sur passes vers l'avant seules avec branche « clos sans correction » ; A2 réserve : ligne de leçon en section 9 ; A3 et A4 facultatifs) ; QC VALIDÉ (réserve de méthode : `git diff` non rejoué faute de terminal). **A1 acceptée par le propriétaire le 16/12/2026 : « j'accepte »**, appliquée dans le `L53c` ; **A2 acceptée par le propriétaire le 16/12/2026 : « j'accepte »**, ligne ajoutée à `docs/agents/revision-feuille-de-route.md` (section 9) ; A4 appliquée (rôle « couverture » distingué du couvreur de la profondeur). Clôture VALIDÉ.
