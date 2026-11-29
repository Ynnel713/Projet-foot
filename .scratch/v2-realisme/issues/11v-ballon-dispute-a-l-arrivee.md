# 11v: Ballon disputé à l'arrivée : deux joueurs qui l'atteignent ensemble, de face ou de biais

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026, éléments sur les duels et le jeu de corps, point 3 « engagement et timing, rapport de force physique et technique » et point 5 « les aimants sans contact »). **Priorité :** P1. **Catégorie :** exécution.

**Constat vérifié (24/11/2026) :** un ballon libre est touché par le premier joueur qui l'atteint (`v2-hauteur-ballon/03a`, contacts de `match`) ; seul le duel d'épaule tranche une arrivée commune, et seulement côte à côte, dans le même sens de course (`duel.shoulder_contact` : courses à moins de 45° l'une de l'autre, contact par le côté), décidé par Strength seule (`shoulder_win_probability`). Deux joueurs qui arrivent de face ou de biais sur un ballon disputé n'ont aucun duel : le premier à entrer dans son rayon prend le ballon, sans que l'élan, l'équilibre ni la détermination comptent.

**What to build:** quand deux adversaires atteignent un ballon libre dans un même court intervalle (de face ou de biais, hors du cas côte à côte du `11c`), un duel tranche : gagnant selon l'élan vers le ballon (vitesse et direction réelles, physique), l'équilibre (contact perdu récent, `12c`), le rapport de force au contact (Strength) et l'engagement (Bravery : aller au contact sans retenue) ; l'issue suit le `11w` (gain net, ballon contré, perte, faute). Le joueur vif gagne en arrivant le premier (physique : Acceleration, Agility, Anticipation qui a lancé sa course plus tôt, `11g`), sans bonus de plus ; le joueur lourd gagne au contact.

**Attributs (ADR 0002, poids à proposer) :** contexte « ballon disputé au contact » : Strength, Bravery (second contexte de Bravery après le `17b`, à déclarer au registre) ; Acceleration, Agility, Pace, Anticipation par la physique et le choix du chasseur, sans bonus ici (R1, R5). Aggression : fréquence de faute existante.

**Blocked by:** `11c`, `11g`, `12c` (livrés) ; `11w` (issues du duel).

**Bloque :** `15e` (seconds ballons disputés au sol), `42`, `v2-collectif/22a`.

**Status:** fusionné dans `11t` (29/11/2026, décision du propriétaire du 29/11/2026, `fusion-sur-main/01b`) : ne pas implémenter ; même sujet que le `11t` (audit du 26/11/2026) ; contenu utile reversé dans sa section « Ajout (fusion) ».

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Hypothèses : la détection réutilise les contacts du ballon (`_ball_contacts`) avec une fenêtre de temps ; la résolution réutilise la courbe de duel partagée. Temps machine, non compté : série de 50 matchs (environ 40 min), suite complète (environ 20 min).

## Tests

- **Scènes :** deux joueurs face à face qui arrivent sur un ballon arrêté à 0,1 s d'écart : duel, pas de prise automatique du premier ; même scène, l'un lancé et l'autre à l'arrêt : le lancé gagne plus souvent ; Strength 99 contre 11 à élan égal : le 99 gagne plus souvent ; joueur venant de perdre un contact (`12c`) : désavantagé.
- **Statistiques (50 matchs) :** duels de ballon disputé par match, répartition des issues (`11w`), part gagnée par le plus fort et par le plus rapide.

## Acceptance criteria

- [ ] Constantes produit (fenêtre d'arrivée commune, poids de l'élan) et chiffres réels (sourcés ou « non trouvé ») validés par le propriétaire avant le code
- [ ] Duel tracé (joueurs, élan, issue)
- [ ] Scènes ci-dessus ; aucun gagnant à 100 %
- [ ] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; test de rayon à jour
- [ ] Durée réelle relevée, comparée à l'estimation et expliquée si l'écart dépasse 30 % (rapport de clôture et `docs/agents/suivi-estimations.md`)
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [ ] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu de `CLAUDE.md`

## Comments
