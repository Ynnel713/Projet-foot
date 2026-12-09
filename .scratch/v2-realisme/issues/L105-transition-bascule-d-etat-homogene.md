# L105: Transition : bascule d'état homogène

**Lot créé le 09/12/2026** (revue du découpage du `L100` par le propriétaire : la bascule homogène, d'abord fusionnée dans le `L98`, en sort comme lot séparé). Constat du visionnage du 09/12/2026 : à la perte ou à la récupération, la bascule de l'équipe est disparate.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic du `L98` :** chacun bascule à son propre délai de perception, sans signal commun ; repli et resserrement à la perte (`L02`, `L03`, livrés) ; cibles du bloc dans `bloc.py`.

**What to build :**

1. À la perte ou à la récupération, **tous les joueurs basculent au même moment**, avec un délai de réaction propre : base + f(Work Rate, Anticipation, Decisions).
2. **Les cibles de repli et de pressing sont celles du bloc** (`bloc.py`, vérifiées par le `L98`) : ce lot ne change que le poids et la priorité des cibles au moment de la bascule ; il ne duplique ni le coulissement ni la compacité.

**Garde-fou (remarque A5 de l'expert, 09/12/2026)** : le signal de bascule est commun, mais le délai de chaque joueur reste réellement dispersé (attributs) ; pas de bascule synchronisée artificielle. Le `L107` mesure cette dispersion.

**Attributs :** Work Rate, Anticipation, Decisions. Anticipation règle déjà la perception (délai de lecture) : vérifier le double comptage, `docs/CARTE_ATTRIBUTS_V2.md`.

**Constantes :** à figer dans ce ticket avant le code, après le diagnostic du `L98` (délai et dispersion mesurés).

**Blocked by :** `L98` (ordre impératif), `L70` (fatigue).

**Lien :** `L02`, `L03` (livrés), `L107` (validation).

**Bloque :** `L107`.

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

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : perte au milieu : tous les joueurs de champ changent de cible dans la fenêtre de leur délai, sans joueur resté dans son rôle offensif
- [ ] En match (100 matchs, PC, avant/après) : dispersion du délai de bascule en baisse (seuil posé après le `L98`) ; dimensions du bloc inchangées ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme ; suite complète passée

## Comments

