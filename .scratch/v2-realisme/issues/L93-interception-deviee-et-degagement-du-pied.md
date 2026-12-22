# L93: Interception déviée et dégagement du pied

**Lot créé le 08/12/2026** (décision du propriétaire, « Clore L40a, ticket à part ») après le diagnostic du `v2-collectif/L40a`. Remarque du propriétaire : à l'écran, le ballon sort extrêmement peu du terrain (touches et sorties de but très rares), ce qui nuit beaucoup au réalisme.

**Constat (100 matchs, PC, série `L40a-apres-100b`) :** 7,5 touches, 4,5 corners et 16,4 sorties de but par match. Réel : environ 40 à 45 touches, 10 corners, 16 à 18 sorties de but. 14,5 des sorties de but viennent de tirs. Relevé de 19 matchs : les touches viennent surtout de passes ratées (4,7 par match) et de contres (1,5). Le freinage du ballon (1,2 m/s² au sol) n'est pas en cause : le ballon est presque toujours capté proprement.

**What to build :**

1. **Interception déviée** : un défenseur qui coupe une passe ne la contrôle pas toujours. Selon la vitesse du ballon, l'effort pour l'atteindre (au bout de sa portée ou dans sa course) et sa technique de réception, il la **dévie** : ballon libre, parti selon la déviation au contact (`possession.deflect`, ticket 05d), qui peut sortir en touche ou en corner. Aujourd'hui, 160 passes interceptées par match, presque toutes contrôlées proprement (`match.py`, réception : `attempt_control`).
2. **Dégagement du pied** : un défenseur sous pression dans son tiers défensif, sans solution sûre, peut dégager du pied : loin devant ou en touche, selon la pression et le côté. Aujourd'hui, seul le dégagement de la tête existe (5 par match).
3. **Passing ressenti sur la passe en profondeur** (réserve du `L40a`) : remesurer, sur les matchs miroirs Passing 99 / 11, la réussite des passes en profondeur à tentative égale. Le passeur à 11 est aujourd'hui à 57 % de ballons gardés, contre 61 % à 99. Si l'écart reste faible, chercher pourquoi une passe imprécise (± 5 m sur 25 m à Passing 11) arrive encore au coureur : passe trop appuyée vers le gardien, trop courte vers le défenseur.

**Lien avec le `L22`** : le tacle gagné toujours en possession propre, ballon arrêté, est la troisième cause relevée. Il est traité par le lot `L22` (ticket `11u`, tacle gagné : possession propre ou ballon dévié). Ce lot ne le reprend pas ; la mesure des touches après le `L22` sert de référence.

**Constantes :** à proposer au propriétaire avant le code (part d'interceptions déviées selon la vitesse du ballon et l'effort ; seuils du dégagement du pied). Chiffres réels à rechercher.

**Attributs :** First Touch et Technique (interception maîtrisée ou déviée), Anticipation (s'être placé avant : moins d'effort), Decisions et Composure (dégager plutôt que relancer sous pression) ; contexte pondéré du registre, sans double comptage (`docs/CARTE_ATTRIBUTS_V2.md`).

**Blocked by :** `L22` (ballon libre après un tacle : même chasseur, même résolution des issues).

**Bloque :** `L80`.

**Status:** découpé au lancement (22/12/2026, DEC-223, décision du propriétaire : « Oui, lance L93a avec la partie 3 en dette ») : `L93a` (diagnostic, mesure seule, parties 1 et 2) ; correctifs créés à la reprise seulement sur issue positive (DEC-108) ; partie 3 (Passing ressenti sur la passe en profondeur) : dette D-60, phase 4. Constat du lancement : le dégagement au pied existe depuis le `v2-collectif/L43b` (`decision.foot_clearance_options`), toujours droit devant (`clearance_point`, direction au `L57`) ; le critère de volume (touches, corners) n'est plus une cible (règle d'or) ; statut précédent : à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 45 min |
| Développement | 2 h |
| Tests | 45 min |
| Intégration et vérifications | 45 min |
| **Total** | **4 h 15** |

Confiance : faible. Au-delà de 4 h : découpage à examiner au lancement (interception déviée ; dégagement du pied ; remesure de Passing). Temps machine à part : une série avant/après de 100 matchs par changement de comportement (environ 10 min chacune, PC), banc de matchs miroirs Passing (environ 10 min).

## Acceptance criteria

- [ ] Constantes validées par le propriétaire avant le code
- [ ] Scène : une passe rapide coupée au bout de la portée est plus souvent déviée qu'une passe lente coupée de face
- [ ] Scène : un défenseur pressé dans son tiers, sans solution sûre, dégage du pied ; sans pression, il relance
- [ ] En match (100 matchs, PC) : touches et corners en nette hausse vers les repères réels (seuils à poser au lancement, avec ceux du `L22`) ; buts dans le bruit ou écart expliqué
- [ ] Matchs miroirs Passing 99 / 11 : écart de réussite des passes en profondeur à tentative égale mesuré, et expliqué s'il reste faible
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
