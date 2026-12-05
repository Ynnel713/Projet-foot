// Ballon mort à l'écran (ticket v2-correctifs-ecran/05, constantes du 05/12/2026 tirées des réponses du propriétaire) :
// le moteur arrête le ballon sur la ligne (but, sortie) puis le pose au point de remise, et le laisse mort le temps que
// chacun se replace (`v2engine/restart.DEAD_S`). L'écran, sans rien changer à la trace :
// - but : le ballon continue sur sa direction d'arrivée jusqu'au fond du filet, qui ondule à l'instant et au point
//   touchés (`goalImpacts`, lu par `v2NetWave.js`) ;
// - sortie : le ballon continue de 3 à 5 m en ralentissant au lieu de s'arrêter net sur la ligne ;
// - temps mort : sauté (`skipTarget`, lu par `useMatchPlayback`) après une courte pause ou la célébration d'un but.
// Fonctions pures, sans état ni horloge (une mémoire par piste, recalculée quand elle s'allonge) : même trace, même
// instant, même résultat. Testées par `node --test` (v2DeadBall.test.js). Repère du moteur (domicile marque en x = L).

export const RUN_OUT_MIN_M = 3; // distance parcourue après la ligne, ballon lent (≤ RUN_OUT_SLOW_MS)
export const RUN_OUT_MAX_M = 5; // ballon rapide (≥ RUN_OUT_FAST_MS)
export const RUN_OUT_SLOW_MS = 5;
export const RUN_OUT_FAST_MS = 20;
export const MIN_SPEED_MS = 4; // ballon trop lent ou sans direction : il sort à cette vitesse, perpendiculaire à la ligne
export const PAUSE_S = 2; // sortie, faute : temps de match montré avant le saut
export const CELEBRATION_S = 5; // but : célébration gardée avant le saut (le ralenti du but se joue avant)
export const LEAD_S = 1; // la lecture reprend 1 s de match avant que la remise soit jouée
export const NET_DROP_S = 0.4; // ballon au fond du filet : il retombe au sol en 0,4 s
const BALL_R = 0.3; // marge pour que le ballon reste dans l'image (rayon dessiné, arrondi)
const ON_LINE_M = 0.01;
const POST_INSET_M = 0.2; // le ballon entre au moins à 0,2 m des poteaux
const MIN_SHOT_MS = 8; // vitesse minimale d'un ballon qui entre dans le but
const MAX_IN_GOAL_Z = 2.2; // sous la barre (2,44 m), ballon compris
const GOAL_MATCH_S = 0.15; // un but et le début du ballon mort qui le suit : au même pas du moteur

const cache = new WeakMap();

const sub = (p, q) => ({ x: p.x - q.x, y: p.y - q.y });
const len = (v) => Math.hypot(v.x, v.y);
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

// Distance avant de quitter le rectangle [lo, hi] en partant de `p` dans la direction unitaire `d`.
function distanceToEdge(p, d, geom) {
  const m = geom.margin - BALL_R;
  let t = Infinity;
  if (d.x > 0) t = Math.min(t, (geom.length + m - p.x) / d.x);
  if (d.x < 0) t = Math.min(t, (-m - p.x) / d.x);
  if (d.y > 0) t = Math.min(t, (geom.width + m - p.y) / d.y);
  if (d.y < 0) t = Math.min(t, (-m - p.y) / d.y);
  return Math.max(0, t);
}

// Direction et vitesse d'arrivée (m/s) d'après les deux derniers points vivants ; null si inconnues.
function arrival(a, b) {
  if (!a || !b || b.minute <= a.minute) return null;
  const v = sub(b, a);
  const l = len(v);
  if (l < 1e-6) return null;
  return { dir: { x: v.x / l, y: v.y / l }, speed: l / ((b.minute - a.minute) * 60) };
}

// Vitesse (m/s) de `b` à `p` sur le pas qui les sépare : borne basse si `p` est un point de sortie (atteint en cours de
// pas), exacte sinon.
const stepSpeed = (b, p) => (b && p.minute > b.minute ? len(sub(p, b)) / ((p.minute - b.minute) * 60) : 0);

