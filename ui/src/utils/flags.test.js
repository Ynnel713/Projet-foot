// Drapeaux et noms de sélection (ticket ecran-avant-match/E08) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { flagUrl, parseFlaggedName, teamLabel } from "./flags.js";

const CATALOG = JSON.parse(readFileSync(new URL("./fixtures/team-catalog.json", import.meta.url), "utf8"));

test("chaque sélection du catalogue : un drapeau, un nom sans emoji ; chaque club : nom inchangé, pas de drapeau", () => {
  for (const team of CATALOG) {
    const { code } = parseFlaggedName(team.name);
    assert.equal(teamLabel(team.name), team.display_name);
    if (team.kind === "nation") assert.match(flagUrl(code, 160), /^https:\/\/flagcdn\.com\/w160\/[a-z]{2}(-[a-z]{3})?\.png$/, team.name);
    else assert.equal(code, null, team.name);
  }
});
