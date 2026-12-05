// Ballon au filet, sorties et temps morts sautés (ticket v2-correctifs-ecran/05) : `node --test` (script `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  CELEBRATION_S,
  LEAD_S,
  PAUSE_S,
  RUN_OUT_MAX_M,
  RUN_OUT_MIN_M,
  deadBallAt,
  deadSpans,
  goalImpacts,
  skipTarget,
} from "./v2DeadBall.js";
import { WAVE_DURATION_S, netWave } from "./v2NetWave.js";

const GEOM = { length: 105, width: 68, goalWidth: 7.32, netDepth: 2, margin: 3 };
const STEP = 0.1 / 60; // un point de piste toutes les 0,1 s (minutes)

// Piste : `live` points vivants le long de `path(k)`, puis `dead` points morts à `deadAt(k)`, puis `after` points vivants.
function track({ t0 = 10, live, path, dead, deadAt, after = 3, restart = { x: 52.5, y: 34 } }) {
  const pts = [];
  let m = t0;
  for (let k = 0; k < live; k += 1, m += STEP) pts.push({ minute: m, ...path(k), z: 0, holder: null, dead: false });
  for (let k = 0; k < dead; k += 1, m += STEP) pts.push({ minute: m, ...deadAt(k), z: 0, holder: null, dead: true });
  for (let k = 0; k < after; k += 1, m += STEP) pts.push({ minute: m, ...restart, z: 0, holder: null, dead: false });
  return pts;
}

// tir du domicile à 20 m/s (2 m par point) vers le but en x = 105, un peu décalé vers y = 36
function goalTrack(dead = 300) {
  const path = (k) => ({ x: 85 + 2 * k, y: 34 + 0.2 * k });
  const pts = track({ live: 10, path, dead, deadAt: (k) => (k === 0 ? { x: 103, y: 35.8 } : { x: 52.5, y: 34 }) });
  return { pts, goals: [{ minute: pts[10].minute, team: "home" }] };
}

test("but : le ballon va jusqu'au fond du filet, entre les poteaux, puis retombe", () => {
  const { pts, goals } = goalTrack();
  const spans = deadSpans(pts, goals, GEOM);
  assert.equal(spans.length, 1);
  assert.equal(spans[0].kind, "but");
  const g = spans[0].goal;
  assert.ok(Math.abs(g.back.x - (105 + 2)) < 0.05);
  assert.ok(Math.abs(g.back.y - 34) < 7.32 / 2);
  // au contact : au fond du filet ; avant, encore en route
  const atImpact = deadBallAt(spans, g.impact + 1e-9);
  assert.ok(Math.abs(atImpact.x - 107) < 0.05);
  assert.equal(deadBallAt(spans, g.impact - 0.05 / 60).moving, true);
  // à mi-chemin après la ligne de but, le ballon est dans le but
  const inside = deadBallAt(spans, g.impact - 0.04 / 60);
  assert.ok(inside.x > 105 && inside.x < 107);
  // la célébration se voit au fond du filet, ballon au sol
  const later = deadBallAt(spans, spans[0].start + 3 / 60);
  assert.deepEqual([later.x, later.y, later.z, later.moving], [g.back.x, g.back.y, 0, false]);
});

test("but en l'air : entrée au point où le moteur arrête le ballon sur la ligne, vitesse du dernier pas", () => {
  // porteur lent près de la ligne (2 m/s), frappe : le point suivant est déjà sur la ligne, 2 m plus loin
  const path = (k) => ({ x: 104.3 + 0.01 * k, y: 27.5 + 0.2 * k });
  const pts = track({ live: 6, path, dead: 100, deadAt: (k) => (k === 0 ? { x: 105, y: 31 } : { x: 52.5, y: 34 }) });
  const goals = [{ minute: pts[6].minute, team: "home" }];
  const g = deadSpans(pts, goals, GEOM)[0].goal;
  assert.deepEqual([g.entry.x, g.entry.y], [105, 31]);
  assert.ok(g.speed > 19); // 2 m en 0,1 s au moins, pas la vitesse du porteur
  // dans la direction de la frappe, presque parallèle à la ligne : au plus 2 m de côté dans le filet
  assert.ok(Math.abs(g.back.y - (31 + 2)) < 1e-9);
});

