# L53b2: Méthode du contrôle « attribut 99 contre 11 » : tirages servis par joueur et contextes communs figés

**Status:** à faire ; phase 1, lot `L53`, créé au `L53b1` (DEC-067, option A validée par le propriétaire le 16/12/2026 : « Option A ») ; placé avant la clôture du `L53b` (exception de la règle 2 : il le bloque).

**Origine :** `L53b1` : les quatre paires signalées au `L53b` sont des défauts de méthode du test (classe (a)) : M1, le décalage des flux par les tirages d'autres joueurs (instant 110) ; M2, l'exemption du contexte partagé levée par une lecture directe sans effet sur la grandeur (instant 479).

**Ce que verra le spectateur :** rien (outil de contrôle seulement, aucun fichier de `v2engine/`).

**Périmètre :** `tests/test_attribut_99_contre_11.py`, fonction `confirmed` seulement (cas candidats) ; `effects` et `double_counts` inchangés ; graines, instants et moteur inchangés.
- Sonde M1 : au profil 11/11, chaque tirage des 11 flux (`flux.STREAMS`) est enregistré sous (flux, joueur concerné, premier objet joueur des cadres d'appel de `v2engine/`) ; aux profils 99/11, 11/99 et 99/99, chaque joueur reçoit ses valeurs dans l'ordre, le flux étant quand même consommé.
- Sonde M2 (si `_shared_context(a, b)`) : notes des contextes du registre qui contiennent a et b, enregistrées pour le joueur suivi au profil 11/11 appel par appel, rendues aux autres profils.
- Classement : « confirmé » (chacun des deux, seul à 99, change encore la grandeur), « conditionnel » (seul 99/99 la change, DEC-039), « écarté » (ni échec ni emploi d'une ligne déclarée).
- Règle prudente : tirage non attribué, joueur qui demande plus de valeurs qu'au profil 11, ou nombre d'appels de contexte différent : la sonde ne conclut pas, rejeu brut, la paire reste.
- Limite écrite aux « Limites » du test (DEC-029) : un attribut lu directement et par un contexte commun sur une même grandeur n'est plus signalé comme paire (exemple : Positioning, erreur de placement et lecture de la ligne de passe, « tenir sa place », instant 479).

**Classification :** local (méthode d'un test, aucun effet sur le jeu ; fusion après validation et GO, sans porte). Clôture normale (garde-fou modifié), pas allégée.

**Critère d'arrêt (seuils figés avant le code) :** retour au propriétaire, sans seconde version, si :
1. sur les graines de scène 0 à 31 (contrôle d'intégration, PC, moteur du `L53b`), une des quatre paires reste confirmée sur ses instants (110, 479), ou une autre paire non déclarée est confirmée ;
2. une ligne de la table « Paires déclarées » cesse de servir (tableau avant/après des cas « confirmé » et « conditionnel » par ligne ; une ligne à 0 : arrêt) ;
3. un cas négatif N1 à N4 en défaut, ou un test existant rouge ;
4. une sonde inconcluante sur les cas des quatre paires (taux global de sondes inconcluantes rapporté, sans seuil) ;
5. contrôle d'intégration au-delà de 26 min sur le PC, en série.

**Blocked by :** `L53b1`. **Bloque :** la clôture du `L53b`.

## Estimation

Analyse 30 min ; développement (120 à 180 lignes de test) 1 h 30 ; cas négatifs 1 h ; intégration, tableau avant/après, documentation 40 min ; clôture normale 1 h 20. **Total ≈ 5 h** (au-delà du seuil de 4 h ; non découpé : M1 et M2 partagent le même rejeu sondé, avis de Fred), confiance moyenne. Temps machine à part : suite complète environ 6 min 30 ; contrôle d'intégration environ 25 min, deux fois (avant/après pour le tableau des lignes).

## Acceptance criteria

- [ ] Les quatre paires « écartées » (ou conditionnelles) sur les instants 110 et 479 ; aucune autre paire non déclarée confirmée
- [ ] Aucune ligne de « Paires déclarées » qui cesse de servir (tableau avant/après)
- [ ] Cas négatifs : N1 (mutation : Acceleration du joueur lue directement dans l'ampleur de son erreur de placement, `bloc.py:298` : paire Acceleration + Positioning confirmée) ; N2 (mutation : terme Anticipation lu directement dans la chance de lecture de la ligne de passe, hors du registre : paire Anticipation + Positioning confirmée) ; N3 (mutation : un tirage « placement » de plus consommé par un autre joueur selon l'attribut du joueur suivi : signalée par `double_counts`, écartée par `confirmed`) ; N4 (tirage sans joueur dans les cadres d'appel : sonde inconcluante, paire gardée)
- [ ] Tests existants verts (`test_ancienne_loi_du_L126_detectee`, `test_scene_rare_montre_sa_ligne_et_echoue_sous_mutation`, `test_paire_d_un_contexte_exemptee_et_lecture_directe_signalee`, `test_rejeu_deterministe`) ; suite complète passée
- [ ] Contrôle d'intégration vert en 26 min au plus (PC, en série) ; limite écrite aux « Limites » du test

## Comments
