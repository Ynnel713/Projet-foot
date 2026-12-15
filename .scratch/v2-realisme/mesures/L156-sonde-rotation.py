r"""Sonde du ticket v2-realisme/L156, renoncement après la rotation (diagnostic, lecture seule, aucun code moteur).

À chaque passe jugée à la fin de sa rotation (`match.lane_closed_during_turn`, appelée par `_step_ball`), la sonde :
- relève la chance crue à la décision, la chance réelle à la fin de la rotation, la baisse, et le verdict de la règle
  actuelle (`LANE_CLOSED_DROP` 0,3 sous `OPEN_LANE_PROBABILITY` 0,7) ;
- rejoue, pour voir, la décision ordinaire du porteur à cet instant (`choose_action`, mêmes arguments que la redécision
  actuelle de `_step_ball`, sur ce qu'il perçoit) : état de tous les flux aléatoires sauvegardé puis restauré, `felt`
  copié ; le match n'en est pas changé (contrôle `--neutre`). Classe le résultat : même passe, autre passe, conduite,
  tir, autre ; et dit si le geste choisi demande une nouvelle rotation ;
- contrôle de la sonde : quand la règle actuelle renonce, la redécision réelle qui suit doit être identique au rejeu.

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L156-sonde-rotation.py 100 --processus 12 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L156-sonde-rotation.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L156-sonde-rotation.py --neutre
  moteur corrigé (`--apres`, critères 2 et 3 du ticket) : à la décision qui crée une rotation de passe au sol, la chance
  crue (adversaires perçus, comme l'ancien code) ; à la redécision de la fin de rotation (`choose_action` appelée avec
  `judged`), la chance réelle, la baisse et le choix (même passe ou non), classés comme au diagnostic.
  repli (B) (`--repli`, DEC-057) : à la fin de la rotation, la passe part ; relève la chance crue à la décision, la
  chance réelle au départ, et, pour les passes que l'ancienne règle abandonnait (baisse d'au moins 0,3 et chance sous
  0,7), les pertes attendues (somme de 1 - chance réelle ; chance calibrée, garde K1) ; `--analyse-repli f.json`."""

from __future__ import annotations

import argparse
import json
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
from v2engine import flux, match  # noqa: E402
from dataclasses import replace  # noqa: E402

from v2engine.possession import pass_success_probability  # noqa: E402

DROP_BINS = (0.0, 0.1, 0.2, 0.3)


def _bin(drop: float) -> str:
    if drop < DROP_BINS[0]:
        return "hausse"
    for lo, hi in zip(DROP_BINS, DROP_BINS[1:]):
        if drop < hi:
            return f"{lo:.1f}-{hi:.1f}"
    return f">={DROP_BINS[-1]:.1f}"


def _kind(pending_action, new) -> str:
    if new.kind == "pass":
        same = getattr(new, "target", None) is not None and new.target.name == pending_action.target.name
        return "même passe" if same else "autre passe"
    return {"dribble": "conduite", "shot": "tir"}.get(new.kind, f"autre ({new.kind})")


