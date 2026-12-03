// Normalisation de la recherche d'équipe (ticket ecran-avant-match/03) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { normalize } from "./teamSearch.js";

test("accents et majuscules ignorés", () => {
  assert.equal(normalize("Atlético"), normalize("atletico"));
  assert.equal(normalize("Atlético de Madrid"), "atletico de madrid");
  assert.equal(normalize("Égypte"), "egypte");
  assert.equal(normalize("1. FC Köln"), "1. fc koln");
});

test("lettres sans décomposition ramenées à l'ASCII", () => {
  assert.equal(normalize("FK Bodø/Glimt"), "fk bodo/glimt");
  assert.equal(normalize("Łódź"), "lodz");
});

test("emoji drapeau retiré, y compris les subdivisions", () => {
  assert.equal(normalize("\u{1F1EB}\u{1F1F7} France"), "france");
  const england = "\u{1F3F4}\u{E0067}\u{E0062}\u{E0065}\u{E006E}\u{E0067}\u{E007F}";
  assert.equal(normalize(`${england} Angleterre`), "angleterre");
});

test("espaces réduits, valeurs vides tolérées", () => {
  assert.equal(normalize("  Real   Madrid \t"), "real madrid");
  assert.equal(normalize(""), "");
  assert.equal(normalize(null), "");
});
