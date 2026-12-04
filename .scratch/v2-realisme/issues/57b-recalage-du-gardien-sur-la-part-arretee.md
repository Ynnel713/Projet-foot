# 57b: Recalage du gardien sur la part arrêtée réelle

**Chantier :** `v2-realisme` (suite du `57a`, demande du propriétaire du 03/12/2026 : « Crée le 56 et finalise le puis enchaine automatiquement sur le suivant »). **Priorité :** P2. **Catégorie :** réglage du moteur V2 (`v2engine/shooting.py`, constantes du gardien).

**Constat (`57a`, PC, 100 matchs) :**
- le gardien arrête trop peu de tirs cadrés : 50,7 % [47,3 ; 53,7] dans la surface (repère 60 %) et 67,1 % [59,9 ; 73,9] hors de la surface (repère 85 %, soccerment, déjà retenu au `05l`) ;
- conversion 18,7 % dans la surface hors penaltys (repère Opta 14,7 % penaltys compris) et 9,7 % hors de la surface (repère 4,2 %) ;
- avec les cadrages actuels et les parts arrêtées réelles, la conversion vaudrait environ 15,2 % et 4,4 %.

**Ce qui change dans le jeu :** le gardien réagit plus vite à la frappe et plonge plus vite vers le ballon. Il atteint donc davantage de tirs cadrés, surtout les frappes de loin, dont le vol lui laisse le temps de plonger. Le tireur le sait : la chance de but qu'il estime avant de tirer (même loi, `occasion_quality`) baisse, il tire donc un peu moins souvent de loin. Rien d'autre ne change : visée, écart du tir, contres, notes. Reflexes règle toujours la réaction autour de la nouvelle référence.

**Constantes (proposées au `57a`, validées par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert ») :**

