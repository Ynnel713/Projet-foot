import { attributeLabel } from "./fmAttributes.js";

// Style de joueur calculé par le moteur V2 (chantier v2-styles-joueurs, ticket 03) : l'API le lit dans
// `v2engine.style_joueur` (`style`, `style_secondaire`, `style_raisons`), l'écran ne fait que l'écrire.

// « renard des surfaces » -> « Renard des surfaces » ; vide ou absent : null.
export function styleLabel(style) {
  if (!style) return null;
  return style.charAt(0).toUpperCase() + style.slice(1);
}

// Attributs qui portent le style, en français (« Taille » reste « Taille ») ; vide si aucun point fort.
export function styleReasons(raisons) {
  return (raisons ?? []).map((a) => attributeLabel(a));
}

// Texte de l'infobulle : « Pivot : Taille, Force, Jeu de tête » ; sans raison, le style seul ; sans style, null.
export function styleTooltip(style, raisons) {
  const label = styleLabel(style);
  if (!label) return null;
  const reasons = styleReasons(raisons);
  return reasons.length ? `${label} : ${reasons.join(", ")}` : label;
}
