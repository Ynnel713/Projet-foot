r"""Sonde du ticket v2-realisme/L147 (diagnostic, moteur inchangé, lecture seule) : définition du face-à-face.

Critères déclarés avant la série (ticket) :
- G1 : part des tirs en face-à-face selon la définition actuelle (`shooting.one_on_one` : 25 m ou moins, cône de 1 m vide)
  égale au relevé du L139b (35 %, 35,6 % au rejeu) à 2 points près.
- G2 : définition par course au tireur (aucun défenseur de champ n'atteint le tireur avant le gardien,
  `decision.arrival_s`, sans seuil nouveau) seule (D2) et jointe à la définition actuelle (D3) ; part des tirs, distance
  médiane, qualité moyenne, part de buts ; définition actuelle trop large confirmée si D3 <= la moitié de D1.
- M1 (demandée par Fred, niveau 1, après la série ; calculée sur le même relevé) : D4 = D1 et défenseur de champ le
  plus proche au-delà du rayon de pression du tir (`shooting.shot_pressure`, constantes importées) ; sans seuil.
- G3 : rôle du cône : distance médiane du défenseur de champ le plus proche du tireur, selon chaque définition.

Enveloppe de `match.one_on_one` (appel du tir, match.py:1385) qui rend le résultat tel quel ; issue et qualité du tir lues
après le match dans `trace.shots`. Aucun tirage.

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L147-sonde-face-a-face.py 100 --processus 15 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L147-sonde-face-a-face.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L147-sonde-face-a-face.py --neutre"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.graines_validation import check_series  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.decision import arrival_s  # noqa: E402
from v2engine.shooting import ONE_ON_ONE_RANGE_M, SHOT_PRESSURE_RADIUS, SHOT_PRESSURE_RADIUS_MAX_M  # noqa: E402

GOAL = "but"


class Probe:
    def __init__(self) -> None:
        self.rows: list[list] = []  # [rang du tir, distance, D1, D2, plus proche de champ (m), One on Ones]

    def face(self, real):
        def wrapped(shooter, goal, defenders):
            result = real(shooter, goal, defenders)
            frame = sys._getframe(1).f_locals
            shots, keeper = frame.get("shots"), frame.get("keeper")
            field = [d for d in defenders if d.poste != "GK"]
            nearest = min((shooter.position.distance_to(d.position) for d in field), default=None)
            d2 = None
            if keeper is not None:
                keeper_s = arrival_s(keeper, shooter.position)
                d2 = all(arrival_s(d, shooter.position) > keeper_s for d in field)
            ones = effective_rating(keeper, "One on Ones") if keeper is not None and keeper.attributes else None
            self.rows.append([len(shots) - 1 if shots is not None else None,
                              round(shooter.position.distance_to(goal), 2), bool(result), d2,
                              None if nearest is None else round(nearest, 2), ones])
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = match.one_on_one
    if probe_on:
        match.one_on_one = probe.face(saved)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        match.one_on_one = saved
    rows = []
    for r in probe.rows:
        shot = trace.shots[r[0]] if r[0] is not None and 0 <= r[0] < len(trace.shots) else None
        rows.append(r + [None if shot is None else shot.outcome, None if shot is None else round(shot.quality, 4)])
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals,
            "tirs en jeu": len(trace.shots), "tirs relevés": rows}


def _block(rows, keep, label) -> dict:
    sel = [r for r in rows if keep(r)]
    if not sel:
        return {label: "aucun"}
    n = len(rows)
    return {f"{label} : part des tirs": f"{len(sel)} / {n} ({100 * len(sel) / n:.1f} %)",
            f"{label} : distance médiane (m)": round(statistics.median(r[1] for r in sel), 1),
            f"{label} : défenseur de champ le plus proche, médiane (m)":
                round(statistics.median(r[4] for r in sel if r[4] is not None), 1),
            f"{label} : qualité moyenne": round(statistics.fmean(r[7] for r in sel if r[7] is not None), 3),
            f"{label} : part de buts": f"{100 * sum(r[6] == GOAL for r in sel) / len(sel):.1f} %"}


def analyse(results: list[dict]) -> dict:
    rows = [r for res in results for r in res["tirs relevés"]]
    out: dict = {"matchs": len(results), "buts": sum(r["buts"] for r in results), "tirs relevés": len(rows)}
    in_range = lambda r: r[1] <= ONE_ON_ONE_RANGE_M  # noqa: E731
    d1 = lambda r: r[2]  # noqa: E731
    d2 = lambda r: r[3] is True and in_range(r)  # noqa: E731
    d3 = lambda r: r[2] and r[3] is True  # noqa: E731
    out["G1 (L139b : 35 %, 35,6 % au rejeu)"] = _block(rows, d1, "D1 actuelle")
    g2 = {}
    g2.update(_block(rows, d2, "D2 course au tireur (25 m ou moins)"))
    g2.update(_block(rows, d3, "D3 actuelle et course"))
    g2.update(_block(rows, lambda r: r[2] and r[3] is False, "D1 sans D2 (un défenseur arrive avant le gardien)"))
    n1, n3 = sum(map(d1, rows)), sum(map(d3, rows))
    g2["D3 / D1"] = f"{n3} / {n1} ({100 * n3 / n1:.1f} %)" if n1 else "-"
    g2["DÉFINITION ACTUELLE TROP LARGE (D3 <= D1 / 2)"] = n1 > 0 and n3 <= n1 / 2
    out["G2"] = g2
    radius = lambda r: min(SHOT_PRESSURE_RADIUS_MAX_M, SHOT_PRESSURE_RADIUS[0] * r[1] + SHOT_PRESSURE_RADIUS[1])  # noqa: E731
    d4 = lambda r: r[2] and (r[4] is None or r[4] > radius(r))  # noqa: E731
    m1 = {}
    m1.update(_block(rows, d4, "D4 actuelle et hors du rayon de pression"))
    m1.update(_block(rows, lambda r: r[2] and not d4(r), "D1 sans D4 (défenseur dans le rayon de pression)"))
    n4 = sum(map(d4, rows))
    m1["D4 / D1"] = f"{n4} / {n1} ({100 * n4 / n1:.1f} %)" if n1 else "-"
    out["M1 (Fred)"] = m1
    out["G3 (hors face-à-face, 25 m ou moins)"] = _block(rows, lambda r: in_range(r) and not r[2], "ni D1")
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
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
        return
    if args.neutre:
        a, b = play(0, 10.0, True), play(0, 10.0, False)
        print("empreintes identiques avec et sans sonde (match 0, 10 min) :", a["empreinte"] == b["empreinte"])
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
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
