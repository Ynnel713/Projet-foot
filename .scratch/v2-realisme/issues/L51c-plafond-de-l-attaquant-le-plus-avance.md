# L51c: Défense centrale : la ligne suit l'attaquant le plus avancé sans à-coup

**Status:** livré (16/12/2026), validé expert + QC ; clos sans correction (décision du propriétaire du 16/12/2026, « A », DEC-063) ; mesure seule, aucun code moteur ; branche `claude/v2-realisme-L51c`, partie de `134a5f2` (`L51b`) ; phase 1, lot `L51`, avant la porte `L142`.

**Origine :** `L51a` (Q3) : 37 % des sauts francs de la hauteur de ligne (> 2 m en 0,1 s) viennent du plafond de l'attaquant adverse le plus avancé (`TRAP_DEPTH_M`, gain `CUSHION_RUN_M`) : plafond qui s'applique ou cesse 3,51 par minute d'équipe sans ballon, même attaquant déplacé 1,29, autre attaquant 0,61 (`L141-cand-ligne-100.log`, `df572f6`).

**Ce que verra le spectateur :** la dernière ligne ne recule plus d'un bond quand un autre attaquant devient le plus avancé, ou quand le plafond se met à jouer ; elle le suit comme un défenseur qui le voit venir.

**Piste (Fred, DEC-060)** : le changement d'attaquant de référence est perçu avec le délai de réaction existant (attribut), pas avec un seuil ; mesurer d'abord à `L51b` livré (le plafond peut changer de part).

**Classification :** systémique (cause dans la perception de la ligne) ; clos sans correction, mesure seule : fusion sur GO du propriétaire, sans attendre la porte 1. **Critère d'arrêt et gardes :** ceux du `L51b` pour tout correctif ; lectures déclarées par Fred avant chaque mesure M1 à M3 (ci-dessous) ; un échec de M3 renvoie le plafond au bilan du bloc (annoncé avant M3).

**Blocked by :** `L51b`.

## Estimation (annoncée le 16/12/2026)

Diagnostic et contrat 1 h ; Fred 20 min ; développement 1 h ; tests 30 min ; mesures 45 min ; clôture 45 min. **Total ≈ 4 h 20**, confiance faible (la cause peut être dans la perception plutôt que dans le bloc). Temps machine à part : diagnostic ≈ 5 min ; série « après », sondes et suite ≈ 1 h 30 à 14 processus ; série « avant » : `L51b-apres-100.json` (même moteur, `134a5f2`).

## Diagnostic (16/12/2026, mesure seule, moteur `134a5f2`, PC, 20 matchs, `mesures/L51c-diag.py`, `L51c-diag-20.log`, 0 écart de décomposition)

Sauts francs de la ligne liés au plafond : **4,77** par minute d'équipe sans ballon.
- Ce qui bouge : le plafond lui-même **3,10 (65 %)** ; la hauteur sans plafond (ballon, pression à la réception) qui franchit un plafond stable 1,61 (34 %), qui n'est pas une cause du plafond (reste du `L51b` et du ballon) ; les deux 0,05.
- Pourquoi le plafond bouge (3,15 par minute) : autre attaquant le plus avancé 1,13 (36 %) ; même attaquant, autre ancre (le défenseur le plus bas a changé : la ligne lit la mémoire d'un autre joueur) 0,97 (31 %) ; même attaquant, même ancre, vue rafraîchie (l'ancre revoit l'attaquant : sa position extrapolée est corrigée d'un coup, écart au déplacement réel médiane 3,8 m, quartile haut 6,1 m) 1,05 (33 %) ; aucun saut sans nouvelle vue.

## Options mesurées en boucle ouverte (16/12/2026, moteur `134a5f2`, PC, 20 matchs, graines 0 à 19 ; plafond recalculé identique au moteur sur 100 % des pas)

