# 05: Report de l'attaque de la surface sur centre (31a à 31e de la branche, 43a à 43e de la base)

**Créé le 01/12/2026** (décision du propriétaire : « oui » à la création du lot 05, suite prévue au chantier après le 04).

**What to build:** reporter sur la base les tickets de la branche `claude/festive-bohr-1khrhb` qui font attaquer la surface quand un centre est possible : `v2-realisme/31a` (`7425901`), `31b0` (`c0d3fae`), `31b1` (`dc10ef8`), `31b2` (`b2145f9`), `31e` (`24bf12a`), `31c` (`ea76421`), `31d` (`bfeaf7d`), dans l'ordre de la branche. Constantes de la branche reprises sans changement (validées par délégation du propriétaire le 30/11/2026 : « je valide automatiquement toutes tes recommandations et conseils d'experts », et le 01/12/2026 pour `31c` et `31d`).

**Numérotation.** À la réconciliation de la feuille de route (`01b`), le chantier `31` à `31f` de la branche a été renuméroté `43` à `43f` sur la base, où ces tickets sont encore « à faire » (les `31a` et `31b` de la base sont d'autres tickets : combinaisons). Chaque sous-ticket du lot met à jour, à sa clôture, le ticket `43x` correspondant de `.scratch/v2-realisme/issues/` (contenu et statut repris de la branche, « livré par report, `fusion-sur-main/05x` ») et crée les sous-tickets nés sur la branche (`43b0`, `43b1`, `43b2`).

| Sous-ticket | Branche | Base | Objet |
|---|---|---|---|
| `05a` | `31a`, `31b0` | `43a`, `43b0` | relevé des centres et mesure par attaquant (script seul, moteur inchangé) |
| `05b` | `31b1`, `31b2` | `43b1`, `43b2` | règle de déclenchement, rôle « attaque de la surface », indicateurs, série |
| `05c` | `31e` | `43e` | garde derrière le ballon pendant l'attaque de la surface |
| `05d` | `31c` | `43c` | cibles de course dans la surface |
| `05e` | `31d` | `43d` | appels dans la surface nourris par les attributs |

**Hors du lot :** `31f` / `43f` (validation en match, « à faire » sur la branche aussi) et `31g` (valeur du centre pour les coureurs qui arrivent, gelé jusqu'à la fin de la fusion, `CLAUDE.md`) restent à faire après la fusion.

**Blocked by:** 04 (livré : `04a1` à `04c`).

**Bloque :** lot 06 (rattraper `main`), puis la fusion finale dans `main` sur demande du propriétaire.

**Estimation** (01/12/2026, essai d'application du code de chaque ticket sur la base `265c756` : `31a`, `31b0`, `31b2` s'appliquent sans conflit ; `31b1` en conflit dans `ball_state`, `cerveau`, `match`, `trace` et un test ; `31e` dans `ball_state`, `cerveau`, `match` ; `31c` dans `cerveau` ; `31d` dans `ball_state`, `cerveau`) : somme des sous-tickets, environ 8 h de travail effectif ; confiance moyenne. Temps machine à part (PC) : un relevé de 10 matchs, quatre séries de 50 matchs (environ 10 à 17 min chacune), un déterminisme et une suite complète par sous-ticket.

**Status:** livré (01/12/2026) : `05a` à `05e` livrés, validés expert + QC

## Acceptance criteria

- [x] Sous-tickets livrés, validés expert + QC (`05a` à `05e`, 01/12/2026)
- [x] Séries de 50 matchs par sous-ticket qui change le jeu (PC ; `docs/INDICATEURS_V2.md` § 90 à 94), comparées aux séries livrées sur la branche (§ 82 à § 87 de `docs/INDICATEURS_V2.md` sur la branche ; sur la base, ces numéros sont déjà pris par les § 82 à § 89 du chantier : nouveaux paragraphes à partir du § 90)
- [x] Tickets `43*` de la base mis à jour (`43a`, `43b`, `43b0` à `43b2`, `43c`, `43d`, `43e` ; `43g` repris, à faire)

## Comments
