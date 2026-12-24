# L54b: Indicateurs de défense collective et rapport défensif de match (mesure seule)

**Status:** découpé (24/12/2026, DEC-267) en `L54b1` (rapport comparé au réel, D-57, D-59, D-74) et `L54b2` (D-09, D-84 (b), D-73, cumuls) ; la phase 3 attend les deux

**Origine :** découpage du `L54` (DEC-253, 23/12/2026) ; reprend les tickets `10j` et `41` (contenu et critères : leurs fiches). Phase 2, après `L54a` ; la phase 3 l'attend.

**En quoi il consiste :** rien ne change dans le jeu. Un rapport dit comment l'équipe défend sur un match : trous entre deux défenseurs voisins, défenseur en retard qui garde un attaquant en jeu, sorties en chaîne sans couverture, défenseurs attirés hors de leur zone, fautes et leur zone, hors-jeu, relances et pertes, origine des buts encaissés.

**À lire aussi (contrat de la porte 2) :** part des défenseurs qui laissent un attaquant en jeu en le marquant (`L53a` : 397 cas sur 40 matchs, 27,0 %, moteur d'avant le `L163`) ; D-57 ; cumul des deux reculs d'un défenseur lent qui lit la profondeur (Pace par la ligne, Anticipation par la couverture, DEC-255) ; origine des buts, qui tient lieu de diagnostic des buts si leur baisse n'est pas démontrée au `L54a`.

**Dettes portées :** D-09, coulissement latéral en retard, surtout du côté faible (DEC-263 ; ce que la mesure doit départager : `docs/DETTES.md`) ; D-84 (b), joueur qui hésite et repart en arrière dans les 2 s, effet à l'écran sans mesure validée (`docs/DETTES.md`, `ECRAN-01`). Rendez-vous des deux : porte 3 (`L106`).

**Ajoutées à la porte 2 (24/12/2026, DEC-265), lecture seule, rendez-vous porte 3 :** D-57 et D-59 (attaquant libre dans et devant la surface), D-73 et D-74 (marqueurs en retard, attaquants seuls entre 25 et 40 m : compter d'abord les cas réels). Découpage à examiner au lancement si l'estimation dépasse 4 h.

**Classification :** mesure seule. **Critère d'arrêt :** seuils, zones et repères réels (sourcés ou « non trouvé ») proposés au propriétaire avant le code ; un écart devient une dette nommée, jamais un ticket créé ici (DEC-108).

**Blocked by :** `L54a`. **Bloque :** phase 3.

## Estimation

2 h 05 (`10j`) + 1 h 30 (`41`) − 20 min : **3 h 15**, confiance moyenne ; à reprendre au lancement. Machine : une série et la suite, environ 25 min.

## Acceptance criteria

- [ ] Critères du `10j` et du `41`, repris et chiffrés au lancement
- [ ] Indicateurs définis dans `docs/INDICATEURS_V2.md`, rapport publié sur 50 matchs au moins
- [ ] D-09 : coulissement relu avec la même sonde, côté faible à part, avec le déplacement du ballon et la part du mouvement dirigée vers la place ; statut de la dette écrit dans `docs/DETTES.md`
- [ ] D-84 (b) : au lancement, avant toute série, choisir un défaut connu et visible à l'image, autre que les allers-retours de rôle corrigés au `L195`, puis vérifier que la sonde le retrouve (DEC-185) ; si oui, mesure rapportée et statut de la dette écrit dans `docs/DETTES.md` ; sinon, retour au propriétaire à la porte 3, sans report automatique
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
- 24/12/2026, Claude : **avant tout usage de D-73 et D-74**, remesurer leur base sur le moteur courant ; leurs chiffres datent d'avant le `L195`, qui a changé la réception des passes au sol (réserve A1 de l'expert au `L54a`, propriétaire : « Accepter A1 (Recommandé) »).
