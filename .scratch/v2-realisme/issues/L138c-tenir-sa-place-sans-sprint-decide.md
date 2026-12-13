# L138c: Tenir sa place sans ballon : pas de sprint décidé (Q3 du L138a)

**Status:** à faire (13/12/2026) ; phase 0, après le `L138a`, avant le `L141` (règle 2) ; contrat à écrire et à soumettre au propriétaire avant tout code.

**Origine :** `L138a` (13/12/2026). Sans ballon, le joueur qui tient sa place (étiquette `holds_place`, cerveau.py:572-585) passe par la course contre la menace (`defense.retreat_urgent` : Anticipation, Decisions, Work Rate, Pace) comme celui qui se replace : il peut « décider de sprinter » alors qu'il est déjà à sa place. Réponse du propriétaire du 13/12/2026 (Q3) : « Non pour tenir sa place sans ballon. Anticipation = timing de sprint, Work Rate = vitesse ; pas de sprint décidé pour “tenir”. »

**Classification :** à poser au contrat (cause dans une seule branche de `cerveau.decide`, mais elle touche la décision d'urgence partagée avec le replacement : diagnostic de l'effet d'abord). **Critère d'arrêt :** à poser dans le contrat (gardes : buts encaissés en transition, arrêts 3a, porte A ; témoins : buts, tirs, face-à-face).

**What to build :** sans ballon, « tenir sa place » ne passe plus par `retreat_urgent` (allure calme de replacement × part de retour) ; « se replacer » inchangé ; les paires Anticipation + Work Rate et Decisions + Work Rate sur l'allure de « tenir sa place » disparaissent du test du `L138` ; série avant / après (graines 0 à 99, PC).

**Blocked by :** `L138a`. **Bloque :** `L141`.

## Estimation

Contrat 30 min ; code et tests 40 ; séries et lecture 50 ; carte et registre 20 ; clôture complète (code moteur) 80. **Total 3 h 40**, confiance moyenne. Temps machine, hors total : banc et sondes de la porte A, avant et après (environ 1 h 30), suite complète (environ 5 min).

## Comments
- 13/12/2026, création (session du `L134`, ticket `L138a`) après la réponse du propriétaire à Q3.
