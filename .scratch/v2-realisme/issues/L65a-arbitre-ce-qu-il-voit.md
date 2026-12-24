# L65a: L'arbitre décide sur ce qu'il voit (fait réel et décision séparés)

**Status:** livré (22/12/2026), validé expert + QC ; clos en mesure seule (aucun fichier de `v2engine/` ni de `tests/`), en dette sur décision du propriétaire (DEC-227 : « Oui, clore en dette ») ; dettes D-63, D-64, D-65 ; phase 2 (défense), rang du `L65`.

**Origine :** découpage du `L65` au lancement, DEC-225 (décision du propriétaire du 22/12/2026 : « Oui, lance L65a ») : `L65a` (ce ticket, ancien `v2-realisme/21a`) ; gravité de la faute selon l'action (ancien `21b`) : dette D-62, porteur `L86`.

**Blocked by :** aucun (`L19` livré le 07/12/2026). **Bloque :** `L68`, `L69`, `L80`, `L84`, `L86`, `L89`, `E06` (repris du `L65`) ; la porte 2 (`L54`).

## Constats du code (22/12/2026, branche `claude/v2-realisme-staging`, établis par lecture)

- Trois sources de fautes, toutes sifflées dès qu'elles sont tirées : tacle (`v2engine/match.py:1080-1117`, `_foul` à `:424`, avantage si la zone vaut le coup), duel d'épaule (`match.py:296-306`), duel aérien (`_aerial_foul`, `match.py:1809-1828`).
- Hors-jeu jugé au départ de la passe sur les positions réelles, à `OFFSIDE_TOLERANCE_M` = 0,3 m près (`offside.offside_at_pass`, `match.py:1473-1484`), sifflé si un joueur signalé touche le ballon (`match.py:1606-1616`). Cette tolérance est déjà une perception de l'assistant cachée dans la règle ; origine « inconnu » au registre des constantes (`docs/REGISTRE_CONSTANTES.md`, ligne « Règle du jeu et perception », DEC-113). Elle sert aussi de plancher à l'angle mort du passeur (`offside.pass_margin_m`).
- L'erreur humaine actuelle sur le hors-jeu est celle du passeur (`perceived_defence_line`, Vision) : autre agent, autre couche.
- Aucune position d'arbitre ni d'assistant ; sorties jugées exactes.

## Repères réels (recherche du 22/12/2026)

- Hors-jeu : Helsen, Gilis, Weston 2006 (J Sports Sci), Coupe du monde 2002 : 26,2 % d'erreurs sur 337 situations, dont 86,6 % de drapeaux levés à tort (attaquant en jeu) contre 13,4 % de hors-jeu non signalés ; position de l'assistant par rapport à la ligne sans différence entre décisions justes et fausses (effet flash-lag : attaquant en mouvement perçu en avance). Coupe du monde 2006 : drapeaux à tort 10,0 % (24/240). Baldo et al. 2002, Gilis et al. 2009 : même mécanisme. Latence du flash-lag en millisecondes : non trouvée.
- Fautes : Mallo et al. 2012 : environ 14 % de décisions erronées (seconde main) ; Vater, Schnyder, Müller 2024 et Hossner 2019 : angle et distance sans effet sur la justesse. Part des fautes non vues en football professionnel : non trouvée.

## Proposition de Fred (niveau 3, DEC-226, soumise au propriétaire)

