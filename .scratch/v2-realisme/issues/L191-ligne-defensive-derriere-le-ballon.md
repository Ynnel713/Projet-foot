# L191: La ligne défensive reste derrière le ballon près du but

**Status:** à faire (22/12/2026) ; phase 2 (défense), **en tête de la phase**, avant `L93b`, `L55c` et `L57`, puis `L148` et `L192` ; dérogation du propriétaire du 22/12/2026 (règle 3 du `L136`, DEC-233 : « Votre ordre, avec dérogation »), valable pour ce seul ticket. Ordre demandé : `L191` → `L148` → `L192`.

**Origine :** constat du propriétaire du 22/12/2026 : « placement incohérents ou hasardeux, trous béants dans la défense, attaquants laissés totalement seuls par moment, passivité inquiétante [...] avec des défenseurs de haut niveau en plus ». Ticket écrit d'abord sous le numéro `10k` dans une ancienne copie du projet (moteur `fc8b8e7`), puis remesuré sur `2b83ca6b` et renuméroté : `10k` est déjà pris ici. Original : `.scratch/v2-realisme/apports-22-12-2026/originaux/`.

**Ce que verra le spectateur (aujourd'hui) :** quand l'adversaire approche du but, la place prévue des défenseurs peut être plus haute que le ballon : ils visent une ligne déjà dépassée.

**Cause supposée :** dans `bloc.Bloc.update`, la hauteur sans ballon (`LINE_HEIGHT_M` + 0,5 x décalage du ballon, plus ou moins la pression) n'est jamais bornée par la place du ballon. Ballon à 20 m du but : ligne prévue vers 19 m, plus jusqu'à 5 m si le porteur est pressé. Le plafond suit l'attaquant le plus avancé plus `TRAP_DEPTH_M`, pas le ballon.

## Mesure de départ (22/12/2026, moteur `2b83ca6b`)

6 extraits de 20 min, instants où le ballon est à moins de 25 m du but défendu :

| | Aujourd'hui | Essai |
|---|---|---|
| Ligne prévue devant le ballon | 61 % (45 à 71 selon l'extrait) | 8 % |
| Joueurs de champ derrière le ballon | 2,8 | 3,9 |
| Tirs à moins de 30 m avec 0 ou 1 défenseur devant le but | 56 % (48 tirs) | 41 % (37 tirs) |

Essai (instrument de mesure seulement, pas la voie du correctif) : ligne au moins 8 m derrière le ballon, jamais au-dessus de l'attaquant le plus avancé, plancher existant de 5 m (`_DEPTH_MARGIN_M`). Rappel de l'ancien moteur : 89 %, 1,9 et 62 %. Le défaut a donc diminué, il n'a pas disparu.

**Limites :** petit échantillon, instants voisins corrélés, pas d'intervalle de confiance, mesuré sur un autre poste que le PC. Effet sur les buts et les hors-jeu non établi. À rejouer sur 100 matchs avant tout code.

## What to build

1. **Base (mesure seule)** : les trois mesures ci-dessus sur 100 matchs, avec leur intervalle ; part due à la hauteur de ligne, au retard du joueur sur elle, et à la pression.
2. **Correctif**, seulement si la base confirme : la hauteur sans ballon tient compte de la place du ballon près du but, dans la même couche (`Bloc.update`), sans rustine.

**Hypothèse actionnable (DEC-108) :** la place prévue est fausse près du but. Positif : ligne devant le ballon dans au moins 30 % des instants (borne basse) : correctif. Négatif (borne haute sous 15 %) : clore en dette. Ambigu : graines 100 à 199. Seuils proposés, à fixer au contrat.

**Écart au ballon, au contrat avant le code :** tout écart entre la ligne et le ballon est classé au contrat (loi, constante physique ou constante de réglage, DEC-148). Une marge fixe sans attribut ni repère réel est refusée (DEC-113), même validée par le propriétaire : les 8 m de l'essai ne sont pas un candidat. Piste : une distance qui découle de la loi existante (vitesse atteignable de la dernière ligne contre celle du porteur, comme `gain` dans `Bloc.update`) ou d'un repère réel sourcé. Plancher existant de 5 m (`_DEPTH_MARGIN_M`) inchangé. Sort du piège du hors-jeu près du but : à décider au contrat. Test de légitimité : `docs/AUTHORED_RULES.md`. (Réserve A1 de l'expert à la clôture de `projet/apports-22-12-2026`, acceptée par le propriétaire le 22/12/2026 : « Oui, accepter A1 ».)

**À lire avant :** `10m1` (abandonné : le recul de la ligne à la perte dégradait le jeu), `L51c` (plafond de l'attaquant le plus avancé), `L140c` et `L150` (retour derrière le ballon), D-57. Garde des hors-jeu : 3 à 5 par match (D-08).

**Attributs :** aucun nouveau. **Classification :** systémique attendue.
**Blocked by:** rien. **Bloque:** `L192`, `L54`.

## Estimation

Analyse et contrat 30 min ; base et lecture 40 min ; développement 40 min ; tests 40 min ; mesures et clôture 1 h. **Total 3 h 30**, confiance faible. Temps machine à part : deux séries de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Base de 100 matchs rapportée avec intervalles, avant tout code
- [ ] Constantes validées par le propriétaire avant le code
- [ ] Ballon à moins de 25 m : au moins 3,5 joueurs de champ derrière lui ; au plus 35 % de tirs avec 0 ou 1 défenseur (seuils proposés, à valider)
- [ ] Hors-jeu dans leur garde ; buts et tirs rapportés en témoins
- [ ] Déterminisme à graine fixée ; suite complète passée
