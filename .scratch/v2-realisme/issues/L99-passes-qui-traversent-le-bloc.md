# L99: Passes qui traversent le bloc : risque réel des passes entre deux ou trois adversaires

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : des passes axiales partent à travers deux ou trois adversaires, là où un joueur réel décalerait sur le côté.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- La chance de coupe d'une passe compte chaque adversaire près de la trajectoire, mais à partir du deuxième son poids est atténué (`possession.CUT_SHADOW = 0.8`, ombre du `L38b`, réglée sur les issues mesurées).
- Le `L43a` (livré) compte le risque d'une option qui FINIT en zone saturée, pas celui de la trajectoire qui TRAVERSE un groupe d'adversaires.
- À l'exécution, la coupe est physique (un adversaire atteint le ballon) : si ces passes réussissent trop souvent, la cause est la portée ou la réaction des défenseurs sur la ligne ; si elles échouent souvent, c'est le choix.
- La proposition « bonus de contournement » n'est pas retenue telle quelle : un bonus ajouté au choix fabriquerait un style. Le contournement doit gagner parce que la passe à travers le bloc est jugée à son vrai risque.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : passes selon le nombre d'adversaires à moins de 2 m et à moins de 4 m de la trajectoire (0, 1, 2, 3 et plus) ; pour chaque groupe, part des passes jouées, chance évaluée par le passeur, réussite réelle, et existence d'une option de décalage libre au même moment. Repère réel à rechercher (réussite des passes qui franchissent une ligne, passes entre les lignes).
2. **Correction selon la cause, proposée au propriétaire** : chance évaluée trop haute → revoir l'ombre pour les trajectoires qui traversent un groupe serré (évaluation alignée sur la réussite réelle) ; réussite réelle trop haute → revoir l'atteinte du ballon par les défenseurs sur la ligne ; les deux si besoin.
3. **La passe verticale ouverte reste jouée** : quand la ligne est réellement libre, un joueur à Vision élevée la voit et la joue ; Vision et Decisions restent les seuls attributs du choix.

**Attributs :** Vision (voir l'option de décalage), Decisions (choisir), Passing (exécution) ; Anticipation des défenseurs (couper la ligne). Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L43a` (zone saturée, livré), `L95` (passes en retrait : même monnaie de valeur), `L41` (lignes de passe anticipées : nourrit la lecture des lignes), `L45` (soutien qui offre le décalage), `L44` (pressing et solutions).

**Bloque :** `L80`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 45 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 25** |

Confiance : moyenne. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) par nombre d'adversaires sur la trajectoire : part jouée, chance évaluée, réussite réelle, décalage disponible ; repère réel sourcé ou « non trouvé »
- [ ] Cause et correction validées par le propriétaire avant le code
- [ ] Scène : axe fermé par trois adversaires, coéquipier libre décalé : le passeur moyen choisit le décalage ; ligne axiale ouverte : le passeur à Vision élevée joue la verticale
- [ ] En match (100 matchs, PC) : part des passes jouées à travers deux adversaires ou plus en forte baisse (seuil posé après le diagnostic), écart chance évaluée / réussite réelle réduit pour ce groupe ; passes réussies et buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

