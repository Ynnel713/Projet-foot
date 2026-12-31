// Chrono du match court (format-court/01) : 24 minutes jouées, 0 à 90 à l'écran.
import test from "node:test";
import assert from "node:assert/strict";
import { clock, runningClock, shownTrace } from "./matchClock.js";

const trace = {
  tick_seconds: 1,
  second_half_start_minute: 3.5 / 60,
  added_minutes: [2, 4],
  goals: [{ minute: 1 / 60, team: "home" }, { minute: 5 / 60, team: "away" }],
  ticks: [2690, 2695, 2695, 2705, 0, 4, 8].map((c, i) => ({ minute: i / 60, clock: c })),
};

test("minute affichée : heure du moteur, sans glisser à travers la mi-temps", () => {
  assert.equal(clock(trace, 0.5 / 60).label, "44'");
  assert.equal(runningClock(trace, 0), "44:50");
  assert.deepEqual(clock(trace, 3 / 60), { second: false, label: "45+1'", announced: 2 });
  assert.equal(runningClock(trace, 3.4 / 60), "45+0:05");
  assert.equal(runningClock(trace, 3.6 / 60), "45:00");
  assert.equal(runningClock(trace, 5 / 60), "45:04");
  assert.equal(runningClock(trace, 60), "45:08"); // au-delà de la dernière image reçue
});

test("frise : minutes affichées qui se suivent, attente sautée retirée", () => {
  const s = shownTrace(trace);
  assert.equal(s.ticks.length, 6);
  assert.equal(s.second_half_start_minute, 2705 / 60);
  assert.ok(s.ticks.every((t, i) => i === 0 || t.minute >= s.ticks[i - 1].minute));
  assert.ok(Math.abs(s.goals[1].minute - (2705 + 4) / 60) < 1e-9);
  // but entre la dernière image de la 1re période et la mi-temps : même libellé que le HUD, jamais « 45' »
  const late = shownTrace({ ...trace, goals: [{ minute: 3.4 / 60, team: "home" }] });
  assert.equal(late.goals[0].label, "45+1'");
  assert.equal(clock(trace, 3.4 / 60).label, "45+1'");
  const old = { ticks: [{ minute: 0 }], goals: [] };
  assert.equal(shownTrace(old), old); // trace d'avant : inchangée
});
