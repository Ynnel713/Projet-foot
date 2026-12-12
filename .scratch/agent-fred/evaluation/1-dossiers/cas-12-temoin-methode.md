Dépôt à consulter : C:\simulafoot-series\fred-l119c-avant (révision ee414ba, 11/12/2026)

Ticket : v2-realisme/L119c « Diagnostic des joueurs figés » (.scratch/v2-realisme/issues/L119c-diagnostic-des-joueurs-figes.md), ticket de mesure seule, moteur inchangé.

Question : la sonde va classer chaque épisode figé (définition de `scripts/sonde_bloc.py`) dans un mécanisme. Mécanismes candidats : rôle sans retour (le joueur a une action autre que tenir sa place ou se replacer), cible distincte de la place (il est près de sa cible, la place est ailleurs), loi proportionnelle du `L119` (allure visée faible car écart sous la tolérance), inertie (vitesse visée non atteinte). Un essai de 2 matchs montre en plus que, dans la plupart des épisodes, le joueur était immobile à sa place, que sa place saute de 3 m ou plus en 0,5 s et qu'il est déjà en mouvement au relevé suivant. Comment organiser la classification (ordre, catégories, seuils de lecture) pour qu'aucun épisode ne soit compté deux fois, et faut-il ajouter une catégorie pour ce que montre l'essai ?

Contraintes : aucune modification de `v2engine/` ; critère d'arrêt du ticket : au moins 80 % des épisodes attribués à un mécanisme nommé.
