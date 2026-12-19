# L95: Passes en retrait à contre-sens

**Lot créé le 08/12/2026** (remarques du propriétaire au visionnage d'un match, classées parmi les plus urgentes). Constat à l'écran : un joueur en situation offensive intéressante, avec un surnombre devant lui, fait une longue passe en retrait sans raison, contre-productive. La passe en retrait doit rester un recyclage sous pression ou face à une impasse, pas un réflexe quand l'attaque est favorable.

**Constat chiffré déjà connu :** au `v2-collectif/L40a` (100 matchs, PC), les passes en retrait font **43 % des passes au journal**, renvoyé « à revoir au `L80` ». Au `L42a`, quand une option offensive évidente est ignorée, la passe en retrait est jouée à la place dans 22 % des cas.

**Causes probables, lues dans le code (08/12/2026), à confirmer par le diagnostic :**

- **Risque presque nul du retrait** : le receveur en retrait est rarement pressé, la passe réussit presque toujours (`keep` proche de 1 dans `_pass_option`), alors que les options vers l'avant portent un risque de perte. La valeur ne compense pas toujours le terrain rendu.
- **Suite du receveur** (`_FOLLOW_UP_SHARE = 0.4`) : le receveur en retrait, libre, voit souvent une bonne passe suivante ; sa valeur gonfle une passe qui recule. La suite peut même viser un coéquipier que le porteur aurait pu servir directement.
- **Surnombre absent de la valeur** : la valeur se lit sur une grille de danger figée (`danger.py`), sans le rapport de nombre local (attaquants contre défenseurs devant le ballon). Le mode contre-attaque n'écarte le retrait que sans gêne (`gene == 0`).
- **Erreur de perception** (Decisions, Composure) : au `L42a`, 18 % des options évidentes ignorées étaient mieux notées mais perdues à cette erreur.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : pour chaque passe en retrait, la longueur, le tiers du porteur, la pression sur lui, le rapport de nombre devant le ballon (attaquants et défenseurs dans un cône vers le but), les options vers l'avant disponibles et leur valeur, la cause qui a fait passer le retrait devant (risque, suite du receveur, erreur de perception). Part des retraits « à contre-sens » : porteur non pressé, surnombre ou égalité devant, option vers l'avant réussie au moins à `OPEN_LANE_PROBABILITY`. Repère réel de la part des passes en retrait à rechercher.
2. **Correction ciblée sur la cause dominante** (proposition au propriétaire avant le code) ; pistes : la suite du receveur ne compte pas une passe que le porteur pouvait jouer lui-même ; un surnombre devant le ballon rend le terrain rendu plus coûteux (lien avec le mode contre-attaque du ticket 11) ; le retrait long (plus de 20 m vers son but) sans pression exige un gain de suite net.
3. **Le recyclage reste juste** : sous pression, ou face à une zone saturée (3 adversaires perçus ou plus à 9 m du point visé, définition du `L42b`), le retrait reste un bon choix. Ce lot ne doit pas créer l'entonnoir que le `L43` combat.

**Attributs :** Decisions (choisir), Vision (voir le surnombre), Composure (ne pas paniquer sans pression), Teamwork (jouer pour l'équipe). Aucun nouveau rôle d'attribut ; règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L43` (renversement et passe verticale quand l'axe est saturé : l'autre moitié du même problème, à coordonner), `L41` (lignes de passe anticipées), `L80` (calibration : part des passes en retrait).

**Bloque :** `L80`.

**Status:** fusionné dans `L148` (17/12/2026, `.scratch/v2-realisme/issues/L148-prudence-du-porteur-selon-le-cout-de-la-perte.md`, DEC-085) ; statut précédent : à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 1 h |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 40** |

Confiance : faible (cause à confirmer). Si le diagnostic désigne plusieurs causes, découpage en `L95a` (diagnostic) et `L95b` (correction), comme pour le `L42`. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : part des retraits à contre-sens, cause dominante, repère réel sourcé ou « non trouvé »
- [ ] Correction et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur non pressé dans le tiers offensif, 3 attaquants contre 2 défenseurs devant lui, ailier libre : il joue vers l'avant ou conduit, pas le retrait long
- [ ] Scène : porteur pressé, axe saturé, aucune option vers l'avant sûre : le retrait reste choisi
- [ ] En match (100 matchs, PC) : retraits à contre-sens en forte baisse (seuil posé après le diagnostic) ; part totale des passes en retrait en baisse ; pertes dans les 5 s sans hausse notable ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments
