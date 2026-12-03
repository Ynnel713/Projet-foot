// Affiche d'ouverture et mémoire du dernier match (ticket ecran-avant-match/04) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { DEFAULT_AWAY, DEFAULT_HOME, LAST_MATCH_KEY, initialTeams, readLastMatch, saveLastMatch } from "./teamCatalog.js";

const team = (name) => ({ kind: "club", name, display_name: name });
const TEAMS = ["Arsenal FC", DEFAULT_HOME, "RC Lens", DEFAULT_AWAY].map(team);

function memoryStorage(initial = {}) {
  const data = { ...initial };
  return { getItem: (k) => data[k] ?? null, setItem: (k, v) => { data[k] = String(v); }, data };
}

test("dernier match repris s'il existe encore dans le catalogue", () => {
  const { home, away } = initialTeams(TEAMS, { home: "RC Lens", away: "Arsenal FC" });
  assert.deepEqual([home.name, away.name], ["RC Lens", "Arsenal FC"]);
});

test("sinon l'affiche par défaut, sinon les deux premières équipes", () => {
  const fallback = initialTeams(TEAMS, { home: "Club disparu", away: "RC Lens" });
  assert.deepEqual([fallback.home.name, fallback.away.name], [DEFAULT_HOME, DEFAULT_AWAY]);
  assert.deepEqual(initialTeams(TEAMS, null).home.name, DEFAULT_HOME);
  const other = initialTeams([team("A"), team("B")], { home: "A", away: "A" });
  assert.deepEqual([other.home.name, other.away.name], ["A", "B"]);
  assert.deepEqual(initialTeams([], null), { home: null, away: null });
});

test("mémoire : aller-retour, valeur corrompue ou stockage indisponible tolérés", () => {
  const storage = memoryStorage();
  saveLastMatch(storage, "RC Lens", DEFAULT_HOME);
  assert.deepEqual(readLastMatch(storage), { home: "RC Lens", away: DEFAULT_HOME });
  assert.equal(readLastMatch(memoryStorage({ [LAST_MATCH_KEY]: "{pas du json" })), null);
  assert.equal(readLastMatch(memoryStorage({ [LAST_MATCH_KEY]: '{"home":1}' })), null);
  const broken = { getItem: () => { throw new Error("interdit"); }, setItem: () => { throw new Error("plein"); } };
  assert.equal(readLastMatch(broken), null);
  assert.doesNotThrow(() => saveLastMatch(broken, "A", "B"));
  assert.equal(readLastMatch(undefined), null);
});
