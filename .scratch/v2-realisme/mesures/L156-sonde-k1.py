r"""Copie du L139a-sonde.py pour le ticket L156 (12 processus au plus sur le PC, seul changement). Sonde du lot L38b, reprise au ticket L139a (passe en profondeur du L40a : `arrival_mps`, `through`) (hors moteur, branchements sans tirage) : chaque passe de jeu (`match.pass_launch` hors remises en
jeu) avec sa situation (longueur, trajet, écarts-types, zone du receveur, écart tiré au point idéal), les adversaires
proches de la ligne passeur -> receveur (avancée, écart à la ligne, distance au receveur), la chance évaluée par le code
(`pass_success_probability`, mêmes drapeaux que la décision) et l'issue, comptée comme l'indicateur de calibration
(`scripts/v2_indicators.py`, tickets 18g et 18h) : premier joueur au contact (`attempt_control`), sinon ballon sorti ou
sifflé avec remise adverse (perdue) ou mort pour soi (non perdue), sinon passe suivante (non perdue).

Utilisation (PowerShell, à la racine) :
`$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L139a-sonde.py DEBUT N sortie.json`."""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")

NEAR_LINE_M = 8.0  # adversaires gardés : à 8 m au plus de la ligne ou du receveur


def one(i):
    from ligue1sim.clubs import load_clubs
    from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH, TICK_S
    from v2engine import match, possession

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    rows, state = [], {"open": None, "restart": False}
    real = {"pass_launch": match.pass_launch, "attempt_control": match.attempt_control,
            "_play_restart": match._play_restart}

    def close(lost, received, how):
        row = state["open"]
        if row is not None:
            row["lost"], row["received"], row["how"] = lost, received, how
            state["open"] = None

    def pass_launch(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False,
                    arrival_mps=possession.IDEAL_ARRIVAL_MPS, through=False):
        close(False, False, "passe suivante")
        aerial = lofted or cross
        if state["restart"]:
            return real["pass_launch"](passer, target, opponents, backheel, one_touch, lofted, cross=cross,
                                          arrival_mps=arrival_mps, through=through)
        cap = possession._speed_cap_mps(passer, lofted)
        d = passer.position.distance_to(target.position)
        t = possession.pass_travel_s(d, cap, arrival_mps)
        ideal = target.position + target.velocity * (t * possession.dosage_quality(passer, cross))
        sd, sl = possession.pass_error_sigmas(passer, target, opponents, backheel, one_touch, aerial, cross, through)
        chance = possession.pass_success_probability(passer, target, opponents, backheel, one_touch, aerial, cross,
                                                     arrival_mps, through)
        accuracy = possession.pass_accuracy_probability(passer, target, opponents, backheel, one_touch, aerial, cross,
                                                       arrival_mps, through)
        velocity, aim = real["pass_launch"](passer, target, opponents, backheel, one_touch, lofted, cross=cross,
                                             arrival_mps=arrival_mps, through=through)
        axis = ideal - passer.position
        length = max(1e-9, axis.length())
        ux, uy = axis.x / length, axis.y / length
        off = aim - ideal
        sx, sy = passer.position.x, passer.position.y
        px, py = target.position.x - sx, target.position.y - sy
        inv = 1.0 / max(1e-9, d)
        dx, dy = px * inv, py * inv
        opps = []
        for o in opponents:
            ox, oy = o.position.x - sx, o.position.y - sy
            along = ox * dx + oy * dy
            gap = abs(-ox * dy + oy * dx)
            to_receiver = o.position.distance_to(target.position)
            if (0.0 < along < d and gap < NEAR_LINE_M) or to_receiver < NEAR_LINE_M:
                opps.append({"n": o.name, "along": along, "gap": gap, "rec": to_receiver,
                             "cut": possession._cut_chance(passer.position, target.position, o)})
        row = {"m": i, "d": d, "t": t, "w": possession.receiver_zone_m(d, cap, arrival_mps), "sd": sd, "sl": sl,
               "lat": -off.x * uy + off.y * ux, "lon": off.x * ux + off.y * uy, "ideal_d": length,
               "lofted": aerial, "cross": cross, "backheel": backheel, "one_touch": one_touch, "through": through,
               "gk": passer.poste == "GK", "note": possession.execution_note(passer, target, backheel, aerial, cross),
               "pressure": possession.pressure(passer, opponents), "chance": chance, "acc": accuracy,
               "team": passer.team, "receiver": target.name, "opp": opps,
               "x": passer.position.x if passer.team == "home" else -passer.position.x,
               "first": None, "lost": None}
        rows.append(row)
        state["open"] = row
        return velocity, aim

    def attempt_control(player, *args, **kwargs):
        controlled = real["attempt_control"](player, *args, **kwargs)
        row = state["open"]
        if row is not None:
            row["first"] = player.name
            close(player.team != row["team"], player.name == row["receiver"] and controlled, "contact")
        return controlled

    def play_restart(*args, **kwargs):
        state["restart"] = True
        try:
            return real["_play_restart"](*args, **kwargs)
        finally:
            state["restart"] = False

    def observer(now_s, players, ball, scoring_team):
        row = state["open"]
        if row is not None and ball.holder is None and ball.receiver is None:
            restart = getattr(ball, "restart", None)
            close(restart is not None and restart.team != row["team"], False, "sans contact")

    match.pass_launch, match.attempt_control, match._play_restart = pass_launch, attempt_control, play_restart
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, tick_seconds=TICK_S, observer=observer)
    finally:
        for name, fn in real.items():
            setattr(match, name, fn)
    close(False, False, "fin")
    from scripts.mesure_passes_contrees import fingerprint  # empreinte du match (L139a : sonde sans effet)
    return rows, fingerprint(trace)[:16]


if __name__ == "__main__":
    start, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(12) as pool:
        parts = list(pool.map(one, range(start, start + n)))
    rows = [r for part, _ in parts for r in part]
    for k, (_, empreinte) in enumerate(parts):
        print(start + k, empreinte)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f)
    print(len(rows), "passes")
