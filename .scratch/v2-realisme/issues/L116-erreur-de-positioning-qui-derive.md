# L116: Erreur de Positioning qui dérive au lieu d'être retirée toutes les 5 s (P3)

**Origine :** `L112` (P3), `L115` (plan révisé, décision du propriétaire du 10/12/2026 : P3 en premier).

**Constat :** `Bloc.placement_error` (`bloc.py:764-773`) tire une nouvelle erreur toutes les `POSITIONING_REDRAW_S` (5 s), direction quelconque, 0 à 2 fois l'erreur moyenne de Positioning (jusqu'à 8 m) : la cible saute sans que le jeu change (5,1 sauts par minute, 17 % des sauts de cible de plus de 1 m, `L112`). La même erreur sert à la couverture (`defense.py:693`) et à la compensation (`:938`) ; le tirage de sortie du bloc (`LEAVE_REDRAW_S`) suit le même rythme.

**What to build :** même amplitude, même attribut, même temps de corrélation (les 5 s existantes) ; l'erreur passe en continu d'un tirage au suivant (interpolation entre tirages successifs, ou dérive bornée), sans constante nouvelle. Modèle proposé au propriétaire avant le code.

**Effet attendu chiffré (honnête, correctif local) :** le saut de cible dû au retirage de l'erreur disparaît (5,1 → moins de 1 par minute) et les sprints de replacement qu'il provoque baissent. Les **changements de rôle ne baissent pas nécessairement** : leur cause dominante est le rangement des rôles par porteur (S1, `L118`), que ce ticket ne touche pas. Une baisse éventuelle sera rapportée, pas visée ; une hausse au-delà de la bande de garde déclenche le critère d'arrêt.

**Attributs :** Positioning (seul). `LEAVE_REDRAW_S` : garder son rythme de 5 s, découplé de l'erreur (à confirmer au modèle).

**Blocked by :** `L115a` (comparateur). **Bloque :** `L117`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse et modèle | 25 min |
| Développement | 30 min |
| Tests de scène | 30 min |
| Mesures et lecture | 45 min |
| Intégration | 20 min |
| **Total** | **2 h 30** |

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **3 h 40** = travail 2 h 20 (analyse et modèle 30 min, développement 30, tests 30, mesures et lecture 50) + 1 clôture 80 min. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Confiance : moyenne. Temps machine à part : sonde `L112b` et banc avant/après (environ 30 min par état, PC), suite complète.

## Acceptance criteria

- **Classification** : local (une fonction, un attribut).
- **Critère d'arrêt** : sauts de cible dus au tirage pas en baisse d'au moins 80 %, ou couverture, compensation, buts en transition, compacité dégradés au-delà de la bande de garde : arrêt, retour au propriétaire.
- [ ] Sauts de cible dus au tirage : 5,1 → moins de 1 par minute (sonde `L112b`, 100 matchs, PC)
- [ ] Défense, replacement, cible ≥ 10 m/s : en baisse (36,0 par minute avant) ; écart moyen cible-place inchangé à ± 0,2 m ; écart cible-place selon Positioning rapporté (lectures de ligne et de profondeur, `L115` § 1.4)
- [ ] Couverture et compensation : précision du placement dans le bruit
- [ ] Changements de rôle : rapportés (sonde `L112b`), sans cible ; pas de hausse au-delà de la bande de garde (± 5 %)
- [ ] Aucune constante nouvelle ; tests de scène ; déterminisme ; suite complète

## Comments
