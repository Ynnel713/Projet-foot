# L192: Attaquants laissés seuls avant la surface, et marqueurs en retard (diagnostic)

**Status:** à faire (22/12/2026) ; phase 2 (défense), en tête de la phase après `L191` (livré le 22/12/2026) et `L148`, avant `L93b`, `L55c` et `L57` ; dérogation du propriétaire du 22/12/2026 (règle 3 du `L136`, DEC-233 : « Votre ordre, avec dérogation »), valable pour ce seul ticket. Diagnostic d'abord, aucun code moteur.

**Origine :** même constat du propriétaire que le `L191` (« attaquants laissés totalement seuls par moment »). Réunit les tickets écrits sous les numéros `10l` et `10m` dans une ancienne copie du projet ; originaux : `.scratch/v2-realisme/apports-22-12-2026/originaux/`.

**Dette portée : D-68** (22/12/2026, DEC-236, décision du propriétaire à la clôture du `L191` : « Clore, dette au L192 ») : défenseurs en replacement devant le ballon près de leur but (C2' 1,04 par instant, cible ≤ 0,5) ; première hypothèse H1 : le retard de Teamwork sur la ligne (`bloc._line_for`, `line_lag_s`) à la montée seulement, comme la directive « piège collectif » du 28/10/2026 (aujourd'hui aussi au recul) ; critère d'arrêt de Fred dans `docs/DETTES.md` (D-68). Sondes réutilisables : `scripts/sonde_suivi_ligne.py`, `scripts/sonde_ligne_ballon.py`.

**Cause supposée :** le marquage ne commence qu'à `defense.DANGER_M` = 25 m du but. Au-delà, un attaquant n'est à personne en particulier. En deçà, un marqueur désigné loin de son attaquant met du temps à le rejoindre.

## Mesure de départ (22/12/2026, moteur `2b83ca6b`, 6 extraits de 20 min)

| | Ancien moteur | Aujourd'hui | Avec l'essai du `L191` |
|---|---|---|---|
| Attaquants entre 25 et 40 m du but : marqués | 19 % | 18 % | 18 % |
| Les mêmes : libres à 5 m ou plus | 61 % | 55 % | 55 % |
| Marqueurs à 5 m ou plus d'un attaquant à 25 m du but ou moins | 47 % | 30 % | 22 % |

Lecture : le `L191` seul ne change rien aux attaquants entre 25 et 40 m ; il réduit le retard des marqueurs. Limites : petit échantillon, instants corrélés, pas d'intervalle, autre poste que le PC. Un attaquant libre loin du ballon n'est pas toujours une faute : séparer côté du ballon et côté opposé, et chercher un repère réel.

## What to build

Diagnostic sur 100 matchs, après le `L191` : part des attaquants libres entre 25 et 40 m selon le côté du ballon et l'accès à une passe ; part qui reçoit puis tire ou fait tirer ; cause du retard des marqueurs (désignation tardive, distance de départ, allure).

**Hypothèse actionnable (DEC-108) :** les attaquants libres et accessibles de cette zone créent un danger mesurable. Positif : correctif créé (prise en charge par zone, le défenseur garde sa ligne). Négatif : clore en dette. Ambigu : graines 100 à 199.

**Déjà écarté sur l'ancien moteur :** étendre le marquage individuel à 40 m ; les attaquants libres baissent, mais la ligne se casse davantage (47 à 55 % près du but).

**À lire avant :** `L20` et ses enfants, `L149` (engagement du marquage, après la calibration), D-57.
**Attributs :** à vérifier au diagnostic (Marking, Positioning déjà lus). **Classification :** mesure seule.
**Blocked by:** `L191`. **Bloque:** `L54`.

## Estimation

Contrat 20 min ; sonde 1 h ; lecture et rapport 40 min ; clôture allégée 40 min. **Total 2 h 40**, confiance faible. Temps machine à part : 100 matchs.

## Acceptance criteria

- [ ] Contrat et seuils écrits avant la série
- [ ] Mesures rapportées avec intervalles, repère réel sourcé ou « non trouvé »
- [ ] Issue nommée (correctif, dette ou série étendue)
