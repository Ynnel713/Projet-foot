"""L126 (diagnostic, mesure seule, moteur inchangé) : Teamwork contre Work Rate, double comptage ?

Profil forcé comme `scripts.measure_v2.run` (une équipe à 99, l'autre à 11, affiche jouée deux fois, rôles inversés,
même graine). À chaque pas, pour chaque joueur de champ : distance parcourue (déplacement réel), bande de vitesse,
activité (rôle et action de l'intention du pas), allure demandée (`Intention.intensity`, part de la vitesse max) ;
agrégé par niveau (haut, bas). Sert à décomposer l'écart 99 - 11 de distance en « décision » (temps passé et
distance dans chaque activité, nombre de départs) et « allure » (vitesse par activité, allure demandée).

Usage (PC) : .venv\\Scripts\\python.exe -m .scratch... n'est pas un module : lancer
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L126-decomposition.py "Teamwork" 100 --processus 19 --json f.json
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\L126-decomposition.py --analyse f.json
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.measure_v2 import AUDIT_SEED, _force_attribute, pick_best_formation  # noqa: E402
from v2engine import match  # noqa: E402

DIST_BINS = ((1.0, "< 1 m"), (2.0, "1-2 m"), (4.0, "2-4 m"), (9.0, "4-9 m"), (math.inf, ">= 9 m"))
RETURN_GROUPS = {"replacement": "retour sans ballon", "tenir sa place": "retour en possession"}
BANDS = ((2.0, "marche <7,2"), (4.0, "trot 7,2-14,4"), (5.5, "course 14,4-19,8"), (math.inf, "rapide >19,8"))


def _activity(intent) -> str:
    if intent is None:
        return "inconnue"
    role, action = intent
    if role == "replacement":
        return f"replacement|{action}"
    return role


def play(args) -> dict:
    i, profile = args
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    k = i // 2
    random.seed(AUDIT_SEED + k)
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    high = "home" if i % 2 == 0 else "away"
    team_of = {p.name: "home" for p in pick_best_formation(home).players}
    team_of.update({p.name: "away" for p in pick_best_formation(away).players})
    unforce = _force_attribute(profile, high, team_of)
    intent: dict[str, tuple] = {}
    demanded: dict[str, float] = {}
    gap: dict[str, float | None] = {}
    dem_d = Counter()  # (niveau, groupe de retour, tranche de distance à sa cible) -> somme allure * dt
    time_d = Counter()
    real_think = match.think

    def think(player, *a, **kw):
        it = real_think(player, *a, **kw)
        intent[player.name] = (it.role, it.action)
        demanded[player.name] = it.intensity
        gap[player.name] = it.distance_m
        return it

    dist = Counter()  # (niveau, activité, bande) -> m
    time_s = Counter()  # (niveau, activité) -> s
    starts = Counter()  # (niveau, activité) -> départs (entrée dans l'activité)
    dem = Counter()  # (niveau, activité) -> somme allure demandée * dt
    players_n = Counter()
    last: dict[str, tuple] = {}
    prev_act: dict[str, str] = {}
    state = {"t": None}

    def observer(now_s, players, ball, scoring_team):
        dt = None if state["t"] is None else now_s - state["t"]
        state["t"] = now_s
        for p in players:
            if p.poste == "GK":
                continue
            lv = "haut" if p.team == high else "bas"
            pos = (p.position.x, p.position.y)
            if dt and p.name in last:
                d = math.hypot(pos[0] - last[p.name][0], pos[1] - last[p.name][1])
                v = d / dt
                if v < 12.0:  # téléportation (remise en jeu, mi-temps) exclue
                    act = _activity(intent.get(p.name))
                    band = next(name for lim, name in BANDS if v < lim)
                    dist[f"{lv}|{act}|{band}"] += d
                    time_s[f"{lv}|{act}"] += dt
                    dem[f"{lv}|{act}"] += demanded.get(p.name, 0.0) * dt
                    it = intent.get(p.name)
                    grp = RETURN_GROUPS.get(it[0]) if it else None
                    if grp is not None and gap.get(p.name) is not None:
                        b = next(name for lim, name in DIST_BINS if gap[p.name] < lim)
                        dem_d[f"{lv}|{grp}|{b}"] += demanded.get(p.name, 0.0) * dt
                        time_d[f"{lv}|{grp}|{b}"] += dt
                    if prev_act.get(p.name) != act:
                        starts[f"{lv}|{act}"] += 1
                    prev_act[p.name] = act
            last[p.name] = pos
        if not players_n:
            for p in players:
                if p.poste != "GK":
                    players_n["haut" if p.team == high else "bas"] += 1

    match.think = think
    try:
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=observer)
    finally:
        match.think = real_think
        unforce()
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "joueurs": dict(players_n), "dist": dict(dist), "temps": dict(time_s), "departs": dict(starts),
            "allure": dict(dem), "allure_distance": dict(dem_d), "temps_distance": dict(time_d)}


def analyse(results: list[dict]) -> None:
    n = len(results)
    acts = sorted({k.split("|", 1)[1].rsplit("|", 1)[0] for r in results for k in r["dist"]})
    def per_player(r, lv, value):
        return value / max(1, r["joueurs"].get(lv, 10))

    def series(fn):  # écart haut - bas par match, par joueur
        return [fn(r, "haut") - fn(r, "bas") for r in results]

    def ci(xs):
        m = statistics.fmean(xs)
        h = 1.96 * statistics.stdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else float("nan")
        return f"{m:+.1f} [{m - h:+.1f} ; {m + h:+.1f}]"

    def mean_lv(fn, lv):
        return statistics.fmean(fn(r, lv) for r in results)

    def tot(r, lv):
        return per_player(r, lv, sum(v for k, v in r["dist"].items() if k.startswith(lv + "|")))
    print(f"{n} matchs ; écart haut - bas par joueur et par match, IC95")
    print(f"distance totale (m) : haut {mean_lv(tot, 'haut'):.0f}, bas {mean_lv(tot, 'bas'):.0f}, écart {ci(series(tot))}")
    for _, band in BANDS:
        f = lambda r, lv, b=band: per_player(r, lv, sum(v for k, v in r["dist"].items() if k.startswith(lv + "|") and k.endswith("|" + b)))
        print(f"  bande {band:18} haut {mean_lv(f, 'haut'):7.0f}  bas {mean_lv(f, 'bas'):7.0f}  écart {ci(series(f))}")
    print("par activité : distance (m), temps (s), départs, vitesse réelle (m/s), allure demandée (part)")
    for a in acts:
        fd = lambda r, lv, a=a: per_player(r, lv, sum(v for k, v in r["dist"].items() if k.startswith(f"{lv}|{a}|")))
        ft = lambda r, lv, a=a: per_player(r, lv, r["temps"].get(f"{lv}|{a}", 0.0))
        fs = lambda r, lv, a=a: per_player(r, lv, r["departs"].get(f"{lv}|{a}", 0))
        if mean_lv(fd, "haut") + mean_lv(fd, "bas") < 50:
            continue
        def speed(lv, a=a, fd=fd, ft=ft):
            d = sum(fd(r, lv) for r in results); t = sum(ft(r, lv) for r in results)
            return d / t if t else float("nan")
        def allure(lv, a=a):
            s = sum(r["allure"].get(f"{lv}|{a}", 0.0) for r in results); t = sum(r["temps"].get(f"{lv}|{a}", 0.0) for r in results)
            return s / t if t else float("nan")
        print(f"- {a}")
        print(f"    distance  haut {mean_lv(fd, 'haut'):6.0f}  bas {mean_lv(fd, 'bas'):6.0f}  écart {ci(series(fd))}")
        print(f"    temps     haut {mean_lv(ft, 'haut'):6.0f}  bas {mean_lv(ft, 'bas'):6.0f}  écart {ci(series(ft))}")
        print(f"    départs   haut {mean_lv(fs, 'haut'):6.1f}  bas {mean_lv(fs, 'bas'):6.1f}  écart {ci(series(fs))}")
        print(f"    vitesse   haut {speed('haut'):.2f}  bas {speed('bas'):.2f} ; allure demandée haut {allure('haut'):.3f}  bas {allure('bas'):.3f}")


def analyse_distance(results: list[dict]) -> None:
    """Allure demandée à distance égale de sa cible (sa place), par rôle de retour : sépare l'effet d'allure (à
    situation égale) de l'effet de mélange (temps passé à chaque distance) ; ajout après le blocage du QC du L126."""
    if not results or "allure_distance" not in results[0]:
        return
    print("allure demandée à distance égale de sa place (rôles de retour) : haut / bas (écart) ; part du temps haut / bas")
    for grp in RETURN_GROUPS.values():
        print(f"- {grp}")
        tot = {lv: sum(v for r in results for k, v in r["temps_distance"].items() if k.startswith(f"{lv}|{grp}|"))
               for lv in ("haut", "bas")}
        for _, b in DIST_BINS:
            row = {}
            for lv in ("haut", "bas"):
                a = sum(r["allure_distance"].get(f"{lv}|{grp}|{b}", 0.0) for r in results)
                t = sum(r["temps_distance"].get(f"{lv}|{grp}|{b}", 0.0) for r in results)
                row[lv] = (a / t if t else float("nan"), t / tot[lv] if tot[lv] else 0.0)
            (ah, th), (ab, tb) = row["haut"], row["bas"]
            rel = f"{ah / ab - 1:+.0%}" if ab and ab == ab and ab > 0 else "n.d."
            print(f"    {b:7} allure {ah:.3f} / {ab:.3f} ({rel}) ; temps {th:.0%} / {tb:.0%}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("profil", nargs="?")
    ap.add_argument("matchs", type=int, nargs="?", default=2)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json")
    ap.add_argument("--analyse")
    a = ap.parse_args()
    if a.analyse:
        data = json.loads(Path(a.analyse).read_text(encoding="utf-8"))["matchs"]
        analyse(data)
        analyse_distance(data)
        return
    t0 = time.perf_counter()
    jobs = [(i, a.profil) for i in range(a.matchs)]
    if a.processus > 1:
        with ProcessPoolExecutor(a.processus) as ex:
            results = list(ex.map(play, jobs))
    else:
        results = [play(j) for j in jobs]
    if a.json:
        Path(a.json).write_text(json.dumps({"profil": a.profil, "matchs": results}, ensure_ascii=False), encoding="utf-8")
    analyse(results)
    analyse_distance(results)
    print(f"durée {time.perf_counter() - t0:.0f} s")


if __name__ == "__main__":
    main()