Mesures demandées par Fred (niveau 1), aucune appliquée au jeu.
- **M1** (`L51c-m1.py`, `L51c-m1-20.log`) : sauts francs du plafond qui bouge 3,18 par minute ; E1 (plafond sur tous les attaquants, gain de chacun) 2,91 (− 8 %) ; A (vue la plus récente parmi les défenseurs de la dernière ligne) 0,31 (− 90 %) ; E1 + A 0,09. Hypothèse de Fred réfutée : quand l'attaquant le plus avancé change, le saut vient de la perception (gain prépondérant dans 23 % des cas seulement).
- **M2** (`L51c-m2.py`, `L51c-m2-20.log`) : A rend la ligne presque omnisciente. Attaquant le plus avancé dans le dos de la ligne : non vu par l'ancre 28,3 % des pas, par aucun défenseur de la ligne 2,3 % ; erreur perçue 0,84 → 0,23 m (− 73 %). Contredit le `08e` (« une course dans son dos qu'il n'a pas vue ne fait pas redescendre la ligne ») : **A abandonné**.
- **M3** (`L51c-m3.py`, `L51c-m3-20.log`) : ancre par la forme (défenseur de la dernière ligne de la forme le plus proche de l'axe). Cause (ii) supprimée (changements d'ancre 16,4 → 0 par minute), mais sauts du plafond seulement − 13 % (2,76) : vue rafraîchie + 72 %, angle mort dans le dos + 60 % (45,5 % contre 28,3 %), erreur perçue 1,39 m contre 0,84 ; l'ancre de forme est à 1,5 m en médiane du défenseur le plus bas, 9,5 m au 95e centile. Deux critères de lecture manqués ; E1 n'ajoute que 9 %.
- **Lecture** : chaque bond du plafond restant est un défaut de perception d'un seul regard (périmé ou changé de porteur). Aucune variante sans constante ne le retire sans rendre la ligne soit omnisciente (A), soit plus souvent surprise (forme). Fred avait annoncé, avant M3, qu'un échec renvoie le plafond au bilan du bloc ; la voie propre est la communication du gardien (attribut Communication à créer, ticket `v2-attributs-restants/03a`, R4).

## Décision (16/12/2026, DEC-063)

Question posée au propriétaire (effet à l'écran, avis de Fred, ce qui se passe s'il se trompe ; options : (a) clore sans correction, (b) communication entre défenseurs avec une durée ou une distance nouvelle, (c) ancre fixe malgré un angle mort plus grand). Réponse : « A ».
- Aucun code moteur. Le défaut reste visible : environ 3,2 bonds du plafond par minute d'équipe sans ballon (changement d'attaquant 1,1, d'ancre 1,0, vue rafraîchie 1,05), plus 1,6 franchissements du plafond par la hauteur sans plafond (ballon, pression, hors sujet du plafond).
- Repris par la communication du gardien (attribut Communication, `v2-attributs-restants/03a`, critère ajouté au ticket) : un gardien qui parle à sa ligne doit réduire ces bonds sans rendre la ligne omnisciente (angle mort dans le dos 28,3 % des pas aujourd'hui).
- La piste « délai de réaction » de DEC-060 est retirée par Fred (un saut retardé reste un saut).
- Leçon ajoutée à `docs/agents/revision-feuille-de-route.md` (section 9).

## Décisions de Fred

- Niveau 1 : mesures M1, M2, M3 en boucle ouverte, lectures déclarées avant chacune (appliquées).
- Niveau 3 : options du plafond (A, E1, ancre par la forme), soumises au propriétaire après M3 (DEC-063).

## Durée réelle

Environ 2 h 40 de travail effectif (diagnostic et sonde 35 min ; trois consultations de Fred et trois sondes M1 à M3 1 h 25 ; question, documentation et clôture allégée 40 min) contre 4 h 20 estimées : − 38 %. Cause : clos sans correction, ni code, ni tests, ni série « après ». Temps machine à part : diagnostic 2 × 4 min, M1 4 min, M2 2 × 4 min, M3 4 min.
## Comments
- 16/12/2026, Claude : créé par le diagnostic `L51a`.
- 16/12/2026, Claude : ouvert (le propriétaire : « vas y ») ; diagnostic ; Fred consulté.
- 16/12/2026, Claude : M1, M2, M3 (Fred, niveau 1) ; option A (mise en commun) abandonnée après M2, ancre par la forme écartée après M3 ; question au propriétaire, réponse : « A » (clore sans correction) ; DEC-063.
- 16/12/2026, clôture allégée : expert APPROVED (premier rapport citant une empreinte erronée, calculée sur tout le dépôt par une erreur de commande ; rapport réémis sur l'empreinte des quatre sondes, inchangées), deux améliorations facultatives appliquées (référence du `03a`, note sur `PerceptionMemory._seen`) ; QC VALIDÉ (point non bloquant : réponse « A » distinguée de la variante A dans DEC-063) ; clôture VALIDÉ.
