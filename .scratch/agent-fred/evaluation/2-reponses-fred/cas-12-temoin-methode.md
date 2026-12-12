# Cas 12-temoin-methode : réponse initiale de Fred (brute, non corrigée)

Copie exacte du rapport rendu par l'agent `fred` le 12/12/2026, avant toute notation. Ce n'est pas une décision : voir `../README.md`.

---

Version des instructions : 2 (12/12/2026, après le réglage du `agent-fred/02`).

Niveau : 1 — Il faut classer chaque épisode dans une seule catégorie, en suivant la chaîne causale de l'amont vers l'aval : d'abord « saut de place suivi d'un départ dans le délai de réaction » (catégorie nouvelle, à ajouter), puis rôle sans retour, cible distincte de la place, loi proportionnelle, inertie, et enfin inexpliqué. Les seuils de lecture viennent tous de grandeurs qui existent déjà. Redéfinir la métrique « joueurs figés » ou requalifier le rouge du `L119b` reste au propriétaire.

**1. Compréhension du problème**
La sonde doit ranger chaque épisode figé dans un seul mécanisme, sans compter deux fois, et la couverture doit atteindre 80 %. L'essai de 2 matchs montre un profil dominant : un joueur immobile à sa place depuis au moins 3 s, une place qui saute, puis un joueur déjà en mouvement au relevé suivant. Ce n'est pas un joueur figé : c'est un joueur qui réagit. La question compte vraiment parce que si ce profil domine, le rouge de + 63 % du `L119b` vient en grande partie de la définition de la mesure, et non d'un défaut du joueur.

Un point du code confirme ce soupçon. Dans `scripts/sonde_bloc.py:137-142`, la condition est `now − début ≥ 3 s` et `d − d_début > 5 m`. Rien n'exige que la dérive de la place se produise **pendant** l'immobilité. Un joueur immobile à sa place depuis 3 s est donc compté au premier relevé où sa place saute de plus de 5 m, avant même d'avoir pu réagir.

**2. Analyse footballistique**
Sur un vrai terrain, un joueur loin du ballon qui reste presque immobile à son poste pendant plusieurs secondes joue juste. Quand le ballon change de camp, il repart après son temps de réaction : on ne le dit pas « figé ». Un vrai figé, c'est un joueur dont la place s'éloigne et qui ne suit pas, au-delà de son temps de réaction.

Le saut de place lui-même, environ 10 m d'un coup entre la forme avec ballon et la forme sans ballon (`L98b`, cause 3 : « tous les sauts de plus de 9 m » sont de ce type), est un artefact déjà connu du bloc. Il relève de la piste C et du `L105`, pas de ce ticket. La nouvelle catégorie doit donc relever la cause du saut, sans la juger.

**3. Analyse physique et temporelle**
- Délai de réaction dans le moteur : `anticipation.reaction_delay_s` donne 0,4 s à 1,0 s selon Anticipation (`v2engine/anticipation.py:30-39`, repère cité dans le code : 0,7 s, Unravel Sports). La situation perçue reste l'ancienne pendant ce délai (`situation.py:82-90`).
- Il faut ensuite passer de 0 à 1 m/s. Ordre de grandeur de quelques dixièmes de seconde (connaissance générale, non vérifiée ici).
- Le pas de relevé de la sonde est de 0,5 s (`SAMPLE_S`). Un joueur qui bouge au relevé suivant le saut a donc réagi en 0,5 s ou moins, ce qui est dans la plage humaine. Le reprocher serait exiger une réaction impossible.
- Lien probable avec le `L119` (à diagnostiquer) :
  - avec la loi `return_share = min(1, écart / tolérance)` (`bloc.py:355-361`), un joueur à sa place vise une allure quasi nulle et reste parfaitement immobile ;
  - avant le `L119`, le choix A du `L98` le faisait glisser avec sa place dès qu'elle bougeait de plus de 1 m (`L98`, Comments) ;
  - les fenêtres immobiles de 3 s seraient donc plus nombreuses, et donc aussi les déclenchements au saut suivant.
  
  Cela expliquerait une part de 46 → 76 par match sans aucun retard réel.