| Constante | Avant | Après | Raison |
|---|---|---|---|
| `KEEPER_REACTION_S` (gardien de référence, Reflexes 75) | 0,30 s | 0,25 s | rejeu du `57a` ; valeur d'avant le `05h`, qui l'avait montée quand les tirs partaient surtout de 25 à 30 m (13,85 m en moyenne aujourd'hui) |
| `KEEPER_DIVE_MPS` | 6,0 m/s | 8,0 m/s | rejeu du `57a` : avec la réaction, 60,9 % et 86,1 % au rejeu, environ 59 % et 80 % en match une fois retiré son biais |
| `KEEPER_REACTION_BOUNDS_S` | (0,18 ; 0,45) | inchangé | Reflexes 93 et plus atteint la borne basse (0,182 s à 93), contre 99 avant ; Ligue 1 (55 à 85) : 0,33 à 0,21 s ; Reflexes 40 : 0,39 s |
| `KEEPER_DIVE_REACH_M` | 2,8 m | inchangé | sans effet au rejeu (au plus 2 points) |

Chiffres réels directs (temps de réaction d'un gardien sur tir, vitesse de plongeon) : non trouvés, ordres de grandeur ; le réglage vise la part arrêtée réelle.

**Attributs :** Reflexes (réaction), One on Ones (portée debout en face-à-face) : rôle inchangé, référence déplacée (`docs/CARTE_ATTRIBUTS_V2.md` à vérifier, aucune nouvelle lecture d'attribut).

**Blocked by :** `57a` (livré). **Bloque :** la reprise du `52b` (nombre de tirs).

**Status:** abandonné (04/12/2026) — essai non concluant, changement annulé, constat repris au `57c`

## Critères d'acceptation chiffrés (posés avant le code ; 100 matchs avant/après, PC, mêmes graines, `bench_series --processus 10`, et relevé `shot_calibration` de 100 matchs après, comparé au `57a`)

| Mesure | Critère |
|---|---|
| Part arrêtée des cadrés, dans la surface | au moins 56 % (avant 50,7 %) |
| Part arrêtée des cadrés, hors de la surface | au moins 78 % (avant 67,1 %) |
| Conversion hors penaltys, dans la surface (réserve A2 du `57a`) | 16 % au plus (avant 18,7 %) |
| Conversion, hors de la surface | 6,5 % au plus (avant 9,7 %) |
| Buts par match | en baisse, IC 95 % de la différence avant/après sous 0 |
| Calage de la chance évaluée | `shot_calibration verifier` : par tranche de distance, chance moyenne dans l'IC du taux observé, au moins autant de tranches calibrées qu'avant |
| Autres indicateurs du `bench_series` | aucune régression non expliquée (comparaison `--comparer`) |
| Déterminisme | deux exécutions d'un même match à graine fixe : même empreinte (tests existants) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (bornes de Reflexes, tests concernés) | 15 min |
| Développement (constantes, commentaires) | 15 min |
| Tests (valeurs validées, portée, notes du gardien) | 30 min |
| Intégration et vérifications (comparaison avant/après, relevé des tirs, calage, rapport) | 60 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne (le rejeu a un biais ; l'effet sur le nombre de tirs n'est pas prévu). Découpage : non nécessaire. Temps machine, non compté : série avant et série après (environ 20 min chacune, 10 processus), relevé des tirs après (environ 26 min), suite complète (environ 4 min).

## Résultats de l'essai (PC, 04/12/2026)

Constantes essayées : `KEEPER_REACTION_S` 0,25 s, `KEEPER_DIVE_MPS` 8,0 m/s ; série avant (`mesures/57b-avant-100.json`) et série après (`mesures/57b-apres-100.json`), 100 matchs chacune, mêmes graines, `bench_series --processus 10` ; comparaison `mesures/57b-comparaison.txt` ; relevé des tirs après (`mesures/57b-tirs-apres.json`, analyse `mesures/57b-analyse-apres.txt`) face au relevé du `57a`.

| Mesure | Critère | Avant (`57a`) | Après |
|---|---|---|---|
| Part arrêtée des cadrés, surface | ≥ 56 % | 50,7 % [47,3 ; 53,7] | 53,0 % [50,3 ; 55,7] — **non tenu** |
| Part arrêtée des cadrés, hors surface | ≥ 78 % | 67,1 % [59,9 ; 73,9] | 64,3 % [54,8 ; 74,4] — **non tenu** |
| Conversion hors penaltys, surface | ≤ 16 % | 18,7 % | 19,5 % [18,0 ; 21,1] — **non tenu** |
| Conversion hors surface | ≤ 6,5 % | 9,7 % | 10,2 % [6,7 ; 14,0] — **non tenu** |
| Buts par match | baisse, IC sous 0 | — | − 0,44 [− 1,05 ; + 0,17] — **non tenu** |

Ce qui s'est passé : tranche par tranche, le gardien arrête bien davantage (12-16 m : 54,3 → 62,9 % ; 16-20 m : 65,5 → 70,0 %), mais les joueurs, qui lisent la chance de but avant de tirer, ont renoncé aux frappes de loin et sont allés tirer plus près :
- tirs par match (hors penaltys) 31,68 → 26,10 (tirs par équipe − 2,79 [− 3,52 ; − 2,06]) ;
- tirs hors de la surface 734 → 294 ; tirs à moins de 12 m 1 115 → 1 424, soit 35,2 → 54,6 % des tirs ;
- distance moyenne de tir 13,85 → 11,85 m, sous la fourchette réelle (13,6 à 16,07 m) ;
- part des buts marqués dans la surface + 8,9 points [+ 3,8 ; + 14,1].

Les tirs de près, que le gardien arrête peu en toute physique, ont compensé : la conversion par zone n'a pas baissé. Le gardien n'est donc pas le bon levier. Ce qui fait marquer trop, c'est **la facilité à se procurer des tirs de près** (déjà 35 % des tirs à moins de 12 m avant l'essai). Le nombre de tirs, lui, devient réaliste avec l'essai (26 par match), ce qui confirme que la décision de tirer réagit bien à la chance annoncée.

Effets de bord relevés dans les scènes construites (six tests échouaient, non corrigés puisque le changement est annulé) :
- tir propre de 16 m à 0,67 fois la table cible du `05l` ;
- saturation de la portée du gardien moyen dès 16 m, Reflexes ne jouant plus au-delà ;
- tirs de 14-15 m qui ne valent plus la conduite dans les scènes de décision.

**Décision :** changement annulé (`v2engine/shooting.py` et tests rendus à leur état de `dde23dc`), conformément aux critères posés avant le code. Aucune constante modifiée. Constat repris au `57c` : diagnostic de l'accès aux tirs de près.
**Première lecture pour le `57c`** (exploration non outillée, script de travail hors dépôt, relevés `57a-tirs.json` et `57b-tirs-apres.json`, à reproduire par un outil versionné) : les tirs de près ne sont pas des tirs libres. À moins de 8 m, 9 % seulement sont sans pression et sans défenseur dans le cône ; 38 % sont sous la pression maximale (0,4) ; ils convertissent pourtant à 28 %. Les deux tiers de ces tirs suivent une conduite du tireur (origine « dribble » : 314 sur 473 à moins de 8 m, 334 sur 642 de 8 à 12 m). Piste : le porteur arrive trop facilement au contact du but en conduite, et un tir de près, même pressé, reste très dangereux. Repère réel à chercher : part des tirs précédés d'une passe décisive (tir assisté) face à ceux qui suivent une action individuelle.

Durée : estimé 2 h ; réel environ 1 h 30 (essai, mesures, analyse, annulation), sans clôture de code. Temps machine hors total : séries avant et après (environ 19 min chacune), relevé des tirs (environ 26 min), suites partielles.

## Acceptance criteria

- [x] Critères chiffrés et constantes validés avant le code
- [ ] Constantes modifiées, commentaires de `shooting.py` mis à jour
- [ ] Tests adaptés (valeurs validées) et suite complète passée
- [ ] Série avant/après de 100 matchs comparée
- [ ] Relevé des tirs après : parts arrêtées et conversion par zone face aux critères
- [ ] Calage de la chance évaluée vérifié
- [ ] Conclusion chiffrée et ticket suivant proposé
