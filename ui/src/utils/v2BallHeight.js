// Hauteur du ballon à l'écran V2 (ticket v2-hauteur-ballon/02b1 ; constantes du ticket 02b, point 2) : le ballon est
// dessiné à sa vraie hauteur `z` (bas du ballon, m, lue dans la trace) et grossit en montant ; son ombre reste au sol,
// nette, et un trait fin les relie (`format-court/03d`, D-165 : l'ombre pâlissait en montant, on ne voyait plus la hauteur). Fonctions pures, testées par `node --test` (v2BallHeight.test.js). Habillage seulement.

export const BALL_R = 0.5; // ballon au sol (m ; 0,4 avant le ticket v2-ecran-match/07, validé par le propriétaire le 18/11/2026)
const GROWTH_PER_M = 0.1; // rayon du ballon : + 10 % par mètre de hauteur…
const GROWTH_MAX = 0.8; // … jusqu'à + 80 % (8 m et au-delà)
const SHADOW_SHRINK_PER_M = 0.02; // rayon de l'ombre : − 2 % par mètre…
const SHADOW_MIN = 0.8; // … jusqu'à 80 % du ballon au sol (10 m et au-delà)
const SHADOW_OPACITY = 0.45;
export const STEM_FROM_M = 1.8; // trait entre l'ombre et le ballon : au-dessus d'une tête de joueur seulement…
const STEM_OPACITY = 0.35;
const STEM_FADE_M = 1; // … apparu en un mètre

const height = (z) => Math.max(0, Number.isFinite(z) ? z : 0);

// Rayon dessiné du ballon à la hauteur `z`.
export function ballRadius(z) {
  return BALL_R * (1 + Math.min(GROWTH_MAX, GROWTH_PER_M * height(z)));
}

// Ombre du ballon à la hauteur `z` : rayon (m) et opacité ; `null` au sol (le ballon couvre sa propre ombre).
export function ballShadow(z) {
  const h = height(z);
  if (h <= 0) return null;
  return {
    r: BALL_R * Math.max(SHADOW_MIN, 1 - SHADOW_SHRINK_PER_M * h),
    opacity: SHADOW_OPACITY,
  };
}

// Opacité du trait vertical entre l'ombre et le ballon à la hauteur `z` ; 0 pour un ballon bas.
export function ballStem(z) {
  return STEM_OPACITY * Math.min(1, Math.max(0, (height(z) - STEM_FROM_M) / STEM_FADE_M));
}
