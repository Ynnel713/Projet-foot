# L145: Ballon pris au contact : un seul calcul ? (diagnostic, Q1 du L139b)

**Status:** à faire (14/12/2026) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** Q1 du `L139b` (audit des duels), décision du propriétaire du 14/12/2026 : « GO pour Q1 ». Deux calculs pour « le défenseur au contact prend le ballon » : la dépossession en conduite (`decision.dribble_lost`, `lost_carry_outcome`, tickets 04a et 04b) donne le ballon à l'adversaire le plus proche dans 1,5 m avec une probabilité égale à la gêne, sans attribut du défenseur (`decision.py:984-986`) ; le tacle (`duel`) le lui donne sur Tackling contre Strength. Série « après » du `L133` (PC, graines 0 à 99) : 24,25 dépossessions par match contre 8,37 tacles gagnés, soit environ 74 % des ballons pris au contact sans Tackling ni Strength. À l'écran : un défenseur médiocre collé au porteur récupère autant qu'un bon ; un porteur puissant ne protège pas mieux son ballon.

**Avis de Fred (niveau 3 pour l'inscription, 1 pour la mesure) :** la perte elle-même (erreur du porteur sous gêne, Dribbling) est légitime ; le doublon porte sur l'**attribution** du ballon au défenseur, plus le cumul de deux risques dans le même rayon (perte en conduite et taux de tacle). Rejette l'ajout immédiat de Tackling dans la dépossession (correctif sans diagnostic).

**What to build :** sonde hors moteur, sans tirage, empreintes vérifiées identiques sans sonde : (1) vérifier d'abord ce que compte le chiffre de 24,25 dépossessions (A1 de l'expert du `L139b`) ; (2) séparer la perte (porteur) de l'attribution (qui reçoit le ballon) ; (3) par canal (dépossession en conduite, tacle), part des ballons pris au contact selon le Tackling du défenseur le plus proche et la Strength du porteur, tranches extrêmes avec IC à 95 % ; (4) cumul des deux risques dans le rayon de 1,5 m. Conclusion : double modèle confirmé ou non ; si confirmé, proposition au propriétaire (un seul calcul du ballon pris au contact), avis de Fred d'abord.

**Interdit avant ce diagnostic :** ajout d'un attribut dans la dépossession, marge ou seuil sans attribut ni repère ; aucune cible de volume (règle d'or).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé systémique (deux couches, conduite et duel). **Critère d'arrêt :** à poser au contrat, avant la série ; critère de lecture proposé par Fred : la part prise au contact varie-t-elle avec le Tackling du plus proche dans chaque canal (tranches extrêmes, IC disjoints).

**Blocked by :** `L139b`. **Bloque :** `L141`.

## Estimation

Contrat 20 min ; sonde 50 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 30**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 18 min), éventuel rejeu sur les graines 100 à 199.

## Comments
- 14/12/2026, création (session du `L139b`) sur décision du propriétaire : « GO pour Q1 ».
