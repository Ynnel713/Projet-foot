# L105: Transition : bascule d'état homogène

**Lot créé le 09/12/2026** (revue du découpage du `L100` par le propriétaire : la bascule homogène, d'abord fusionnée dans le `L98`, en sort comme lot séparé). Constat du visionnage du 09/12/2026 : à la perte ou à la récupération, la bascule de l'équipe est disparate.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic du `L98` :** chacun bascule à son propre délai de perception, sans signal commun ; repli et resserrement à la perte (`L02`, `L03`, livrés) ; cibles du bloc dans `bloc.py`.

**What to build :**

1. À la perte ou à la récupération, **tous les joueurs basculent au même moment**, avec un délai de réaction propre : base + f(Work Rate, Anticipation, Decisions).
2. **Les cibles de repli et de pressing sont celles du bloc** (`bloc.py`, vérifiées par le `L98`) : ce lot ne change que le poids et la priorité des cibles au moment de la bascule ; il ne duplique ni le coulissement ni la compacité.

**Garde-fou (remarque A5 de l'expert, 09/12/2026)** : le signal de bascule est commun, mais le délai de chaque joueur reste réellement dispersé (attributs) ; pas de bascule synchronisée artificielle. La porte A (`L121`, ex-`L107`) mesure cette dispersion.

**Attributs :** Work Rate, Anticipation, Decisions. Anticipation règle déjà la perception (délai de lecture) : vérifier le double comptage, `docs/CARTE_ATTRIBUTS_V2.md`.

**Constantes :** à figer dans ce ticket avant le code, après le diagnostic du `L98` (délai et dispersion mesurés).

**Blocked by :** `L98` (ordre impératif) ; `L119` (modèle de retour posé avec celui-ci) et `L119b` (smoke test des P-fixes : arrêt si rouge ; rouge le 11/12/2026, joueurs figés + 63 %, cause `L119`), puis `L119c` (diagnostic des figés, livré le 11/12/2026) et `L119d` (décision du propriétaire du 11/12/2026 : métrique des figés corrigée, hausse des figés réels due au `L119` acceptée comme réserve nommée ; condition ci-dessous), roadmap « portes » du 10/12/2026. **Note** : si `L120` est déclenché, il passe avant le `L105` (ordre, pas de dépendance dure). **`L70` (fatigue) n'est plus prérequis** (décision du propriétaire du 10/12/2026, « L105 AVANT la Porte A », dépendance résolue au `L115`) : le délai de bascule passe seulement par `anticipation.reaction_delay_s`, sans terme de fatigue propre ; `L70` y ajoutera la fatigue en un seul point, et la porte C+D relira la bascule.

**Lien :** `L02`, `L03` (livrés), `L121` (validation géométrique, ex-`L107`).

**Bloque :** `L121` (porte A, qui ferme le cœur collectif, bascule comprise ; elle reprend les mesures du `L107`, absorbé le 10/12/2026).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 25 min |
| Développement | 1 h 00 |
| Tests | 40 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 45** |

Confiance : moyenne. Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- **Classification** : systémique (signal de bascule commun à toute l'équipe) ; modèle posé avec celui du `L119`.
- **Critère d'arrêt** : à écrire au lancement, avant le code ; sans lui, le ticket ne démarre pas (contrat du `L115`).
- [ ] Vérifier l'absence de double lecture de Work Rate avec `L113` (décision du propriétaire du 10/12/2026) : le suiveur gardé par le `L113` court à `follow_intensity`, plancher `_REPLACE_INTENSITY` (Work Rate, allure) ; et avec `L108b` (`_URGENCY_MARGIN_S`, Work Rate, moment du départ) : un seul calcul du moment du départ
- [ ] Délai de bascule calculé seulement par `anticipation.reaction_delay_s` (plus la répartition de Work Rate fixée au `L119`), sans terme de fatigue propre (condition de la levée de `L70`, `L115`)
- [ ] **Décision d'urgence (réserve A1 de l'expert du `L119`, acceptée par le propriétaire le 11/12/2026, dans le périmètre de ce ticket, ni ticket annexe ni rustine)** : depuis le `L119`, l'allure de retour exécutée vaut allure × min(1, écart / tolérance de Teamwork), alors que `retreat_urgent` (`defense.py`) calcule le temps de retour à l'allure non pondérée et garde le sprint jusqu'à `ARRIVAL_M` : le joueur se croit arrivé plus tôt qu'il ne l'est. Le contrat écrit au lancement dit explicitement que la décision d'urgence utilise le délai de réaction (`reaction_delay_s`, Anticipation) déjà en place et le temps de retour à l'allure réellement exécutée, **sans constante nouvelle** ; mesuré avant/après sur les mêmes graines (scène : Teamwork 11, à 5 m de sa place, décision et arrivée simulée concordantes à 10 % près ; en match, 100 matchs, PC)
- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : perte au milieu : tous les joueurs de champ changent de cible dans la fenêtre de leur délai, sans joueur resté dans son rôle offensif
- [ ] En match (100 matchs, PC, avant/après) : dispersion du délai de bascule en baisse (seuil posé après le `L98`) ; dimensions du bloc inchangées ; buts dans le bruit ou écart expliqué
- [ ] **Figés des DC non amplifiés** (condition 3 du propriétaire, 11/12/2026, ticket `L119d`) : avant la clôture, sonde du bloc (définition du `L119d`), 100 matchs avant / après, figés par match et par poste, DC d'abord. Le `L105` ajoute des sauts de place, motif des faux positifs du `L119c`, et peut amplifier les vrais figés. Amplification significative des figés des DC -> arrêt et diagnostic ciblé (leçon `L108` / `L111` : effet aval d'un changement sur un défaut déjà connu).
- [ ] Déterminisme ; suite complète passée

## Comments

**09/12/2026, chiffres du diagnostic `L110` (100 matchs, PC, état `ebb79b9`) :** dans les contres (récupération à 40 m ou plus du but, 0,62 but par match), 5,3 défenseurs de champ sont derrière le ballon à la récupération, 2,3 à + 5 s, 0,9 au tir. Au tir, les défenseurs devant le ballon tiennent surtout le rôle `replacement` (60 %) plutôt que `repli` (15 %) ; à + 1 s, ils se replacent (24 %) plus qu'ils ne repassent derrière le ballon (18 %), à une allure de 0,69. Ce sont eux que la bascule à la perte doit faire repasser derrière le ballon. Relevés : `mesures/L110-actuel-100.json`, `mesures/L110-comparaison.log`.
