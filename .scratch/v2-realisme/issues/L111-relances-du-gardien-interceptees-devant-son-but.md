# L111: Relances du gardien interceptées devant son but

**Origine :** diagnostic `L110` (09/12/2026, 100 matchs par état, PC, sonde `scripts/sonde_transitions.py`). Cause principale des buts « en transition » : les ballons perdus devant son propre but, et d'abord les **passes du gardien interceptées** : 3,8 par match, dont **11,7 % finissent en but**, en 2 s environ (0,44 but par match, environ 7 % de tous les buts). C'était déjà le cas avant le `L108a` (3,3 par match, 10,5 % en but). Toutes pertes du gardien confondues : 5,9 par match, 28 % suivies d'un tir en 15 s, 9,3 % d'un but. Repère Opta (ticket `57e`) : 0,3 but par match après toutes les récupérations hautes réunies (0,6 au plus large) ; le moteur en fait 1,53.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :** `L94` (livré) a rendu le gardien prudent balle au pied hors de sa surface (conduites hors de sa surface 9,8 → 0,7 par match) ; `15a` (court ou long selon le pressing) et `15e1` (remise du gardien jugée comme en jeu) règlent le choix de la relance ; `L43b` (livré) donne le dégagement au pied aux seuls joueurs de champ ; `L102` (à faire) traite le gardien hors de sa surface qui attend le contact.

**What to build :**

1. **Diagnostic d'abord (moteur inchangé)** : pour chaque passe du gardien interceptée, la passe choisie (longueur, receveur, chance de réussite évaluée au départ), la pression sur le gardien et sur le receveur, ce que le gardien aurait pu jouer d'autre (passe longue, dégagement, garder le ballon en main), dans sa surface ou non, en jeu ou sur une remise (sortie de but). Comparer la chance évaluée à la réussite réelle (étalonnage) : la passe est-elle mal jugée, mal exécutée ou choisie sans autre option ?
2. **Correction ciblée, proposée au propriétaire après le diagnostic** : par exemple une chance de réussite qui lit le presseur qui ferme la ligne, une relance longue ou un dégagement quand aucune passe courte n'est sûre (option à ouvrir au gardien, en lien avec le `L102`), ou une réception mieux préparée par les défenseurs. Aucune constante sans accord.
3. **Banc** : buts en transition comptés par famille (second ballon à moins de 20 m, récupération haute 20-40 m, contre à 40 m ou plus) et pertes du gardien suivies d'un but, pour suivre ce ticket et les suivants.

**Attributs :** Passing, Kicking, Decisions, Composure du gardien ; Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** `L110`.

**Lien :** `L102`, `L97` (pertes des défenseurs centraux devant leur but : 0,43 but par match), `15a`, `15e1`, `L94`.

**Status:** à faire

## Estimation

| Étape | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (sonde et lecture des cas) | 1 h |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 45 min |
| **Total** | **3 h 30** |

Confiance : faible (la correction dépend du diagnostic). Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 15 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : passes du gardien interceptées par contexte, chance évaluée contre réussite, options disponibles ; repère réel sourcé ou « non trouvé »
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : gardien avec le ballon dans sa surface, presseur qui ferme la passe courte : il ne joue pas la passe interceptable
- [ ] En match (100 matchs, PC) : buts après une passe du gardien interceptée nettement en baisse (0,44 par match aujourd'hui) ; buts en transition et part dans les repères ou écart expliqué ; buts dans le bruit ou écart expliqué
- [ ] Banc : buts en transition par famille
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
