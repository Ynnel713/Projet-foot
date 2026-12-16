# L53b2: Méthode du contrôle « attribut 99 contre 11 » : tirages servis par joueur et contextes communs figés

**Status:** livré (16/12/2026), validé expert + QC ; phase 1, lot `L53`, créé au `L53b1` (DEC-067, option A validée par le propriétaire le 16/12/2026 : « Option A ») ; placé avant la clôture du `L53b` (exception de la règle 2 : il le bloque).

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

## Réalisation (16/12/2026)

`tests/test_attribut_99_contre_11.py` seulement :
- `_Probe` (sondes M1 et M2) et `probed_cumulated` : les quatre profils rejoués sous les sondes ; consommateur d'un tirage = (fichier, ligne, fonction, joueurs locaux) du premier cadre de `v2engine/` (hors `flux`) qui contient un joueur, reconnu par sa classe (`PlayerState`) ; tirages enregistrés au profil 11/11, servis dans l'ordre aux autres, flux quand même consommé ; notes des contextes communs aux deux attributs figées pour le joueur suivi ; `_Inconclusive` (règle prudente) : tirage sans joueur, consommateur qui demande une valeur non reçue au profil 11/11, appel de contexte en plus.
- `classify` : « confirmé » inchangé ; sous les sondes, « conditionnel » au sens de DEC-039 (l'un n'agit que quand l'autre est à 99 : profil 99/99 différent du profil où l'autre est seul à 99), sinon « écarté ». Lecture de DEC-067 précisée au code : la formule littérale de l'avis (« 99/99 change alors qu'un des deux seul ne la change pas ») rangeait en « conditionnel » les quatre paires du `L53b`, où l'un des deux attributs n'agit ni seul ni avec l'autre ; le sens de DEC-039, que l'avis demande de garder, les range en « écarté ». Rejeu brut (sonde inconcluante) : ancienne règle (tout ce qui n'est pas confirmé est conditionnel).
- `confirmed` : sondes d'abord, rejeu brut si la sonde ne conclut pas ; compteur `PROBE_STATS` (sondés, inconcluants) pour le rapport.
- Cas négatifs : `test_sonde_garde_un_vrai_double_comptage_direct` (N1), `test_sonde_garde_un_double_comptage_hors_du_contexte_partage` (N2), `test_sonde_ecarte_un_pur_decalage_du_flux` (N3), `test_sonde_inconcluante_garde_le_rejeu_brut` (N4), `test_classement_des_profils_sondes` ; cas choisis dans l'échantillon courant (graines 0 à 3) par le mécanisme visé, jamais au vu du résultat sous sonde.
- N3 : la mutation retire un tirage d'un autre joueur quand l'attribut monte (le cas réel du `L53b1`) ; dans l'autre sens (un tirage **ajouté** à un autre joueur), la règle prudente rend la sonde inconcluante et le rejeu brut garde la paire (constaté au premier essai de N3) : faux positif possible, jamais un double comptage caché ; écrit dans les « Limites » du test avec la limite de DEC-067.
- Quatre cas réels (instants 110 et 479 figés sur le moteur du `L53b`) : rejeu brut « confirmé », sous sondes « écarté » pour les quatre (`mesures/L53b2-cas.py`).

## Résultats (16/12/2026, PC, moteur du `L53b`, graines de scène 0 à 31)

Tableau des lignes déclarées (`mesures/L53b2-table.py`, avant `L53b2-table-avant.log`, après `L53b2-table-apres.log`) :
- paires non déclarées confirmées : 4 (les paires du `L53b`) -> **0** ; conditionnelles non déclarées : 6 cas -> 3 (Pace + Teamwork, information sans échec) ;
- lignes déclarées : cas confirmés inchangés, sauf Pace + Positioning « se replacer » 266 -> 265 ; cas conditionnels écartés seulement sur Anticipation + Work Rate (allure : « se replacer » 28 -> 23, « se replier » 13 -> 3, « tenir sa place » 79 -> 29), lignes toujours employées par leurs cas confirmés ou restants ; Pace + Positioning « compenser » (ligne exposée selon Fred) : 8 confirmés -> 8 ; aucune ligne qui cesse de servir (les clés à 0 l'étaient déjà avant, sur des lignes employées par leurs autres actions) ;
- sondes : 2 848 cas sondés, 13 inconcluants (0,5 %), aucun sur les quatre cas visés ;
- durée du calcul : 1 339 s avant, 1 384 s après (+ 3,4 %).

Contrôle complet (`-m integration`, en série, `mesures/L53b2-attribut-99-11.txt`) : **2 passés en 23 min 25** (plafond 26 min ; rouge au `L53b` en 23 min 21 sur le même moteur). Suite complète (PC, `-n 14`) : **4 502 passés, 5 ignorés** (4 497 au `L53b` + 5 tests des sondes).

## Acceptance criteria

- [x] Les quatre paires « écartées » (ou conditionnelles) sur les instants 110 et 479 ; aucune autre paire non déclarée confirmée
- [x] Aucune ligne de « Paires déclarées » qui cesse de servir (tableau avant/après)
- [x] Cas négatifs : N1 (mutation : Acceleration du joueur lue directement dans l'ampleur de son erreur de placement, `bloc.py:298` : paire Acceleration + Positioning confirmée) ; N2 (mutation : Anticipation, qui partage des contextes avec Positioning, lue directement dans l'ampleur de l'erreur de placement, `bloc.positioning_error_m`, hors du registre : contextes communs figés, paire Anticipation + Positioning confirmée ; mutation choisie à la réalisation à la place d'un terme dans la chance de lecture de la ligne de passe, qui ne se distingue pas du contexte figé) ; N3 (mutation : un tirage « placement » de plus consommé par un autre joueur selon l'attribut du joueur suivi : signalée par `double_counts`, écartée par `confirmed`) ; N4 (tirage sans joueur dans les cadres d'appel : sonde inconcluante, paire gardée)
- [x] Tests existants verts (`test_ancienne_loi_du_L126_detectee`, `test_scene_rare_montre_sa_ligne_et_echoue_sous_mutation`, `test_paire_d_un_contexte_exemptee_et_lecture_directe_signalee`, `test_rejeu_deterministe`) ; suite complète passée
- [x] Contrôle d'intégration vert en 26 min au plus (PC, en série) ; limite écrite aux « Limites » du test

## Durée réelle

Environ 2 h 15 de travail effectif (analyse 20 min, sondes 45 min, cas négatifs 30 min, tableau et documentation 15 min, clôture 25 min) contre 5 h estimées (− 55 %) : la cause des quatre paires était déjà isolée au `L53b1` (chemins et mutations prêts), les sondes ont conclu sur les quatre cas au premier essai, et un seul ajustement de N3 (sens du tirage). Temps machine à part : tableau avant 22 min, après 23 min, contrôle complet 23 min 25, suite 6 min 07.

## Comments

- 16/12/2026, clôture : expert **APPROVED** (rapport `L53b2-expert-1.md`, scratch) ; QC **VALIDÉ** ; décision de clôture **VALIDÉ** (expert APPROVED, QC VALIDÉ). Aucune réserve. Remarque du QC appliquée avant clôture : description de N2 alignée sur le code. Points facultatifs de l'expert : A1, l'angle mort « un attribut, deux chemins sur une même grandeur » (DEC-067) n'a pas de ticket : soumis au propriétaire, aucun ticket créé sans lui ; A2, N4 dépend de l'absence de joueur dans les cadres au-dessus de `Bloc.update` (non repris). À surveiller : durée du contrôle complet (23 min 25 pour 26), taux de sondes inconcluantes (0,5 %) relu à chaque porte.
