# 01: Match court, deux périodes de 12 minutes

**Status:** livré (31/12/2026), validé expert + QC

**Origine :** propriétaire, 31/12/2026 : « Les mi temps vont maintenant durer 12 min chacunes. Le chrono lui affichera toujours 90 min […]. On oublie les options résumé et temps fort. Les attributs joueurs doivent toujours être fidèlement représentés et le nombre de buts par match doit osciller entre 2,7 et 3 en moyenne. […] Refais la roadmap et continuons sur ce nouveau projet plus simple », puis « commence par la durée des matchs » et « Continue sans moi jusqu'à nouvel ordre ». Réponses à ses huit questions : DEC-366.

**Regroupe** le `v2-realisme/L208` (`L206` et `L207` remis, même demande de fond, validation commune).

**Ce que voit le spectateur :** un match complet en 24 minutes d'écran, chrono de 0 à 90 ; joueurs et ballon 10 % plus rapides ensemble ; des joueurs peu endurants émoussés à la fin.

**Classification :** systémique. **Critère d'arrêt :** chrono qui recule ou saute à l'écran, hors attente sautée et hors ralenti d'un but (la lecture y revient de 8 s, comme avant) ; vitesse d'un joueur ou du ballon changée dans le moteur ; énergie finale des attaquants hors de 0,50 à 0,75.

## Contenu

