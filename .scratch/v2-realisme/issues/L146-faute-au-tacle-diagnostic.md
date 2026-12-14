# L146: Une faute sur deux au tacle (diagnostic, Q2 du L139b)

**Status:** à faire (14/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** Q2 du `L139b`, décision du propriétaire du 14/12/2026 : « GO pour Q2 ». Série « après » du `L133` (PC, graines 0 à 99) : 43 tacles tentés par match, environ 20 fautes issues des tacles, 44 % des tacles debout en faute (39 % de face, 50 % de côté, 68 % par derrière), 69 % des tacles glissés ; 19 % des tacles gagnent le ballon. Deux couches empilées : la base de faute `_FOUL_BASELINE` 0,30 (ticket 30, calée sur « une dizaine de fautes par match ») multipliée par les facteurs d'angle et de vitesse du `11d`, sans recalage. Et la faute est tirée indépendamment de la réussite puis annule le gain (`duel.py:365-369`) : un tacle propre et réussi est sifflé aussi souvent qu'un tacle raté. À l'écran : un défenseur sur deux qui tacle est sifflé.

**Avis de Fred (niveau 3) :** le total (23,7 fautes par match) est dans la fourchette réelle : défaut de comportement, pas de volume. Lier la faute à l'échec ferait entrer Tackling dans la faute, ce que le ticket 30 exclut : décision antérieure, au propriétaire, après le diagnostic. Baisser la base : calibration de volume, renvoi au `L80` (Q5).

**What to build :** sonde hors moteur, sans tirage : part de faute par vitesse de rapprochement et par angle, contribution de chaque facteur du `11d` ; part de faute parmi les tacles réussis et parmi les tacles ratés ; glissés à part. Conclusion et proposition au propriétaire, avis de Fred d'abord.

**Interdit avant ce diagnostic :** recalage de `_FOUL_BASELINE` ou des facteurs, cible de nombre de fautes (règle d'or).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat. **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** `L139b`. **Bloque :** `L141`.

## Estimation

Contrat 20 min ; sonde 40 ; lecture et rapport 30 ; clôture allégée 40. **Total 2 h 10**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 18 min).

## Comments
- 14/12/2026, création (session du `L139b`) sur décision du propriétaire : « GO pour Q2 ».