test("but : le filet ondule au contact du ballon, au point touché", () => {
  const { pts, goals } = goalTrack();
  const spans = deadSpans(pts, goals, GEOM);
  const [impact] = goalImpacts(spans, goals);
  assert.ok(impact.minute > goals[0].minute);
  assert.equal(netWave([impact], impact.minute - 0.01 / 60, Infinity, 105, 68), null); // pas avant le contact
  const w = netWave([impact], impact.minute, Infinity, 105, 68);
  assert.deepEqual([w.x, w.k, w.y], [105, 1, spans[0].goal.back.y]);
  // 2e période : la scène est retournée, le point touché aussi
  const w2 = netWave([impact], impact.minute, 0, 105, 68);
  assert.deepEqual([w2.x, w2.y], [0, 68 - spans[0].goal.back.y]);
  assert.equal(netWave([impact], impact.minute + (WAVE_DURATION_S + 1e-9) / 60, Infinity, 105, 68), null);
  // but sans arrêt dans la piste : minute du but, milieu du filet
  assert.deepEqual(goalImpacts([], goals), [{ minute: goals[0].minute, team: "home", y: null }]);
});

function outTrack(speed, dead = 200) {
  // ballon vers la ligne de touche y = 68, en biais (vitesse `speed` m/s), sortie au point (40, 68)
  const per = speed * 0.1;
  const path = (k) => ({ x: 40 - (9 - k) * per * 0.6, y: 68 - (10 - k) * per * 0.8 });
  return track({ live: 10, path, dead, deadAt: () => ({ x: 40, y: 68 }) });
}

test("sortie : le ballon continue de 3 à 5 m en ralentissant, puis s'arrête", () => {
  for (const [speed, want] of [[3, RUN_OUT_MIN_M], [12.5, (RUN_OUT_MIN_M + RUN_OUT_MAX_M) / 2], [30, RUN_OUT_MAX_M]]) {
    const pts = outTrack(speed);
    const spans = deadSpans(pts, [], { ...GEOM, margin: 10 });
    assert.equal(spans[0].kind, "sortie");
    const r = spans[0].run;
    assert.ok(Math.abs(r.distance - want) < 1e-9, `${speed} m/s : ${r.distance}`);
    const at = (s) => deadBallAt(spans, spans[0].start + s / 60);
    const end = at(r.duration + 0.01);
    assert.ok(Math.abs(Math.hypot(end.x - 40, end.y - 68) - want) < 1e-6);
    assert.equal(end.moving, false);
    assert.ok(end.y > 68); // au-delà de la ligne, dans la direction d'arrivée
    // vitesse décroissante : moins de chemin sur le 2e quart que sur le 1er
    const d = (t1, t2) => Math.hypot(at(t2).x - at(t1).x, at(t2).y - at(t1).y);
    assert.ok(d(r.duration / 4, r.duration / 2) < d(0, r.duration / 4));
  }
});

test("sortie : le ballon reste dans l'image (bord de pelouse dessiné)", () => {
  const spans = deadSpans(outTrack(30), [], GEOM);
  // 5 m en biais (0,8 vers l'extérieur) : il atteindrait y = 72 ; le bord visible est à 68 + 3 − 0,3
  assert.ok(spans[0].run.distance < RUN_OUT_MAX_M);
  const end = deadBallAt(spans, spans[0].start + 1.9 / 60);
  assert.ok(Math.abs(end.y - (68 + 2.7)) < 1e-6);
});

