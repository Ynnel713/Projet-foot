r"""Diagnostic du ticket v2-realisme/L129 (mesure seule) : arrêts en possession dans le rôle « tenir sa place »
(ligne 3b de la porte A), par écart à sa place, durée, enchaînements arrêt-départ-arrêt.

Dérive la sonde de la porte (`scripts.sonde_trace_sans_ballon.Probe`) sans la modifier : même clé (camp, rôle), même
règle d'arrêt (vitesse sous 0,5 m/s après un mouvement, départ au-dessus de 1 m/s), même dénominateur (temps dans le
rôle). Le nombre d'arrêts relevé ici est donc celui de la ligne 3b, match par match (contrôle de cohérence).

Lancé depuis le dossier dont on mesure le moteur (dossier courant mis en tête du chemin d'import) :
  relevé  : <dossier>\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L129-arrets.py 100 --processus 19 --json f.json
  analyse : ... L129-arrets.py --comparer avant.json apres.json

Relevés par match, rôle « tenir sa place », camp possession (coéquipier du porteur) :
- temps dans le rôle et arrêts, par tranche d'écart à sa cible au moment de l'arrêt (la cible du rôle est sa place,
  `Bloc.replacement`) : < 0,5 m, 0,5-1 m, 1-2 m, 2-4 m, >= 4 m (le temps est réparti selon l'écart à chaque pas) ;
- durée de chaque arrêt : de l'arrêt au départ suivant (fin de l'arrêt) ; un arrêt clos par la sortie du rôle ou du
  camp est compté à part (« interrompu ») ;
- enchaînements : intervalle entre deux arrêts successifs du même joueur dans le même épisode de rôle (arrêt, départ,
  arrêt) ; cycle court si cet intervalle est de 3 s ou moins ;
- écart à sa place au départ (ce qui le remet en route).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

from scripts import sonde_trace_sans_ballon as trace  # noqa: E402

KEY = ("possession", "tenir sa place")
GAP_BINS = ((0.5, "< 0,5 m"), (1.0, "0,5-1 m"), (2.0, "1-2 m"), (4.0, "2-4 m"), (math.inf, ">= 4 m"))
DUR_BINS = ((0.5, "< 0,5 s"), (1.0, "0,5-1 s"), (2.0, "1-2 s"), (5.0, "2-5 s"), (math.inf, ">= 5 s"))
GAP_LABELS = tuple(b[1] for b in GAP_BINS)
DUR_LABELS = tuple(b[1] for b in DUR_BINS) + ("interrompu",)
CYCLE_S = 3.0
INTERVAL_BINS = ((1.0, "<= 1 s"), (2.0, "1-2 s"), (3.0, "2-3 s"), (6.0, "3-6 s"), (math.inf, "> 6 s"))
INTERVAL_LABELS = tuple(b[1] for b in INTERVAL_BINS) + ("premier de l'épisode",)


def _bin(value: float, bins) -> str:
    return next(label for top, label in bins if value < top)


class Probe(trace.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.l_time: Counter = Counter()
        self.l_stops: Counter = Counter()
        self.l_dur: Counter = Counter()
        self.l_dur_sum = 0.0
        self.l_dur_n = 0
        self.l_interval: Counter = Counter()
        self.l_short_by_gap: Counter = Counter()
        self.l_start_gap: Counter = Counter()
        self.l_state: dict = {}  # nom -> {"stop_t", "last_stop_t"} dans l'épisode de rôle en cours

    def _invariants(self, p, intention, camp, now_s, dt) -> None:
        key = (camp, intention.role)
        before_stops = self.inv_stops[key]
        before_state = self.inv_last.get(p.name)
        counted = before_state is not None and before_state["camp"] == camp  # même garde que la sonde de la porte
        super()._invariants(p, intention, camp, now_s, dt)
        if key != KEY:
            self._close(p.name, now_s)
            return
        if not counted:
            return
        if before_state["role"] != intention.role:  # nouvel épisode de rôle
            self._close(p.name, now_s)
        gap = p.position.distance_to(intention.target)
        label = _bin(gap, GAP_BINS)
        self.l_time[label] += dt
        st = self.l_state.setdefault(p.name, {"stop_t": None, "last_stop_t": None})
        after = self.inv_last[p.name]
        if self.inv_stops[key] > before_stops:  # arrêt compté par la sonde de la porte (ligne 3b)
            self.l_stops[label] += 1
            last = st["last_stop_t"]
            if last is None:
                self.l_interval["premier de l'épisode"] += 1
            else:
                self.l_interval[_bin(now_s - last, INTERVAL_BINS)] += 1
                if now_s - last <= CYCLE_S + 1e-9:
                    self.l_short_by_gap[label] += 1
            st["stop_t"], st["last_stop_t"] = now_s, now_s
        elif before_state["moving"] is False and after["moving"] and st["stop_t"] is not None:  # départ
            d = now_s - st["stop_t"]
            self.l_dur[_bin(d, DUR_BINS)] += 1
            self.l_dur_sum += d
            self.l_dur_n += 1
            self.l_start_gap[label] += 1
            st["stop_t"] = None

    def _close(self, name, now_s) -> None:
        st = self.l_state.pop(name, None)
        if st is not None and st["stop_t"] is not None:
            self.l_dur["interrompu"] += 1

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        # un joueur sorti du camp (porteur, défense) : son épisode se clôt comme dans la sonde de la porte
        super().__call__(now_s, players, ball, scoring_team)
        for name in list(self.l_state):
            if name not in self.inv_last:
                self._close(name, now_s)

    def result(self) -> dict:
        out = super().result()
        return {
            "3b arrêts": out["inv arrêts"].get("|".join(KEY), 0),
            "3b temps": out["inv temps"].get("|".join(KEY), 0.0),
            "temps": dict(self.l_time), "arrêts": dict(self.l_stops), "durées": dict(self.l_dur),
            "durée somme": self.l_dur_sum, "durée n": self.l_dur_n, "intervalles": dict(self.l_interval),
            "cycles courts par écart": dict(self.l_short_by_gap), "départs par écart": dict(self.l_start_gap),
        }


def play(i: int) -> dict:
    real_probe = trace.Probe
    trace.Probe = Probe
    try:
        out = trace.play(i)
    finally:
        trace.Probe = real_probe
    return {k: v for k, v in out.items() if k in ("match", "affiche", "empreinte") or not isinstance(v, list)
            and k in ("3b arrêts", "3b temps", "temps", "arrêts", "durées", "durée somme", "durée n", "intervalles",
                      "cycles courts par écart", "départs par écart")}


def _ci(values: list[float]) -> tuple[float, float]:
    m = statistics.fmean(values)
    h = 1.96 * statistics.stdev(values) / math.sqrt(len(values)) if len(values) > 1 else float("nan")
    return m, h


def _paired(ref, cand, f) -> str:
    a = [f(x) for x in ref]
    b = [f(x) for x in cand]
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    m, h = _ci([y - x for x, y in zip(a, b)])
    rel = f" ({m / ma:+.1%})" if ma else ""
    sig = "significatif" if abs(m) > h else "non significatif"
    return f"{ma:9.3f} -> {mb:9.3f} ; écart {m:+.3f} ± {h:.3f}{rel} ; {sig}"


def compare(ref_path: str, cand_path: str) -> None:
    ref = sorted(json.load(open(ref_path, encoding="utf-8"))["matchs"], key=lambda m: m["match"])
    cand = sorted(json.load(open(cand_path, encoding="utf-8"))["matchs"], key=lambda m: m["match"])
    assert [m["match"] for m in ref] == [m["match"] for m in cand], "graines différentes"
    print(f"{len(ref)} matchs appariés par graine ; IC95 de l'écart apparié ; avant -> après")
    mins = lambda m: m["3b temps"] / 60.0  # noqa: E731
    print("\nContrôle (ligne 3b) :")
    print("  arrêts par match            ", _paired(ref, cand, lambda m: m["3b arrêts"]))
    print("  minutes dans le rôle / match ", _paired(ref, cand, mins))
    print("  arrêts par minute (3b)       ", _paired(ref, cand, lambda m: m["3b arrêts"] / mins(m)))
    print("  somme des tranches = 3b      ", all(sum(m["arrêts"].values()) == m["3b arrêts"] for m in ref + cand))
    print("\n1. Écart à sa place au moment de l'arrêt (arrêts par match ; part du temps ; arrêts par minute dans la tranche)")
    for g in GAP_LABELS:
        print(f"  {g:8} arrêts/match  ", _paired(ref, cand, lambda m: m["arrêts"].get(g, 0)))
        print(f"  {'':8} part du temps  ", _paired(ref, cand, lambda m: m["temps"].get(g, 0.0) / m["3b temps"]))
        print(f"  {'':8} arrêts/min     ", _paired(ref, cand, lambda m: m["arrêts"].get(g, 0) / max(1e-9, m["temps"].get(g, 0.0) / 60.0)))
    near = lambda m: m["arrêts"].get("< 0,5 m", 0) + m["arrêts"].get("0,5-1 m", 0)  # noqa: E731
    far = lambda m: m["3b arrêts"] - near(m)  # noqa: E731
    print("  < 1 m    arrêts/match  ", _paired(ref, cand, near))
    print("  >= 1 m   arrêts/match  ", _paired(ref, cand, far))
    total = statistics.fmean(c["3b arrêts"] - r["3b arrêts"] for r, c in zip(ref, cand))
    part = [ (near(c) - near(r)) for r, c in zip(ref, cand)]
    print(f"  part de la hausse sous 1 m : {statistics.fmean(part) / total:.0%} (hausse totale {total:+.1f} par match)")
    print("\n2. Durée des arrêts (par match)")
    for d in DUR_LABELS:
        print(f"  {d:12}", _paired(ref, cand, lambda m: m["durées"].get(d, 0)))
    print("  durée moyenne (s)", _paired(ref, cand, lambda m: m["durée somme"] / max(1, m["durée n"])))
    print("\n3. Enchaînements : intervalle depuis l'arrêt précédent du même épisode (par match)")
    for k in INTERVAL_LABELS:
        print(f"  {k:22}", _paired(ref, cand, lambda m: m["intervalles"].get(k, 0)))
    short = lambda m: sum(m["intervalles"].get(k, 0) for k in ("<= 1 s", "1-2 s", "2-3 s"))  # noqa: E731
    print(f"  {'cycles courts (<= 3 s)':22}", _paired(ref, cand, short))
    print(f"  part de la hausse en cycles courts : {statistics.fmean(short(c) - short(r) for r, c in zip(ref, cand)) / total:.0%}")
    for g in GAP_LABELS:
        print(f"  cycles courts, arrêt à {g:8}", _paired(ref, cand, lambda m: m["cycles courts par écart"].get(g, 0)))
    print("\n4. Écart à sa place au départ (départs par match)")
    for g in GAP_LABELS:
        print(f"  {g:8}", _paired(ref, cand, lambda m: m["départs par écart"].get(g, 0)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args()
    if args.comparer:
        compare(*args.comparer)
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
        print(r["match"], r["affiche"], r["empreinte"], "3b", r["3b arrêts"], "somme", sum(r["arrêts"].values()),
              "durées", sum(r["durées"].values()))
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
