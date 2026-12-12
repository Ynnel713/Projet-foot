r"""Mesure du ticket v2-realisme/L131 (mesure seule) : glissade de la place d'un joueur en possession, rôle « tenir sa
place » (sa cible est sa place, `Bloc.replacement`). Amplitude, sauts, vitesse moyenne et pics, changements de sens,
pas sans mise à jour de la cible, par état du ballon ; trace d'un milieu pour le contrôle visuel.

Dérive la sonde du `L129` (elle-même dérivée de la sonde de la porte, sans la modifier). Méthode et règle de lecture :
ticket `.scratch/v2-realisme/issues/L131-glissade-de-la-place-en-possession.md`.

  relevé  : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L131-glissade.py 10 --processus 10 --json f.json
  lecture : ... L131-glissade.py --analyse f.json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, os.getcwd())

_spec = importlib.util.spec_from_file_location("l129", Path(__file__).with_name("L129-arrets.py"))
l129 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(l129)
trace = l129.trace

ROLE = "tenir sa place"
JUMP_MPS = 6.0
STEP_BINS = ((1.0, "0 à 1"), (2.0, "1 à 2"), (4.0, "2 à 4"), (6.0, "4 à 6"), (10.0, "6 à 10"), (math.inf, "10 et plus"))
STEP_LABELS = ("inchangée",) + tuple(b[1] for b in STEP_BINS)
WINDOW_STEPS = 5  # 0,5 s
TURN_MIN_M = 0.25
MIDS = ("MC", "MDC", "MOC")
TRACE_WINDOW_S = 20.0


def _bin(v: float) -> str:
    if v == 0.0:
        return "inchangée"
    return next(label for top, label in STEP_BINS if v < top)


class Probe(l129.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.g_prev: dict = {}  # nom -> (cible, intention, temps)
        self.g_window: dict = {}  # nom -> [cible au début de la fenêtre, pas, déplacement précédent (Vec2) ou None]
        self.g_steps: Counter = Counter()  # (état du ballon, tranche)
        self.g_dist: Counter = Counter()  # (état du ballon, tranche) -> mètres
        self.g_time: Counter = Counter()  # état du ballon -> secondes
        self.g_kept: Counter = Counter()  # état du ballon -> pas où l'intention n'a pas été recalculée
        self.g_jump_sizes: list = []  # (état, taille m)
        self.g_win_speeds: list = []  # (état au dernier pas, vitesse sur 0,5 s)
        self.g_turns: Counter = Counter()
        self.g_windows: Counter = Counter()
        self.g_holder = None
        self.g_trace: list = []  # match 0 : (t, nom, poste, vitesse, écart, vitesse de la place, état, arrêt)
        self.g_stop_names: set = set()

    def _invariants(self, p, intention, camp, now_s, dt) -> None:
        before = sum(self.l_stops.values())
        super()._invariants(p, intention, camp, now_s, dt)
        after = sum(self.l_stops.values())
        if after > before:
            self.g_stop_names.add(p.name)

    def _state(self, ball) -> str:
        if ball.restart is not None:
            return "arrêté"
        if ball.holder is not None:
            return "conduite" if ball.holder == self.g_holder else "changement de porteur"
        return "en vol" if ball.receiver is not None else "libre"

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.g_stop_names = set()
        super().__call__(now_s, players, ball, scoring_team)
        state = self._state(ball)
        seen = set()
        for p in players:
            if p.poste == "GK":
                continue
            it = self.intentions.get(p.name)
            camp_ok = it is not None and it.situation in trace.WITH_BALL and p.name != ball.holder
            if not camp_ok or it.role != ROLE:
                continue
            seen.add(p.name)
            prev = self.g_prev.get(p.name)
            self.g_prev[p.name] = (it.target, it, now_s)
            if prev is None or now_s - prev[2] > 0.15:
                self.g_window.pop(p.name, None)
                continue
            dt = now_s - prev[2]
            move = it.target - prev[0]
            v = move.length() / dt
            label = _bin(v)
            self.g_time[state] += dt
            self.g_steps[(state, label)] += 1
            self.g_dist[(state, label)] += move.length()
            if it is prev[1]:
                self.g_kept[state] += 1
            if v >= JUMP_MPS:
                self.g_jump_sizes.append((state, round(move.length(), 2)))
            w = self.g_window.get(p.name)
            if w is None:
                self.g_window[p.name] = [prev[0], 1, None]
            else:
                w[1] += 1
                if w[1] >= WINDOW_STEPS:
                    disp = it.target - w[0]
                    self.g_win_speeds.append((state, round(disp.length() / (WINDOW_STEPS * dt), 2)))
                    if disp.length() >= TURN_MIN_M:
                        last = w[2]
                        if last is not None:
                            self.g_windows[state] += 1
                            if disp.x * last.x + disp.y * last.y < 0.0:
                                self.g_turns[state] += 1
                        self.g_window[p.name] = [it.target, 0, disp]
                    else:
                        self.g_window[p.name] = [it.target, 0, w[2]]
            if self.match_index == 0 and p.poste in MIDS:
                self.g_trace.append((round(now_s, 1), p.name, p.poste, round(p.velocity.length(), 2),
                                     round(p.position.distance_to(it.target), 2), round(v, 2), state,
                                     int(p.name in self.g_stop_names)))
        for name in list(self.g_prev):
            if name not in seen:
                self.g_prev.pop(name)
                self.g_window.pop(name, None)
        self.g_holder = ball.holder

    def result(self) -> dict:
        out = super().result()
        out.update({
            "g pas": {"|".join(k): v for k, v in self.g_steps.items()},
            "g distance": {"|".join(k): v for k, v in self.g_dist.items()},
            "g temps": dict(self.g_time), "g gardée": dict(self.g_kept),
            "g sauts": self.g_jump_sizes, "g fenêtres": self.g_win_speeds,
            "g changements de sens": dict(self.g_turns), "g fenêtres comparées": dict(self.g_windows),
            "g trace": self.g_trace,
        })
        return out


def play(i: int) -> dict:
    real_probe = trace.Probe

    def make():
        probe = Probe()
        probe.match_index = i
        return probe
    trace.Probe = make
    try:
        out = trace.play(i)
    finally:
        trace.Probe = real_probe
    keep = ("match", "affiche", "empreinte", "3b arrêts", "3b temps")
    return {k: v for k, v in out.items() if k in keep or k.startswith("g ")}


def _q(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))] if values else float("nan")


def analyse(path: str) -> None:
    ms = json.load(open(path, encoding="utf-8"))["matchs"]
    states = ("conduite", "changement de porteur", "en vol", "libre", "arrêté")
    steps, dist, tm, kept, turns, wins = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    jumps, wspeeds = [], []
    for m in ms:
        for k, v in m["g pas"].items():
            steps[tuple(k.split("|"))] += v
        for k, v in m["g distance"].items():
            dist[tuple(k.split("|"))] += v
        tm.update(m["g temps"]); kept.update(m["g gardée"])
        turns.update(m["g changements de sens"]); wins.update(m["g fenêtres comparées"])
        jumps += m["g sauts"]; wspeeds += m["g fenêtres"]
    total_t = sum(tm.values())
    print(f"{len(ms)} matchs ; {total_t / 60 / len(ms):.1f} min de joueur par match dans le rôle (possession)")
    print("\nPas de 0,1 s par tranche de vitesse de la place (m/s) : part des pas ; part du déplacement de la place")
    for s in states + ("tous",):
        sel = [st for st in states] if s == "tous" else [s]
        n = sum(steps[(x, b)] for x in sel for b in STEP_LABELS)
        d = sum(dist[(x, b)] for x in sel for b in STEP_LABELS)
        t = sum(tm[x] for x in sel)
        if not n:
            continue
        print(f"- {s} : {t / total_t:.0%} du temps ; vitesse moyenne de la place {d / t:.2f} m/s ; intention gardée {sum(kept[x] for x in sel) / n:.0%} des pas")
        print("    " + " ; ".join(f"{b} {sum(steps[(x, b)] for x in sel) / n:.1%}/{sum(dist[(x, b)] for x in sel) / d:.0%}" for b in STEP_LABELS))
        jd = sum(dist[(x, b)] for x in sel for b in ("6 à 10", "10 et plus"))
        nj = sum(steps[(x, b)] for x in sel for b in ("6 à 10", "10 et plus"))
        sizes = [z for st, z in jumps if st in sel]
        print(f"    sauts (>= {JUMP_MPS:g} m/s) : {nj / (t / 60):.2f} par minute de rôle ; part du déplacement {jd / d:.0%} ;"
              f" taille médiane {_q(sizes, 0.5):.2f} m, 90e centile {_q(sizes, 0.9):.2f} m")
        ws = [v for st, v in wspeeds if st in sel]
        print(f"    vitesse sur 0,5 s : médiane {_q(ws, 0.5):.2f}, 90e centile {_q(ws, 0.9):.2f}, 99e {_q(ws, 0.99):.2f} m/s")
        tw, wn = sum(turns[x] for x in sel), sum(wins[x] for x in sel)
        print(f"    changements de sens (> 90°, fenêtres de 0,5 s, place bougeant de 0,25 m ou plus) : {tw / (t / 60):.2f} par minute ;"
              f" {tw / wn if wn else 0:.0%} des fenêtres comparées")
    all_d = sum(dist.values())
    jd = sum(v for (s, b), v in dist.items() if b in ("6 à 10", "10 et plus"))
    share = jd / all_d
    verdict = "glissement régulier" if share < 0.10 else "sauts dominants" if share >= 0.40 else "mixte"
    print(f"\nRègle de lecture : sauts = {share:.0%} du déplacement total de la place -> {verdict}")
    m0 = next((m for m in ms if m["match"] == 0), None)
    if m0 and m0["g trace"]:
        rows = m0["g trace"]
        best = None
        by_name: dict = {}
        for r in rows:
            by_name.setdefault(r[1], []).append(r)
        for name, rs in by_name.items():
            j = 0
            for k in range(len(rs)):
                while rs[k][0] - rs[j][0] > TRACE_WINDOW_S:
                    j += 1
                window = rs[j:k + 1]
                if window[-1][0] - window[0][0] < TRACE_WINDOW_S * 0.9:
                    continue
                stops = sum(r[7] for r in window)
                if best is None or stops > best[0]:
                    best = (stops, name, window[0][2], window[0][0], window[-1][0], window)
        if best:
            stops, name, poste, t0, t1, window = best
            print(f"\nMoment pour le contrôle visuel (match 0, {m0['affiche']}) : {name} ({poste}), de {int(t0 // 60)}:{int(t0 % 60):02d}"
                  f" à {int(t1 // 60)}:{int(t1 % 60):02d}, {stops} arrêts sur {t1 - t0:.0f} s de match")
            print("  t (s) ; vitesse (m/s) ; écart à sa place (m) ; vitesse de la place (m/s) ; ballon ; arrêt")
            for r in window[::5]:
                print(f"  {r[0]:7.1f} ; {r[3]:4.2f} ; {r[4]:4.2f} ; {r[5]:5.2f} ; {r[6]} ; {'ARRÊT' if r[7] else ''}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse)
        return
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if args.processus == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(args.processus) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    for r in results:
        print(r["match"], r["affiche"], r["empreinte"], "3b", r["3b arrêts"])
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