test("faute : pas de ballon dessiné, la piste du moteur fait foi", () => {
  const pts = track({ live: 10, path: (k) => ({ x: 50 + k, y: 30 }), dead: 200, deadAt: () => ({ x: 59, y: 30 }) });
  const spans = deadSpans(pts, [], GEOM);
  assert.equal(spans[0].kind, "arrêt");
  assert.equal(deadBallAt(spans, spans[0].start + 1 / 60), null);
});

test("temps mort sauté : de la fin de la pause à 1 s avant la reprise", () => {
  const pts = outTrack(10, 150); // 15 s de ballon mort
  const spans = deadSpans(pts, [], GEOM);
  const s = spans[0];
  const sec = (m) => m * 60;
  assert.equal(skipTarget(spans, sec(s.start) + PAUSE_S - 0.01), null); // pendant la pause
  const target = skipTarget(spans, sec(s.start) + PAUSE_S + 1e-6);
  assert.ok(Math.abs(target - (sec(s.end) - LEAD_S)) < 1e-9);
  assert.equal(skipTarget(spans, target), null); // déjà à la reprise : plus de saut
  assert.equal(skipTarget(spans, sec(s.end) + 1), null);
  // pendant le fondu (lecture figée après la pause), le ballon reste arrêté après la ligne, jamais au point de remise ;
  // à la reprise de la lecture, la piste (point de remise) fait foi (réserve A1 de l'expert)
  const r = s.run;
  const held = deadBallAt(spans, s.skipAt + 1e-9);
  assert.equal(held.moving, false);
  assert.ok(Math.abs(Math.hypot(held.x - r.exit.x, held.y - r.exit.y) - r.distance) < 1e-6);
  assert.notEqual(deadBallAt(spans, target / 60 - 1e-6), null);
  assert.equal(deadBallAt(spans, target / 60 + 1e-9), null);
});

test("but : la célébration est gardée avant le saut", () => {
  const { pts, goals } = goalTrack(450);
  const spans = deadSpans(pts, goals, GEOM);
  const start = spans[0].start * 60;
  assert.equal(skipTarget(spans, start + CELEBRATION_S - 0.01), null);
  assert.ok(Math.abs(skipTarget(spans, start + CELEBRATION_S + 1e-6) - (spans[0].end * 60 - LEAD_S)) < 1e-9);
  // pendant le fondu, le ballon reste au fond du filet (réserve A1 de l'expert)
  const held = deadBallAt(spans, spans[0].skipAt + 1e-9);
  assert.deepEqual([held.x, held.y, held.z], [spans[0].goal.back.x, spans[0].goal.back.y, 0]);
});

test("pas de saut sans reprise calculée, ni trop court, ni à cheval sur la mi-temps", () => {
  const open = outTrack(10, 150).slice(0, -3); // calcul en direct : la reprise n'est pas encore là
  const spansOpen = deadSpans(open, [], GEOM);
  assert.equal(spansOpen[0].end, null);
  assert.equal(skipTarget(spansOpen, spansOpen[0].start * 60 + 10), null);
  const short = deadSpans(outTrack(10, 25), [], GEOM); // 2,5 s : pause 2 s, reprise − 1 s = 1,5 s
  assert.equal(skipTarget(short, short[0].start * 60 + PAUSE_S), null);
  const pts = outTrack(10, 150);
  const spans = deadSpans(pts, [], GEOM);
  const half = spans[0].start + 5 / 60; // la 2e période commence pendant l'arrêt
  assert.equal(skipTarget(spans, spans[0].start * 60 + PAUSE_S, half), null);
});

test("mémoire par piste : recalculée quand la piste s'allonge", () => {
  const pts = outTrack(10, 150);
  const partial = pts.slice(0, -3);
  const goals = [];
  const a = deadSpans(partial, goals, GEOM);
  assert.equal(deadSpans(partial, goals, GEOM), a); // même piste, mêmes buts : non recalculé
  partial.push(...pts.slice(-3));
  assert.notEqual(deadSpans(partial, goals, GEOM)[0].end, null);
});
