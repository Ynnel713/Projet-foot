// Minute du match lue dans une trace V2 (déplacé sans modification depuis `components/match/trace.js` par le ticket
// v2-ecran-match/08, pour le tester sous node : ce module n'importe rien).
const HALF_TIME_MIN = 45; // repli tant que le moteur n'a pas encore donné le début de la 2e période

// Début de la 2e période selon le moteur (ticket v2-coach-et-gestion-de-match/07).
export const halfStart = (trace) => trace.second_half_start_minute ?? HALF_TIME_MIN;
// Période et minutes affichées depuis son début (format-court/01) : le match dure 24 minutes réelles et le chrono va de 0 à
// 90. Le moteur donne l'heure affichée de chaque image (`tick.clock`, en s) ; entre deux images, ligne droite, sans
// traverser la mi-temps (même règle que `v2engine.trace.MatchTrace.clock_at`). Trace d'avant : temps réel.
export function shown(trace, minute) {
  const start = trace.second_half_start_minute;
  const second = start != null && minute >= start;
  const ticks = trace.ticks;
  if (ticks?.[0]?.clock == null) return { second, elapsed: second ? minute - start : minute };
  const exact = Math.max(0, (minute * 60) / trace.tick_seconds);
  const i = Math.min(ticks.length - 1, Math.floor(exact + 1e-6));
  const a = ticks[i];
  const b = ticks[Math.min(ticks.length - 1, i + 1)];
  if (second && a.minute < start) return { second, elapsed: 0 };
  if (!second && start != null && b.minute >= start) return { second, elapsed: a.clock / 60 };
  const f = Math.min(1, Math.max(0, exact - i));
  return { second, elapsed: (a.clock + (b.clock - a.clock) * f) / 60 };
}

// La trace vue au chrono, pour la frise de momentum : minutes affichées qui se suivent d'une période à l'autre (temps
// additionnel de la 1re compris). Les images où le chrono est arrêté (attente sautée à l'écran) sont retirées ; chaque but garde le libellé du HUD (un but à la
// dernière seconde de la 1re période reste « 45+2' »).
export function shownTrace(trace) {
  if (trace.ticks?.[0]?.clock == null) return trace;
  const start = trace.second_half_start_minute;
  const lastFirst = start == null ? null : trace.ticks.findLast((t) => t.minute < start);
  const base = lastFirst ? lastFirst.clock / 60 : 0;
  const at = (minute) => {
    const s = shown(trace, minute);
    return (s.second ? base : 0) + s.elapsed;
  };
  const ticks = [];
  trace.ticks.forEach((t, i) => {
    const last = i === trace.ticks.length - 1;
    if (last || trace.ticks[i + 1].clock !== t.clock) ticks.push({ ...t, minute: (start != null && t.minute >= start ? base : 0) + t.clock / 60 });
  });
  return { ...trace, ticks, goals: trace.goals.map((g) => ({ ...g, minute: at(g.minute), label: clock(trace, g.minute).label })), second_half_start_minute: start == null ? null : base, at };
}

// Minute affichée, temps additionnel compris (ticket v2-coach-et-gestion-de-match/03, même règle que
// `v2engine.added_time.display_minute`) : 12', 45+2', 67', 90+4'. Renvoie aussi la période et, en temps additionnel,
// les minutes annoncées.
export function clock(trace, minute) {
  const { second, elapsed } = shown(trace, minute);
  const base = second ? HALF_TIME_MIN : 0;
  const added = elapsed >= HALF_TIME_MIN;
  return {
    second,
    label: added ? `${base + HALF_TIME_MIN}+${Math.floor(elapsed - HALF_TIME_MIN) + 1}'` : `${Math.floor(base + elapsed)}'`,
    announced: added ? trace.added_minutes?.[second ? 1 : 0] : null,
  };
}

// Horloge à la seconde du HUD (demande du propriétaire du 04/12/2026) : même découpage que `clock`, en minutes et
// secondes : 00:00, 12:41, 44:59, puis en temps additionnel 45+0:23, 90+3:07 (minutes et secondes jouées au-delà de la
// 45e de la période). Les buteurs et la bannière de but gardent la minute (`clock`).
const mmss = (seconds, pad) => `${String(Math.floor(seconds / 60)).padStart(pad, "0")}:${String(seconds % 60).padStart(2, "0")}`;
export function runningClock(trace, minute) {
  const { second, elapsed } = shown(trace, minute);
  const base = second ? HALF_TIME_MIN : 0;
  if (elapsed >= HALF_TIME_MIN) {
    return `${base + HALF_TIME_MIN}+${mmss(Math.floor((elapsed - HALF_TIME_MIN) * 60 + 1e-6), 1)}`;
  }
  return mmss(Math.floor((base + elapsed) * 60 + 1e-6), 2);
}
