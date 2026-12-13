# L138b: Repli après la perte : l'allure pour le seul Work Rate (Teamwork retiré, DEC-035)

**Status:** à faire (13/12/2026) ; phase 0, après le `L138a`, avant le `L141` (règle 2) ; contrat à écrire et à soumettre au propriétaire avant tout code.

**Origine :** `L138a` (13/12/2026), critère d'arrêt (a) de DEC-034 : le rejeu contrefactuel montre que Teamwork règle l'allure de « se replier » et de « repasser derrière le ballon » par le contexte « repli après la perte » (Work Rate 0,7, Teamwork 0,3, `contextes.py:73`, `defense.retreat_intensity`), et, par un second calcul, le suivi de la place qui recule (`bloc.line_lag_s` dans `bloc.Bloc.target`) : deux effets « revenir plus tôt » pour le même attribut, schéma du `L126` ; le `L128` avait retiré Teamwork de l'allure de retour à sa place, pas de celle du repli. Décision du propriétaire du 13/12/2026 (Q0) : « Q0 oui, comme Fred ».

**Classification :** systémique (cause : deux couches pour un même effet de Teamwork, comme au `L126` et au `L128`) ; la fusion attend la porte 0 (`L141`). **Critère d'arrêt :** à poser dans le contrat (gardes : buts sur transition, buts encaissés dans les 15 s d'une perte, temps de repli, porte A ; témoins : buts, tirs, face-à-face).

**What to build :** `defense.retreat_intensity` lit Work Rate seul (courbe du presseur et courbe de retour inchangées) ; le contexte `REPLI_APRES_LA_PERTE` est retiré du registre des contextes et de la carte des attributs (Teamwork garde le retard de ligne et l'étiquette « tenir sa place ») ; acceptation provisoire de la paire Teamwork + Work Rate sur l'allure du repli (`L138a`) retirée ; registre des couches mis à jour ; série avant / après (graines 0 à 99, PC).

**Blocked by :** `L138a`. **Bloque :** `L141`.

## Estimation

Contrat 30 min ; code et tests 45 ; séries et lecture 50 ; carte, registre, contexte 30 ; clôture complète (code moteur) 80. **Total 3 h 55**, confiance moyenne (modèle du `L128`). Temps machine, hors total : banc et sondes de la porte A, avant et après (environ 1 h 30), suite complète (environ 5 min).

## Comments
- 13/12/2026, création (session du `L134`, ticket `L138a`), après l'avis de Fred (niveau 3) et la décision du propriétaire « Q0 oui, comme Fred ».
