# L93b: L'effort dans le contrôle à l'interception (correctif à la cause)

**Status:** à faire (créé le 22/12/2026 sur issue positive du `L93a`, DEC-108, DEC-224) ; phase 2 (défense), ajouté en fin de phase, avant la porte 2 (`L54`), règle 2 du `L136` ; systémique (la cause, la loi du contrôle, sert toute réception) : fusion après la porte 2.

**Origine :** `L93a` (22/12/2026, mesure seule, 100 matchs, PC, `L93a-base-100.log`) : 95,0 % [93,1 ; 96,7] des interceptions difficiles (ballon à 14 m/s ou plus, défenseur au bout de sa portée, lancé ou de côté) sont contrôlées proprement, autant que les interceptions faciles (Sd − Sf − 1,1 point [− 3,4 ; + 1,0]). Cause établie par lecture : la difficulté du contrôle (`possession.control_difficulty`, `v2engine/possession.py:337-339`) ne lit ni l'écart au contact, ni la vitesse du joueur, ni l'angle.

**Blocked by :** `L93a` (livré). **Bloque :** la porte 2 (`L54`).

**Ce que le ticket doit changer à l'écran :** un défenseur qui coupe une passe appuyée en extension, lancé ou de côté, ne la garde plus au pied presque à coup sûr : il la dévie plus souvent, et le ballon repart libre. Une passe lente coupée de face reste maîtrisée.

**Cadre fixé par le `L93a` (DEC-224) :**
- Un seul chemin : la probabilité de contrôle (`control_probability`) et, à l'échec, le contrôle raté existant (`missed_control_velocity`) ; jamais `possession.deflect` en plus (une couche de plus, registre `docs/REGISTRE_COUCHES_V2.md`).
- À décider avant le code, avec Fred (niveau 3 probable) puis le propriétaire : forme du terme d'effort (écart au contact rapporté à la portée, vitesse du joueur, angle) ; s'il vaut pour toute réception ou pour le seul contact non préparé (les réceptions visées se contrôlent aujourd'hui pareil à vitesse égale) ; attribut qui l'atténue (First Touch, Technique, Anticipation : risque de double comptage avec la lecture de passe et la portée du lecteur, `docs/CARTE_ATTRIBUTS_V2.md`) ; direction et vitesse du ballon après une interception manquée (aujourd'hui moitié de sa vitesse, 20 à 60° d'écart : une seule touche en 100 matchs vient d'une interception manquée).
- Constantes produit au propriétaire avant le code ; aucun repère réel trouvé pour la part d'interceptions maîtrisées (données ouvertes StatsBomb : calcul facultatif).
- Volumes (touches, corners) : garde de non-dégradation lue en bande, jamais une cible (règle d'or).

**Contrat d'acceptation (à écrire au lancement, avant le code) :** classification (systémique) ; critère d'arrêt ; base = `L93a-base-100.json` (même sonde) ; effet attendu et indicateur (I1 du `L93a`, part contrôlée en Sd) ; batterie de non-dégradation (12 indicateurs) et gardes des dettes (`docs/agents/portes.md`) ; témoins buts, tirs, face-à-face (règle 4).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (Fred, constantes au propriétaire) | 1 h |
| Développement | 1 h |
| Tests (scène « passe rapide coupée au bout de la portée contre passe lente de face ») | 45 min |
| Intégration et vérifications (série avant/après, batterie, registre des couches) | 1 h |
| **Total** | **3 h 45** |

Confiance : faible (forme du terme d'effort et attribut à trancher). Temps machine à part : série de sonde après (environ 15 min), série `bench_series` avant/après (environ 10 min chacune), suite complète (environ 8 min).

## Acceptance criteria

- [ ] Contrat écrit avant le code (classification, critère d'arrêt, effet attendu et indicateur), avis de Fred, constantes validées par le propriétaire
- [ ] Scène : une passe rapide coupée au bout de la portée est plus souvent manquée qu'une passe lente coupée de face
- [ ] En match (100 matchs, PC) : I1 remesuré avec la sonde du `L93a` ; batterie de non-dégradation dans ses bandes ou écart expliqué ; témoins rapportés
- [ ] Registre des couches mis à jour ; test « attribut 99 contre 11 » à jour si un attribut est branché
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