Option « C+ » : fait réel au centimètre (loi 11) ; décision de l'assistant = position de l'attaquant perçue en avance (vitesse vers le but × latence flash-lag), signalée si elle dépasse la ligne ; retrait de `OFFSIDE_TOLERANCE_M` du jugement de la règle ; assistants tracés (hauteur de l'avant-dernier défenseur ou du ballon) ; fautes et sorties : décision égale au fait, « faute non vue » en dette (lot des petits contacts) ; arbitre central en dette d'écran ou de VAR. Classification : systémique (attend la porte 2). Constantes au propriétaire : latence flash-lag ; tolérance ramenée à 0 dans le jugement.

**Décision du propriétaire (22/12/2026)** : « Option (a), proposée » (DEC-226 validée ; hausse probable des hors-jeu par match acceptée ; latence à proposer après la base).

## Contrat (écrit avant la série de base, 22/12/2026)

- **Classification :** systémique (cause perceptive : la décision de l'assistant agit sur la ligne, les appels, l'hésitation des défenseurs) ; fusion après la porte 2 (`L54`).
- **Critère d'arrêt (correctif) :** drapeaux levés à tort entre 10 et 26 % des situations serrées (Helsen 2006, Coupe du monde 2006 et 2002), plus nombreux que les hors-jeu non signalés ; batterie de 12 indicateurs dans la bande DEC-155 ; buts, tirs, face-à-face en témoins ; hors-jeu par match rapporté en témoin seulement (règle d'or). Un seul essai : en cas d'échec, arrêt et retour au propriétaire, pas de seconde version.
- **Plancher du passeur :** `pass_margin_m` garde son plancher de 0,3 m (angle mort du passeur, autre agent) ; seule la règle (fait) passe à 0. Aucun changement du comportement du passeur.

### Base (mesure seule, moteur `41e177bb`, graines 0 à 99, PC, 18 processus)

Sonde `.scratch/v2-realisme/mesures/l65a_sonde.py` : enveloppes de `match.offside_at_pass` et `match._log` (lecture seule, aucun tirage, aucun flux) ; empreintes identiques à `L188-l99-sonde-100.json` exigées (sonde neutre).

