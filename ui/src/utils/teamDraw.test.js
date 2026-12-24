// Tirage « Équipes aléatoires » (ticket ecran-avant-match/05) et « Aléatoire » de la modale (E08) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { drawPool, drawRoulette, drawTeams } from "./teamDraw.js";

// Générateur reproductible (mulberry32) : même graine, mêmes tirages.
function seeded(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const team = (kind, i) => ({ kind, name: `${kind}-${i}`, display_name: `${kind} ${i}` });
const CATALOG = [...Array.from({ length: 214 }, (_, i) => team("club", i)), ...Array.from({ length: 91 }, (_, i) => team("nation", i))];

test("1 000 tirages : deux équipes distinctes, du même type, les deux types à peu près à parts égales", () => {
  const rng = seeded(20261203);
  const kinds = { club: 0, nation: 0 };
  const seen = new Set();
  for (let k = 0; k < 1000; k += 1) {
    const { home, away } = drawTeams(CATALOG, rng);
    assert.notEqual(home.name, away.name);
    assert.equal(home.kind, away.kind);
    kinds[home.kind] += 1;
    seen.add(home.name).add(away.name);
  }
  assert.ok(kinds.club > 0 && kinds.nation > 0);
  assert.ok(Math.abs(kinds.club - 500) < 60, `clubs : ${kinds.club}`); // 50/50 : écart-type ≈ 16 sur 1 000 tirages
  assert.ok(seen.size > 250, `équipes tirées : ${seen.size}`); // tout le catalogue est accessible
});

test("bornes du générateur : 0 et presque 1 restent dans le catalogue", () => {
  assert.deepEqual(Object.values(drawTeams(CATALOG, () => 0)).map((t) => t.name), ["club-0", "club-1"]);
  const top = drawTeams(CATALOG, () => 0.999999);
  assert.deepEqual([top.home.name, top.away.name], ["nation-90", "nation-89"]);
});

test("type trop petit : l'autre type ; catalogue trop petit : aucun tirage", () => {
  const few = [team("club", 0), team("club", 1), team("nation", 0)];
  const draw = drawTeams(few, () => 0.9); // « deux sélections » demandé, une seule disponible
  assert.deepEqual([draw.home.kind, draw.away.kind], ["club", "club"]);
  assert.equal(drawTeams([team("club", 0), team("nation", 0)], () => 0.1), null);
  assert.equal(drawTeams(null, () => 0.1), null);
});

test("1 000 tirages dans le filtre : toujours dans le vivier, jamais l'adversaire ni l'équipe actuelle", () => {
  const rng = seeded(20261224);
  const shown = CATALOG.slice(0, 20);
  const pool = drawPool(shown, shown[3], shown[7]);
  assert.equal(pool.length, 18);
  const drawn = new Map();
  for (let k = 0; k < 1000; k += 1) {
    const steps = drawRoulette(pool, 8, rng);
    assert.equal(steps.length, 8);
    for (const [i, t] of steps.entries()) {
      assert.ok(pool.includes(t));
      assert.ok(t !== shown[3] && t !== shown[7]);
      if (i > 0) assert.notEqual(t, steps[i - 1]);
    }
    const last = steps.at(-1).name;
    drawn.set(last, (drawn.get(last) ?? 0) + 1);
  }
  assert.equal(drawn.size, 18); // toutes les équipes du vivier sortent
  for (const n of drawn.values()) assert.ok(n > 25 && n < 95, `sorties : ${n}`); // attendu 56, écart-type ≈ 7
});

test("vivier d'une seule équipe : cette équipe ; vivier vide : aucun tirage", () => {
  const [a, b, c] = CATALOG;
  assert.deepEqual(new Set(drawRoulette(drawPool([a, b, c], a, b), 8)), new Set([c]));
  assert.equal(drawRoulette(drawPool([a, b], a, b), 8), null);
  assert.equal(drawPool([a, b, c], a, a).length, 2); // équipe actuelle hors du vivier affiché : rien de plus à retirer
});
