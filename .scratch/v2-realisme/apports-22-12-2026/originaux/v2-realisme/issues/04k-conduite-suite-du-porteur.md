# 04k: Conduite : compter ce que le porteur devra faire ensuite

**Chantier :** `v2-realisme` (audit de réalisme du 05/11/2026, `spec.md`). **Priorité :** P0 (P1 validée puis promue le 22/12/2026, chantier « QI foot » ; les défenseurs et le gardien portent trop le ballon sous pression). **Catégorie :** décision.

**Origine :** constat du propriétaire (22/12/2026) : les joueurs, surtout les défenseurs et le gardien, portent le ballon plus que nécessaire ; un défenseur ou un gardien devrait jouer sobre et sûr.

**Constat vérifié :** `decision.dribble_options` donne à la conduite la chance de garder le ballon 1,5 s (`DRIBBLE_REFERENCE_S`) x le danger de l'endroit atteint. Le porteur devra pourtant encore passer ou tirer ensuite, et ce risque n'est compté nulle part. La conduite (88 % de garde) bat donc la passe la plus sûre (75 % en moyenne pour un DC), même sous forte pression et sans terrain gagné, et le choix se répète toutes les 0,5 s.

**What to build:** La valeur d'une conduite tient compte de la meilleure suite du porteur (passe ou tir) après elle, dans la monnaie commune du ticket `v2-collectif/33`. Même règle pour tous les postes : le jeu sobre des défenseurs et du gardien doit en découler. Pas de règle « un défenseur ne conduit pas » : un DC garde le droit de monter dans un espace libre.

**Façon de faire : A, validée par le propriétaire le 22/12/2026 ; B en repli.**
- **A, sans constante (retenue, non mesurée)** : évaluer la meilleure suite depuis le point atteint, avec la pression et les lignes de passe à cet endroit. Une conduite qui ouvre une passe est récompensée. Coût de calcul à mesurer.
- **B, avec un dosage** : valeur de la suite = part `a` de la meilleure option actuelle, le reste comme aujourd'hui. Mesuré ci-dessous ; `a` = 0,75 proposé si A ne tient pas les seuils : valeur **non validée**, à soumettre au propriétaire avant tout passage à B.

**Point de vigilance (asymétrie) :** une passe reçue est aussi évaluée comme si le receveur gardait le ballon sans avoir à le rejouer (`now = danger(mate.position)`). Ne corriger que la conduite avantage la passe : les parts mesurées ci-dessous sont donc des bornes basses pour la conduite. D'où la règle du receveur ci-dessous.

**Règle du receveur (validée par le propriétaire le 22/12/2026) :** la même règle s'applique au receveur d'une passe : ce qu'il devra faire ensuite compte, et le risque de cette suite est compté **là où il se trouve**. Un partenaire sans solution près de son propre but est donc fortement pénalisé ; un attaquant sans solution loin de ce but l'est peu. Jamais « pas de solution, donc mauvaise passe » : cela découragerait le ballon long sous pression (`v2-collectif/15`). Effet mesuré séparément de celui de la conduite ; ticket à part si l'estimation est dépassée.