class Probe:
    def __init__(self, real_choose) -> None:
        self.c: Counter = Counter()
        self.real_choose = real_choose
        self.expected: dict[str, tuple] = {}  # porteur -> (classe, cible) du rejeu, à comparer à la redécision réelle

    def replay(self, f: dict):
        holder, ball, players, rivals, now_s = f["holder"], f["ball"], f["players"], f["rivals"], f["now_s"]
        memory, keeper, runs = f.get("memory"), f.get("keeper"), f.get("runs")
        seen = memory.perceived_opponents(holder, rivals, now_s, keeper.name if keeper else None) \
            if memory is not None else None
        planned = ball.plan[1] if ball.plan is not None and ball.plan[0] == holder.name else None
        felt = dict(ball.felt[1]) if ball.felt is not None and ball.felt[0] == holder.name else {}
        runners = match.reception_spots(holder.team, ball, players)
        beaten = frozenset(name for name, (_, _, passed) in ball.beaten.items() if passed > now_s)
        deep = match._deep_runners(runs, now_s)
        states = {k: s.getstate() for k, s in flux.STREAMS.items()}
        glob = random.getstate()
        try:
            return self.real_choose(holder, players, f["goal"], f["read_keeper"], (f.get("modes") or {}).get(holder.team),
                                    planned, felt, False, seen, False, match.builds_up(holder),
                                    match.build_up_pressed(holder, players),
                                    **({"box_runners": runners} if runners else {}),
                                    **({"beaten": beaten} if beaten else {}),
                                    **({"deep_runners": deep} if deep else {}))
        finally:
            for k, s in flux.STREAMS.items():
                s.setstate(states[k])
            random.setstate(glob)

    def lane(self, real):
        def wrapped(holder, target, rivals, backheel, decided):
            closed = real(holder, target, rivals, backheel, decided)
            f = sys._getframe(1).f_locals
            pending_action = f["action"]
            now = pass_success_probability(holder, target, rivals, backheel)
            drop = decided - now
            c = self.c
            c["passes jugées après la rotation"] += 1
            c["renoncements (règle actuelle)"] += closed
            c[f"baisse|{_bin(drop)}"] += 1
            c[f"baisse|{_bin(drop)}|sous 0,7"] += now < 0.7
            c[f"baisse|{_bin(drop)}|renoncées"] += closed
            new = self.replay(f)
            kind = _kind(pending_action, new)
            again = getattr(new, "rotation_s", 0.0) > 0.0
            tag = "renoncée" if closed else "partie"
            c[f"rejeu|{tag}|{kind}"] += 1
            c[f"rejeu|tous|{kind}"] += 1
            c[f"rejeu|baisse {_bin(drop)}|{kind}"] += 1
            c[f"rejeu|{tag}|nouvelle rotation"] += again
            c["rejeu|tous|nouvelle rotation"] += again
            if kind == "même passe":
                c["rejeu|même passe, rotation restante > 0"] += again
            if closed:
                self.expected[holder.name] = (new.kind, getattr(getattr(new, "target", None), "name", None))
            return closed
        return wrapped

    def choose(self, real):
        def wrapped(holder, *args, **kwargs):
            result = real(holder, *args, **kwargs)
            exp = self.expected.pop(holder.name, None)
            if exp is not None and sys._getframe(1).f_code.co_name == "_step_ball":
                got = (result.kind, getattr(getattr(result, "target", None), "name", None))
                self.c["contrôle : redécisions réelles comparées"] += 1
                self.c["contrôle : redécision réelle identique au rejeu"] += got == exp
            return result
        return wrapped


class ProbeAfter:
    """Moteur corrigé (ticket L156) : redécision à la fin de la rotation avec l'erreur de jugement gardée."""

    def __init__(self) -> None:
        self.c: Counter = Counter()
        self.decided: dict[str, float] = {}

    def choose(self, real):
        def wrapped(holder, *args, **kwargs):
            result = real(holder, *args, **kwargs)
            frame = sys._getframe(1)
            if frame.f_code.co_name != "_step_ball":
                return result
            f = frame.f_locals
            if "judged" in kwargs:
                pending_action = f["action"]
                decided = self.decided.pop(holder.name, None)
                if decided is None:
                    self.c["redécisions sans chance crue"] += 1
                    return result
                now = pass_success_probability(holder, match._aimed(pending_action), f["rivals"],
                                               getattr(pending_action, "backheel", False))
                b = _bin(decided - now)
                kind = _kind(pending_action, result)
                self.c["passes jugées après la rotation"] += 1
                self.c[f"baisse|{b}"] += 1
                self.c[f"rejeu|tous|{kind}"] += 1
                self.c[f"rejeu|baisse {b}|{kind}"] += 1
                again = getattr(result, "rotation_s", 0.0) > 0.0
                self.c["rejeu|tous|nouvelle rotation"] += again
            elif result.kind == "pass" and getattr(result, "rotation_s", 0.0) > 0.0 and not result.lofted:
                seen = f.get("seen_opponents")
                believed = f["rivals"] if seen is None else seen
                self.decided[holder.name] = pass_success_probability(holder, match._aimed(result), believed,
                                                                     getattr(result, "backheel", False))
            return result
        return wrapped


