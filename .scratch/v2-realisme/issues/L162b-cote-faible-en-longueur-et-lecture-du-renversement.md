# L162b: Diagnostic du côté faible en longueur et lecture du renversement (conditionnelle au diagnostic)

**Status:** livré (18/12/2026), validé expert + QC ; phase 1, avant la porte 1 (`L142`) ; fusion des `L162` (diagnostic du côté faible en longueur) et `L160` (lecture du renversement par le côté faible), décision du propriétaire du 17/12/2026 (DEC-084 : « Fusion L162 + L160 en L162b (4 h, critère d'arrêt : 2 h de sonde max) le 17/12/2026. »).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L162b` ») : `.scratch/v2-realisme/issues/L162-diagnostic-cote-faible-en-longueur.md` (origine, questions d'entrée, sonde `scripts/sonde_cote_faible.py`, avis facultatifs de l'expert du `L96`) et `.scratch/v2-realisme/issues/L160-lecture-du-renversement-par-le-cote-faible.md` (scène attendue, attributs).

**Déroulé :** 1. diagnostic du `L162` (mesure, sans code moteur) ; 2. seulement si le diagnostic donne une cause actionnable, correction à la cause (lecture du renversement du `L160` ou autre cause trouvée), règle et constantes proposées au propriétaire avant le code.

**Critère d'arrêt (DEC-084) :** si le diagnostic ne produit pas de cause actionnable en 2 h de sonde, le lot se clôt en dette nommée (tableau des dettes) et la partie correctif est retirée.

**Hypothèse actionnable (règle du juste-à-temps, DEC-108, ajoutée le 17/12/2026) :** l'écart en longueur (environ 17 m) vient de ce que le côté faible ne lit pas le renversement pendant le vol (lecture du `L160`). Diagnostic négatif (pas de cause actionnable en 2 h de sonde) : clore en dette nommée (`docs/DETTES.md`) et retirer la partie correctif. Positif (cause nommée, mesurable) : corriger à la cause. Ambigu : rejouer la sonde sur les graines 100 à 199 avant de trancher.

**Classification :** mesure seule pour la partie diagnostic ; à poser avant le code pour la partie correctif (vraisemblablement systémique).

**Blocked by :** aucun. **Bloque :** porte 1 (`L142`).

## Estimation

**Total 4 h** (décision du propriétaire, au lieu de 2 h 40 + 3 h 10) : diagnostic et sonde 2 h au plus ; correctif conditionnel, tests et clôture 2 h. Confiance : faible. Temps machine à part : une série de 100 matchs (environ 12 min, PC), une série avant/après et la suite complète si un correctif est codé.

## Lancement (18/12/2026)

**Estimation** : inchangée (4 h, DEC-084 ; diagnostic 2 h au plus). **Classification** : mesure seule pour le diagnostic ; un correctif éventuel serait classé à sa création, sur sa cause.

### Diagnostic : déclaré avant la série

Instrument : `scripts/sonde_cote_faible.py`, complété (décomposition longueur / largeur, profondeur de l'ailier par rapport à la dernière ligne et à la ligne des milieux, identité et rôle du défenseur le plus proche, milieu du côté faible ; au départ des changements de côté, vitesse du défenseur le plus proche vers le receveur et distance regagnée pendant le vol ; réserve A1 du `L96` faite : la docstring ne cite plus `Bloc._update_weak_guards`). Graines 0 à 99, 18 processus, PC. Lecture sur l'ensemble et en « défense placée ».

Règles de lecture :
- **R1 (prémisse du `L162`)** : pour l'ailier opposé à plus de 15 m de tout défenseur, l'écart médian en longueur est-il plus grand que l'écart médian en largeur ? Oui : prémisse tenue ; non : l'écart est en largeur ;
- **R2 (lecture du renversement, `L160`)** : au départ des changements de côté, défenseur le plus proche à moins de 0,5 m/s vers le receveur dans au moins 60 % des cas, et receveur libre (plus de 9 m) à la réception dans au moins 50 % ;
- **R3 (attribution)** : pour l'ailier à plus de 15 m, défenseur le plus proche « autre » (ni latéral ni milieu du côté faible) dans au moins 50 % des échantillons.

Suites écrites avant la série (DEC-108, point 3) :
- **R2 vraie** : cause nommée (le côté faible ne lit pas le renversement avant le départ du ballon) : la lecture du `L160` va à Fred puis au propriétaire avec ses constantes avant tout code ;
- **R3 vraie** (et R2 fausse) : cause nommée (personne n'a l'ailier haut du côté faible) : correctif à la cause soumis à Fred puis au propriétaire ;
- **R2 et R3 fausses** : pas de cause actionnable ; si R1 est fausse, la prémisse « en longueur » est réfutée et l'écart restant est le resserrement du côté faible déjà traité et retiré au `L96` (DEC-070 à DEC-072) ; le lot se clôt en dette nommée et la partie correctif est retirée (critère d'arrêt de DEC-084) ;
- **ambigu** (R2 ou R3 à moins de 5 points de son seuil) : sonde rejouée sur les graines 100 à 199 avant de trancher.

Essai de l'instrument (1 match, graine 0, non décisif) : pour l'ailier à plus de 15 m, écart médian en longueur 4,9 à 6,3 m contre 16,9 à 18,2 m en largeur ; latéral et milieu du côté faible à environ 5 m de l'axe.

### Résultats (18/12/2026, PC)

Série : `.scratch/v2-realisme/mesures/L162b-sonde-100.log` (encodé cp1252), `.json` ; graines 0 à 99, 18 processus, 12,2 min.

- **R1 fausse** : ailier opposé à plus de 15 m de tout défenseur (ballon dans un couloir extérieur) : écart médian au plus proche 6,6 m en longueur, 17,4 m en largeur (défense placée 6,3 / 17,6) ; la prémisse « en longueur » du `L162` est réfutée (l'ailier est 16 m devant la dernière ligne, mais un milieu est à sa hauteur).
- **R2 fausse** : au départ des 8 487 changements de côté, plus proche à moins de 0,5 m/s vers le receveur 59,7 % [58,7 ; 60,8] (seuil 60 %) ; receveur libre (plus de 9 m) à la réception 17,2 % (seuil 50 %) ; la défense regagne 6,3 m (médiane) pendant le vol de 1,9 s ; issue : reçue 66,9 %, interceptée 23,4 %. Clause « ambigu » : la première condition est à 0,3 point de son seuil, la seconde à 33 points ; R2 étant une conjonction, aucun rejeu ne peut la rendre vraie (lecture de Fred, décision du propriétaire, DEC-132).
- **R3 fausse** : défenseur le plus proche de l'ailier à plus de 15 m : milieu du côté faible 52,7 %, latéral du côté faible 29,2 %, autre 18,1 % ; rôle « bloc » 90,6 %.
- Défense placée : ailier opposé à plus de 15 m de tout défenseur 71,2 % du temps, à plus de 9 m 95,0 % ; latéral opposé à 5,0 m de l'axe (médiane), milieu du côté faible à 5,2 m. Transition défensive : 13,7 %.
- Repère réel (question 3 du `L162`) : distance à l'axe du latéral du côté faible **non trouvé** (recherche de Fred) ; repère le plus proche : largeur d'équipe 35 à 48 m, tous états confondus (`docs/INDICATEURS_V2.md`).

**Suite appliquée** (« R2 et R3 fausses ») : pas de cause actionnable ; l'écart restant est le resserrement du côté faible déjà nommé au `L96`, dont le traitement est fixé par DEC-105 (biais doux, après l'audit `PER-01`). Avis de Fred (niveau 3) : clore en dette nommée sans rejouer, lot porteur `PER-01`. Décision du propriétaire du 18/12/2026 (DEC-132) : « Clore maintenant (Recommandé) ». Partie correctif (lecture du renversement du `L160`) retirée (DEC-084) ; dette D-39 ; aucun ticket créé (DEC-108) ; aucun fichier de `v2engine/` modifié.

## Acceptance criteria

Diagnostic (depuis le `L162`) :
- [x] Critères chiffrés posés avant la série
- [x] Décomposition largeur / longueur rapportée (100 matchs, PC), par situation
- [x] Joueur le plus proche de l'ailier haut et place du milieu du côté faible rapportés ; repère réel sourcé ou « non trouvé »
- [x] Proposition de correction à la cause (ticket créé dans sa phase) ou clôture du défaut, avec l'avis de Fred et la décision du propriétaire

Correctif, seulement si le diagnostic donne une cause actionnable (depuis le `L160`, la condition d'ouverture étant remplacée par le critère d'arrêt ci-dessus) :
- [x] (remplacé) La condition d'ouverture du `L160` (série « après » du `L96`) ne s'applique plus : le correctif ne s'ouvre que si le diagnostic donne une cause actionnable en 2 h de sonde au plus (critère d'arrêt de DEC-084)
- [ ] Diagnostic rapporté (100 matchs, PC)
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur orienté vers le côté faible : le latéral opposé ressort sur son ailier avant la passe
- [ ] Série avant/après (100 matchs appariés, PC) ; témoins de la règle 4 ; déterminisme ; suite complète passée

## Comments

- 17/12/2026, Claude : créé par la fusion du `L162` et du `L160` (revue de la feuille de route, partie 1, DEC-084).
- 18/12/2026, Claude : diagnostic livré (R1, R2, R3 fausses) ; avis de Fred (niveau 3) ; décision du propriétaire (DEC-132, « Clore maintenant (Recommandé) ») : clôture en dette nommée D-39, partie correctif retirée (cases du correctif sans objet).
- 18/12/2026 — clôture allégée (mesure seule). Expert : APPROVED (`L162b-expert-1.md`). QC : VALIDÉ. A1 (bande d'ambiguïté à écrire par condition) et A2 (chiffres homogènes dans D-39, fait) facultatives.
