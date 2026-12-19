# L53b1: Diagnostic des quatre paires du contrôle « attribut 99 contre 11 » révélées au `L53b`

**Status:** livré (16/12/2026), validé expert + QC ; phase 1, lot `L53`, créé au `L53b` (DEC-066, option B validée par le propriétaire le 16/12/2026 : « Option B ») ; placé avant la clôture du `L53b` (exception de la règle 2 : il le bloque).

**Origine :** au `L53b`, le contrôle complet (`tests/test_attribut_99_contre_11.py::test_integration_aucun_double_comptage_sur_32_graines`, `-m integration`, graines de scène 0 à 31, 640 instants) est rouge sur quatre paires, un cas chacune, toutes sur la cible de `think` : Acceleration + Positioning (instant 110, Takumi Minamino, « se replacer ») ; Acceleration + Teamwork et Pace + Teamwork (110, Mathys Detourbet, « se démarquer ») ; Anticipation + Positioning (479, Fredrik Oppegård, « tenir sa place ») (`mesures/L53b-attribut-99-11.txt`). Les instants 110 et 479, figés avec le moteur du `L53b` et rejoués avec le code de la base `6e55164`, donnent des cibles identiques au centimètre et confirment les quatre paires : elles préexistent ; le `L53b` change seulement l'échantillon (ses scènes passent par le cap du corps). La base est verte sur son propre échantillon (`mesures/L53b-attribut-99-11-base.txt`).

**Ce que verra le spectateur :** rien (mesure seule).

**Périmètre :** mesure seule, aucun fichier de `v2engine/` ; code du `L53b` figé pendant le diagnostic. Pour chaque cas : trace des lectures sous les profils 11 et 99 (situation, chasseurs, rôles de défense, lignes de passe, couverture de la profondeur, tirages consommés par flux avant celui du joueur, erreur de placement), chemin fichier:ligne qui reproduit l'écart, cas négatif en coupant un des deux attributs dans ce seul chemin. Classement :
- (a) défaut du rejeu du test (consommation des flux, contexte mal filtré) : correction de méthode du test, sans liste blanche ;
- (b) même mécanisme voulu : ligne « Paires déclarées » avec fonction, fichier:ligne et décision datée du propriétaire ;
- (c) double comptage : ticket correctif en fin de phase 1, avant `L142`, acceptation provisoire datée limitée à `think.cible@<action>` ;
- (d) inexpliqué : retour au propriétaire.

**Classification :** mesure seule (clôture allégée). **Critère d'arrêt :** chacun des quatre cas rattaché à un chemin fichier:ligne qui reproduit l'écart, avec cas négatif ; sinon (cas inexpliqué, défaut du rejeu qui demande un changement de méthode du test, double comptage confirmé) ou au-delà de 3 h de travail : retour au propriétaire.

**Blocked by :** `L53b` (implémenté). **Bloque :** `L53b2` (méthode du test, DEC-067), puis la clôture du `L53b`.

## Estimation

Diagnostic 2 h à 3 h (instants et scripts de rejeu déjà prêts : `L53b-figer.py`, `L53b-rejouer.py`) ; clôture allégée 40 min. **Total ≈ 3 h 10**, confiance faible (chemins encore hypothétiques, avis de Fred). Temps machine à part : contrôle complet sur le `L53b` après classement (environ 23 min).

## Constat (16/12/2026, PC, moteur du `L53b`)

