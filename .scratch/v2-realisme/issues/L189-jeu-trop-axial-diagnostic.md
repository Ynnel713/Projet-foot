# L189: Jeu trop axial, ailiers et latéraux démarqués non servis (diagnostic, mesure seule)

**Status:** à faire (21/12/2026) ; lot de la phase 4 (attaque), joué en avance sur **dérogation du propriétaire du 21/12/2026** (règle 3, DEC-219) : « Oui, dérogation pour le diagnostic après L52a ». Dérogation valable pour ce seul ticket, et pour le seul diagnostic : tout correctif qui en sortirait reste en phase 4, sauf nouvelle dérogation écrite.

**Origine :** constat du propriétaire du 21/12/2026, pendant le `L52a` (situations de porteur au ras de la ligne très rares) : « le jeu est beaucoup trop axial, les ailiers et latéraux sont rarement servis même démarqués, il faut remédier à ça rapidement car il s'agit d'un des défauts les plus visibles ». Constat déjà fait le 21/11/2026 (`docs/INDICATEURS_V2.md`, section 56 : « les joueurs s'obstinaient dans l'axe alors que des solutions existaient sur les côtés »). Dettes voisines : D-51 (perception des défenseurs sur la ligne de passe), D-52 (passes choisies contre la propre lecture du passeur), toutes deux « rendez-vous phase 4 ».

**Place :** juste après la clôture du `L52a`, avant le `L52b`. **Blocked by :** `L52a` (ordre seulement). **Bloque :** rien dans la phase 2 ; nommera le porteur de la correction en phase 4.

**Ce que mesure le ticket (sans rien changer au jeu) :** combien de fois un porteur garde ou joue dans l'axe alors qu'un ailier ou un latéral est démarqué sur le côté ; si le porteur le voit (perception, mémoire) ; comment il évalue cette passe face à celle qu'il choisit (chance de passe, valeur, risque) ; et d'où vient l'écart (perception, évaluation de la passe vers le côté, bruit de Decisions ou goût du risque). Repères réels à chercher (part des attaques par les côtés, passes reçues par les latéraux et ailiers), ou « non trouvé ».

## Contrat (écrit avant la série)

À écrire au lancement, après l'avis de Fred (hypothèses décisionnelles, seuils d'instrument, issues DEC-108), sonde validée selon DEC-185 avant la série.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (avis de Fred) | 40 min |
| Sonde et validation (DEC-185) | 1 h 20 |
| Lecture, documentation, porteur nommé | 40 min |
| **Total (travail effectif)** | **2 h 40** |

Confiance : faible (périmètre de la sonde à fixer avec Fred). Temps machine, non compté : une série de 100 matchs (environ 10 min).

## Acceptance criteria

- [ ] Dérogation citée (DEC-219) ; aucun fichier de `v2engine/` ni de `tests/` dans le diff
- [ ] Contrat écrit avant la série : classification, critère d'arrêt, hypothèses et issues (DEC-108)
- [ ] Sonde validée avant la série (DEC-185)
- [ ] Série de 100 matchs (PC, graines 0 à 99)
- [ ] Porteur de la correction nommé (lot de la phase 4 existant ou créé selon la règle 2), dettes mises à jour
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
