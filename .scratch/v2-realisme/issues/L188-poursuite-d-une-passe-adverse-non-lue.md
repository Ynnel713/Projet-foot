# L188: Poursuite d'une passe adverse non lue

**Status:** à faire (phase 2, ajouté en fin de phase avant la porte 2, `L54`)

**Origine :** ticket créé le 21/12/2026 par décision du propriétaire (DEC-211, `L164b`) : « A : garder, ticket (Recommandé) ». Le `L164b` met les lecteurs de la défense sur le temps d'arrivée commun ; il retire des lecteurs que l'ancienne loi rendait éligibles à tort, et révèle un défaut antérieur de la logique des rôles. Phase 2 (défense), rangé en fin de phase avant sa porte (règle 2 de l'ordre unique des phases).

**Classification :** systémique (cause : l'attribution des rôles pendant une passe adverse, lue par la défense entière) ; fusion après la porte 2 verte.

**Blocked by :** `L164b` (livré sur la branche). **Bloque :** la porte 2 (`L54`).

**Dette portée :** D-55 (`docs/DETTES.md`) ; relit les gardes n° 18 (ballons libres) et MDC (course rapide MDC), ré-acceptées à titre provisoire au `L164b` (`docs/agents/gardes-dettes.json`), contre leur référence précédente (`L142-cand-banc-100.json`).

**Ce que fera le joueur :** pendant une passe adverse en vol qui a un receveur, le joueur le plus proche du ballon qui n'a ni lecture, ni marquage, ni rôle de défense ne court plus après la passe comme après un ballon perdu ; il se comporte comme lorsque le receveur a déjà le ballon (presser, couvrir ou tenir sa place selon la défense). Un vrai ballon perdu (sans receveur) reste disputé comme aujourd'hui.

## État du moteur (lu le 21/12/2026, `L164b`)

- `cerveau.interpret` : `LECTURE` si le joueur a un point de lecture (`cerveau.py:284`) ; pendant une passe adverse en vol, le rôle de défense attribué est gardé (`:286-289`) ; sinon, quand `ball.holder is None`, le joueur de champ sans rôle le plus proche prend `BALLON_LIBRE` (`:298-301`), y compris pendant une passe adverse qui a un receveur.
- Sonde des chasseurs (`.scratch/v2-realisme/mesures/l164b_sonde_chasseurs.py`, 100 matchs, PC) : prises du rôle `BALLON_LIBRE` pendant une passe adverse en vol 392,1 par match (base `9416403c`) → 640,2 (`L164b`) ; vrais ballons libres 248,9 → 244,4.
- Effets mesurés au `L164b` (graines 0 à 99, puis rejeu 100 à 199) : ballons libres disputés + 44,0 % / + 42,5 % ; course rapide MDC - 11,1 % / - 11,7 % ; pressings suivis d'une récupération en 5 s - 17,5 % / - 17,7 % ; DC - 4,8 % / - 7,2 %.

## Conditions (avant tout code)

- **Étape 1, diagnostic** (DEC-108, issues écrites avant la série) : la poursuite explique-t-elle la baisse des pressings récupérateurs et de la course rapide MDC ? Double comptage d'Anticipation à examiner (R1, `docs/CARTE_ATTRIBUTS_V2.md` : Anticipation est déjà lue par `pass_readers`). Négatif (la poursuite n'explique pas la baisse) : retour au propriétaire avant tout code, la baisse des pressings du `L164b` est alors à diagnostiquer seule. Positif : correctif ci-dessous. Ambigu : série étendue aux graines 100 à 199.
- **Correctif à la cause** : une seule branche de rôle pour le joueur sans rôle pendant une passe adverse avec receveur, celle du receveur en possession (`cerveau.py:290-297`) ; aucun seuil, aucune exception par poste ; registre des couches mis à jour.
- Effet attendu à l'écran et indicateur qui le mesure, en une ligne (DEC-187), écrits avant la série ; sonde validée (DEC-185).

## Acceptance criteria

- [ ] Étape 1 (diagnostic) avec ses trois issues écrites avant la série
- [ ] Contrat : classification et critère d'arrêt ; critères chiffrés avant la série
- [ ] Poursuites pendant une passe adverse avec receveur au plus 5 % de 640 par match (sonde des chasseurs, 100 matchs, PC)
- [ ] Vrais ballons libres dans la bande DEC-155 contre la base
- [ ] D-21 (passes au sol frôlées par un seul adversaire, part non perdue) non dégradée (0,632 au `L164b`)
- [ ] Gardes n° 18 et MDC relues contre leur référence précédente ; batterie des 12 indicateurs ; buts, tirs et face-à-face en témoins
- [ ] Suite complète passée, compte comparé à l'attendu ; durée réelle relevée

**Critère d'arrêt (DEC-211) :** vrais ballons libres dans la bande, poursuites au plus 5 % de 640 par match, D-21 non dégradée ; échec : retour au propriétaire, sans seconde version.

## Estimation

Analyse 45 min, développement 45 min, tests 45 min, intégration et vérifications 45 min : total environ 3 h, confiance moyenne (diagnostic dont l'issue décide du correctif). Temps machine à part : sonde des chasseurs base et après (environ 15 min chacune), série de 100 matchs (environ 10 à 15 min), suite complète (environ 6 min).

## Comments
