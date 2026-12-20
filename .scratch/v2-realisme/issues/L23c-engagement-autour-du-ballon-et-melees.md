# L23c: Engagement autour du ballon et fin des mêlées

**Status:** à faire

**Origine :** découpage du lot `L23` au lancement, décision du propriétaire du 20/12/2026 : « Oui au découpage en trois tickets, dans l'ordre L23a → L23b → L23c, chacun avec une seule série avant/après. » Phase 2 (défense), rang du lot `L23` ; troisième des trois. Reprend `v2-realisme/28b` (`.scratch/v2-realisme/issues/28b-plafond-d-engagement-autour-du-ballon.md`, fusionné dans `L23`), le diagnostic `28a` (excès local de 35 % à 10 m du ballon, 21/11/2026, à remesurer sur le moteur actuel) et le visionnage du propriétaire du 09/12/2026 (mêlées de surface, porteur qu'on ne voit plus).

**Blocked by :** `L23b`.

**Ce que fera le joueur :** autour du ballon, seuls les joueurs les mieux placés pour arriver vite restent engagés ; les autres gardent leur place, couvrent ou vont dans un espace libre, au lieu de s'agglutiner. Une mêlée se dénoue par le jeu (passe, dégagement, ballon gagné ou perdu) selon les attributs du duel.

## Conditions du propriétaire (20/12/2026), avant tout code

« L23c : « plafond d'engagement » et « durée minimale d'engagement » ne peuvent pas être des nombres posés à la main — ce serait une rustine (seuil qui force l'issue indépendamment des attributs). Le plafond doit émerger de la compétition des temps d'arrivée et des attributs (Anticipation, Decisions, Positioning), pas d'un « max N joueurs ». La fin de mêlée ne peut pas être une « issue forcée » : l'issue doit suivre les attributs du duel. Test de légitimité avant code, scènes de test d'abord. »

« Systémique : L23c ne fusionne pas avant la porte 2. »

## Contrat à écrire au lancement, avant le code

- Base remesurée (joueurs à moins de 10, 15, 20 m du ballon par équipe, intentions du `28a`, durée des mêlées), sonde validée (DEC-185, DEC-187).
- Aucun nombre maximal de joueurs, aucune durée minimale fixe : l'engagement émerge de la compétition des temps d'arrivée et des attributs (Anticipation, Decisions, Positioning) ; R1 : vérifier que ces attributs ne sont pas déjà lus pour la même décision (registre des couches, `docs/REGISTRE_COUCHES_V2.md`).
- Fin de mêlée : aucune issue forcée ni délai qui tranche ; l'issue suit les attributs du duel (`L23b`).
- Scènes de test d'abord, test de légitimité avant le code ; effet attendu et indicateur en une ligne (DEC-187).
- Classification : **systémique** (collectif, plusieurs intentions) ; ne fusionne pas avant la porte 2 (`L54`). Critère d'arrêt au contrat.

## Acceptance criteria

- [ ] Base remesurée, scènes et test de légitimité avant le code
- [ ] Aucun « max N joueurs », aucune durée minimale fixe, aucune issue forcée
- [ ] Une série avant/après (100 matchs, PC), batterie de non-dégradation, buts, tirs et face-à-face en témoins
- [ ] À vérifier à l'écran : porteur identifiable dans la mêlée (sinon ticket d'écran)
- [ ] Registres `CON-01` et des couches mis à jour ; suite complète ; durée réelle relevée

## Estimation

Base et diagnostic 50 min ; contrat, scènes, test de légitimité 50 min ; code et tests 1 h ; série, lecture et rapport 30 min ; total **3 h 10**. Confiance : faible (une loi émergente remplace le plafond chiffré prévu au `28b`, 2 h 05). Machine (hors total) : base, une série avant/après, suite complète.

## Comments
