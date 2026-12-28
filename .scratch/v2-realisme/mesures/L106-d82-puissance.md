# D-82, porte 3 : définition exacte et puissance, écrites avant toute mesure de réussite (28/12/2026)

Règle : DEC-294, fiche `L106`. Sonde : `l106_pressings.py` (un seul calcul, `Windows`, pour le moteur et le réel). Vu avant d'écrire ceci : les **volumes** du réel (`L106-d82-volumes.log`, option `--aveugle`, réussites ni affichées ni écrites) et les chiffres du banc déjà publiés (porte 1 0,2075, `L188` 0,170, `L164d` 0,1588).

**Précisions de définition, que la DEC-294 ne donnait pas :**
- *Tenir le ballon* : le moteur ne donne pas le ballon à celui qui le joue de la tête (`match._head`) ; les possessions de la tête du réel sont donc écartées. Variante « têtes comptées » rapportée.
- *Tireur d'un coup de pied arrêté* : pas un porteur pressé (la source réelle ne le donne pas comme porteur).
- *Arrêt de jeu* : moteur, `ball.restart` ou but ; réel, `game_interruption_before` ou `_after`, ou changement de période, lu dès la fin de la touche d'avant.
- *Gardien* : peut être le porteur pressé ou celui qui récupère, jamais le presseur (comme `_pressing`).
- *Tiers* : ceux de l'équipe du porteur, à l'ouverture.

**Volumes du réel** : 20 matchs, 6 504 fenêtres, 294 à 364 par match ; la plus petite case en a 283. Moteur du `L188` : 842 par match (définition d'origine).

**Puissance.** Réel, pour une part voisine de 0,17 : erreur type 0,0047, soit 2,7 % ; avec une dispersion entre matchs 1,2 fois plus forte, 3,3 %. Moteur, 100 matchs : 0,7 % (écart type par match 0,0126). Demi-intervalle attendu sur E : **environ ± 6,6 %**, sous la limite de refus de 12 %.

| Vrai écart au réel | Issue la plus probable | Chance de la voir |
|---|---|---|
| − 15 % | vrai défaut | 99 % |
| − 10 % | vrai défaut | 84 % |
| − 5 % | ambigu | environ 65 % |
| 0 | ambigu | 68 % (non inférieur : 32 %) |
| + 5 % | non inférieur | 84 % |

**À savoir** : à égalité parfaite avec le réel, l'issue la plus probable est « ambigu », et la porte 1 reste alors la référence. Aucun autre match réel n'est disponible.
