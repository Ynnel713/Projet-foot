// Thème d'équipe de l'écran avant-match (ticket ecran-avant-match/03) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { UI_BACKGROUND, UI_CONTRAST_MIN, contrast } from "./teamColors.js";
import { TEAM_FALLBACK, teamTheme } from "./teamTheme.js";

const SAMPLE = JSON.parse(readFileSync(new URL("./teamColors.sample.json", import.meta.url), "utf-8"));

test("club sombre (PSG) : vraie couleur gardée, variante d'interface lisible à 4,5:1", () => {
  const theme = teamTheme({ color: "#293657", secondary: "#7d2537", known_kit: true });
  assert.equal(theme["--c1"], "#293657");
  assert.equal(theme["--c2"], "#7d2537");
  assert.ok(contrast("#293657", UI_BACKGROUND) < UI_CONTRAST_MIN);
  assert.ok(contrast(theme["--c1-ui"], UI_BACKGROUND) >= UI_CONTRAST_MIN);
});

test("tous les kits connus : variante d'interface à 4,5:1 au moins", () => {
  for (const kit of SAMPLE) {
    const theme = teamTheme({ ...kit, known_kit: true });
    assert.ok(contrast(theme["--c1-ui"], UI_BACKGROUND) >= UI_CONTRAST_MIN, kit.color);
  }
});

test("kit inconnu ou couleur invalide : repli neutre", () => {
  for (const team of [{ color: "#808080", secondary: "#606060", known_kit: false }, { color: "rouge", known_kit: true }, null]) {
    const theme = teamTheme(team);
    assert.equal(theme["--c1"], TEAM_FALLBACK);
    assert.equal(theme["--c2"], TEAM_FALLBACK);
    assert.ok(contrast(theme["--c1-ui"], UI_BACKGROUND) >= UI_CONTRAST_MIN);
  }
});

test("secondaire absente : la principale la remplace ; même entrée, même résultat", () => {
  const team = { color: "#C51C1C", known_kit: true };
  assert.deepEqual(teamTheme(team), { "--c1": "#c51c1c", "--c2": "#c51c1c", "--c1-ui": teamTheme(team)["--c1-ui"] });
  assert.deepEqual(teamTheme(team), teamTheme({ ...team }));
});

test("forme courte #rgb acceptée, comme dans teamColors.js", () => {
  assert.equal(teamTheme({ color: "#FFF", secondary: "#000", known_kit: true })["--c1"], "#fff");
});
