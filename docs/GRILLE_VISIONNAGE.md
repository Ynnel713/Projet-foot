# Grille de visionnage (VIS-01)

Créé le 17/12/2026 (DEC-093), lot `methode/VIS-01` (5 h : 1 h de grille, 4 h de synthèse et de suivi ; le temps de visionnage du propriétaire est hors budget du projet), section « Outillage et méthode ».

**Pourquoi :** deux visionnages (08/12 et 09/12/2026) ont produit dix tickets urgents et un arbre de cinq sous-lots (`L100`) sur un diagnostic unique. La grille rend le visionnage reproductible : un visionnage produit un ticket, pas un arbre.

## Cadence

Un match complet par vingt lots livrés, aux créneaux VIS-02 à VIS-07 :

| Créneau | Moment |
|---|---|
| VIS-02 | porte 1 verte (`L142`) |
| VIS-03 | porte 2 (`L54`) |
| VIS-04 | porte 3 (`L106`) |
| VIS-05 | porte 4 (`L144`) |
| VIS-06 | porte 5 (`L124`) |
| VIS-07 | fin de la calibration (`L82`) — **porte dure** (DEC-110) : deux matchs complets sur le moteur calibré, grille signée par le propriétaire ; sans elle, la calibration n'est pas déclarée verte |

Le match visionné est tiré sur la révision de la porte, graine notée dans le ticket du créneau (indice et rejeu : section « Mode opératoire »).

Les tickets nés des visionnages VIS-02 à VIS-07 sont pris sur la réserve « correctifs post-VIS-xx » (lot `methode/RESERVE-VIS`, 25 h non allouées, activables seulement sur GO du propriétaire, DEC-111).

## Mode opératoire (VIS-01, 18/12/2026)

Le match visionné doit être **rejouable et mesurable** : ce que le propriétaire voit à l'écran est le match que Claude mesure ensuite, au tick près. Aucun code nouveau : l'outil d'enregistrement et le rejeu existent (`scripts/record_v2_trace.py`, ticket `v2-ecran-match/00`).

1. **Choix du match (Claude, au créneau)** : indice `k = 700 + n` pour VIS-0n (VIS-02 : 702 ; VIS-07, deuxième match : 717) ; graine `AUDIT_SEED + k` (20 260 923 + k) et affiche du banc (`clubs[2k mod 18]` contre `clubs[2k + 1 mod 18]`, Ligue 1). C'est le match d'indice `k` de `scripts.bench_series` et de `scripts.scenarios` (contrôle du 18/12/2026 : indice 1 enregistré par cet outil, Angers 1-0 Troyes, même score que le banc). Indices hors de la réserve de validation et des séries de référence en cours (graines 0 à 199 des portes) ; d'autres séries passées ont pu les jouer, sans conséquence pour un visionnage, sur lequel rien n'est réglé.
2. **Enregistrement (Claude)** : `.venv\Scripts\python.exe -m scripts.record_v2_trace vis-0n "<domicile>" "<extérieur>" <graine>` sur la révision de la porte (environ 2 min ; fichier `ui/src/dev/fixtures/vis-0n.json`, hors git ; à VIS-07, deux fichiers : `vis-07a` pour l'indice 707, `vis-07b` pour l'indice 717). Révision, indice, graine et affiche notés dans le ticket du créneau.
3. **Visionnage (propriétaire)** : `simulafoot.bat`, puis l'adresse `http://localhost:5173/v2?fixture=vis-0n` ; `&t=<minute>` ouvre à une minute, `&speed=<x>` règle la vitesse, `&paused=1` démarre en pause. Une ligne par item du modèle de compte rendu, avec la minute.
4. **Mesure (Claude, après)** : chaque item `jaune` ou `rouge` est relu dans la trace du même match (minute, joueurs, événements), puis confronté aux repères ci-dessous avant de créer un ticket.

## Repères déjà mesurés, par item

Ce que les mesures disent déjà, à confronter à l'œil.