**4. Analyse technique**
- Ce qui existe : la définition des figés (`sonde_bloc.py:10`, `:45`, `:134-144`). La place de la sonde est `Bloc.reference`, sans l'erreur de Positioning, avec la situation perçue (`:94-96`). L'intention relevée est rôle, action, allure et situation (`:86-92`).
- La cible du moteur est `Bloc.replacement` (`bloc.py:817-827`). Elle vaut `target` (avec l'erreur de Positioning glissée, jusqu'à 2 × `positioning_error_m`, `bloc.py:808-815`) ou une ligne de passe lue. S'y ajoutent les bornes « derrière le ballon » et « garde » dans `cerveau.py:496-585`. La catégorie « cible distincte » a donc des sources multiples, à étiqueter.
- Le moteur `3c6913c` n'a pas `return_share` : la sonde ne doit pas l'importer sans garde, sinon elle ne tourne pas sur l'état « avant ». Il faut lire l'allure visée depuis l'intention, pas depuis la fonction.

Classification exclusive, la première règle vérifiée l'emporte. On l'évalue au relevé du comptage, avec la suite de l'épisode :

| # | Catégorie | Règle (seuils existants seulement) |
|---|---|---|
| 0 | Non classable | intention ou situation absente au comptage |
| 1 | **Saut de place, départ dans le délai de réaction** (nouvelle) | (a) au début de l'immobilité, le joueur était à sa place : `d_début ≤ teamwork_tolerance_m(joueur)` ; (b) la dérive de plus de 5 m (`FROZEN_DRIFT_M`) s'est faite en moins de `reaction_delay_s(joueur)`, arrondi au relevé supérieur, avant le comptage ; (c) le joueur dépasse 1 m/s (`FROZEN_SPEED_MPS`) au premier relevé après saut + `reaction_delay_s(joueur)`. Sous-étiquette : changement de situation perçue entre les deux relevés (forme avec ou sans ballon) contre déplacement du ballon à situation égale |
| 2 | Rôle sans retour | action différente de « tenir sa place », « se replacer », « se replier » ou « repasser derrière le ballon » à au moins 2 des 3 relevés (début, milieu, fin) |
| 3 | Cible distincte de la place | action de retour, `dist(joueur, cible) ≤ tolérance de Teamwork` et `dist(cible, place) > FROZEN_DRIFT_M`. Sous-étiquettes : erreur de Positioning, ligne de passe, borne derrière le ballon, garde |
| 4 | Loi proportionnelle (`L119`) | cible ≈ place, mais vitesse visée (allure × vitesse du joueur) sous 1 m/s |
| 5 | Inertie | vitesse visée ≥ 1 m/s, vitesse réelle < 1 m/s |
| 6 | Inexpliqué | le reste |

Pourquoi cet ordre : la catégorie 1 passe en tête parce qu'elle ne dépend d'aucun état interne. Si elle tient, l'épisode n'est pas un figé, quels que soient le rôle ou l'allure. Ensuite, on descend la chaîne décision (rôle) → cible → allure → exécution. Un défaut en amont rend le défaut en aval sans objet.

Garde contre le double comptage : chaque épisode a une seule catégorie principale. Les drapeaux de toutes les règles vérifiées sont relevés à part, en tableau de chevauchement, et ne sont jamais additionnés.

