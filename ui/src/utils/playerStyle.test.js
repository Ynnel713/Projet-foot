import test from "node:test";
import assert from "node:assert/strict";
import { styleLabel, styleReasons, styleTooltip } from "./playerStyle.js";

test("étiquette : majuscule initiale, rien sans style", () => {
  assert.equal(styleLabel("renard des surfaces"), "Renard des surfaces");
  assert.equal(styleLabel(""), null);
  assert.equal(styleLabel(null), null);
});

test("raisons traduites, la taille reste « Taille »", () => {
  assert.deepEqual(styleReasons(["Taille", "Strength", "Heading"]), ["Taille", "Force", "Jeu de tête"]);
  assert.deepEqual(styleReasons(undefined), []);
});

test("infobulle : style et raisons, style seul sans raison", () => {
  assert.equal(styleTooltip("pivot", ["Taille", "Strength", "Heading"]), "Pivot : Taille, Force, Jeu de tête");
  assert.equal(styleTooltip("gardien", []), "Gardien");
  assert.equal(styleTooltip(null, ["Strength"]), null);
});