**Rouge couvert par une dette (DEC-120)** : un rouge ne crée pas de ticket s'il est couvert par une dette **ouverte** dont le lot porteur passe **après le créneau, n'est pas encore exécuté et passe avant `L80`**, ou par un ticket déjà prévu au tableau ; une dette portée par le visionnage lui-même (« premier VIS-xx ») ou par la porte du créneau **ne couvre pas** (réserve A1 de l'expert, acceptée par le propriétaire le 18/12/2026). Un rouge couvert confirme la dette (mention « Vu au VIS-0n (minute) : … » ajoutée à la fin de sa cellule « Mesure actuelle » dans le registre de `docs/DETTES.md`), et le ticket naît au lot porteur (juste-à-temps, DEC-108). Une dette « renvoyée post-cal » ou « acceptée » **ne couvre pas** : le rouge compte dans les deux tickets du visionnage, comme un rouge sans dette. Le numéro de la dette est noté dans la ligne rouge du compte rendu, couvrante ou non.

| Item | Repères | Dettes |
|---|---|---|
| a Forme d'équipe et pressing | coulissement en retard, sauts de ligne à la passe, centraux figés, ligne qui monte pendant la passe ; pressing de toute l'équipe au même instant, perception omnisciente des rôles | D-09 à D-13, D-20, D-22 à D-24 |
| b Premières touches et contrôle | First Touch : très visible à l'extrême, non concluant entre 60 et 85 (ATT-01b) | D-28 |
| c Transitions | qui revient derrière le ballon : non mesuré (S8) ; contre-pressing instantané | D-22, D-32 |
| d Centres et corners | trop peu de centres (4,2 par équipe contre 12 à 15, build staging, 100 matchs) et de corners (3,9 par match contre 9 à 10) ; centre en retrait non mesuré (S6) | D-03, D-04, D-32 |
| e Coups francs et coups de pied arrêtés | corners non travaillés avant `L60`, `L61` ; corner à la 90e non mesuré (S5) | D-04, D-32 |
| f Gestion du score en fin de match | l'équipe qui mène ne recule pas, elle reste plus haute qu'à égalité ; l'équipe menée ne presse pas plus, son gardien ne monte pas (SCE-01, 60 matchs) | D-29, D-31 |
| g Gardien | relance sous pressing non mesurée (S7) ; face-à-face | D-14, D-32 |
| h Actions individuelles | Tackling visible entre 60 et 85 ; Dribbling et Flair sans effet établi ; tir à vitesse fixe 30 m/s | D-18, D-27 |
| i Cohérence des attributs | visibles entre 60 et 85 : Aggression, Tackling, Decisions ; effet faible : Anticipation, Passing ; non concluants : First Touch, Long Shots ; Vision dans le mauvais sens ; 18 non mesurés (`docs/ATTRIBUTS_VISIBLES.md`, tableau 3) | D-25 à D-28 |
| Volumes (témoins, jamais item) | 6,0 buts par match (build staging, 100 matchs), 17,7 tirs par équipe : un match riche en buts est le niveau actuel du moteur, pas un rouge | D-01, D-02, D-33 |

## Suivi des créneaux

Mis à jour par Claude à chaque créneau (synthèse de VIS-01). La réserve « correctifs post-VIS-xx » (`methode/RESERVE-VIS`, 25 h, DEC-111) ne se consomme que sur GO du propriétaire.

| Créneau | Porte | Statut | Révision | Indice, graine, affiche | Rouges (dont couverts par une dette) | Tickets créés | Réserve consommée |
|---|---|---|---|---|---|---|---|
| VIS-02 | `L142` | en attente de la porte | | 702 | | | |
| VIS-03 | `L54` | en attente | | 703 | | | |
| VIS-04 | `L106` | en attente | | 704 | | | |
| VIS-05 | `L144` | en attente | | 705 | | | |
| VIS-06 | `L124` | en attente | | 706 | | | |
| VIS-07 | `L82` (porte dure) | en attente | | 707 et 717 | | | |

## Séquencement

Ouverture (0 à 15 min), milieu (15 à 75 min), fin (75 à 90 min et temps additionnel).

## À regarder, dans l'ordre

| | Item | Exemples de questions |
|---|---|---|
| a | Forme d'équipe et pressing | le bloc coulisse-t-il d'un seul tenant ? la ligne tient-elle ? qui couvre ? |
| b | Premières touches et contrôle | les contrôles ratés ont-ils une cause visible ? |
| c | Transitions | à la perte, qui revient ? à la récupération, qui part ? |
| d | Centres et corners | volume, variété, attaque de la surface |
| e | Coups francs et coups de pied arrêtés | placement, exécution |
| f | Gestion du score en fin de match | l'équipe qui mène gère-t-elle ? l'équipe menée pousse-t-elle ? (renvoi `SCE-01`) |
| g | Gardien | placement, sorties, relance |
| h | Actions individuelles | dribbles, duels, têtes |
| i | Cohérence des attributs | les meilleurs joueurs se voient-ils ? (renvoi `ATT-01`, `docs/ATTRIBUTS_VISIBLES.md`) |

## Échelle

Pour chaque item : `vert` (comme le réel), `jaune` (à revoir), `rouge` (faux). Une ligne par item, avec la minute et ce qui a été vu ; pas d'impression générale.

## Sortie obligatoire

- Au plus **deux tickets** par visionnage, un par item rouge retenu, chacun avec une hypothèse et la mesure attendue ; un rouge couvert par une dette ouverte portée avant `L80` (ou par un ticket déjà prévu) n'en crée pas (DEC-120).
- Pas d'arbre, pas de sous-lot, pas de diagnostic conditionnel créé au visionnage ; un rouge au-delà des deux premiers est noté au créneau suivant.
- Les tickets créés entrent dans leur phase selon la règle 2 du `L136`.

## Modèle de compte rendu (dans le ticket du créneau)

| Item | Minute | Vu | Couleur | Dette (couvrante : oui / non) | Ticket |
|---|---|---|---|---|---|
| a | | | | | |
| … | | | | | |
