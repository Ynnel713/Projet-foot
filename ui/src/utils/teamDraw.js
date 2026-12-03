// Tirage « Équipes aléatoires » de l'écran avant-match (chantier ecran-avant-match, AM-05). Décision du propriétaire
// du 03/12/2026 (« Type d'abord, 50/50 ») : pile ou face entre deux clubs et deux sélections, puis deux équipes
// distinctes de ce type, jamais un club contre une sélection. `rng` : générateur dans [0, 1[, `Math.random` en vrai
// (choix d'interface, hors résultat sportif : la règle de déterminisme du moteur ne s'applique pas), injecté en test.

export const KIND_SHARE_CLUB = 0.5;

function pickIndex(length, rng) {
  return Math.min(length - 1, Math.floor(rng() * length));
}

// { home, away } : deux équipes distinctes du même type ; si un type compte moins de deux équipes, l'autre type ; null
// si le catalogue entier en compte moins de deux.
export function drawTeams(teams, rng = Math.random) {
  const preferred = rng() < KIND_SHARE_CLUB ? "club" : "nation";
  const byKind = (kind) => (teams ?? []).filter((t) => t.kind === kind);
  let pool = byKind(preferred);
  if (pool.length < 2) pool = byKind(preferred === "club" ? "nation" : "club");
  if (pool.length < 2) return null;
  const i = pickIndex(pool.length, rng);
  let j = pickIndex(pool.length - 1, rng);
  if (j >= i) j += 1; // second tirage parmi les autres : jamais deux fois la même équipe
  return { home: pool[i], away: pool[j] };
}