class ProbeFallback:
    """Repli (B) du ticket L156 : la passe tournée part ; pertes attendues des passes que l'ancienne règle abandonnait."""

    def __init__(self) -> None:
        self.c: Counter = Counter()
        self.decided: dict[str, float] = {}

    def choose(self, real):
        def wrapped(holder, *args, **kwargs):
            result = real(holder, *args, **kwargs)
            frame = sys._getframe(1)
            if frame.f_code.co_name == "_step_ball" and result.kind == "pass" \
                    and getattr(result, "rotation_s", 0.0) > 0.0 and not result.lofted:
                f = frame.f_locals
                seen = f.get("seen_opponents")
                believed = f["rivals"] if seen is None else seen
                self.decided[holder.name] = pass_success_probability(holder, match._aimed(result), believed,
                                                                     getattr(result, "backheel", False))
            return result
        return wrapped

    def lost(self, real):
        def wrapped(holder, rivals, *args, **kwargs):
            result = real(holder, rivals, *args, **kwargs)
            frame = sys._getframe(1)
            if frame.f_code.co_name != "_step_ball":
                return result
            f = frame.f_locals
            pending, action = f.get("pending"), f.get("action")
            if pending is None or action is not pending[1] or action.kind != "pass" or getattr(action, "lofted", False):
                return result
            decided = self.decided.pop(holder.name, None)
            if result or decided is None:
                self.c["passes tournées perdues pendant la rotation ou sans chance crue"] += 1
                return result
            fresh = next((p for p in f["players"] if p.name == action.target.name), action.target)
            aimed = match._aimed(replace(action, target=fresh))
            now = pass_success_probability(holder, aimed, rivals, getattr(action, "backheel", False))
            b = _bin(decided - now)
            old_drop = now < 0.7 and decided - now >= 0.3
            c = self.c
            c["passes parties après la rotation"] += 1
            c["pertes attendues, toutes (x1000)"] += round(1000 * (1 - now))
            c[f"baisse|{b}"] += 1
            c[f"baisse|{b}|pertes attendues (x1000)"] += round(1000 * (1 - now))
            c["ancienne règle : passes abandonnées, parties ici"] += old_drop
            c["ancienne règle : pertes attendues (x1000)"] += round(1000 * (1 - now)) if old_drop else 0
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True, after: bool = False,
         fallback: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    names = ("choose_action", "dribble_lost") if fallback else ("choose_action",) if after \
        else ("lane_closed_during_turn", "choose_action")
    saved = {n: getattr(match, n) for n in names}
    probe = ProbeFallback() if fallback else ProbeAfter() if after else Probe(saved["choose_action"])
    if probe_on and fallback:
        match.choose_action = probe.choose(saved["choose_action"])
        match.dribble_lost = probe.lost(saved["dribble_lost"])
    elif probe_on and after:
        match.choose_action = probe.choose(saved["choose_action"])
    elif probe_on:
        match.lane_closed_during_turn = probe.lane(saved["lane_closed_during_turn"])
        match.choose_action = probe.choose(saved["choose_action"])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        for n, f in saved.items():
            setattr(match, n, f)
    return {"match": i, "empreinte": fingerprint(trace), "compteurs": dict(probe.c)}


def _play_after(i: int) -> dict:
    return play(i, after=True)


def _play_fallback(i: int) -> dict:
    return play(i, fallback=True)


def analyse_fallback(results: list[dict]) -> dict:
    rng = random.Random(20261215)
    c: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
    m = len(results)
    out: dict = {"matchs": m, "compteurs par match": {k: round(v / m, 3) for k, v in sorted(c.items())}}
    out["ancienne règle : passes abandonnées qui partent, par match"] = round(
        c["ancienne règle : passes abandonnées, parties ici"] / m, 2)
    out["ancienne règle : pertes attendues sur ces passes, par match"] = round(
        c["ancienne règle : pertes attendues (x1000)"] / 1000 / m, 2)
    vals = [r["compteurs"].get("ancienne règle : pertes attendues (x1000)", 0) / 1000 for r in results]
    boots = sorted(sum(vals[rng.randrange(m)] for _ in range(m)) / m for _ in range(1000))
    out["  IC 95 % (bootstrap par match)"] = f"[{boots[25]:.2f} ; {boots[974]:.2f}]"
    out["pertes attendues par tranche de baisse, par match"] = {
        b: f"{c[f'baisse|{b}|pertes attendues (x1000)'] / 1000 / m:.2f} sur {c[f'baisse|{b}'] / m:.1f} passes"
        for b in ("hausse", "0.0-0.1", "0.1-0.2", "0.2-0.3", ">=0.3")}
    return out


