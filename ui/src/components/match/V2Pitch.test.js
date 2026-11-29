// Structure des couches du terrain (ticket v2-ecran-match/22d) : `node --test src/components/match/V2Pitch.test.js`.
// Le composant est réellement rendu (rendu statique React) : V2Pitch.jsx est assemblé à la volée par rolldown (dépendance
// de Vite, déjà installée), React restant externe ; le balisage produit est ensuite lu.
import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { rolldown } from "rolldown";

const HERE = dirname(fileURLToPath(import.meta.url));

async function loadV2Pitch() {
  const bundle = await rolldown({
    input: join(HERE, "V2Pitch.jsx"),
    external: (id) => /^react(-dom)?(\/|$)/.test(id),
    transform: { jsx: { runtime: "automatic" } },
    logLevel: "silent",
  });
  const { output } = await bundle.generate({ format: "esm" });
  await bundle.close();
  // fichier temporaire dans ui/ (hors src/) pour que `react` se résolve dans ui/node_modules
  const dir = mkdtempSync(join(HERE, "../../../.v2pitch-test-"));
  try {
    const file = join(dir, "V2Pitch.mjs");
    writeFileSync(file, output[0].code);
    return (await import(pathToFileURL(file).href)).default;
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

const player = (name, x, y) => ({ name, x, y, facing: 0 });
const bench = (side) => [
  { name: `${side}-gk`, poste: "GK", number: 16 },
  ...[12, 13, 14, 15].map((n) => ({ name: `${side}-${n}`, poste: "MC", number: n })),
];
const PROPS = {
  tick: { players: [player("A", 30, 30), player("B", 60, 40)], ball: { x: 50, y: 34, z: 0, holder: "A" } },
  seconds: 3000,
  warmUpFromS: 2800, // 2e période : des remplaçants s'échauffent
  numbers: { A: 9, B: 4 },
  lineups: { home: { bench: bench("h") }, away: { bench: bench("a") } },
  selected: null,
  onSelect: () => {},
};

// balise ouvrante de chaque élément portant `attr`, dans l'ordre du document
const openTags = (html, attr) => html.match(new RegExp(`<[a-z]+[^>]*${attr}[^>]*>`, "g")) ?? [];
const classOf = (tag) => (tag.match(/class="([^"]*)"/)?.[1] ?? "").split(/\s+/);

const V2Pitch = await loadV2Pitch();

test("sans className : un conteneur positionné, deux couches qui le remplissent, le jeu par-dessus le fond", () => {
  const html = renderToStaticMarkup(createElement(V2Pitch, PROPS));
  const [box] = openTags(html, "data-pitch=");
  assert.ok(box?.startsWith("<div"), "conteneur du terrain");
  assert.ok(classOf(box).includes("relative"), "conteneur positionné");
  assert.ok(classOf(box).includes("w-full") && classOf(box).includes("rounded-lg"), "className par défaut sur le conteneur");
  assert.match(box, /aspect-ratio/, "proportions sur le conteneur");
  const layers = openTags(html, "data-pitch-layer=");
  assert.deepEqual(layers.map((t) => t.match(/data-pitch-layer="([^"]*)"/)[1]), ["fond", "jeu"]);
  for (const layer of layers) {
    assert.ok(layer.startsWith("<svg"));
    for (const c of ["absolute", "inset-0", "w-full", "h-full", "rounded-[inherit]"]) assert.ok(classOf(layer).includes(c), `${c} sur une couche`);
  }
  // les deux couches sont des enfants directs du conteneur, dans l'ordre fond puis jeu
  assert.match(html, /^<div[^>]*data-pitch=""[^>]*><svg[^>]*data-pitch-layer="fond"/);
  assert.match(html, /<\/svg><svg[^>]*data-pitch-layer="jeu"[^>]*>.*<\/svg><\/div>$/s);
});

test("pointeur : le jeu le laisse passer, joueurs et remplaçants à l'échauffement le reprennent ; couche de composition", () => {
  const html = renderToStaticMarkup(createElement(V2Pitch, PROPS));
  const [, game] = openTags(html, "data-pitch-layer=");
  assert.match(game, /pointer-events:none/);
  assert.match(game, /will-change:transform/);
  const gameSvg = html.slice(html.indexOf(game));
  // un groupe cliquable par joueur (curseur main), chacun en visiblePainted
  const clickable = gameSvg.match(/<g style="cursor:pointer;pointer-events:visiblePainted">/g) ?? [];
  assert.equal(clickable.length, PROPS.tick.players.length);
  // remplaçants à l'échauffement : un groupe par banc, en visiblePainted
  const warmers = gameSvg.match(/<g style="pointer-events:visiblePainted">/g) ?? [];
  assert.equal(warmers.length, 2);
  assert.match(gameSvg, /s&#x27;échauffe<\/title>/);
});

test("conteneur déjà placé par l'appelant (écran de match) : className repris tel quel, sans `relative` ajouté", () => {
  const className = "absolute left-2 top-2 w-[calc(100%-1rem)] h-[calc(100%-1rem)]";
  const html = renderToStaticMarkup(createElement(V2Pitch, { ...PROPS, className }));
  const [box] = openTags(html, "data-pitch=");
  assert.equal(classOf(box).join(" "), className);
  assert.equal(openTags(html, "data-pitch-layer=").length, 2);
});
