// Normalisation et recherche d'équipe (tickets ecran-avant-match/03 et E08) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { ALIASED_NAMES, normalize, searchIndex, searchTeams } from "./teamSearch.js";

// Noms du catalogue réel (`/api/v2/teams`, relevés le 24/12/2026).
const CATALOG = JSON.parse(readFileSync(new URL("./fixtures/team-catalog.json", import.meta.url), "utf8"));
const INDEX = searchIndex(CATALOG);
const find = (query, kind = "club") => searchTeams(INDEX, kind, query).map((t) => t.display_name);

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

test("recherche : accents et majuscules sans effet", () => {
  assert.deepEqual(find("atletico"), ["Atlético de Madrid"]);
  assert.deepEqual(find("Atlético"), find("atletico"));
  assert.deepEqual(find("ATLETICO"), find("atletico"));
  assert.deepEqual(find("etats", "nation"), ["États-Unis"]);
});

test("recherche : initiales, exactes et à partir de deux lettres", () => {
  assert.deepEqual(find("psg"), ["Paris Saint-Germain"]);
  assert.deepEqual(find("om"), ["Olympique Marseille"]);
  assert.ok(find("ol").includes("Olympique Lyon"));
  assert.deepEqual(find("qpr"), ["Queens Park Rangers"]);
  assert.ok(find("p").every((name) => normalize(name).split(/[^a-z0-9]+/).some((w) => w.startsWith("p"))));
});

test("recherche : chaque mot tapé commence un mot du nom, dans n'importe quel ordre", () => {
  assert.deepEqual(find("man"), ["Manchester City", "Manchester United", "Le Mans FC"]);
  assert.deepEqual(find("man city"), ["Manchester City"]);
  assert.deepEqual(find("united sheff"), ["Sheffield United"]);
  assert.deepEqual(find("al-nassr"), ["Al-Nassr FC"]);
  assert.deepEqual(find("1. fc koln"), ["1.FC Köln"]);
  assert.deepEqual(find("adrid"), []); // jamais au milieu d'un mot
});

test("recherche : raccourcis validés, tous rattachés à une équipe du catalogue", () => {
  const names = new Set(INDEX.map((entry) => entry.text));
  assert.deepEqual(ALIASED_NAMES.filter((name) => !names.has(name)), []);
  assert.deepEqual(find("Barça"), ["FC Barcelona"]);
  assert.deepEqual(find("man utd"), ["Manchester United"]);
  assert.deepEqual(find("rennes"), ["Stade Rennais FC"]);
  assert.deepEqual(find("Cologne"), ["1.FC Köln"]);
  assert.deepEqual(find("la corogne"), ["Deportivo A Coruña"]);
  assert.deepEqual(find("saint-pétersbourg"), ["Zenit St. Petersburg"]);
  assert.deepEqual(find("bruges").sort(), ["Cercle Brugge", "Club Brugge KV"]);
  assert.deepEqual(find("usa", "nation"), ["États-Unis"]);
  assert.deepEqual(find("rdc", "nation"), ["RD Congo"]);
});

test("recherche : noms français de villes ajoutés à l'E08", () => {
  assert.deepEqual(find("Barcelone"), ["FC Barcelona", "RCD Espanyol Barcelona"]);
  assert.deepEqual(find("augsbourg"), ["FC Augsburg"]);
  assert.deepEqual(find("parme"), ["Parma Calcio 1913"]);
  assert.deepEqual(find("Côme"), ["Como 1907"]);
  assert.deepEqual(find("groningue"), ["FC Groningen"]);
  assert.deepEqual(find("La Haye"), ["ADO Den Haag"]);
  assert.deepEqual(find("Nimègue"), ["NEC Nijmegen"]);
  assert.deepEqual(find("Le Pirée"), ["Olympiacos Piraeus"]);
});

test("recherche : noms qui commencent par la recherche d'abord, un seul type à la fois", () => {
  const names = find("real");
  assert.deepEqual(names, ["Real Betis Balompié", "Real Madrid", "Real Sociedad"]);
  assert.equal(find("inter")[0], "Inter Milan");
  const bo = find("bo").map((name) => normalize(name).startsWith("bo"));
  assert.ok(bo.includes(true) && bo.includes(false));
  assert.deepEqual(bo, [...bo].sort((a, b) => Number(b) - Number(a)));
  assert.deepEqual(find("france"), []);
  assert.deepEqual(find("france", "nation"), ["France"]);
});

test("recherche : vide ou sans lettre ni chiffre, aucun filtre", () => {
  for (const query of ["", "   ", "-", null]) assert.equal(searchTeams(INDEX, "club", query), null);
  assert.deepEqual(searchIndex(null), []);
});

test("recherche : chaque équipe se retrouve par son nom complet", () => {
  for (const team of CATALOG) assert.ok(searchTeams(INDEX, team.kind, team.display_name).some((t) => t.name === team.name), team.name);
});
