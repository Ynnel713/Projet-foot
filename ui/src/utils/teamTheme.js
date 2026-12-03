// Thème d'une équipe sur l'écran avant-match (chantier ecran-avant-match, AM-03 ; jetons décidés au ticket 00).
// Entrée : une équipe du catalogue `/api/v2/teams` (`color`, `secondary`, `known_kit`). Sortie : les variables CSS posées
// sur la carte ou la mini-carte de l'équipe. Fonction pure : même entrée, même résultat.
import { uiColor } from "./teamColors.js";

// Repli neutre d'un club sans kit connu (gris par défaut de l'API) : jeton `--color-team-fallback` de index.css (AM-00).
export const TEAM_FALLBACK = "#5c6878";

const HEX = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i; // mêmes formes que `valid` de teamColors.js (remarque A2 d'AM-03)

// `--c1` : couleur principale du maillot ; `--c2` : secondaire (la principale si elle manque) ; `--c1-ui` : variante
// d'interface de la principale, éclaircie jusqu'à 4,5:1 sur le fond de l'écran (règle `uiColor` de teamColors.js) --
// halo, ombre du logo et textes l'utilisent, sinon un club sombre (PSG, Angers) disparaît sur le fond.
export function teamTheme(team) {
  const known = Boolean(team?.known_kit) && HEX.test(team?.color ?? "");
  const c1 = known ? team.color.toLowerCase() : TEAM_FALLBACK;
  const c2 = known && HEX.test(team?.secondary ?? "") ? team.secondary.toLowerCase() : c1;
  return { "--c1": c1, "--c2": c2, "--c1-ui": uiColor(c1) };
}
