r"""Sonde du ticket v2-realisme/L154, course au ballon lâché (diagnostic, lecture seule ; contrat du 15/12/2026, avis de
Fred niveau 1).

Critères déclarés avant la série (ticket, section « Contrat ») :
- C1 : part des fenêtres de touche lâchée atteignables par un adversaire (temps d'arrivée depuis le tirage, Pace,
  Acceleration, réaction) ; < 10 % : fenêtre trop courte, conséquence voulue ; sinon C2.
- C2 : parmi les fenêtres atteignables, part où un adversaire court vers le ballon (cos >= 0,7, vitesse >= 0,5 m/s,
  au moins la moitié des pas où le ballon est hors de portée du porteur) ; < 50 % : manque de couche (poursuite non déclenchée tant qu'un porteur existe).
- C3 : prises réelles / fenêtres atteignables ; < 0,5 : course perdue, causes ventilées.
- C4 : tacles tentés pendant une fenêtre lâchée, distance ballon-porteur au tacle (> 1,5 m : cible artificielle) ;
  tacles par match avant et après le L151 (séries existantes, `--tacles`).
- Q4 (réserve A1 du L151) : gestes ratés dont le défenseur visé est au sol ou déséquilibré ; non négligeable si >= 3 %
  des gestes ratés ou >= 0,2 par match.

Enveloppes qui rendent le résultat tel quel : `match.dribble_lost`, `match._touch_intercepted`, `match.choose_action`,
`match.resolve_tackle`, `match._ball_won_at_contact`. Aucun tirage ajouté (temps d'arrivée : fonctions pures).

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L154-sonde-course.py 100 --processus 12 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L154-sonde-course.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L154-sonde-course.py --neutre
  tacles avant / après L151 : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L154-sonde-course.py --tacles"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.graines_validation import check_series  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.movement import accel_tau_s, reachable_speed_mps  # noqa: E402

HEADING_COS = 0.7  # seuil de lecture (contrat) : « va vers le ballon »
MOVING_MPS = 0.5  # seuil de lecture (contrat) : en dessous, il ne court pas
FAR_TACKLE_M = 1.5  # seuil de lecture (contrat) : ballon loin du porteur taclé
GESTURES = ("contournement", "crochet")


class Window:
    __slots__ = ("t0", "start", "ticks", "far_ticks", "heading", "reachable", "first", "excluded", "taken", "tackles")

    def __init__(self, t0: float, rivals) -> None:
        self.t0 = t0
        # état de chaque adversaire de champ au tirage : position, vitesse atteignable, montée, réaction
        self.start = {p.name: (p.position, reachable_speed_mps(p), accel_tau_s(effective_rating(p, "Acceleration")),
                               reaction_delay_s(p)) for p in rivals if p.poste != "GK"}
        self.ticks = 0
        self.far_ticks = 0  # pas où le ballon est hors de portée du porteur (seuls lus par C2)
        self.heading: Counter = Counter()
        self.reachable = False
        self.first: str | None = None  # premier adversaire qui l'atteindrait
        self.excluded: str | None = None  # cause d'exclusion de ce premier adversaire à ce pas
        self.taken = False
        self.tackles = 0


def _exclusion(ball, name: str, now_s: float) -> str | None:
    if ball.control_ban_until_s.get(name, 0.0) > now_s:
        return "contrôle raté"
    if ball.tackle_ban_until_s.get(name, 0.0) > now_s:
        return "tacle raté"
    if ball.unsettled_until_s.get(name, 0.0) > now_s:
        return "déséquilibré"
    if ball.offside_out_until.get(name, 0.0) > now_s:
        return "hors-jeu"
    return None


class Probe:
    def __init__(self) -> None:
        self.c: Counter = Counter()
        self.open: dict[str, Window] = {}

    def _close(self, name: str, how: str) -> None:
        w = self.open.pop(name)
        self.c["fenêtres"] += 1
        self.c[f"fin|{how}"] += 1
        if w.taken:
            self.c["prises"] += 1
        if w.far_ticks and max(w.heading.values(), default=0) * 2 >= w.far_ticks:
            self.c["fenêtres où un adversaire court vers le ballon"] += 1
        if w.reachable:
            self.c["atteignables"] += 1
            if w.far_ticks and max(w.heading.values(), default=0) * 2 >= w.far_ticks:
                self.c["atteignables, un adversaire court vers le ballon"] += 1
            if w.taken:
                self.c["atteignables, prises"] += 1
            else:
                cause = f"écarté ({w.excluded})" if w.excluded else f"fin par {how}"
                self.c[f"atteignables non prises|{cause}"] += 1
        self.c["tacles pendant la fenêtre"] += w.tackles

    def lost(self, real):
        def wrapped(holder, rivals, *args, **kwargs):
            result = real(holder, rivals, *args, **kwargs)
            f = sys._getframe(1).f_locals
            if result and getattr(f.get("action"), "kind", None) == "dribble":
                if holder.name in self.open:
                    self._close(holder.name, "nouvelle perte")
                self.open[holder.name] = Window(f.get("now_s", 0.0), rivals)
            return result
        return wrapped

    def intercepted(self, real):
        def wrapped(ball, holder, players, start, dt, now_s):
            w = self.open.get(holder.name)
            if w is not None:
                w.ticks += 1
                elapsed = now_s - w.t0
                bp = ball.position
                out_of_reach = holder.position.distance_to(bp) > match.RECEIVER_REACH_M
                w.far_ticks += out_of_reach
                for p in players:
                    if not out_of_reach or p.name not in w.start:
                        continue
                    to_ball = bp - p.position
                    dist, speed = to_ball.length(), p.velocity.length()
                    if speed >= MOVING_MPS and dist > 1e-6 and \
                            (p.velocity.x * to_ball.x + p.velocity.y * to_ball.y) / (speed * dist) >= HEADING_COS:
                        w.heading[p.name] += 1
                if out_of_reach and not w.reachable:
                    best = None
                    for name, (pos, vmax, tau, react) in w.start.items():
                        need = pos.distance_to(bp) / max(vmax, 1e-6) + tau + react
                        if need <= elapsed and (best is None or need < best[0]):
                            best = (need, name)
                    if best is not None:
                        w.reachable, w.first = True, best[1]
                        w.excluded = _exclusion(ball, best[1], now_s)
            taker = real(ball, holder, players, start, dt, now_s)
            if taker is not None and w is not None:
                w.taken = True
                self._close(holder.name, "prise")
            return taker
        return wrapped

    def choose(self, real):
        def wrapped(holder, *args, **kwargs):
            if sys._getframe(1).f_code.co_name == "_step_ball":
                for name in list(self.open):
                    self._close(name, "décision du porteur" if name == holder.name else "autre porteur")
            return real(holder, *args, **kwargs)
        return wrapped

    def tackle(self, real):
        def wrapped(tackler, holder, *args, **kwargs):
            ball = sys._getframe(1).f_locals.get("ball")
            self.c["tacles"] += 1
            if ball is not None:
                far = holder.position.distance_to(ball.position) > FAR_TACKLE_M
                self.c["tacles, ballon à plus de 1,5 m du porteur"] += far
                if holder.name in self.open:
                    self.open[holder.name].tackles += 1
                    self.c["tacles en fenêtre, ballon à plus de 1,5 m"] += far
            return real(tackler, holder, *args, **kwargs)
        return wrapped

    def won(self, real):
        def wrapped(ball, winner, holder, players, now_s, *args, **kwargs):
            lost_by = args[2] if len(args) > 2 else kwargs.get("lost_by")
            if lost_by in GESTURES:
                self.c["gestes ratés"] += 1
                down = ball.down_until_s.get(winner.name, 0.0) > now_s
                unsettled = ball.unsettled_until_s.get(winner.name, 0.0) > now_s
                self.c["gestes ratés, visé au sol"] += down
                self.c["gestes ratés, visé déséquilibré (pas au sol)"] += unsettled and not down
                self.c["gestes ratés, visé au sol ou déséquilibré"] += down or unsettled
            return real(ball, winner, holder, players, now_s, *args, **kwargs)
        return wrapped


NAMES = ("dribble_lost", "_touch_intercepted", "choose_action", "resolve_tackle", "_ball_won_at_contact")


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = {n: getattr(match, n) for n in NAMES}
    if probe_on:
        for n, wrap in zip(NAMES, (probe.lost, probe.intercepted, probe.choose, probe.tackle, probe.won)):
            setattr(match, n, wrap(saved[n]))
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        for n, f in saved.items():
            setattr(match, n, f)
    for name in list(probe.open):
        probe._close(name, "fin du match")
    return {"match": i, "empreinte": fingerprint(trace), "compteurs": dict(probe.c)}


def _boot(pairs, rng, n=1000) -> tuple[float, float, float]:
    est = sum(a for a, _ in pairs) / max(1e-9, sum(b for _, b in pairs))
    vals = []
    for _ in range(n):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        vals.append(sum(a for a, _ in s) / max(1e-9, sum(b for _, b in s)))
    vals.sort()
    return est, vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def _read(results, rng, num: str, den: str | None, threshold: float, pct: bool = True) -> dict:
    pairs = [(r["compteurs"].get(num, 0), r["compteurs"].get(den, 0) if den else 1) for r in results]
    est, lo, hi = _boot(pairs, rng)
    k = 100.0 if pct else 1.0
    unit = " %" if pct else ""
    return {"valeur": f"{k * est:.2f}{unit} [{k * lo:.2f} ; {k * hi:.2f}]",
            "effectif": f"{sum(a for a, _ in pairs)} / {sum(b for _, b in pairs)}",
            "au-dessus du seuil": est >= threshold, "IC chevauche le seuil": lo < threshold <= hi or lo <= threshold < hi}


def analyse(results: list[dict]) -> dict:
    rng = random.Random(20261215)
    c: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
    m = len(results)
    out: dict = {"matchs": m, "compteurs par match": {k: round(v / m, 3) for k, v in sorted(c.items())}}
    out["C1 fenêtres atteignables (seuil 10 %)"] = _read(results, rng, "atteignables", "fenêtres", 0.10)
    out["C2 un adversaire court vers le ballon, parmi les atteignables (seuil 50 %)"] = _read(
        results, rng, "atteignables, un adversaire court vers le ballon", "atteignables", 0.50)
    out["C2 (information) toutes fenêtres"] = _read(results, rng, "fenêtres où un adversaire court vers le ballon",
                                                    "fenêtres", 0.50)
    out["C3 prises / atteignables (seuil 0,5)"] = _read(results, rng, "atteignables, prises", "atteignables", 0.5,
                                                        pct=False)
    out["C3 atteignables non prises, par cause (par match)"] = {
        k.split("|", 1)[1]: round(v / m, 3) for k, v in sorted(c.items()) if k.startswith("atteignables non prises|")}
    out["C4 tacles en fenêtre lâchée"] = {
        "par match": round(c["tacles pendant la fenêtre"] / m, 3),
        "part des tacles": round(c["tacles pendant la fenêtre"] / max(1, c["tacles"]), 4),
        "dont ballon à plus de 1,5 m (part)": round(c["tacles en fenêtre, ballon à plus de 1,5 m"]
                                                    / max(1, c["tacles pendant la fenêtre"]), 4),
        "tous tacles, ballon à plus de 1,5 m du porteur (part)": round(
            c["tacles, ballon à plus de 1,5 m du porteur"] / max(1, c["tacles"]), 4)}
    out["Q4 gestes ratés, visé au sol ou déséquilibré (seuil 3 %)"] = _read(
        results, rng, "gestes ratés, visé au sol ou déséquilibré", "gestes ratés", 0.03)
    out["Q4 par match (seuil 0,2)"] = _read(results, rng, "gestes ratés, visé au sol ou déséquilibré", None, 0.2,
                                            pct=False)
    q4 = out["Q4 gestes ratés, visé au sol ou déséquilibré (seuil 3 %)"]["au-dessus du seuil"] or \
        out["Q4 par match (seuil 0,2)"]["au-dessus du seuil"]
    out["Q4 non négligeable"] = q4
    out["arrêt : échantillon suffisant (>= 1 500 fenêtres, >= 30 gestes ratés)"] = \
        c["fenêtres"] >= 1500 and c["gestes ratés"] >= 30
    return out


def tackles() -> dict:
    rng = random.Random(20261215)
    out = {}
    for label in ("avant", "apres"):
        path = ROOT / ".scratch" / "v2-realisme" / "mesures" / f"L151-{label}-100.json"
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        values = d["par match"]["tacles par match"]
        pairs = [(v, 1) for v in values]
        est, lo, hi = _boot(pairs, rng)
        out[label] = f"{est:.2f} [{lo:.2f} ; {hi:.2f}] ({len(values)} matchs)"
    return out


def _print(obj, indent: int = 0) -> None:
    for key, value in obj.items():
        if isinstance(value, dict):
            print(" " * indent + f"{key} :")
            _print(value, indent + 2)
        else:
            print(" " * indent + f"{key} : {value}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--neutre", action="store_true")
    parser.add_argument("--tacles", action="store_true")
    args = parser.parse_args(argv)
    if args.tacles:
        _print(tackles())
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
        return
    if args.neutre:
        for i in (0, 1, 2):
            a, b = play(i, 10.0, True), play(i, 10.0, False)
            print(f"match {i}, 10 min : empreintes identiques avec et sans sonde :", a["empreinte"] == b["empreinte"])
            print(a["compteurs"])
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs, 12))  # 12 processus au plus sur le PC
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
