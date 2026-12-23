# L54a: Porte 2 : défense (mesure seule)

**Status:** porte jouée le 23/12/2026, **arrêtée : 2 rouges confirmés** (cause principale commune, DEC-254) ; à rejouer après le `L195`

**Origine :** découpage du `L54` au lancement (DEC-253, avis de Fred, niveau 3 ; propriétaire le 23/12/2026 : « Trois, phase 3 après les trois (Recommandé) »). Phase 2 ; ouvre la phase 3 avec `L54b` et `L54c`.

**En quoi il consiste :** rien ne change dans le jeu. Cent matchs du moteur actuel sont comparés à la porte 1 : bloc, dernière ligne, pressing, courses, hors-jeu ; puis buts, tirs et face-à-face (règle 4 du `L136`) ; puis les dettes et les décisions en attente de la défense.

**Hypothèse actionnable (DEC-108) :** sans objet pour une porte : le contrat (`docs/agents/portes.md`, section « Porte 2 ») fixe avant la série les métriques, les seuils et la suite (verte, alerte rejouée, rouge, diagnostic).

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** contrat écrit et validé par le propriétaire avant la série ; rouge confirmé, critère de D-41 ou témoin manqué : arrêt, retour au propriétaire, aucun correctif ici.

**Blocked by :** `L195` (23/12/2026) ; tous les lots de la phase 2 (`L54`) ; `L164c` rangé en phase 3 par dérogation (DEC-253). **Bloque :** fusion dans `main` des lots systémiques de la phase 2, `L54b`, `L54c`, phase 3.

## Estimation

