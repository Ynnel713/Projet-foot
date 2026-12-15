# L154: Course au ballon lâché : qui l'atteint, et selon quels attributs (diagnostic)

**Status:** à faire (15/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** `L151` (correctif, 15/12/2026), mesure M1 non tenue sur deux séries : sur une touche lâchée en conduite, l'adversaire qui atteint le ballon avant le porteur est surtout celui qui se trouve sur sa trajectoire ; l'écart de vitesse (Pace, Acceleration) n'y change presque rien (rapport 1,82 puis 1,23 au contact, IC recouvrants ; cumul 1,51). Décision du propriétaire du 15/12/2026 sur Q-L151b : « Clore, diagnostic en phase 0 (Recommandé) ».

**Ce que verra le spectateur :** aujourd'hui, un ballon qui échappe au porteur va au joueur qui se trouve sur son chemin, rapide ou lent ; le diagnostic dira si un joueur vif, qui lit le jeu, devrait le prendre plus souvent, et à quelle couche le manque appartient.

**Questions :**
- La poursuite d'un ballon libre (touche lâchée, touche longue, ballon contré) : qui y court, à quelle allure, avec quelle lecture (Anticipation, Pace, Acceleration) ; où se décide « aller au ballon » (registre des couches).
- La détection du contact (`match._touch_intercepted`, `_contacts`) est géométrique : est-ce un manque (personne ne court vers une touche lâchée) ou une conséquence voulue (fenêtre trop courte pour une course, `LOOSE_TOUCH_STRETCH` 2,0, dette au `L80`) ?
- Pourquoi les tacles ne réagissent pas à la disparition de 24 dépossessions par match (signalé par Fred, DEC-051).
- Réserve A1 de l'expert du `L151` (acceptée le 15/12/2026) : compter les contournements et crochets ratés dont le défenseur visé était au sol ou déséquilibré (il reçoit alors le ballon, alors que le tacle l'exclut) ; si ce compte n'est pas négligeable, ouvrir en phase 0 le correctif local proposé (défenseurs déséquilibrés ajoutés aux battus transmis à la décision, match.py:1183, sans constante).

**Critères (à déclarer au contrat, avant la série ; sonde `L151-sonde-mesures.py` reprise, graines 0 à 99, PC) :** à poser au lancement, avec l'avis de Fred ; aucune cible de volume.

**Interdit :** code moteur (diagnostic) ; ajouter un attribut à la détection du contact (double lecture R1).

**Classification :** diagnostic (mesure seule). **Critère d'arrêt :** à poser au contrat.

**Blocked by :** `L151`. **Bloque :** `L141`.

## Estimation

Contrat et avis de Fred 30 min ; sonde 45 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 35**, confiance moyenne. Temps machine, hors total : sonde (environ 25 min), éventuel rejeu sur les graines 100 à 199.

## Comments
- 15/12/2026, création (session du `L151`) sur décision du propriétaire : « Clore, diagnostic en phase 0 (Recommandé) ».
