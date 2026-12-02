# Chantier « écran avant-match » (AM) — refonte du choix d'équipe de la V2

**Status:** ouvert le 01/12/2026, roadmap validée par le propriétaire le 01/12/2026.

## Objectif

Remplacer l'écran de réglage de la V2 (`ui/src/components/match/MatchSetup.jsx` : deux menus déroulants et un bouton) par
un écran « face-à-face » premium pour configurer un match amical regardé en simulation visuelle : deux cartes d'équipe
(logo, nom, formation, couleurs du club), un élément central « VS », un bouton « LANCER LE MATCH » et un bouton
« Équipes aléatoires » ; le choix d'une équipe se fait dans une modale (recherche insensible aux accents, onglets CLUBS /
SÉLECTIONS, groupes par championnat ou continent, grille de mini-cartes, tirage aléatoire dans le filtre actif).

## Exclusions (demande du propriétaire)

Ni météo, ni arbitre, ni stade, ni bilan des forces (la note `strength` de l'API n'est pas affichée), ni forme récente.
Aucun menu déroulant classique. Thème sombre, sobre, haut de gamme.

## État des lieux (code lu le 01/12/2026)

- Écran actuel : `MatchSetup.jsx` (66 lignes), monté par `ui/src/routes/V2Match.jsx`, alimenté par `GET /api/clubs`.
- Vivier jouable (`list_perso_clubs`) : 214 clubs ; Premier League 20, Championship 24, Ligue 1 18, LaLiga 20, Serie A 20,
  Bundesliga 18, Eredivisie 18, Liga Portugal 18, Jupiler Pro League 18, Autres clubs 40. 183 ont un kit connu.
- Sélections (`load_national_teams`) : 91 ; UEFA 41, CAF 20, AFC 12, CONMEBOL 9, CONCACAF 7, OFC 2. Les 91 ont un kit
  (`CLUB_KIT`, chantier `kits-maillots`). Noms préfixés d'un emoji drapeau (drapeau image via `ui/src/utils/flags.js`).
- **Le moteur V2 ne joue pas les sélections** : `_find_club` (`api/routers/v2.py`) ne cherche que dans `load_all_clubs`.
- Formation et couleurs : `GET /api/v2/lineup` (`pick_best_formation`, même choix que le moteur ; `color`, `secondary`,
  `known_kit`).
- Logos : 156 fichiers dans `ui/public/logos/clubs/` pour 214 clubs ; repli actuel sur les initiales (`ClubLogo`).
- Design system : `docs/DESIGN.md` (fond `#0b0f14`, surfaces sans ombre, bouton principal bleu `accent`, or réservé aux
  trophées) ; la demande (halo, verre dépoli, bouton non bleu) s'en écarte : décisions au ticket 00.
- Outils déjà présents : Tailwind v4 (jetons en CSS), framer-motion, lucide-react, zustand, React 19.

## Correspondance des groupes

| Onglet | Groupe affiché | Source |
|---|---|---|
| CLUBS | Angleterre | Premier League + Championship (deux sous-titres) |
| CLUBS | France | Ligue 1 |
| CLUBS | Belgique | Jupiler Pro League |
| CLUBS | Italie | Serie A |
| CLUBS | Pays-Bas | Eredivisie |
| CLUBS | Espagne | LaLiga |
| CLUBS | Portugal | Liga Portugal |
| CLUBS | Allemagne | Bundesliga |
| CLUBS | Autres clubs | Autres clubs |
| SÉLECTIONS | Europe, Amérique du Sud, Afrique, Asie, Amérique du Nord et centrale, Océanie | UEFA, CONMEBOL, CAF, AFC, CONCACAF, OFC |

## Arborescence visée

```
ui/src/components/match/setup/
  MatchSetup.jsx (assembleur)  TeamCard.jsx  VsBadge.jsx  SetupActions.jsx
  picker/TeamPickerDialog.jsx  PickerTabs.jsx  GroupRail.jsx  TeamGrid.jsx  TeamTile.jsx  SearchField.jsx
ui/src/components/common/TeamLogo.jsx
ui/src/utils/teamCatalog.js  teamSearch.js  teamTheme.js  (+ tests node --test)
ui/src/hooks/useMatchSetup.js
```

## Tickets

| # | Ticket | Bloqué par | Estimation |
|---|---|---|---|
| 00 | Choix visuels à valider (jetons) | — | 0 h 30 |
| 01 | Catalogue des équipes (API) | — | 1 h 45 |
| 02 | V2 : jouer une sélection | — | 1 h 30 (faible) |
| 02b | Un seul gardien titulaire (réserve A1 d'AM-02) | 02 | 1 h 20 |
| 03 | Fondations UI (logo, thème d'équipe, normalisation) | 00, 01 | 1 h 30 |
| 04 | Écran face-à-face (cartes + VS) | 03 | 2 h |
| 05 | Barre d'actions (Lancer, Équipes aléatoires) | 04 | 1 h 15 |
| 06 | Coquille de la modale | 03 | 1 h 30 |
| 07 | Contenu de la modale (onglets, rail, grille) | 06, 01, 02b | 2 h |
| 08 | Recherche intelligente | 07 | 1 h 15 |
| 09 | Aléatoire dans le filtre actif | 07 | 0 h 45 |
| 10 | Finitions et recette | 02 à 09 | 1 h 30 |

Total ≈ 15 h de travail effectif (confiance moyenne), hors temps machine. Le ticket « couleurs des sélections » envisagé
dans la roadmap est retiré : les 91 sélections ont déjà leur kit.

## Décisions ouvertes

- Ticket 00 : jetons visuels (bouton ivoire, halo, ombre colorée du logo, verre dépoli du VS, couleur de repli).
- Ticket 05 : « Équipes aléatoires » tire-t-il le type d'abord (deux clubs ou deux sélections, recommandé) ou mélange-t-il
  clubs et sélections ?
- Ticket 08 : table d'alias de recherche (PSG, OM, OL, Barça…).
