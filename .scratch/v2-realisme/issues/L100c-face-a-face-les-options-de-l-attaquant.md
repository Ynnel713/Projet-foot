# L100c: Face-à-face : les options de l'attaquant

**Lot créé le 09/12/2026**, par découpage du `L100` (cahier des charges du propriétaire et sa revue, 09/12/2026).

**What to build :** l'attaquant score ses options normalement ; le choix émerge du scoring, pas d'une règle :

- **tirer** (pénalisé par l'angle fermé, `L100b`) ;
- **feinter** (gestes contre le gardien du `L100a1`) ;
- **passer, au sens large** : en retrait, latéralement vers un coéquipier démarqué, en avant (dernière passe), centre en retrait ; la cible est choisie par le scoring des passes (`L43a`, `L99`) ;
- **continuer**, si l'angle est encore ouvert ;
- le **lob** est au `L100d`.

La « feinte obligatoire » doit émerger du tir pénalisé par l'angle fermé.

**Attributs, par rôle :**

| Rôle | Attributs |
|---|---|
| tir | Finishing |
| feinte | Dribbling, Agility, Flair |
| passe et choix | Vision, Decisions, Composure |
| lob (`L100d`) | Technique, Composure |

`docs/CARTE_ATTRIBUTS_V2.md` (Flair et Composure ont déjà des rôles : vérifier avant le code).

**Constantes :** à figer dans ce ticket **avant le code et avant le `L106`** (qui les mesure).

**Blocked by :** `L100b`, `L43a` (livré), `L99` (passes qui traversent le bloc).

**Lien :** `L106`, `L100d`.

**Bloque :** `L100d`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 1 h 15 |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 55** |

Confiance : moyenne. Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : angle fermé, coéquipier démarqué : passe ou feinte préférées au tir ; angle ouvert : tir ; coéquipier devant, latéral ou derrière : les trois passes possibles
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; passes en retrait, latérales et en avant toutes non nulles
- [ ] Déterminisme ; suite complète passée

## Comments

