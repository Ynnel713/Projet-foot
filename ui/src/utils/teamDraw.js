// Tirages au hasard de l'écran avant-match (chantier ecran-avant-match). « Équipes aléatoires » (AM-05). Décision du propriétaire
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

// Bouton « Aléatoire » de la modale (E08) : vivier du tirage = équipes affichées, sans l'adversaire ni l'équipe actuelle.
export function drawPool(shown, current, opponent) {
  return shown.filter((t) => t.name !== current?.name && t.name !== opponent?.name);
}

// Parcours du surlignage : `count` équipes du vivier, la dernière est l'équipe tirée (chacune a la même chance). Jamais
// deux fois de suite la même tuile, sauf vivier d'une seule équipe. Vivier vide : null.
export function drawRoulette(pool, count, rng = Math.random) {
  if (!pool.length) return null;
  const steps = [pickIndex(pool.length, rng)];
  while (steps.length < count) {
    const next = steps[0];
    let i = pool.length > 1 ? pickIndex(pool.length - 1, rng) : 0;
    if (pool.length > 1 && i >= next) i += 1;
    steps.unshift(i);
  }
  return steps.map((i) => pool[i]);
}