// Chemin du ballon d'un but : du dernier point vivant `b` à la ligne de but, puis au fond du filet. Tir en l'air : le
// moteur arrête le ballon au point où il franchit la ligne (`first`), qui donne l'entrée et la direction ; tir cadré
// en ligne droite : arrêté juste avant la ligne, la direction d'arrivée (`a` → `b`) est prolongée.
function goalPath(team, a, b, first, geom) {
  const lineX = team === "home" ? geom.length : 0;
  const out = team === "home" ? 1 : -1;
  const half = geom.goalWidth / 2 - POST_INSET_M;
  const centre = geom.width / 2;
  const arr = arrival(a, b);
  const onLine = Math.abs(first.x - lineX) <= ON_LINE_M;
  let dir = onLine ? arrival(b, first)?.dir : arr?.dir;
  if (!dir || dir.x * out < 0.05) {
    const v = { x: lineX - b.x, y: centre - b.y };
    const l = len(v) || 1;
    dir = { x: v.x / l, y: v.y / l };
  }
  const speed = Math.max(MIN_SHOT_MS, arr?.speed ?? 0, onLine ? stepSpeed(b, first) : 0);
  const t = Math.max(0, (lineX - b.x) / dir.x);
  const entry = { x: lineX, y: clamp(onLine ? first.y : b.y + dir.y * t, centre - half, centre + half) };
  // dans le filet : au plus autant de côté que de profondeur (un ballon presque parallèle à la ligne bute sur le filet
  // latéral au lieu de traverser tout le but)
  const side = clamp((dir.y / Math.abs(dir.x)) * geom.netDepth, -geom.netDepth, geom.netDepth);
  const back = { x: lineX + out * geom.netDepth, y: clamp(entry.y + side, centre - half, centre + half) };
  const d1 = len(sub(entry, b));
  const d2 = len(sub(back, entry));
  const vz = arr && a ? ((b.z ?? 0) - (a.z ?? 0)) / ((b.minute - a.minute) * 60) : 0;
  return { from: b, entry, back, d1, d2, speed, z0: Math.max(0, b.z ?? 0), vz, impact: b.minute + (d1 + d2) / speed / 60 };
}

function runOut(a, b, exit, geom) {
  const arr = arrival(a, b);
  // direction : du dernier point vivant vers le point de sortie (elle traverse bien la ligne) ; vitesse : la plus grande
  // de l'arrivée (`a` → `b`) et du dernier pas (un ballon frappé depuis `b`)
  const toExit = b ? sub(exit, b) : null;
  const l = toExit ? len(toExit) : 0;
  let dir = l > 1e-6 ? { x: toExit.x / l, y: toExit.y / l } : arr?.dir;
  let raw = Math.max(arr?.speed ?? 0, stepSpeed(b, exit));
  const outward = {
    x: exit.x <= ON_LINE_M ? -1 : exit.x >= geom.length - ON_LINE_M ? 1 : 0,
    y: exit.y <= ON_LINE_M ? -1 : exit.y >= geom.width - ON_LINE_M ? 1 : 0,
  };
  const goesOut = dir && (dir.x * outward.x > 0.05 || dir.y * outward.y > 0.05);
  if (!goesOut || raw < 0.5) {
    const n = len(outward) || 1;
    dir = { x: outward.x / n, y: outward.y / n };
    raw = MIN_SPEED_MS;
  }
  const share = clamp((raw - RUN_OUT_SLOW_MS) / (RUN_OUT_FAST_MS - RUN_OUT_SLOW_MS), 0, 1);
  const distance = Math.min(RUN_OUT_MIN_M + (RUN_OUT_MAX_M - RUN_OUT_MIN_M) * share, distanceToEdge(exit, dir, geom));
  const speed = Math.max(MIN_SPEED_MS, raw);
  return { exit, dir, distance, speed, duration: (2 * distance) / speed, z0: Math.max(0, exit.z ?? 0) };
}

// Arrêts de jeu lus dans la piste du ballon : une suite de points « mort ». Chacun : `from` (minute à partir de laquelle
// l'écran dessine lui-même le ballon), `start` (premier point mort), `end` (premier point vivant suivant, null s'il n'est
// pas encore calculé), `kind` (« but », « sortie », « arrêt »), `skipAt` (fin de la pause ou de la célébration) et le
// chemin du ballon (`goal` ou `run`). `geom` : { length, width, goalWidth, netDepth, margin } (m).
export function deadSpans(track, goals, geom) {
  if (!track || track.length < 2) return [];
  const hit = cache.get(track);
  if (hit && hit.n === track.length && hit.goals === goals) return hit.spans;
  const spans = [];
  for (let i = 0; i < track.length; i += 1) {
    if (!track[i].dead || (i > 0 && track[i - 1].dead)) continue;
    let e = i + 1;
    while (e < track.length && track[e].dead) e += 1;
    const first = track[i];
    const b = i > 0 ? track[i - 1] : null;
    const a = i > 1 && !track[i - 2].dead ? track[i - 2] : null;
    const goal = (goals || []).find((g) => Math.abs(g.minute - first.minute) * 60 <= GOAL_MATCH_S);
    const onLine = first.x <= ON_LINE_M || first.x >= geom.length - ON_LINE_M || first.y <= ON_LINE_M || first.y >= geom.width - ON_LINE_M;
    const span = { start: first.minute, end: e < track.length ? track[e].minute : null, from: first.minute };
    if (goal && b) {
      Object.assign(span, { kind: "but", team: goal.team, goal: goalPath(goal.team, a, b, first, geom), from: b.minute });
      span.skipAt = first.minute + CELEBRATION_S / 60;
    } else if (onLine) {
      Object.assign(span, { kind: "sortie", run: runOut(a, b, first, geom) });
      span.skipAt = first.minute + PAUSE_S / 60;
    } else {
      span.kind = "arrêt";
      span.skipAt = first.minute + PAUSE_S / 60;
    }
    spans.push(span);
    i = e - 1;
  }
  cache.set(track, { n: track.length, goals, spans });
  return spans;
}