- **Unité :** départ d'une passe (appel de `offside_at_pass`), receveur visé (cible de la passe) dans la moitié adverse. Écart e = progression du receveur − ligne (le plus avancé du ballon et de l'avant-dernier adversaire), en mètres, positif = au-delà ; v = vitesse du receveur vers le but adverse au départ.
- **Situation serrée S :** |e| ≤ 1 m.
- **B1 :** situations serrées par match.
- **B2 :** distribution de v dans S (médiane, part ≥ 3 m/s, part ≥ 5,5 m/s).
- **B3 :** part de S tranchée par la tolérance actuelle (0 < e ≤ 0,3 m : hors-jeu dans les faits, non signalé aujourd'hui).
- **B4 (décisif) :** part de S dont la décision change entre la règle actuelle (signalé si e > 0,3) et la règle visée (signalé si e + v·L > 0), à L = 0,08 s ; sensibilités L = 0,05, 0,10, 0,15 s ; parts de drapeaux à tort (e ≤ 0 et e + v·L > 0) et de hors-jeu non signalés (e > 0 et e + v·L ≤ 0) rapportées.
- **Témoins :** hors-jeu sifflés par match, buts, tirs.
- **Issues (écrites avant la série, DEC-108) :**
  - **Positive :** B4 ≥ 5 % à L = 0,08 s et B1 ≥ 1 par match → correctif codé dans ce ticket, latence proposée au propriétaire (calée sur la bande Helsen) avant le code.
  - **Négative :** B1 < 1 par match → pas de correctif ; dette « décision de l'assistant » ; seul le retrait de la tolérance part au propriétaire.
  - **Ambiguë :** B4 entre 3 et 5 % ou IC à 95 % qui chevauche 5 % → graines 100 à 199, puis le propriétaire tranche.
- **IC :** bootstrap par match, 2 000 rééchantillonnages, graine 20261222.

## Résultats de la base (22/12/2026, moteur `41e177bb`, graines 0 à 99, PC, 18 processus, 14,8 min)

Fichiers : `.scratch/v2-realisme/mesures/L65a-base-100.log` et `.json` ; essai de 2 matchs (empreintes 2/2) avant la série.

- **Neutralité :** empreintes identiques à `L188-l99-sonde-100.json` : 100/100 ; contrôle de l'instrument : signalés au départ = règle recalculée (e > 0,3), écart 0.
- **B1 :** 4 524 situations serrées, 45,24 par match (66 746 passes vers un receveur dans la moitié adverse).
- **B2 :** vitesse vers le but : médiane 0,12 m/s ; ≥ 3 m/s 10,9 % ; ≥ 5,5 m/s 2,1 %.
- **B3 :** 0 < e ≤ 0,3 m : 18,9 % [17,7 ; 20,1] ; signalées aujourd'hui (e > 0,3) : 10,4 % [9,4 ; 11,4].
- **B4 :** décision changée à L = 0,08 s : 21,0 % [19,7 ; 22,3] ; drapeau à tort / hors-jeu non signalé : 0,05 s 3,6 % / 2,5 % ; 0,08 s 5,8 / 4,0 ; 0,10 s 6,8 / 5,2 ; 0,15 s 9,6 / 7,3.
- **Témoins :** hors-jeu sifflés 4,56, buts 5,97, tirs 35,46 par match.
- **Issue au contrat :** positive (B4 ≥ 5 %, B1 ≥ 1). **Lecture :** B4 est porté surtout par le retrait de la tolérance (B3), pas par le flash-lag ; le critère d'arrêt (10-26 % des situations serrées) comparait des taux sur des dénominateurs différents (Helsen : 337 situations en 64 matchs, environ 5 par match ; ici 45) ; ramené au match, le modèle ferait environ 4,4 erreurs contre environ 1,4 (2002) et 0,4 (2006). Conception écartée avant tout code (DEC-227).

## Décisions de Fred

- **DEC-226** (niveau 3, validée par le propriétaire le 22/12/2026 : « Option (a), proposée ») : option C+ (flash-lag, retrait de la tolérance, fautes et sorties en identité), contrat de la base.
- **DEC-227** (niveau 3, validée par le propriétaire le 22/12/2026 : « Oui, clore en dette ») : ne pas coder C+ ; dettes D-63 (décision de l'assistant), D-64 (tolérance couplée au passeur), D-65 (faute non vue, porteur `L66`) ; Fred reconnaît le critère d'arrêt mal posé (leçon ajoutée, `docs/agents/revision-feuille-de-route.md`, section 9).

## Rapport de clôture

- **Tests :** aucun fichier de `v2engine/` ni de `tests/` ; suite complète non relancée (mesure seule, moteur inchangé depuis `41e177bb`) ; autotest de la sonde : OK.
- **Déterminisme :** sonde neutre (100/100 empreintes identiques à la référence).
- **Durée :** estimée 3 h 20 (ticket avec code), réelle environ 1 h 50 de travail effectif ; écart − 45 % : périmètre réduit à la base et à la clôture en dette (décision du propriétaire), estimation non réannoncée avant la clôture.

## Estimation

| Poste | Durée |
|---|---|
| Analyse, sources, conception | 40 min |
| Base mesurée (sonde, série) | 40 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 35 min |
| **Total (travail effectif)** | **3 h 20** |

Confiance : moyenne à faible (latence non sourcée ; effet sur les hors-jeu par match, D-08, non chiffré). Temps machine, hors total : deux séries de 100 matchs (environ 10 min chacune), suite complète (environ 7 min).

## Acceptance criteria

- [x] Conception tranchée par le propriétaire (DEC-226), constantes validées avant le code
- [x] Base mesurée avant le code, issues écrites d'avance
- [ ] ~~Fait et décision tracés séparément~~ : sans objet (clos en dette, DEC-227)
- [x] Classification et critère d'arrêt au contrat
- [ ] ~~Série avant/après~~ : sans objet (aucun changement du moteur) ; témoins de la base rapportés
- [x] Déterminisme : sonde neutre, 100/100 empreintes identiques
- [ ] ~~Suite complète~~ : non relancée, aucun fichier de `v2engine/` ni de `tests/` (mesure seule)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- **22/12/2026, passage 1 (clôture allégée, mesure seule)** : expert `APPROVED` (empreinte 2a1d47f6) ; QC `VALIDÉ` (réserve de méthode : absence de `v2engine/` et `tests/` vérifiée sur le patch, sans `git diff` ; confirmée par `git diff --stat 41e177bb -- v2engine tests` vide) ; clôture journalisée `VALIDÉ`. Améliorations facultatives : A1 porteur exact de D-63 et D-64 à désigner au plus tard à la porte 4 (`L144`) ; A2 estimation non réannoncée après la réduction du périmètre (reconnue, écart expliqué). À surveiller (expert) : refaire la base avec cette sonde quand les appels livreront des receveurs lancés ; tout critère calé sur Helsen en erreurs par match.
