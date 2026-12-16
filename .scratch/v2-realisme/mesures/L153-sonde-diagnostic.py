r"""Sonde du ticket v2-realisme/L153 (diagnostic demandé par Fred, niveau 1 ; moteur inchangé, lecture seule, aucun tirage).

Seuils de lecture figés par Fred avant exécution (avis du 15/12/2026) :
- M1 : au moins 70 % de la baisse des tirs (avant -> après) vient de la cellule « ligne libre (cône vide), 25 m ou moins,
  pression au tir > 0, gardien en FACE_A_FACE » de la série avant ; sinon défaut à diagnostiquer. La décomposition par
  cellule (cône, pression, état du gardien, tranche de distance) est donnée en entier.
- M2 : pour les tirs de la cellule M1 (série avant), chance de but vue par le tireur (`shooting.occasion_quality`) avec
  le gardien réel moins la même avec le gardien immobile à son point de placement (`gardien.placement`) : médiane > 0 ->
  mécanisme « gardien en mouvement, frappe plus attractive » établi ; médiane < 0 -> chemin causal inconnu (niveau 3).
- M3 : part des tirs en face-à-face (après : nouvelle définition ; avant : D4b, cône vide et pression nulle) dont le
  tireur, dans les 2 s avant le tir (fenêtre d'observation), a porté le ballon à 25 m ou moins sous pression > 0 ;
  part après nettement supérieure à la part avant -> les face-à-face supplémentaires sont expliqués.
- Contrôle : durée médiane d'un épisode FACE_A_FACE du gardien ; pression nulle sur 100 % des tirs D1 (après).

Enveloppes : `match.one_on_one` (appel du tir, match.py:1385, résultat rendu tel quel) et `match.think` (état du gardien
et porteur à chaque pas, résultat rendu tel quel). Calculs de la sonde par fonctions pures de `shooting` et `gardien`.

Usage (PC, depuis la racine du dépôt ou du worktree, 12 processus au plus) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L153-sonde-diagnostic.py 100 --processus 12 --json f.json
  lecture : ... L153-sonde-diagnostic.py --comparer avant.json apres.json
  neutralité : ... L153-sonde-diagnostic.py --neutre"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from collections import defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.graines_validation import check_series  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import gardien, match  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.shooting import ONE_ON_ONE_RANGE_M, block_probability, occasion_quality, shot_pressure  # noqa: E402

WINDOW_S = 2.0  # fenêtre d'observation de M3 (Fred), pas une constante du jeu
FACE = "face-à-face"
def band(distance: float) -> str:
    if distance < 11.0:
        return "< 11 m"
    if distance < 18.0:
        return "11-18 m"
    return "18-25 m" if distance <= ONE_ON_ONE_RANGE_M else "> 25 m"


class Probe:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.keeper_reason: dict[str, str] = {}
        self.history: dict[str, deque] = defaultdict(deque)  # gardien -> (instant s, porteur, porteur pressé à 25 m)
        self.face_since: dict[str, float] = {}
        self.last_now: dict[str, float] = {}
        self.episodes: list[float] = []  # durée des épisodes FACE_A_FACE (s), de la première à la dernière décision

    def think(self, real):
        def wrapped(player, ball, players, minute, *args, **kwargs):
            out = real(player, ball, players, minute, *args, **kwargs)
            if player.poste == "GK":
                name, now = player.name, minute * 60.0
                self.keeper_reason[name] = out.reason
                if out.reason.startswith(FACE):
                    self.face_since.setdefault(name, now)
                elif name in self.face_since:
                    self.episodes.append(self.last_now[name] - self.face_since.pop(name))
                self.last_now[name] = now
                holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
                pressed = False
                if holder is not None and holder.team != player.team and holder.poste != "GK":
                    goal = gardien.own_goal(player.team)
                    mates = [p for p in players if p.team == player.team]
                    pressed = (holder.position.distance_to(goal) <= ONE_ON_ONE_RANGE_M
                               and shot_pressure(holder, goal, mates) > 0.0)
                hist = self.history[name]
                hist.append((now, holder.name if holder is not None else None, pressed))
                while hist and now - hist[0][0] > WINDOW_S + 1.0:
                    hist.popleft()
            return out
        return wrapped

    def face(self, real):
        def wrapped(shooter, goal, defenders):
            result = real(shooter, goal, defenders)
            frame = sys._getframe(1).f_locals
            shots, keeper, players, now = frame.get("shots"), frame.get("keeper"), frame.get("players"), frame.get("now_s")
            distance = shooter.position.distance_to(goal)
            pressure = shot_pressure(shooter, goal, defenders)
            cone_empty = block_probability(shooter, goal, defenders) == 0.0
            state = self.keeper_reason.get(keeper.name, "") if keeper is not None else ""
            mates = [p for p in (players or []) if p.team == shooter.team and p.name != shooter.name]
            xg_real = xg_placed = None
            if keeper is not None:
                xg_real = occasion_quality(shooter, goal, keeper, list(defenders), mates)
                placed = replace(keeper, position=gardien.placement(keeper, shooter.position), velocity=Vec2(0.0, 0.0))
                others = [placed if d.name == keeper.name else d for d in defenders]
                xg_placed = occasion_quality(shooter, goal, placed, others, mates)
            pressed_before = None
            if keeper is not None and now is not None:
                pressed_before = any(h == shooter.name and p for t, h, p in self.history[keeper.name]
                                     if 0.0 <= now - t <= WINDOW_S)
            self.rows.append({"rang": len(shots) - 1 if shots is not None else None, "distance": round(distance, 2),
                              "d1": bool(result), "cone_vide": cone_empty, "pression": round(pressure, 3),
                              "gardien_face": state.startswith(FACE), "xg_reel": xg_real, "xg_place": xg_placed,
                              "presse_avant": pressed_before})
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved_face, saved_think = match.one_on_one, match.think
    if probe_on:
        match.one_on_one, match.think = probe.face(saved_face), probe.think(saved_think)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        match.one_on_one, match.think = saved_face, saved_think
    probe.episodes.extend(probe.last_now[k] - v for k, v in probe.face_since.items())
    rows = []
    for r in probe.rows:
        shot = trace.shots[r["rang"]] if r["rang"] is not None and 0 <= r["rang"] < len(trace.shots) else None
        r["issue"] = None if shot is None else shot.outcome
        rows.append(r)
    return {"match": i, "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals,
            "tirs en jeu": len(trace.shots), "tirs relevés": rows, "épisodes face-à-face (s)": probe.episodes}


def cell(r: dict) -> tuple:
    free = r["cone_vide"] and r["distance"] <= ONE_ON_ONE_RANGE_M
    return ("ligne libre" if free else "cône occupé ou > 25 m", "pression > 0" if r["pression"] > 0 else "pression nulle",
            "gardien FACE" if r["gardien_face"] else "gardien autre", band(r["distance"]))


def m1_cell(r: dict) -> bool:
    return (r["cone_vide"] and r["distance"] <= ONE_ON_ONE_RANGE_M and r["pression"] > 0 and r["gardien_face"])


def summary(results: list[dict]) -> dict:
    rows = [r for res in results for r in res["tirs relevés"]]
    episodes = [e for res in results for e in res["épisodes face-à-face (s)"]]
    d1 = [r for r in rows if r["d1"]]
    out = {"matchs": len(results), "buts": sum(res["buts"] for res in results), "tirs": len(rows),
           "D1 (face-à-face au tir)": len(d1),
           "D1 à pression nulle (part)": (sum(r["pression"] == 0 for r in d1) / len(d1)) if d1 else None,
           "épisodes FACE_A_FACE": len(episodes),
           "épisode FACE_A_FACE, durée médiane (s)": round(statistics.median(episodes), 3) if episodes else None,
           "épisode FACE_A_FACE, part d'une seule décision (0 s)": (sum(e == 0.0 for e in episodes) / len(episodes)) if episodes else None}
    return out


def compare(before: list[dict], after: list[dict]) -> dict:
    rb = [r for res in before for r in res["tirs relevés"]]
    ra = [r for res in after for r in res["tirs relevés"]]
    out: dict = {"avant": summary(before), "après": summary(after)}
    drop = len(rb) - len(ra)
    cb, ca = defaultdict(int), defaultdict(int)
    for r in rb:
        cb[cell(r)] += 1
    for r in ra:
        ca[cell(r)] += 1
    table = {}
    for key in sorted(set(cb) | set(ca)):
        table[" | ".join(key)] = f"avant {cb[key]}, après {ca[key]}, écart {ca[key] - cb[key]:+d}"
    out["décomposition des tirs (cône, pression, gardien, distance)"] = table
    n_b, n_a = sum(map(m1_cell, rb)), sum(map(m1_cell, ra))
    free_pressed = lambda r: r["cone_vide"] and r["distance"] <= ONE_ON_ONE_RANGE_M and r["pression"] > 0  # noqa: E731
    f_b, f_a = sum(map(free_pressed, rb)), sum(map(free_pressed, ra))
    out["M1"] = {"baisse totale des tirs": drop,
                 "cellule M1 (ligne libre, <= 25 m, pression > 0, gardien FACE)": f"avant {n_b}, après {n_a}",
                 "part de la baisse dans la cellule M1 (seuil 70 %)":
                     f"{100 * (n_b - n_a) / drop:.0f} %" if drop > 0 else "-",
                 "ligne libre, <= 25 m, pression > 0 (tout état du gardien)": f"avant {f_b}, après {f_a}",
                 "part de la baisse dans cette cellule élargie": f"{100 * (f_b - f_a) / drop:.0f} %" if drop > 0 else "-",
                 "reste des tirs (hors cellule élargie)": f"avant {len(rb) - f_b}, après {len(ra) - f_a}"}
    gaps = [r["xg_reel"] - r["xg_place"] for r in rb if m1_cell(r) and r["xg_reel"] is not None]
    out["M2 (cellule M1, série avant)"] = {
        "tirs": len(gaps),
        "écart médian xG gardien réel - gardien placé (seuil > 0)": round(statistics.median(gaps), 4) if gaps else None,
        "écart moyen": round(statistics.fmean(gaps), 4) if gaps else None,
        "part des écarts > 0": f"{100 * sum(g > 0 for g in gaps) / len(gaps):.0f} %" if gaps else None,
        "xG moyen gardien réel": round(statistics.fmean(r["xg_reel"] for r in rb if m1_cell(r)), 4) if gaps else None,
        "xG moyen gardien placé": round(statistics.fmean(r["xg_place"] for r in rb if m1_cell(r)), 4) if gaps else None}
    face_b = [r for r in rb if r["cone_vide"] and r["distance"] <= ONE_ON_ONE_RANGE_M and r["pression"] == 0]
    face_a = [r for r in ra if r["d1"]]
    share = lambda rows: (sum(bool(r["presse_avant"]) for r in rows) / len(rows)) if rows else None  # noqa: E731
    out["M3 (porteur pressé à 25 m ou moins dans les 2 s avant le tir)"] = {
        "avant, D4b": f"{len(face_b)} tirs, part {100 * share(face_b):.1f} %" if face_b else "-",
        "après, D1": f"{len(face_a)} tirs, part {100 * share(face_a):.1f} %" if face_a else "-"}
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
    parser.add_argument("--comparer", nargs=2, metavar=("AVANT", "APRES"))
    parser.add_argument("--neutre", action="store_true")
    args = parser.parse_args(argv)
    if args.comparer:
        with open(args.comparer[0], encoding="utf-8") as f:
            before = json.load(f)["matchs"]
        with open(args.comparer[1], encoding="utf-8") as f:
            after = json.load(f)["matchs"]
        _print(compare(before, after))
        return
    if args.neutre:
        a, b = play(0, 10.0, True), play(0, 10.0, False)
        print("empreintes identiques avec et sans sonde (match 0, 10 min) :", a["empreinte"] == b["empreinte"])
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs, 12))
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
    _print(summary(results))
    print("durée (min) :", round((time.perf_counter() - started) / 60.0, 1))


if __name__ == "__main__":
    main(sys.argv[1:])
