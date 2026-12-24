# L197: Largeur de la forme sans ballon : centraux, puis ballon en couloir

**Status:** à faire (créé le 24/12/2026 à la clôture du `L54b2b`, DEC-272, DEC-273, DEC-274)

**Origine :** dettes D-88 (trous entre défenseurs) et D-39 (équipe qui se tasse). Phase 2, avant la phase 3 par dérogation du propriétaire du 24/12/2026 (« Avant le gardien (Recommandé) », « Un seul ticket (Recommandé) »). Un échec ne bloque pas la phase 3.

**En quoi il consiste :** quand notre équipe défend, ses deux centraux sont trop loin l'un de l'autre, et elle se resserre quand le ballon va sur le côté, alors qu'une vraie équipe s'étire. On essaie deux corrections de la place des joueurs, l'une après l'autre, d'abord en copie.

**Mesures de départ (100 matchs, PC, `9a55a608`)**
- Ballon à 25-40 m : plus grand écart entre défenseurs voisins 14,71 m contre 12,46 au réel (`L54b2a`).
- Équipe entière, défense placée, axe puis couloir : 34,4 puis 31,5 m, contre 30,3 puis 35,7 au réel (`L54b2b`).
- Suivi du côté faible : - 14,6 % à l'image, - 8,0 % positions estimées comprises (`L54b2b`).

**Contrat proposé par Fred (24/12/2026) ; toute valeur et tout seuil non encore validés sont soumis au propriétaire au lancement**

1. **Essai 1, centraux** : 0,75 m de baisse du plus grand écart, borne basse (DEC-272).
   - Sans ballon seulement : `formation._AXIAL_SPACING_M` sert aussi avec ballon ; entrée naturelle : `bloc.ROLE_PLACE_WITHOUT_BALL`.
   - Lire central-central et central-latéral, ballon dans l'axe et hors de l'axe, à composition égale (réserve A1 du `L54b2a`). Attendu écrit d'avance : l'écart central-latéral, déjà trop grand dans l'axe (9,4 m contre 8,0), s'aggrave.
2. **Essai 2, largeur ballon en couloir**, seul contre la même base ; si les deux passent, un troisième passage les cumule. Ne pas toucher la largeur ballon dans l'axe (sens contraire selon la distance).
   - Loi continue : la rentrée du côté opposé reste proportionnelle à l'écart du ballon à l'axe ; une seule valeur remplace `bloc.SLIDE_FAR_TUCK` (0,5, sans repère réel cité).
   - Valeur tirée de la courbe réelle (distance à l'axe du joueur le plus excentré de chaque côté, selon la place du ballon), ajustée sur 10 matchs SkillCorner, vérifiée sur les 10 autres et Metrica ; écrite avant l'essai, sans balayage.
   - Si l'élargissement réel vient surtout du côté du ballon : pas d'essai 2, retour au propriétaire.
   - D-16 (garde à 1 m de l'axe) relue : combien de fois agit-elle encore ?
   - Critère proposé, 36 matchs appariés, graines neuves, ballon à 25-40 m, défense placée : retenu si la variation axe -> couloir est au-dessus de 0 en borne basse ; écarté si la borne haute est sous 0 ; entre les deux, propriétaire.
   - Gardes proposées, toutes exigées : suivi du côté faible au-dessus de - 20 % du réel sur les deux lectures SkillCorner (moins rentrer ce côté le fait aussi moins bouger : estimation de Fred, 0,23, soit - 24 à - 28 %) ; largeur en couloir au plus 36,2 m ; trous de plus de 18 m sans hausse ; largeur à 40-70 m qui ne s'éloigne pas du réel.
3. **Interdits** : marge, zone, position forcée, réglage par poste sans repère réel, glissement augmenté du côté du ballon pour compenser des joueurs en retard.

**Témoins :** attaquant seul en couloir (82,5 % contre 51,6 %), suivi du côté fort, demi-tours, défenseur qui traîne (D-87), marqueurs en retard (D-73, base 28,2 %), hors-jeu, buts, tirs, face-à-face ; batterie de non-dégradation et tableau de bord d'effet écran.

**Classification :** systémique. **Critère d'arrêt :** essai 1 sous 0,75 m, ou essai 2 non retenu, ou garde rompue : aucun code pour cet essai, pas de second jeu de valeurs, dette à la porte 3 (`L106`).

**Blocked by :** `L54b2b`. **Bloque :** lot « cible du marqueur » (D-87), `L54c`, phase 3.

## Estimation

Analyse et courbe réelle 35 min, essais en copie et code 50 min, tests 25 min, lecture et vérifications 30 min, clôture 40 min, total **3 h**, confiance moyenne ; hypothèse : sondes du `L54b2a` et du `L54b2b` réutilisées telles quelles. Machine : trois essais de 36 matchs, puis séries avant et après de 100 matchs et suite, environ 1 h 30.

## Acceptance criteria

- [ ] Seuils, valeurs et gardes validés par le propriétaire avant toute série
- [ ] Essai 1 et essai 2 joués séparément, critères appliqués
- [ ] Si un essai est retenu : code, tests, registre des couches et des constantes, série de 100 matchs, batterie, effet écran
- [ ] D-39, D-88, D-16 mises à jour dans `docs/DETTES.md`
- [ ] Déterminisme, suite complète, durée réelle relevée
