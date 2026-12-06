r"""Sonde du lot L38a (hors moteur) : chaque passe jouée (`match.pass_launch`, remises comprises) avec sa situation, la
chance de précision de l'ancien modèle (tout ou rien, recalculée ici avec ses constantes), les écarts-types de la nouvelle
loi, l'écart tiré au point idéal (en travers et en longueur) et la suite : premier joueur qui prend le ballon (receveur,
partenaire, adversaire) ou ballon mort. Sert à caler la zone du receveur (`RECEIVER_CATCH_MPS`) et le niveau des écarts.

Utilisation (PowerShell, à la racine) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L38a-sonde-passes.py 38 sortie.json`."""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def _old_accuracy(possession, passer, target, opponents, backheel, one_touch, lofted, cross):
    """Chance de précision du modèle tout ou rien (avant L38a), constantes d'alors."""
    from v2engine.attributes import duel_probability
    skill = possession.execution_note(passer, target, backheel, lofted, cross)
    d = passer.position.distance_to(target.position)
    per_m = 0.8 if lofted else 1.8
    diff = 10.0 + per_m * max(0.0, d - 10.0)
    diff += 15.0 * possession.pressure(passer, opponents) * possession.composure_factor(passer)
    if any(target.position.distance_to(o.position) < 2.0 for o in opponents):
        diff += 10.0
    diff += 20.0 if backheel else 0.0
    acc = duel_probability(skill, diff, baseline=0.5, amplitude=0.47, min_prob=0.05, max_prob=0.98)
    return acc * possession.one_touch_precision(passer) if one_touch else acc


def one(i):
    from ligue1sim.clubs import load_clubs
    from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH, TICK_S
    from v2engine import match, possession

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    rows, pending = [], {}
    real_launch, real_step = match.pass_launch, match._step_ball

    def pass_launch(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False):
        aerial = lofted or cross
        cap = possession._speed_cap_mps(passer, lofted)
        d = passer.position.distance_to(target.position)
        t = possession.pass_travel_s(d, cap)
        ideal = target.position + target.velocity * (t * possession.dosage_quality(passer, cross))
        sd, sl = possession.pass_error_sigmas(passer, target, opponents, backheel, one_touch, aerial, cross)
        velocity, aim = real_launch(passer, target, opponents, backheel, one_touch, lofted, cross=cross)
        axis = (ideal - passer.position)
        length = max(1e-9, axis.length())
        ux, uy = axis.x / length, axis.y / length
        off = aim - ideal
        row = {"d": d, "t": t, "lofted": aerial, "cross": cross, "backheel": backheel, "one_touch": one_touch,
               "gk": passer.poste == "GK", "note": possession.execution_note(passer, target, backheel, aerial, cross),
               "pressure": possession.pressure(passer, opponents) * possession.composure_factor(passer),
               "old": _old_accuracy(possession, passer, target, opponents, backheel, one_touch, aerial, cross),
               "new": possession.pass_accuracy_probability(passer, target, opponents, backheel, one_touch, aerial, cross),
               "sd": sd, "sl": sl, "ideal_d": length,
               "lon": off.x * ux + off.y * uy, "lat": -off.x * uy + off.y * ux,
               "marked": any(target.position.distance_to(o.position) < 2.0 for o in opponents),
               "receiver": target.name, "team": passer.team, "out": None}
        rows.append(row)
        pending["row"] = row
        return velocity, aim

    def step(ball, dt, players, now_s=0.0, *args, **kwargs):
        result = real_step(ball, dt, players, now_s, *args, **kwargs)
        row = pending.get("row")
        if row is not None and row["out"] is None:
            if ball.holder is not None:
                holder = next(p for p in players if p.name == ball.holder)
                row["out"] = "receveur" if holder.name == row["receiver"] else \
                    "partenaire" if holder.team == row["team"] else "adversaire"
            elif getattr(ball, "restart", None) is not None or result is not None:
                restart = getattr(ball, "restart", None)
                row["out"] = "mort, à nous" if restart is not None and restart.team == row["team"] else "mort, à eux"
            if row["out"] is not None:
                pending.pop("row", None)
        return result

    match.pass_launch, match._step_ball = pass_launch, step
    random.seed(AUDIT_SEED + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    match.simulate_match(home, away, duration_minutes=90.0, tick_seconds=TICK_S)
    return rows


if __name__ == "__main__":
    n, out = int(sys.argv[1]), sys.argv[2]
    with ProcessPoolExecutor(19) as pool:
        rows = [r for part in pool.map(one, range(n)) for r in part]
    json.dump(rows, open(out, "w", encoding="utf-8"))
    print(len(rows), "passes")