1. `v2engine/horloge.py` : 13,2 min simulées par période (12 min d'écran à + 10 %), chrono × 3,41, arrêté pendant les attentes que l'écran saute (au-delà de 3 s, 6 s après un but).
2. `Tick.clock`, `MatchTrace.clock_at` : heure affichée de chaque instant ; API, HUD, buteurs, frise de momentum.
3. Temps additionnel compté au chrono affiché.
4. `movement.EFFORT_SCALE` = 3 : la fatigue d'un match entier.
5. Lecture à × 1,1 (`useMatchPlayback.PLAYBACK_SPEED`), ralentis inchangés.
6. Banc, sondes et tranches passés au nouveau format ; suite de tests répartie sur GitHub (`scripts/suite_github.py`).
7. `docs/FEUILLE_DE_ROUTE.md`, méthode allégée dans `CLAUDE.md`.

Constantes données par le propriétaire (12 min, 90 affichées, « comme sur 90 min », « très légèrement ») ; valeurs 3 et 10 % choisies par Claude, confirmées par lui le 31/12/2026.

## Test de légitimité

(a) Type : durées, vitesse de lecture et attentes, **produit** (demande du propriétaire) ; `EFFORT_SCALE`, **loi** (échelle de temps de la fatigue). (b) Sans objet. (c) `EFFORT_SCALE` : un match de 90 min et le match court doivent vider la même part de la réserve ; calée sur l'énergie finale mesurée, jamais sur les buts. (d) Ablation : sans lui, l'attaquant finit à 0,87-0,89 et Stamina n'agit presque plus. (e) Contradiction : aucune ; la récupération entre deux sprints, en secondes, reste en temps réel. `RECEPTION_CALM_S` 2,3 → 1,7 et `standoff_margin_m` : tests aux fiches `L206` et `L207`, décision DEC-364.

## Essai avant code (`mesures/f24-essai.log`, 200 matchs par essai, moteur du `L208`, 24 min sans temps additionnel ni accélération)

1,79 but [1,60 ; 1,98] ; 10,7 tirs ; 437 passes ; conversion 17 %. Énergie finale : avant-centre 0,87, ailiers 0,89 sans fatigue comprimée ; 0,64 et 0,69 avec.

## Résultat (série `fc1`)

200 matchs (indices 0 à 199, GitHub, moteur `496ef85b77cff6bb`), et 300 autres pour les résultats selon l'écart de niveau (`mesures/FC1-resultats.log`).

| | Match court | But |
|---|---|---|
| Buts par match | 2,10 [1,89 ; 2,32] | 2,7 à 3 |
| Tirs par match | 11,9 | 13 à 16 |
| Tirs cadrés ; transformés | 36 % ; 15 % | — |
| Passes ; réussies | 537 ; 89 % | — |
| Centres ; corners par match | 3,4 ; 1,1 | plus (étape 3) |
| Fautes ; hors-jeu ; tacles | 6,1 ; 1,9 ; 10,8 | — |

| Écart de niveau (100 matchs chacun, terrain neutre) | Favori gagne | Nul | Surprise |
|---|---|---|---|
| Égal (0,7 point de note) ; réel 36,5 / 27 / 36,5 | 35 % | 29 % | 36 % |
| Moyen (5,3) | 46 % | 34 % | 20 % |
| Gros (13,8) | 60 % [50 ; 69] | 28 % | 12 % |

Aucun résultat n'est imposé. Les nuls sont un peu trop nombreux tant qu'il manque des buts ; comparaison aux cotes à la dernière étape.

Vu sur le vrai écran (Chromium, PSG - OM) : 29,7 secondes affichées pour 8 secondes réelles (attendu 30), aucune erreur.

Relevé : `mesures/FC1-serie.log`. Un match calculé en environ 155 s par processus sur GitHub, 405 s avant.

Énergie finale (`mesures/energie-fin.log`, 9 matchs, temps additionnel compris) : avant-centre 0,59, ailiers 0,64, meneur 0,69, autres 0,74 à 0,77 (cible des attaquants : 0,60 à 0,65).

## Acceptance criteria

- [x] 12 min par période à l'écran, chrono 0 à 90, attentes sautées non comptées
- [x] Même graine, même match
- [x] Fatigue de fin de match dans la cible du 09/12/2026 (attaquants vers 0,60 à 0,65)
- [x] Référence mesurée, suite complète, feuille de route

## Relecture (31/12/2026)

- Contrôle qualité, passage 1 : refusé. Un but à la dernière seconde de la 1re période s'affichait « 45' » sur la frise au lieu de « 45+N' » : corrigé ; tests ajoutés (libellé, arrêt du chrono dans un vrai match, 70e minute au chrono, facteur 3 de la fatigue).
- Expert, passage 1 : pas de verdict sans le contrôle « 99 contre 11 ». Corrigés : délégation écrite trop largement ; attaquant seul présenté à tort comme réglé (2,29 [2,06 ; 2,53] par match court, taux par minute inchangé).
- `GRACE_S` (30 s) et `HARD_STOP_S` (180 s) de `added_time.py` restent en secondes du moteur, environ 1,7 et 10 minutes affichées ; à préciser dans l'en-tête au prochain lot qui touche le moteur (l'empreinte de la série en dépend).
- `FC1-banc-100.json` : listes par match des graines 0 à 99, moyennes « agrégé » des 200 matchs (noté dans le fichier).
- Contrôle « 99 contre 11 » complet (32 graines, poste cloud, 54 min) : 1 passé, **1 échec** : trois paires non déclarées sur la place visée par le premier défenseur (Acceleration + Anticipation, Aggression + Agility, Agility + Anticipation ; 1 ou 2 cas). Critère d'arrêt du `L208` atteint ; même mécanisme que la marge gardée par le propriétaire le 30/12 : déclarées, moteur inchangé (DEC-367). Rejoué en entier après la déclaration : 2 passés, 0 échec.
- Ces trois paires, l'accélération de 10 % et la fatigue × 3 : confirmées (propriétaire, 31/12/2026 : « Je confirme les trois points, continue l'étape 2 »).

- Contrôle qualité, passage 2 : validé.
- Expert, passage 2 : APPROVED, aucune réserve ; facultatif : préciser l'en-tête de `added_time.py`, citer la confirmation du 31/12 dans la carte, durée par match du banc.
- Suite courante, GitHub : 4 990 passés, 5 ignorés ; avec les outils en archive, avant ces corrections : 6 428 passés, 5 ignorés.

## Points à vérifier à l'écran

- L'accélération de 10 % se sent-elle comme naturelle ? Un seul chiffre à changer (deux fichiers, un test les compare).
- Le saut du chrono après une attente.

## Estimation

3 h (moyenne). Durée réelle : environ 4 h, projet redéfini en cours de route compris.

## Comments

- 31/12/2026, Claude : créé à la demande du propriétaire.
