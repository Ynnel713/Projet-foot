# L147: Définition du face-à-face (diagnostic, Q3 du L139b)

**Status:** à faire (14/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** Q3 du `L139b`, décision du propriétaire du 14/12/2026 : « GO pour Q3 ». La définition (`shooting.one_on_one` : porteur à 25 m ou moins, aucun défenseur dans le cône de 1 m du tir, `block_probability` = 0, `shooting.py:383`, héritée du cône du 28a) range 35 % des tirs en face-à-face (35,6 % au rejeu), à 15,9 m en médiane (`L139b`, PC, graines 0 à 99 et 100 à 199). One on Ones y change la chance de but de 34 % (25 contre 90) et devient une note d'arrêt générale des tirs de près, alors que la carte la réserve à l'occasion franche ; le gardien avance (`FACE_ADVANCE_SHARE`) dans des situations qui n'en sont pas.

**Avis de Fred (niveau 1 pour la mesure, 3 pour la décision) :** comparer la définition actuelle (cône de 1 m) à une définition par temps d'arrivée (un défenseur peut-il intervenir avant la frappe, `decision.arrival_s` existe), sans seuil nouveau sans attribut ; donner la part de tirs selon chaque définition avant tout choix. S'il se trompe (définition trop stricte) : One on Ones devient presque inerte. Le cône `block_probability` (ex-Q7 du `L139b`) se traite ici.

**What to build :** sonde hors moteur, sans tirage : pour chaque tir, définition actuelle et définition par temps d'arrivée (défenseurs à portée de contre ou de retour avant la frappe) ; part des tirs selon chacune, distance, chance de but, écart One on Ones 25 contre 90 ; rôle du cône `block_probability`. Décision de la définition au propriétaire, avis de Fred d'abord. À trancher avant la porte gardien (`L106`).

**Interdit :** seuil nouveau sans attribut ni repère.

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat. **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** `L139b`. **Bloque :** `L141`, `L106`.

## Estimation

Contrat 20 min ; sonde 45 ; lecture et rapport 30 ; clôture allégée 40. **Total 2 h 15**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 18 min).

## Comments
- 14/12/2026, création (session du `L139b`) sur décision du propriétaire : « GO pour Q3 ».
