# L98: Bloc : joueurs décrochés de leur place et bascule à la perte

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : « 11 agents plutôt qu'une équipe organisée » ; des joueurs loin de l'action restent figés dans leur rôle, la bascule à la perte ou à la récupération est disparate.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- Le bloc collectif existe (`bloc.py`, tickets `v2-collectif/04`, `05`, `v2-realisme/09e`, `09j`, `10e`) : centre qui suit le ballon (50 % en longueur, 30 % en largeur), forme 32 x 40 m sans ballon et 42 x 46 m avec, écarts entre lignes bornés, coulissement côté ballon, place propre à chaque rôle, Positioning et Teamwork. Mesure du `L43b` (100 matchs, PC) : 33,1 x 39,0 m sans ballon, 35,1 x 44,6 m avec (réel 31-46 x 35-48 m). La proposition « centroïde d'équipe et compacité » est donc déjà en place : elle n'est pas refaite.
- Ce qui reste plausible : la moyenne est juste, mais des joueurs quittent leur place du bloc pour un rôle du cerveau (presseur, marquage, chasseur, appel, garde derrière le ballon) et n'y reviennent qu'au-delà de l'écart toléré par Teamwork (jusqu'à 9 m) ; à la perte, chacun bascule à son propre délai de perception, sans signal commun. Mesure du `L43b` : 84 % de pertes avec 4 joueurs ou plus derrière le ballon 1 s après.
- Fond des propositions L98 (centroïde), L105 (bascule homogène) et L106 (validation géométrique) du document d'analyse : d'abord fusionnées ici ; le 09/12/2026, le propriétaire a sorti la bascule homogène au `L105` et la validation géométrique au `L107` (l'identifiant `L106` sert à la validation des face-à-face). Le `L107` rejoint aussi le `L54`.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : par poste et par situation (possession installée, transition, défense placée), distance de chaque joueur à sa place du bloc, part du temps à plus de 8 m et à plus de 15 m, rôle du cerveau tenu pendant ce temps ; joueurs « figés » (moins de 1 m/s pendant 3 s ou plus alors que leur place s'éloigne de plus de 5 m) ; à la perte et à la récupération, délai entre le changement de possession et le premier mouvement vers la nouvelle place, dispersion de ce délai dans l'équipe ; suivi latéral du bloc (corrélation entre le déplacement du ballon en largeur et celui du centre du bloc). Repères réels à rechercher (temps de réorganisation après la perte, suivi du centre d'équipe).
   **Paramètres du bloc vérifiés par le même diagnostic** (revue du propriétaire du 09/12/2026, les cinq cibles de sa description « centroïde, compacité, coulissement », déjà en place dans `bloc.py`, sont contrôlées plutôt que refaites ; lecture de Claude des « 5 cibles », à corriger par le propriétaire si besoin) :
   1. centre du bloc (centroïde) : suivi du ballon en longueur et en largeur, retard et lissage ;
   2. ligne de référence liée au ballon (hauteur de la ligne selon la position du ballon) ;
   3. compacité : longueur, largeur, écart entre lignes, écart minimal dans une ligne, en défense et en possession ;
   4. coulissement latéral au renversement (corrélation entre le déplacement du ballon en largeur et celui du bloc ; défenseurs et attaquants séparés) ;
   5. pondération de la cible de chaque joueur hors du ballon entre sa place de rôle et le bloc (écart toléré par Teamwork).
   **Si le diagnostic révèle un paramètre faux, sa correction est dans le périmètre du `L98`** ; le découpage (`L98a`, `L98b`, `L98c`) se décide alors, pas avant (décision du propriétaire du 09/12/2026).
2. **Correction ciblée, proposée au propriétaire après le diagnostic** : selon la cause, par exemple le retour à la place plus tôt quand le rôle du cerveau prend fin, ou l'écart toléré du Teamwork resserré en transition défensive. Pas de nouveau modèle de bloc : les cibles restent celles de `bloc.py`. La bascule commune à la perte est sortie au `L105` (décision du propriétaire du 09/12/2026).
3. **Le style reste visible** : un ailier peut rester haut côté opposé si son rôle le demande ; un joueur à Teamwork faible reste plus souvent hors de sa place qu'un joueur à Teamwork élevé.
4. **Mesures géométriques versées au banc** (longueur, largeur, écart entre lignes, joueurs figés, délai de bascule), reprises par le `L54` pour la validation de la défense.

**Attributs :** Teamwork (revenir à sa place), Positioning (place juste), Work Rate (effort du repli), Anticipation (percevoir la perte). Rayons existants. Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L02` et `L03` (repli et resserrement à la perte, livrés), `L96` (côté faible : même famille, séries à lire ensemble), `L54` (validation de la défense), `L70` (fatigue : la bascule tardive d'un joueur épuisé viendra là).

**Bloque :** `L105`, `L107`, `L54`, `L80`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 1 h |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 45 min |
| **Total** | **3 h 45** |

Confiance : faible (la cause n'est pas connue avant le diagnostic ; si plusieurs causes, découpage en L98a, L98b). Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : distance à la place par poste et par situation, joueurs figés, délai et dispersion de la bascule ; repères réels sourcés ou « non trouvé »
- [ ] Cause et correction validées par le propriétaire avant le code
- [ ] Scène : perte du ballon au milieu, les dix joueurs de champ visent leur place du bloc sans défense dans un délai réglé par leur perception (aucun ne reste dans son rôle offensif au-delà)
- [ ] En match (100 matchs, PC) : part du temps à plus de 15 m de sa place et joueurs figés en forte baisse (seuils posés après le diagnostic) ; dimensions du bloc dans le repère réel ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

**09/12/2026, chiffres du diagnostic `L110` (100 matchs, PC) :** après une récupération adverse dans le jeu, joueurs de champ derrière le ballon 6,14 à la récupération, 5,87 à + 5 s, 6,03 à + 10 s (sur `main` avant le `L108a` : 6,22, 5,98, 6,10 ; baisse à + 5 s significative mais faible). Dans les contres qui finissent en but, la moitié des défenseurs derrière le ballon au tir sont à plus de 15 m de leur place de formation. Voir le `L105` pour la bascule.