def _boot(pairs, rng, n=1000) -> tuple[float, float, float]:
    est = sum(a for a, _ in pairs) / max(1e-9, sum(b for _, b in pairs))
    vals = []
    for _ in range(n):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        vals.append(sum(a for a, _ in s) / max(1e-9, sum(b for _, b in s)))
    vals.sort()
    return est, vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def _share(results, rng, num: str, den: str) -> str:
    pairs = [(r["compteurs"].get(num, 0), r["compteurs"].get(den, 0)) for r in results]
    est, lo, hi = _boot(pairs, rng)
    return f"{100 * est:.1f} % [{100 * lo:.1f} ; {100 * hi:.1f}] ({sum(a for a, _ in pairs)} / {sum(b for _, b in pairs)})"


def analyse(results: list[dict]) -> dict:
    rng = random.Random(20261215)
    c: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
    m = len(results)
    out: dict = {"matchs": m, "compteurs par match": {k: round(v / m, 3) for k, v in sorted(c.items())}}
    kinds = ("même passe", "autre passe", "conduite", "tir")
    for tag, den in (("tous", "passes jugées après la rotation"), ("partie", None), ("renoncée", None)):
        total = sum(v for k, v in c.items() if k.startswith(f"rejeu|{tag}|") and "rotation" not in k)
        for r in results:  # dénominateur par match pour l'IC
            r["compteurs"][f"_den|{tag}"] = sum(v for k, v in r["compteurs"].items()
                                                if k.startswith(f"rejeu|{tag}|") and "rotation" not in k)
        out[f"rejeu, passes {tag} ({total})"] = {k: _share(results, rng, f"rejeu|{tag}|{k}", f"_den|{tag}") for k in kinds}
        out[f"rejeu, passes {tag} ({total})"]["nouvelle rotation"] = _share(
            results, rng, f"rejeu|{tag}|nouvelle rotation", f"_den|{tag}")
    out["changement d'avis par tranche de baisse (rejeu : autre que la même passe)"] = {
        b: f"{100 * (1 - c[f'rejeu|baisse {b}|même passe'] / max(1, c[f'baisse|{b}'])):.1f} % sur {c[f'baisse|{b}']}"
        for b in ("hausse", "0.0-0.1", "0.1-0.2", "0.2-0.3", ">=0.3")}
    flat = c["baisse|hausse"] + c["baisse|0.0-0.1"]
    kept = c["rejeu|baisse hausse|même passe"] + c["rejeu|baisse 0.0-0.1|même passe"]
    out["critère 2 : changement d'avis sans baisse (hausse ou 0 à 0,1 ; seuil 20 % au plus)"] = \
        f"{100 * (1 - kept / max(1, flat)):.1f} % sur {flat}"
    rates = [1 - c[f"rejeu|baisse {b}|même passe"] / max(1, c[f"baisse|{b}"])
             for b in ("hausse", "0.1-0.2", "0.2-0.3", ">=0.3")]
    out["critère 3 : croissant (hausse <= 0,1-0,2 <= 0,2-0,3 <= 0,3 et plus) et 0,3 et plus >= 50 %"] = \
        all(a <= b for a, b in zip(rates, rates[1:])) and rates[-1] >= 0.5
    out["contrôle de la sonde (redécision réelle identique au rejeu)"] = \
        f"{c['contrôle : redécision réelle identique au rejeu']} / {c['contrôle : redécisions réelles comparées']}"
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
    parser.add_argument("--apres", action="store_true", help="moteur corrigé (ticket L156)")
    parser.add_argument("--repli", action="store_true", help="repli (B) du ticket L156")
    parser.add_argument("--analyse-repli")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
        return
    if args.analyse_repli:
        with open(args.analyse_repli, encoding="utf-8") as f:
            _print(analyse_fallback(json.load(f)["matchs"]))
        return
    if args.neutre:
        for i in (0, 1, 2):
            a, b = play(i, 10.0, True, args.apres, args.repli), play(i, 10.0, False, args.apres, args.repli)
            print(f"match {i}, 10 min : empreintes identiques avec et sans sonde :", a["empreinte"] == b["empreinte"])
            print(a["compteurs"])
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs, 12))  # 12 processus au plus sur le PC
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    run = _play_fallback if args.repli else _play_after if args.apres else play
    if workers == 1:
        results = [run(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(run, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse_fallback(results) if args.repli else analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