Scripts (mesure seule) : `mesures/L53b1-tirages.py` (suites de tirages par profil, première divergence), `mesures/L53b1-lectures.py` (lectures de l'attribut, joueur de chaque tirage, état du bloc), `mesures/L53b1-mutations.py` (cas négatifs) ; instants 110 et 479 figés par `mesures/L53b-figer.py` (rejeu sous deux moteurs : `mesures/L53b-rejouer.py`) ; relevé `mesures/L53b1-mutations.log`.

**Instant 110, Acceleration (Minamino ; Detourbet) et Pace (Detourbet) : décalage du flux « placement », pas un effet.** Chemin : la vitesse de l'attaquant entre dans son temps d'arrivée (`defense.arrival_time_s`, `defense.py:260`), lu par les compensations (`DefensiveRoles._compensate`) ; à 99, un défenseur adverse (Clément Akpa) n'est plus sollicité : son tirage d'accord (`defense.py:938`, flux défense) et le tirage de son erreur de placement (`bloc.py:855-856`, flux placement) disparaissent ; les tirages suivants du flux placement glissent d'un rang, et le joueur suivi reçoit d'autres valeurs : son erreur de placement (Minamino, `bloc.py:838-846`) ou son tirage d'appel en profondeur (Detourbet, `off_ball.py:183`). **Cas négatif** : flux placement servi joueur par joueur (chacun reçoit au profil 99 les valeurs qu'il a reçues au profil 11) : la cible revient exactement à celle du profil 11 pour Acceleration (Minamino, Detourbet) et Pace (Detourbet). Contrôles positifs : Positioning (Minamino, ampleur de l'erreur, `bloc.py:298`) et Teamwork (Detourbet, `bloc.py:354`, `teamwork_tolerance_m`) gardent leur effet sous le même service : effets propres. Les paires Acceleration + Positioning, Acceleration + Teamwork et Pace + Teamwork n'ont donc qu'une jambe réelle.

**Instant 479, Anticipation + Positioning (Oppegård, « tenir sa place ») : le contexte partagé, mal filtré.** Les deux attributs agissent par le contexte « placement sur une ligne de passe » (Positioning 0,6, Anticipation 0,4 ; `bloc.lane_read_probability`, `bloc.py:325`) : à 99, la note de contexte (30,8 -> 66,0 pour Anticipation, 30,2 -> 83,0 pour Positioning) fait passer le tirage (0,221, `bloc.py:683`) sous la chance de lecture ; la ligne de passe est lue et remplace la place ; cibles identiques au centimètre à 99 pour les deux attributs. Le test exempte une paire dont les deux attributs partagent un contexte **sauf** si l'un est lu directement pendant le rejeu ; ici Positioning est lu directement pour l'erreur de placement (`bloc.py:298`) et Anticipation pour le délai de réaction (`anticipation.py:39`), lectures qui ne déplacent pas la cible dans ce cas. **Cas négatif** : chance de lecture figée à sa valeur du profil 11 : Anticipation n'a plus d'effet ; Positioning garde un petit effet (erreur de placement, 28,976 ; 19,962 -> 28,748 ; 19,352), sans Anticipation. La paire tient au seul contexte, déclaré comme tel.

**Classement : (a) pour les quatre**, deux défauts de méthode distincts du test :
- M1 : le rejeu restaure les flux au début du pas, mais l'attribut change le nombre de tirages consommés par d'autres joueurs dans le même flux ; le joueur suivi reçoit une autre réalisation du hasard (aucun mécanisme ne relie l'attribut à sa cible) ;
- M2 : l'exemption du contexte partagé lit « lu directement quelque part pendant le rejeu » au lieu de « lu directement sur le chemin qui change la grandeur ».

Critère d'arrêt atteint (défaut du rejeu qui demande un changement de méthode du test) : retour au propriétaire. Avis de Fred (niveau 3) : correction de la méthode dans `confirmed` (tirages servis par joueur sur les 11 flux, contextes communs figés, classement confirmé / conditionnel / écarté, règle prudente, cas négatifs N1 à N4), dans un ticket à part `L53b2`, clôture normale ; flux par joueur dans le moteur écarté. **Décision du propriétaire du 16/12/2026 : « Option A »** (DEC-067). Le critère « contrôle complet vert » passe au `L53b2`.

Durée réelle : environ 1 h 45, clôture comprise, contre 3 h 10 estimées (− 45 %) : les chemins sont apparus au premier relevé des tirages et deux cas négatifs ont suffi ; les instants figés et le script de rejeu existaient déjà.

Relevés gardés (réserve A1 de l'expert) : `mesures/L53b1-tirages.log`, `mesures/L53b1-lectures.log`, `mesures/L53b1-mutations.log` (UTF-8) ; le fichier des instants figés n'est pas gardé (binaire), il se refait par `mesures/L53b-figer.py` sur le moteur du `L53b`.

## Acceptance criteria

- [x] Chaque cas rattaché à un chemin fichier:ligne, avec cas négatif
- [x] Chaque paire classée (a), (b), (c) ou (d), décision du propriétaire citée pour (b), (c), (d) et pour tout changement de méthode du test (« Option A », DEC-067)
- [ ] Contrôle complet vert sur le `L53b` après traitement : reporté au `L53b2` (DEC-067)

## Comments

- 16/12/2026, clôture allégée (mesure seule), passage 1 : expert **APPROVED** ; QC **VALIDÉ** (journal 0be6b645) ; clôture **VALIDÉ**. Améliorations facultatives de l'expert : A1 sorties des sondes à garder (fait : `L53b1-tirages.log`, `L53b1-lectures.log`) ; A2 variable `scene` inutilisée dans `L53b1-tirages.py` (laissée : script figé par l'empreinte) ; A3 relevé des mutations en encodage Windows (converti en UTF-8). Réserves du QC (mineures) : même encodage ; scripts non relus en détail. Points à surveiller au `L53b2` (expert) : attribution des tirages par les cadres d'appel ; ligne « Pace + Positioning, compenser » ; le `L53b` ne se clôt pas avant un contrôle complet vert.
