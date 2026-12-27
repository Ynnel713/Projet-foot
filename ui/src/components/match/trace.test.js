// Ballon juste avant un but (ticket v2-correctifs-ecran/06) : `node --test src/components/match/trace.test.js`.
// trace.js importe un JSON et des modules sans extension : il est assemblé par rolldown (dépendance de Vite), comme
// dans V2Pitch.test.js.
import assert from "node:assert/strict";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { rolldown } from "rolldown";

const HERE = dirname(fileURLToPath(import.meta.url));

async function loadTrace() {
  const bundle = await rolldown({ input: join(HERE, "trace.js"), logLevel: "silent" });
  const { output } = await bundle.generate({ format: "esm" });
  await bundle.close();
  return import(`data:text/javascript;base64,${Buffer.from(output[0].code).toString("base64")}`);
}

const { interpolatedTick } = await loadTrace();

// Tir de 11 m vers le côté y = 31 (28,5 m/s), but à 0,9 s, entre les images 0,5 et 1,0 s ; le moteur remet ensuite
// le ballon au centre, mort.
const GOAL_S = 0.9;
const shot = (s) => ({ x: 105 - 11 * (1 - (s - 0.5) / 0.4), y: 34 - 3 * ((s - 0.5) / 0.4), z: 2 * (s - 0.5) });
const player = (x) => ({ name: "Buteur", x, y: 34, facing: 0 });
const tick = (s, ball) => ({ minute: s / 60, players: [player(94)], ball: { z: 0, holder: null, mode: "aérien", dead: false, ...ball } });
const centre = { x: 52.5, y: 34, z: 0, dead: true };
const ticks = [tick(0, { x: 94, y: 34, holder: "Buteur" }), tick(0.5, shot(0.5)), tick(1, centre), tick(1.5, centre)];
const track = Array.from({ length: 16 }, (_, k) => {
  const s = k / 10;
  const at = s < 0.5 ? { x: 94, y: 34, z: 0 } : s < GOAL_S - 0.05 ? shot(s) : k === 9 ? { ...shot(GOAL_S), dead: true } : centre;
  return { minute: s / 60, holder: s < 0.45 ? "Buteur" : null, dead: false, ...at };
});
const trace = (extra) => ({
  tick_seconds: 0.5,
  second_half_start_minute: 45,
  goals: [{ minute: GOAL_S / 60, team: "home", scorer: "Buteur" }],
  ticks,
  ...extra,
});
const gap = (p, q) => Math.hypot(p.x - q.x, p.y - q.y);

// La courbe du ticket 04b garde le ballon sur sa ligne et sur les points du moteur (toutes les 0,1 s) ; entre deux points
// elle peut avancer ou retarder le ballon de 0,42 m le long de cette ligne quand un voisin manque (départ, arrivée).
const off = (p) => Math.abs((p.x - 94) * -3 - (p.y - 34) * 11) / Math.hypot(11, 3);

test("avec la piste, le ballon garde sa ligne de tir et passe par les points du moteur", () => {
  const t = trace({ ball_track: track });
  for (let s = 0.52; s < GOAL_S - 0.005; s += 0.01) {
    const ball = interpolatedTick(t, s).ball;
    assert.ok(off(ball) < 0.05, `${s.toFixed(2)} s : ${off(ball).toFixed(2)} m hors de la ligne`);
    assert.ok(gap(ball, shot(s)) < 0.45);
    assert.ok(Math.abs(ball.z - shot(s).z) < 0.02);
  }
  for (const s of [0.601, 0.701, 0.801]) assert.ok(gap(interpolatedTick(t, s).ball, shot(s)) < 0.05);
});

test("avec la piste, ni saut ni retour en arrière jusqu'au fond du but", () => {
  const t = trace({ ball_track: track });
  let prev = interpolatedTick(t, 0.52).ball;
  for (let s = 0.54; s < 1.1; s += 0.02) {
    const ball = interpolatedTick(t, s).ball;
    assert.ok(gap(ball, prev) < 0.9, `${s.toFixed(2)} s : ${gap(ball, prev).toFixed(2)} m`); // 0,57 m à vitesse égale
    assert.ok(ball.x >= prev.x - 1e-6);
    prev = ball;
  }
  assert.ok(prev.x > 105, "au fond du but");
});

test("sans piste, ou avant qu'elle arrive en direct, le repli mène le ballon au centre du but", () => {
  for (const extra of [{}, { ball_track: track.slice(0, 5) }]) {
    const half = interpolatedTick(trace(extra), 0.7).ball;
    assert.ok(gap(half, { x: 99.5, y: 34 }) < 1e-6);
    assert.ok(gap(interpolatedTick(trace(extra), 0.95).ball, { x: 105, y: 34 }) < 1e-6);
  }
});
