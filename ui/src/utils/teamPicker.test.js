// Rangement et navigation de la modale de choix d'équipe (ticket ecran-avant-match/E07) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { groupTeams, nextTile } from "./teamPicker.js";

const team = (kind, name, group, subgroup = group) => ({ kind, name, group, subgroup });
const TEAMS = [
  team("club", "Arsenal", "Angleterre", "Premier League"),
  team("club", "Chelsea", "Angleterre", "Premier League"),
  team("club", "Leeds", "Angleterre", "Championship"),
  team("club", "Lens", "France", "Ligue 1"),
  team("nation", "France", "Europe", "UEFA"),
];

test("groupes et sections dans l'ordre du catalogue, un seul type, chaque équipe une seule fois", () => {
  const groups = groupTeams(TEAMS, "club");
  assert.deepEqual(groups.map((g) => g.name), ["Angleterre", "France"]);
  assert.deepEqual(groups[0].sections.map((s) => [s.name, s.teams.length]), [["Premier League", 2], ["Championship", 1]]);
  const names = groups.flatMap((g) => g.sections.flatMap((s) => s.teams.map((t) => t.name)));
  assert.deepEqual(names, ["Arsenal", "Chelsea", "Leeds", "Lens"]);
  assert.deepEqual(groupTeams(TEAMS, "nation").map((g) => g.name), ["Europe"]);
  assert.deepEqual(groupTeams(null, "club"), []);
});

test("gauche, droite, Origine et Fin : jamais hors de la grille", () => {
  assert.equal(nextTile("ArrowRight", 0, 4, [6]), 1);
  assert.equal(nextTile("ArrowRight", 5, 4, [6]), 5);
  assert.equal(nextTile("ArrowLeft", 0, 4, [6]), 0);
  assert.equal(nextTile("Home", 4, 4, [6]), 0);
  assert.equal(nextTile("End", 1, 4, [6]), 5);
  assert.equal(nextTile("a", 1, 4, [6]), null);
});

test("haut et bas selon le nombre de colonnes ; ligne plus courte : sa dernière tuile", () => {
  assert.equal(nextTile("ArrowDown", 1, 4, [10]), 5);
  assert.equal(nextTile("ArrowDown", 1, 3, [10]), 4);
  assert.equal(nextTile("ArrowDown", 7, 4, [10]), 9);
  assert.equal(nextTile("ArrowDown", 9, 4, [10]), 9);
  assert.equal(nextTile("ArrowUp", 5, 4, [10]), 1);
  assert.equal(nextTile("ArrowUp", 2, 4, [10]), 2);
});

test("passage d'une section à l'autre : la colonne est gardée", () => {
  // 6 tuiles puis 5, 4 colonnes : lignes 0-3, 4-5, 6-9, 10
  assert.equal(nextTile("ArrowDown", 5, 4, [6, 5]), 7);
  assert.equal(nextTile("ArrowUp", 7, 4, [6, 5]), 5);
  assert.equal(nextTile("ArrowUp", 9, 4, [6, 5]), 5);
  assert.equal(nextTile("ArrowDown", 8, 4, [6, 5]), 10);
});