// Arrêt dont la fenêtre [from, fin) contient `minute` (fin : reprise du jeu, ou l'infini si elle n'est pas calculée).
export function spanAt(spans, minute) {
  let lo = 0;
  let hi = spans.length - 1;
  let found = -1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (spans[mid].from <= minute) {
      found = mid;
      lo = mid + 1;
    } else hi = mid - 1;
  }
  const s = found >= 0 ? spans[found] : null;
  return s && (s.end == null || minute < s.end) ? s : null;
}

function alongGoal(g, minute) {
  const t = (minute - g.from.minute) * 60;
  const s = g.speed * t;
  const z = (at) => clamp(g.z0 + g.vz * at, 0, MAX_IN_GOAL_Z);
  if (s <= g.d1) {
    const f = g.d1 > 0 ? s / g.d1 : 1;
    return { x: g.from.x + (g.entry.x - g.from.x) * f, y: g.from.y + (g.entry.y - g.from.y) * f, z: z(t), moving: true };
  }
  if (s < g.d1 + g.d2) {
    const f = (s - g.d1) / g.d2;
    return { x: g.entry.x + (g.back.x - g.entry.x) * f, y: g.entry.y + (g.back.y - g.entry.y) * f, z: z(t), moving: true };
  }
  // au fond du filet : il retombe au sol
  const tImpact = (g.impact - g.from.minute) * 60;
  const zImpact = z(tImpact);
  const drop = clamp((t - tImpact) / NET_DROP_S, 0, 1);
  return { x: g.back.x, y: g.back.y, z: zImpact * (1 - drop), moving: false };
}

function alongRun(r, start, minute) {
  const t = clamp((minute - start) * 60, 0, r.duration);
  const s = r.speed * t - (r.speed / (2 * r.duration || 1)) * t * t;
  const share = r.duration > 0 ? t / r.duration : 1;
  return { x: r.exit.x + r.dir.x * s, y: r.exit.y + r.dir.y * s, z: r.z0 * (1 - share), moving: share < 1 };
}

// Ballon dessiné par l'écran à `minute` pendant un but ou une sortie, jusqu'à l'instant où la lecture reprend après le
// saut (`end` − LEAD_S ; l'infini tant que la reprise n'est pas calculée) : pendant le fondu vers le noir, la lecture est
// figée après `skipAt` et le ballon doit rester au filet ou après la ligne, pas apparaître au point de remise (réserve
// A1 de l'expert, 05/12/2026) ; il y reste aussi sur un arrêt trop court pour être sauté. { x, y, z, moving } ; null
// ailleurs (faute, après la reprise, hors arrêt) : la piste du moteur fait foi.
export function deadBallAt(spans, minute) {
  const s = spanAt(spans, minute);
  if (!s || (s.end != null && minute >= s.end - LEAD_S / 60)) return null;
  if (s.goal) return alongGoal(s.goal, minute);
  if (s.run) return alongRun(s.run, s.start, minute);
  return null;
}

// Contact du ballon avec le fond du filet, pour chaque but de `goals` : { minute, team, y } (repère du moteur) ; un but
// sans arrêt dans la piste (trace sans piste, ou pas encore reçue) garde sa minute, sans point touché (milieu du filet).
export function goalImpacts(spans, goals) {
  return (goals || []).map((g) => {
    const s = spans.find((d) => d.goal && Math.abs(d.start - g.minute) * 60 <= GOAL_MATCH_S);
    return s ? { minute: s.goal.impact, team: g.team, y: s.goal.back.y } : { minute: g.minute, team: g.team, y: null };
  });
}

// Saut du temps mort : instant (s de match) où reprendre la lecture si `seconds` tombe entre la fin de la pause (ou de
// la célébration) et 1 s avant la reprise du jeu ; null sinon (reprise pas encore calculée, arrêt trop court, ou arrêt à
// cheval sur la mi-temps, début de 2e période `halfMinute`).
export function skipTarget(spans, seconds, halfMinute = Infinity) {
  const minute = seconds / 60;
  const s = spanAt(spans, minute);
  if (!s || s.end == null || minute < s.skipAt) return null;
  const land = s.end - LEAD_S / 60;
  if (minute >= land || (s.start < halfMinute && land >= halfMinute)) return null;
  return land * 60;
}
