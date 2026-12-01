# 43b: Déclenchement de l'attaque de la surface et nombre d'attaquants

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026 : « il n'y a pas beaucoup de centres pour le moment dans le moteur et j'aimerais corriger ça avant de continuer le chantier des têtes »). **Priorité :** P1. **Catégorie :** décision.

**What to build:** une règle de déclenchement lue par le cerveau (`cerveau.interpret`, rôle des coéquipiers du porteur) :
- **quand** : un coéquipier a le ballon dans la zone de centre, ou s'en approche en conduite à une distance à fixer, ou va la recevoir (passe en cours vers un receveur dans la zone) ;
- **combien** : nombre d'attaquants qui partent dans la surface (base, plus un quand l'équipe a le nombre, borne), comptés à part des appelants ordinaires (`CALLER_CAP`) ou dedans : à trancher ;
- **qui** : priorité par poste et position (attaquant axial, ailier opposé, milieu offensif le plus proche), jamais les joueurs de la garde (`43e`), jamais le porteur ni le gardien.
Rôle nouveau du cerveau (par exemple « attaque de la surface »), tracé. Les cibles précises sont au `43c` (ici : provisoire, la surface la plus proche) et les attributs au `43d` (ici : délai de départ existant, `off_ball.call_delay_s`).

**Constantes à proposer avant le code :** distance d'approche de la zone (indicatif : 15 m) ; nombre de base et borne (indicatif : 2, jusqu'à 3) ; priorité des postes ; durée de vie du déclenchement après la sortie du porteur de la zone.

**Attributs :** aucun rôle nouveau (délai d'appel existant : Off the Ball).

**Blocked by:** `43a`, `43b0`. **Bloque :** `43c`, `43d`, `43e`.

**Status:** découpé (30/11/2026) en `43b1` (règle, rôle, trace, scènes) et `43b2` (indicateurs et série), livrés par report sur la base (01/12/2026, `fusion-sur-main/05b`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : faible (interaction avec `CALLER_CAP`, `02f` tenir et `02g` appel à étudier au lancement). Temps machine, non compté : série de 50 matchs (environ 45 min), suite complète (environ 23 min).

## Acceptance criteria

- [x] Constantes validées avant le code (30/11/2026)
- [ ] Scène : ailier avec le ballon dans la zone de centre : le nombre validé d'attaquants part vers la surface ; porteur hors zone et loin : personne
- [ ] Série : coéquipiers dans la surface au moment d'un centre possible et centres par équipe relevés (avant / après), buts encaissés en transition rapportés
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; durée réelle relevée

## Comments

**Décisions du propriétaire (30/11/2026), après la mesure du `43b0`** : piste « déclenchement seul » (ni appel qui franchit la ligne au départ du centre, ni retouche de la défense `10h`) ; constantes proposées validées « telles quelles » :
- déclenchement : porteur dans la zone de centre, ou en conduite vers elle à 15 m ou moins, ou passe en cours vers un receveur dans la zone ;
- nombre : 2 attaquants de base, 3 quand l'équipe a plus d'attaquants près de la surface que l'adversaire n'a de défenseurs dans sa surface ; comptés à part des appelants ordinaires (`CALLER_CAP`) ;
- priorité : avant-centre, puis ailier opposé, puis milieu offensif le plus proche ;
- maintien : 2 s après la sortie du porteur de la zone.
Mesure par attaquant découpée en `43b0` (décision du propriétaire du 30/11/2026).

**Précisions du propriétaire (30/11/2026), après l'analyse de l'architecte** (défauts proposés, validés tels quels) :
- « attaquants près de la surface » (règle des 3) : coéquipiers de champ dans la surface ou à sa lisière (22 m ou moins de la ligne de but, dans la largeur de la surface), comparés aux adversaires de champ dans leur surface ; le nombre (2 ou 3) est fixé au déclenchement et ne varie plus ;
- « en conduite vers la zone » : la direction de conduite décidée par le porteur le rapproche de la zone (sans seuil de vitesse) ; le maintien de 2 s vaut aussi pour une approche qui n'entre pas ;
- « passe vers un receveur dans la zone » : point où il recevra le ballon ;
- priorité : avant-centre (postes BU et ATT, puis SA ; avec deux attaquants, le plus proche de la surface d'abord), puis ailier du côté opposé au ballon, puis milieu offensif (poste MOC, puis mezzala ou box to box, le plus proche de la surface) ; poste manquant : le suivant dans l'ordre, le nombre est gardé ; jamais le porteur, le receveur, le gardien ni un joueur écarté pour hors-jeu ;
- course : cible provisoire (jusqu'au `43c`) au point de la surface le plus proche, 2 m vers l'intérieur (constante validée), ramenée à la ligne du hors-jeu s'il la respecte ; intensité d'un appel ordinaire (Off the Ball), sprint conservé en contre-attaque ; déclenchement aussi sur coup franc excentré et corner joués court ;
- organisation : découpage en `43b1` puis `43b2` (estimation de l'architecte : environ 3 h au total).