**Hors de ce ticket :** risque de la passe (18g) ; coût d'une perte selon la couverture défensive (ticket à créer si une mesure sur plus de matchs confirme l'écart ci-dessous) ; comportement propre au gardien (seulement s'il avance encore trop après ce ticket) ; jeu long (`v2-collectif/15`).

**Attributs :** aucun rôle nouveau (Dribbling, Passing, Vision et Decisions gardent le leur)

**Blocked by:** 04a, `v2-collectif/33` (livrés).

**Bloque :** 24b, `v2-collectif/22a`. À faire de préférence avant 18g et 18e, dont il change les volumes.

**Status:** à faire (façon A, règle du receveur, seuils et priorité validés le 22/12/2026 ; toute constante nouvelle à proposer avant le code)

## Mesures de départ (22/12/2026, moteur à `fc8b8e7`)

7 extraits de match de 30 min (affiches 7 à 13, graines 20260930 à 20260936), lecture seule. Possessions commencées dans son propre tiers, temps de réception compris :

| Poste | Possessions | Durée moyenne | Plus de 6 s | Avancée médiane | Perte en conduisant | Perte sur passe |
|---|---|---|---|---|---|---|
| Gardien | 35 | 4,6 s | 20 % | 8,8 m | 14 % | 9 % |
| DC | 173 | 3,2 s | 9 % | 5,5 m | 8 % | 12 % |
| Latéraux | 145 | 2,9 s | 8 % | 5,7 m | 12 % | 14 % |

Part des décisions où conduire est la meilleure option réelle, selon la part `a` de la suite (0 : moteur actuel) :

| Situation | Décisions | a = 0 | 0,25 | 0,5 | 0,75 | 1 |
|---|---|---|---|---|---|---|
| DC, son tiers | 417 | 73 % | 68 % | 58 % | 23 % | 2 % |
| DC, peu gêné (gêne < 0,4) | 46 | 87 % | 83 % | 76 % | 61 % | 20 % |
| DC, pressé (gêne >= 0,7) | 246 | 73 % | 66 % | 53 % | 14 % | 0 % |
| Gardien, son tiers | 122 | 83 % | 82 % | 61 % | 18 % | 6 % |
| Hors GK, DC et latéraux, dernier tiers | 1 388 | 88 % | 87 % | 86 % | 83 % | 26 % |

- **Augmenter le coût d'une perte ne suffit pas** : multiplié par 3, 6 ou 10, conduire reste la meilleure option du DC dans 73 % des cas, car la passe échoue plus souvent que la conduite.
- **Perte en conduite dans son tiers** : le moteur compte 0,037, l'adversaire obtient 0,089 xG dans les 15 s (43 pertes ; 0,012 sans perte).
- **Limites** : petit échantillon, décisions voisines corrélées, pas d'intervalle de confiance ; meilleure option réelle et non choix en match (ni perception, ni adaptation du jeu).
- **Reproduire** : `mesures/04k-sonde.py <affiche> <minutes> <sortie.json>` depuis la racine avec le python du `.venv` (fichiers `p<affiche>.json`), puis `mesures/04k-analyse.py <dossier>` ; résultats : `mesures/04k-resultats.txt`.

**Chiffres réels :** possession individuelle moyenne 2,49 s pour un joueur de champ, 4,61 s pour un gardien ([arXiv 2308.05460](https://arxiv.org/pdf/2308.05460)). Durée par poste, part des conduites et distance de conduite d'un DC ou d'un gardien : **non trouvées, à sourcer**.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 30 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 35 min |
| Intégration et vérifications | 35 min |
| **Total (travail effectif)** | **2 h 25** |

Confiance : faible (façon A non essayée, effet sur les volumes inconnu). Hypothèses : une seule façon codée ; aucun réglage d'une autre constante. Au-delà de 2 h : découpage à examiner avant le code.
Temps machine, non compté : séries de 50 matchs (environ 70 min chacune), série de 500 matchs, suite complète (environ 40 min).

## Tests

- **Unitaires (scènes fixes) :** DC pressé avec une passe simple ouverte : la passe est la meilleure option ; DC avec 10 m libres devant lui : la conduite le reste ; gardien pressé avec un partenaire libre : il ne conduit pas ; attaquant face à un espace libre dans le dernier tiers : la conduite reste la meilleure option ; porteur sans aucune passe jouable : il conduit
- **Statistiques (séries de matchs) :** 50 matchs avant / après, par poste et par tiers

## Acceptance criteria

Seuils validés par le propriétaire le 22/12/2026 (« Je valide tout »).

- [x] Façon A, seuils ci-dessous et priorité P1 validés par le propriétaire (22/12/2026)
- [x] Règle du receveur validée par le propriétaire (22/12/2026)
- [ ] Scène fixe : à chance de réussite et pression égales, un receveur sans solution près de son but est plus pénalisé qu'un receveur sans solution loin de son but
- [ ] Effet de la règle du receveur mesuré séparément de celui de la conduite
- [ ] Toute constante nouvelle et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] DC pressé (gêne >= 0,7) dans son tiers : conduire meilleure option dans au plus 25 % des décisions (73 % au départ)
- [ ] DC peu gêné (gêne < 0,4) dans son tiers : au moins 40 % (87 % au départ)
- [ ] Gardien : avancée médiane au plus 4 m (8,8 m), possessions de plus de 6 s au plus 10 % (20 %)
- [ ] Pertes dans son propre tiers, conduite et passe ensemble : pas de hausse par possession
- [ ] Dernier tiers, hors GK, DC et latéraux : conduire meilleure option dans au moins 70 % des décisions (88 %)
- [ ] Passes par match : au plus 948 (niveau du 18f, dérogation du 12/11/2026), sinon décision du propriétaire
- [ ] Buts, tirs, tacles et passes par possession rapportés avant et après, chaque écart expliqué
- [ ] Taux de meilleur choix selon Decisions remesuré (réglé au `v2-collectif/33`), écart signalé sans réglage ici
- [ ] Temps de calcul par match : + 25 % au plus
- [ ] Aucun effet d'attribut inversé ni annulé (scènes A/B rejouées)
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments

- 22/12/2026, propriétaire : « Je valide tout », en réponse à la question sur la méthode préférée (A), les seuils du ticket et la priorité P1. Le traitement du receveur n'était pas dans la question : il reste ouvert.
- 22/12/2026, propriétaire : « Je valide », pour la règle du receveur (risque compté là où il se trouve) et le test ajouté au `v2-collectif/15`.
- 22/12/2026 : passé de P1 à P0 avec le chantier « QI foot », jugé urgent par le propriétaire (« crée les assez tot dans la roadmap car à mon sens le chantier est urgent »). À faire après le 24a, qui mesure l'effet avant et après.