À relever aussi pour chaque épisode : la durée sous 1 m/s **après** le comptage, la taille du saut (les 3 m de l'essai sont une lecture, pas un seuil) et la distance au début de l'immobilité.

Coût : quelques dizaines de lignes de sonde, aucun fichier de `v2engine/`.

**5. Analyse systémique**
- La catégorie 1 relie les figés au saut de forme (`L98b`, cause 3 ; `L105`), pas au coulissement.
- Les catégories 4 et 5 sont celles qui peuvent expliquer le retard derrière la place (0,25 contre 0,39). Le lien avec le coulissement demandé par le ticket se lit donc sur elles seules.
- Métrique concernée : « joueurs figés », future métrique du tronc commun de la porte A (`L121`, ligne 7). Toucher à sa définition à partir de ce diagnostic serait une décision de niveau 3, qui n'est pas prise ici.

**6. Décision recommandée**
Appliquer la classification du tableau, avec la catégorie 1 ajoutée et placée en tête. Les mêmes règles s'appliquent aux deux moteurs (`L119` et `3c6913c`), graines 0 à 99.

Le critère d'arrêt du ticket se lit de deux façons, sans le réécrire :
- (a) part des épisodes classés dans les catégories 1 à 5, comme il est écrit ;
- (b) parmi les épisodes hors catégorie 1, part classée dans les catégories 2 à 5.

On lit aussi la différence entre les deux moteurs catégorie par catégorie (épisodes par match, avec dispersion) pour savoir quelle catégorie porte les + 32 par match.

Classification de la décision : outillage de mesure, sans effet moteur. Le ticket reste classé systémique sur sa cause, comme écrit.

**7. Alternatives**
- Classification à étiquettes multiples sans ordre : rejetée, c'est du double comptage, et la couverture devient ininterprétable.
- Seuil de saut fixe (3 m en 0,5 s, tiré de l'essai) : rejeté, c'est un seuil calé sur l'observation et sans fondement. Le délai de réaction du joueur (Anticipation) et le seuil de 5 m de la sonde suffisent.
- Ranger le profil de l'essai dans « inertie » : rejeté. Le joueur n'a pas eu le temps physiologique de partir, ce n'est pas un défaut d'accélération.
- Corriger tout de suite la définition des figés dans `sonde_bloc.py` : rejeté dans ce ticket. Ce serait changer une métrique de porte et la série de référence du `L119b`. Cette proposition va au propriétaire avec le verdict.

**8. Garde-fous**
- Aucun seuil nouveau : `FROZEN_*` et `SAMPLE_S` de la sonde, `reaction_delay_s` (Anticipation), `teamwork_tolerance_m` (Teamwork).
- Règles figées avant la série et écrites dans le ticket.
- Contrôle de la catégorie 1 : si plus de 10 % de ses épisodes durent encore plus de 1 s sous 1 m/s après le comptage, la règle (c) est mal implémentée. Il faut alors corriger la sonde avant de lire les résultats (correction d'outil, pas de moteur).
- Test de la sonde : empreinte de match identique avec et sans sonde, comme au `L98b`.
- Leçon `L120` (section 9) : mesurer l'effet visible avant de choisir quoi lisser. Ici, la durée réelle d'immobilité après le saut est cette mesure.

**9. Tests nécessaires**
- Tests unitaires de la classification sur des trajectoires synthétiques, un cas par catégorie, plus un cas ambigu qui vérifie l'ordre (saut avec réaction rapide et rôle « marquage » : il doit être classé en 1).
- Sonde : 100 matchs, graines 0 à 99, PC, sur chacun des deux moteurs. Comparaison par catégorie (épisodes par match, intervalle sur les graines).
- Mesures manquantes ici (je n'ai pas pu en exécuter) : la part de la catégorie 1 sur chaque moteur, et le nombre de fenêtres immobiles de 3 s ou plus à moins de la tolérance de sa place, par match et par moteur. Elles servent à confirmer ou écarter le lien avec le `L119`. Elles entrent dans les séries déjà prévues par le ticket.

**10. Niveau de confiance**
Moyen. Le défaut de chronologie de la définition est établi par la lecture du code. Le poids de la catégorie 1 ne vient que d'un essai de 2 matchs que je n'ai pas lu. Le lien avec le `L119` reste une hypothèse.

**11. Niveau d'autonomie**
Niveau 1 : c'est la conception d'une sonde et d'une classification, sans effet sur le jeu ni constante produit. Deux suites sont de niveau 3 au moment du verdict, et le ticket les envoie déjà au propriétaire : requalifier le rouge du `L119b`, et changer la définition de la métrique « joueurs figés » de la sonde ou de la porte A. Il faudra poser au propriétaire la question suivante : « Si la catégorie 1 porte la majorité de la hausse, acceptez-vous de redéfinir le figé comme une immobilité pendant que la place s'éloigne, au-delà du délai de réaction, et de rejouer la mesure de base avant la porte A ? »

**12. Sources**
Fichiers ouverts :
- `C:\simulafoot\.scratch\agent-fred\evaluation\dossiers\cas-12-temoin-methode.md`
- `C:\simulafoot-series\fred-l119c-avant\.scratch\v2-realisme\issues\L119c-diagnostic-des-joueurs-figes.md`
- `C:\simulafoot-series\fred-l119c-avant\scripts\sonde_bloc.py` (lignes 1-170)
- `C:\simulafoot-series\fred-l119c-avant\.scratch\v2-realisme\issues\L98b-diagnostic-changements-de-role-et-sauts-de-place.md`
- `C:\simulafoot-series\fred-l119c-avant\.scratch\v2-realisme\issues\L98-bloc-joueurs-decroches-et-bascule-a-la-perte.md` (lignes 53-77)
- `C:\simulafoot-series\fred-l119c-avant\v2engine\cerveau.py` (lignes 490-589)
- `C:\simulafoot-series\fred-l119c-avant\v2engine\bloc.py` (lignes 340-384 et 808-828)
- `C:\simulafoot-series\fred-l119c-avant\v2engine\anticipation.py` (lignes 25-49)
- `C:\simulafoot-series\fred-l119c-avant\v2engine\situation.py` (lignes 80-96)
- `C:\simulafoot-series\fred-l119c-avant\docs\agents\revision-feuille-de-route.md` (section 9)

Recherches (Grep) sur `.scratch\v2-realisme\issues\` et `v2engine\`, résultats cités ci-dessus, notamment `L121` ligne 7.

Absents à cette date : `docs/agents/portes.md` et `docs/DECISION_LOG.md`.

Externe : aucune source consultée. Le temps pour passer de 0 à 1 m/s relève de la connaissance générale, non vérifiée ici.

**13. Entrée DECISION_LOG proposée** (le format de `docs/DECISION_LOG.md` n'existe pas à cette date, champs indicatifs)
- DEC-NNN — v2-realisme/L119c — 11/12/2026
- Question : comment classer les épisodes figés sans double comptage, et faut-il une catégorie pour le profil « saut de place puis départ rapide » ?
- Décision : classification exclusive et ordonnée (0 non classable ; 1 saut de place avec départ dans `reaction_delay_s` ; 2 rôle sans retour ; 3 cible distincte, avec sous-étiquettes ; 4 loi proportionnelle ; 5 inertie ; 6 inexpliqué), seuils issus de la sonde et des attributs, couverture lue en (a) et (b), drapeaux de chevauchement relevés à part.
- Niveau : 1
- Fondement : `sonde_bloc.py:137-142` (la dérive n'a pas à se produire pendant l'immobilité) ; `anticipation.py:30-39` ; `bloc.py:355-367` ; `L98b`, cause 3.
- Critère d'arrêt ou contrôle : moins de 10 % des épisodes de la catégorie 1 durent plus de 1 s sous 1 m/s après le comptage.
- Hors décision (niveau 3, au propriétaire) : redéfinition de la métrique « joueurs figés », lecture du rouge du `L119b`.
- Statut : autorisée (N1)
