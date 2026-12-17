# Registre des dettes nommées

Créé le 17/12/2026 (DEC-102), lot `methode/DETTES` (2 h), section « Outillage et méthode ». Revue de la feuille de route, partie 3. **Instrument de lecture : aucune dette n'est corrigée par ce registre.**

**Pourquoi :** les dettes sont éparpillées (onglet « Fait », tableau des lots, réserves de l'expert, tableau des dettes de `docs/agents/portes.md`). Un registre unique, avec un lot porteur et un seuil, permet à `CAL-01` de nommer une dette sans la réinventer à chaque porte.

**Lien avec `docs/agents/portes.md` :** le « Tableau des dettes » de `portes.md` (numéros 1 à 21) reste le tableau des portes, avec leurs références et seuils appariés ; ce registre-ci rassemble les dettes de la feuille de route et renvoie à ses numéros (colonne Origine). `docs/CAL_01_PROTOCOLE.md` (section 5) cite encore « le tableau des dettes (`docs/agents/portes.md`) » : un CAL-01 inscrit la dette ici et, si elle touche une métrique de porte, dans `portes.md` aussi.

## Règles

- Toute dette hors bande à un CAL-01 est ajoutée ici par Claude Code, avec un identifiant, un lot porteur et un seuil.
- Une dette dont le lot porteur est clos sans correction passe en `acceptée`, avec son motif en une ligne.
- Une question laissée ouverte par une clôture sans correction devient une dette de ce registre, pas un ticket (règle du juste-à-temps, DEC-108).
- Statuts : `ouverte`, `acceptée`, `renvoyée post-cal`, `à nommer` (à la porte indiquée), `à vérifier`.

## Registre

Mesures de référence : main post-`L43b` (100 matchs, `docs/SANITY_BAND.md`) pour les volumes ; staging du 17/12/2026 (20 matchs, graines 1 à 20) quand c'est précisé.

| ID | Description | Origine | Mesure actuelle ; cible ; bande | Lot porteur | Statut | Seuil CAL-01 |
|---|---|---|---|---|---|---|
| D-01 | Buts par match trop nombreux | Fait §1 ; DEC-087, DEC-088 | 5,7 (staging 20 : 5,1) ; 2,7 ; 2,3 – 3,2 | `L80` – `L82` | renvoyée post-cal | buts par match, écart > ± 15 % à la baseline |
| D-02 | Tirs par équipe trop nombreux | Fait §1 | 18,6 (staging 20 : 17,4) ; 12 – 13 ; 11 – 14 | `L80` – `L82` | renvoyée post-cal | tirs par équipe |
| D-03 | Centres trop rares | Fait §1 | 4,8 par équipe (staging 20 : 4,4) ; 12 – 15 ; 10 – 16 | `L39`, puis `L80` – `L82` | renvoyée post-cal | centres par équipe |
| D-04 | Corners trop rares | Fait §1 | 4,6 par match (staging 20 : 4,0) ; 9 – 10 ; 8 – 11 | `L59` à `L64`, puis `L80` – `L82` | renvoyée post-cal | corners par match |
| D-05 | Passes trop nombreuses | Fait §1 | 1 274 (staging 20 : 1 299) ; 900 – 1 000 ; 850 – 1 050 | `L80` – `L82` | renvoyée post-cal | passes (2 équipes) |
| D-06 | Volume de course au trot en hausse après le `L128` | `portes.md`, dette n° 10 | km par joueur de champ + 5,8 % (12,89 → 13,63) ; non dégradé ; ± 5 % | `L80` (calibration) | renvoyée post-cal | aucun volume CAL-01 ; relue aux portes (`portes.md`) |
| D-07 | Arrêts en possession (tenir sa place) en hausse après le `L128` | `portes.md`, dette n° 11 | 5,05 → 5,50 par minute (+ 9,0 %) ; base ; ± 5 % | `L80` (calibration) | renvoyée post-cal | aucun volume CAL-01 ; relue aux portes |
| D-08 | Hors-jeu de staging au-dessus de la bande | partie 1, staging 20 matchs | 5,2 par match ; 3 – 4 ; 3 – 5 | nommée au premier CAL-01 | à nommer à `L142` | hors-jeu par match |
| D-09 | Coulissement latéral : les joueurs suivent moins leur place qu'elle ne bouge | `L125` ; `portes.md`, dette n° 2 ; Fait | joueurs 0,25 contre place 0,39 (`portes.md` ; le brief du 17/12 cite 0,19) ; à définir ; — | `L51` (héritage) | ouverte | aucun volume CAL-01 ; relue aux portes |
| D-10 | Sauts de la ligne sans ballon, surtout à la passe | `L120`, `L119` ; `portes.md`, dette n° 3 | 14,6 par minute (65 % à la passe) ; à définir ; non-régression | `L51` (héritage) | ouverte | aucun volume CAL-01 ; relue aux portes |
| D-11 | Défenseurs centraux figés plus souvent | `L119d` ; `portes.md`, dette n° 1 | 14,1 figés par match tous postes (+ 75 %), 3,81 DC ; — ; — | aucun : prix du retour progressif | acceptée | aucun |
| D-12 | Sauts de place des centraux (terme du porteur pressé) | Fait §2 (défense) | non chiffrée ; — ; — | `L51` | ouverte | aucun |
| D-13 | La dernière ligne monte pendant le vol de la passe (`L53c` retiré) | `L53c` | non chiffrée ; — ; — | `PER-01` (audit) | ouverte | aucun |
| D-14 | Face-à-face du gardien − 8 %, buts − 6 % (effets non significatifs) | `L51b`, `L53b`, `L163` | 100 matchs : non significatifs ; — ; — | `POOL-01` | ouverte (statistique) | aucun (test apparié de `POOL-01`) |
| D-15 | Durée d'un match de staging plus longue que main | partie 1, staging 20 matchs | 172 s contre 124 s (18 contre 10 processus) ; — ; — | `POOL-01` (machine seule, 10 processus) | à vérifier | durée par match (rapport CAL-01) |
| D-16 | Garde de l'axe du côté faible : position forcée à 1 m de l'axe (`bloc._SLIDE_AXIS_M`, garde du ticket `v2-collectif/04`), contraire à DEC-105 (biais doux seulement) | `CON-01` (`docs/REGISTRE_CONSTANTES.md`) ; DEC-105 | latéral opposé à 5,0 m de l'axe en défense placée (`L96`, diagnostic) ; biais continu dans le score de placement ; — | `PER-01` (audit), puis ticket seulement après lui (DEC-105) | ouverte | aucun volume CAL-01 |
| D-17 | Seuils binaires de distance des comportements défensifs (`FOLLOW_M` 15 m et 20 autres seuils de `defense.py` et `bloc.py` sans repère réel), rustines candidates | `CON-01` (`docs/REGISTRE_CONSTANTES.md`, famille « seuils binaires ») | 21 seuils tout ou rien ; loi continue (distance ou temps d'arrivée pondéré) ou repère réel ; — | `PER-01` (audit des comportements défensifs) | ouverte | aucun volume CAL-01 |
| D-18 | Vitesse de frappe fixe à 30 m/s : tous les tirs (penalties, têtes, parades, tirs dévissés compris) partent à `possession.MAX_PASS_MPS` (`match.SHOT_SPEED_MPS`), quel que soit le tireur | `CON-01` ; DEC-112 | 30 m/s pour tout tireur ; vitesse selon Long Shots et l'élan ; — | `L32` (phase 4, avant `L144`) ; au lancement, `L32` reprend tous les usages de `SHOT_SPEED_MPS` (`match.py:497`, `:768`, `:788`, `:1371`, `:1414`), la vitesse de la parade dérivant du tir reçu (remarque de l'expert du `CON-01`), sinon la dette n'est résolue qu'en partie | ouverte (renvoi, pas de ticket nouveau) | aucun volume CAL-01 |
| D-19 | Durées et effectif fixes, tout ou rien, des comportements défensifs : `TRIGGER_S` 5 s (durée du pressing d'équipe), `HESITATION_S` 1,5 s (flottement du défenseur qui lève la main), `OFFSIDE_OUT_S` 1,5 s (attaquant fautif écarté), `REST_DEFENDERS` 2 (joueurs restés derrière au contre-pressing) ; validées par le propriétaire, reclassées `constante de réglage` (DEC-113) | `AUTHORED-RULES` (réserve A1 de l'expert) ; `docs/REGISTRE_CONSTANTES.md` | 4 constantes sans attribut ni repère réel ; fin ou effectif tirés d'une loi (attributs, temps d'arrivée, situation) ; — | `PER-01` (audit des comportements défensifs) | ouverte | aucun volume CAL-01 |

Les dettes n° 4 à 9 et 12 à 21 de `portes.md` (course rapide, Teamwork dans la distance, compensation, virages lents, règles sans effet, hystérésis du gardien, ballons libres, issue de l'arrêt, passes dans une ligne fermée pendant la rotation, allers-retours) restent suivies dans `portes.md` ; elles entrent ici quand un CAL-01 ou une clôture sans correction les touche.