| Poste | Durée |
|---|---|
| Contrat, avis de Fred, cadrage | 35 min |
| Outillage (table « 2 », témoins, sonde d'alignement, deux sondes réparées) et tests | 35 min |
| Lecture, rejeux, séance de décisions | 45 min |
| Documentation et clôture | 45 min |
| **Total (travail effectif)** | **2 h 40** |

Confiance : moyenne. Temps machine, à part : environ 2 h 30 (neuf séries de 100 matchs, contrôle 99 contre 11, suite), rejeux en plus.

## Acceptance criteria

- [x] Contrat écrit dans `docs/agents/portes.md` et validé par le propriétaire avant toute série
- [x] Contrôle des outils : graines 0 à 4 du moteur `236986c`, 0 écart sur les clés du contrat
- [x] (moteur `256fb3e7`) Tableau des 28 lignes ; toute alerte ou tout rouge rejoué sur les graines 100 à 199
- [x] (moteur `256fb3e7`) Règle 4 lue sur 200 graines, témoin par témoin
- [x] (moteur `256fb3e7`) K1, D-49, D-50 et D-41 lues selon le contrat ; contrôle « attribut 99 contre 11 » complet
- [ ] Décisions de niveau 3 soumises au propriétaire, réponses citées ; dettes mises à jour
- [ ] Suite complète passée, compte comparé à l'attendu ; durée réelle relevée

## Lancement et résultat (23/12/2026)

Contrat validé par le propriétaire à 18 h 47 (« Valider le contrat (Recommandé) »), première série à 18 h 50. Candidat `256fb3e7`, référence `236986c` (exceptions au contrat). PC, 18 processus, code figé.

| Étape | Résultat |
|---|---|
| Contrôle des outils (graines 0 à 4 de `236986c`, scripts du candidat, `L54a-controle-g0-4.log`) | 0 écart sur 3 840 clés communes : références gardées |
| Sonde d'alignement | 10 cas sur 10 refaits par calcul depuis les positions affichées (`L54a-cas-alignement.log`) ; empreintes égales à la sonde de ligne 100 sur 100 (candidat) et à la porte 1 100 sur 100 (référence) |
| Tableau, graines 0 à 99 (`L54a-porte-2.log`) | 25 verts ; 2 rouges : 2 allers-retours de rôle en 2 s, défense en replacement, 2,554 → 3,218 par minute (+ 26,0 %), 6 coulissement sur 5 s 0,2711 → 0,2554 (− 5,8 %) ; 1 alerte : 14 hors-jeu 4,66 → 4,08 (− 12,4 %) |
| Rejeu du hors-jeu, graines 100 à 199 (`L54a-rejeu-hors-jeu.log`) | non confirmé (4,54 → 4,24, p = 0,315) ; dans la garde de 3 à 5 |
| Règle 4, 200 graines (`L54a-temoins.log`) | tenue : tirs par équipe − 10,4 % [− 2,49 ; − 1,36 tir], tirs en face-à-face − 21,5 %, face-à-face du gardien − 17,0 % (baisses démontrées), buts − 0,39 [− 0,83 ; + 0,05] (écart moyen sous 0) |
| K1, passes au sol (`L54a-k1-100.log`, `L54a-k1-g100-199.log`) | **non tenue**, dans le même sens sur les deux séries : 7 tranches hors intervalle, chance évaluée 0,862 contre 0,896 de passes non perdues, écart − 3,42 points (0 à 99 et 100 à 199) ; décision du propriétaire avec D-50 |
| K1, attribution sur relevés existants (`L54a-k1-attribution-L164a.log`, `-L164b.log`) | − 0,03 point et 1 tranche avant le `L164b`, − 3,28 points et 7 tranches après : la table, ajustée sur des défenseurs qui lisaient trop de passes, n'a pas été relue quand les lecteurs ont baissé de 44,7 % ; écart non signalé à la clôture du `L164b` |
| D-50 (`L54a-l99-pivots-100.log`, `-g100-199.log`) | la surestimation à travers deux adversaires ou plus a disparu et s'est inversée : pivot − 5,9 points [− 9,1 ; − 2,5], puis − 4,3 [− 7,0 ; − 1,6] (base du `L99` : + 4,1) |
| Contrôles de la sonde `L99` (`L54a-l99-valider-*.log`) | témoin de décroissance tenu ; reproduction de la part lue et contrôle positif **en échec** : `_eligible` recopie la règle de lecture d'avant le `L164b` ; seul le maillon E en dépend, il n'est pas lu ici ; K1 et D-50 ne lisent que la chance du code et l'issue |
| D-49 (`L54a-grappes.log`, contre `L23c-sonde-100.json`) | (ii) pressing attribué **baisse** : 3,82 → 3,25 pas-joueurs pour 100 pas en jeu, − 14,8 % [− 0,65 ; − 0,48] ; temps en grappe 7,95 → 6,59 % (réel 0,56 à 1,30 %) ; description au candidat : presser 52,1 %, couverture 33,9 %, couvrir 14,0 % |
| Rejeu des deux rouges, graines 100 à 199, sondes jouées sur les deux moteurs (`L54a-rejeu-rouges.log`) | **confirmés** : ligne 2, 2,545 → 3,161 (+ 24,2 %) ; ligne 6, 0,2700 → 0,2550 (− 5,6 %) ; 200 graines : + 25,1 % [+ 23,5 ; + 26,7] et − 5,7 % [− 6,2 ; − 5,1] |
| Attribution, 36 matchs (graines 100 à 135), moteurs successifs (`L54a-attribution.log`) | ligne 2 : `L164b` + 20,6 % [+ 17,4 ; + 23,9], `L188` + 2,3 % (non significatif), suite nulle ; ligne 6 : `L164b` − 1,8 % [− 2,9 ; − 0,7], `L188` − 3,7 % [− 5,1 ; − 2,4], suite nulle |
| Description de la ligne 2 (mêmes 36 matchs) | la hausse suit surtout le début et la fin des passes adverses (« ballon : passe » 680 → 1 109 par match au `L164b`), avec 45 % de lecteurs de passe en moins ; arrêts en replacement + 1,9 %, sauts de cible de plus de 10 m/s en replacement + 0,2 % |
| Batterie (`L54a-batterie-porte1.log`, `L54a-batterie-L191.log`) | contre la porte 1 : 3 alertes déjà connues (pressings récupérateurs − 19,3 %, courses rapides − 9,5 %, hors-jeu − 12,4 %, non confirmé au rejeu) ; contre le `L191` : 0 alerte, tirs par équipe − 1,2 %, buts + 1,3 %, duels aériens + 2,5 % [− 5,3 ; + 10,3] (réserve A2 du `L55c` ; intervalle lu sans journal conservé, à tracer au rejeu) |
| Suite complète (`L54a-suite.txt`, `-n 16`, 6 min 40) | 4 707 passés, 5 ignorés (PC), compte attendu |
| Contrôle complet « attribut 99 contre 11 » (`L54a-attribut-99-11.txt`, 20 min 48) | **1 échoué, 1 passé** : Anticipation + Pace, un cas sur 32 graines (graine de scène 24, instant 14, latéral droit, « se replacer », cible). Diagnostic (`L54a-99-11-cas.log`) : deux règles existantes qui se rencontrent, pas deux calculs du même effet : Pace par la hauteur de ligne (défenseur le plus lent ; le Pace de ses partenaires déplace sa place autant que le sien, 3,08 m), Anticipation par la couverture de la profondeur (`10c`, recul de 3,00 m exactement ; Positioning agit aussi). Paire absente de la table « Paires déclarées » : décision du propriétaire (DEC-030) |

**Essai M1 (avis de Fred, niveau 1, seuils écrits avant l'essai, 23/12/2026) :** l'hypothèse « va-et-vient ancien démasqué » est contredite par les relevés (suivis repris après 0,1 s : 90 par match à la référence, 363 au `L164b`, 368 au candidat ; repris après plus de 0,3 s : inchangés). Mécanisme supposé : `anticipation.meeting_point`, changé par le `L164b`, exige que le centre du joueur atteigne le ballon sur une grille de 0,1 s ; près de la réception, le point visé peut sauter plus loin, et l'organisation de la défense, construite sur ce point, avec lui. Essai : copie hors dépôt du candidat, seul `meeting_point` remis à sa loi d'avant le `L164b`, graines 100 à 135, sondes de la trace et du suivi. Ligne 2 : référence 2,552, candidat 3,138 ; **≤ 2,68 : défaut confirmé ; ≥ 2,95 : hypothèse du va-et-vient ancien gardée ; entre les deux : causes mêlées, propriétaire.** Ligne 6 lue en même temps (0,2701 ; 0,2541). Essai de cause seulement : ce n'est pas un correctif.

**Résultat de M1 (`L54a-m0-scene.log`, `L54a-m1-lecture.log`) : défaut confirmé.** Scène : receveur arrêté, ballon à 1,5 m, le point visé saute de 5,6 m plus loin avec la loi du `L164b`, pas avec l'ancienne. Ligne 2 : référence 2,552, candidat 3,138, essai 2,512 (− 1,6 % [− 4,2 ; + 1,1] contre la référence) ; suivis repris après 0,1 s : 90, 368, 91 par match. Ligne 6 : 0,2701, 0,2541, 0,2665 (− 1,3 % [− 2,4 ; − 0,3]) : les deux rouges viennent pour l'essentiel de `anticipation.meeting_point`. L'essai n'est pas un correctif : il remettrait la vitesse de pointe sans élan ni montée en vitesse.

**Après la déclaration de la paire (DEC-255), même moteur, PC :** suite complète 4 708 passés, 5 ignorés (`L54a-suite-2.txt`, `-n 16`, 6 min 31 ; un cas de test paramétré de plus) ; contrôle « attribut 99 contre 11 » complet **2 passés** (`L54a-attribut-99-11-2.txt`, 20 min 34) ; scène dédiée `_depth_cover_in_a_slow_line` : scène construite après le cas ; cumul confirmé sur 16 graines de scène sur 40 (`L54a-scene-paire.log`), graine 1 retenue, existence seulement, échoue sous mutation de l'un ou l'autre attribut. Copies de travail des séries supprimées ; le seul changement de moteur essayé (M1) est gardé en `L54a-m1-essai.patch`, à ne pas appliquer.

**Relectures demandées en revue (`L54a-empreintes-puissance.log`, aucune série) :** sonde du risque de passe, empreintes identiques aux séries existantes sur 200 matchs sur 200 (graines 0 à 99 : `L54a-cand-alignement-100`, `L57c-sonde-100` ; 100 à 199 : `L57b-apres-sonde-g100-199`), K1 et D-50 sont donc lues sur le jeu du candidat ; hors-jeu sur les 200 graines réunies, 4,60 → 4,16, − 9,6 % [− 18,1 ; − 1,1], p = 0,028 : la règle du rejeu ne le confirme pas (− 6,6 %, p = 0,315), mais une baisse est probable ; écart détectable par ligne : 4,5 % ou moins, sauf les lignes 5, 11, 12 et 14 (détail dans `docs/agents/portes.md`).

**Durée** (estimée sur l'horloge, ticket non clos) : environ 3 h de travail effectif pour 2 h 40 prévues (+ 12 %), attribution des rouges, essai M1 et paire à déclarer non prévus ; machine environ 5 h pour 2 h 30 prévues (rejeux, attribution, second contrôle complet).

**Verdict (23/12/2026) : porte 2 rouge, arrêtée selon le contrat ; aucun correctif ici.** Propriétaire : « Créer le ticket, arrêter là » (`L195` écrit, non lancé) ; « Garder les deux (Recommandé) » (paire Anticipation + Pace déclarée, DEC-255). Tout est à rejouer sur le moteur du `L195`, références gardées ; les critères cochés le seront de nouveau à ce moment-là.

**Décisions de Fred :** essai M1 (niveau 1, appliqué) ; DEC-254 et DEC-255 (niveau 3, tranchées par le propriétaire). Avis en attente de la séance qui suivra le rejeu : K1 et D-50, recaler la table une seule fois en fin de phase 3, après `L164c` et `L187`, avant la porte 3 (à relire sur le nouveau moteur ; K1 tenue : pas de recalage) ; D-35, D-36, D-37 accepter, relire après `L187` et `L27` ; D-46 diagnostic avec `L187` ; D-47 accepter ; D-49 déjà tranché (DEC-202) ; D-56 et D-66 `L24` ; D-57, D-59, D-73, D-74 rendez-vous après `L54b` ; D-68 garder ; D-61 et D-80 un seul lot « dégagement » en phase 4 ; D-78 `L56` ; D-22 `L164c` ; D-23 accepter jusqu'après la calibration ; D-25 et D-27 `L54c`, puis phases 3 et 4 ; `CHASE_RADIUS_M` à inscrire au registre des constantes, avec D-17 ; tolérances de calcul autorisées, test d'identité obligatoire.

## Comments

**24/12/2026, enregistrement de l'état intermédiaire (`projet/porte-2-rouge`, le ticket reste ouvert) :**
- Expert, passage 1 : `APPROVED_WITH_RESERVATIONS` : A1 (cause des dettes D-82 et n° 17), A2 (puissance non déclarée), A3 (empreintes de la sonde du risque de passe), A4 à A6 (rédaction) ; toutes corrigées, aucune à accepter par le propriétaire.
- Expert, passage 2 : A1 à A6 levées, A8 (rédaction) ; passage 3 : `APPROVED`.
- Contrôle qualité : `VALIDÉ` ; trois observations non bloquantes (intervalle des duels aériens sans journal, trois chiffres descriptifs non vérifiés, part du `L188` dans la ligne 6).
