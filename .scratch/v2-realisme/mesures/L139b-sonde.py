r"""Ticket L139b : sonde hors moteur (aucun tirage, aucune écriture dans l'état du match) sur le tir et l'arrêt.

Elle enveloppe, dans l'espace de noms de `v2engine.match` seulement :
- `post_shot_xg` : retient la dernière valeur (xG après frappe de l'arrêt en cours) ;
- `save_outcome` : relève la chance lue par l'issue de l'arrêt (`flight.chance`, modèle du 28a), l'xG après frappe du même
  arrêt, la note de Handling et l'issue (K1) ;
- `one_on_one` : relève, à chaque tir, s'il est jugé en face-à-face (témoin T1) ;
- `occasion_quality` : appelée une fois par tir (trace) ; calcule en plus, sur des copies du gardien, la chance de but
  avec Eccentricity 25, 40, 99 (K2) et One on Ones 25 et 90 (T1). `occasion_quality` ne tire rien.

Utilisation : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L139b-sonde.py 0 100 sortie.json`
Imprime l'empreinte de chaque match (`scripts.mesure_passes_contrees.fingerprint`), à comparer au L139a."""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

sys.path.insert(0, ".")


def _variant(keeper, **notes):
    attributes = dict(keeper.attributes)
    attributes.update(notes)
    return replace(keeper, attributes=attributes)


def one(i):
    from ligue1sim.clubs import load_clubs
    from scripts.measure_v2 import AUDIT_SEED, CLUBS_PATH, TICK_S
    from scripts.mesure_passes_contrees import fingerprint
    from v2engine import match

    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    real = {name: getattr(match, name) for name in ("post_shot_xg", "save_outcome", "one_on_one", "occasion_quality")}
    state = {"psxg": None}
    saves, shots = [], []

    def post_shot_xg(*args, **kwargs):
        value = real["post_shot_xg"](*args, **kwargs)
        state["psxg"] = value
        return value

    def save_outcome(*args):
        outcome = real["save_outcome"](*args)
        chance, origin = args[0], args[1]
        saves.append({"chance": chance, "psxg": state["psxg"], "handling": args[3] if len(args) > 3 else None,
                      "issue": outcome, "x": origin.x, "y": origin.y})
        state["psxg"] = None
        return outcome

    def occasion_quality(player, goal, keeper, opponents, mates=()):
        value = real["occasion_quality"](player, goal, keeper, opponents, mates)
        row = {"q": value, "x": player.position.x, "y": player.position.y}
        if keeper is not None and keeper.attributes:
            for note in (25, 40, 99):
                row[f"ecc{note}"] = real["occasion_quality"](player, goal, _variant(keeper, Eccentricity=note),
                                                             opponents, mates)
            for note in (25, 90):
                row[f"oo{note}"] = real["occasion_quality"](player, goal, _variant(keeper, **{"One on Ones": note}),
                                                            opponents, mates)
        shots.append(row)
        return value

    match.post_shot_xg, match.save_outcome = post_shot_xg, save_outcome
    match.occasion_quality = occasion_quality
    # le face-à-face est jugé après l'enregistrement du tir (`record` puis `one_on_one`) : on le rattache au tir suivant
    # relevé, dans l'ordre des appels ; `one_on_one` n'est appelé que si le gardien existe (ligne de `keeper_profile`)
    faces = []
    def oo_logged(shooter, goal, defenders):
        value = real["one_on_one"](shooter, goal, defenders)
        faces.append((len(shots) - 1, value))
        return value

    match.one_on_one = oo_logged
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, tick_seconds=TICK_S, observer=lambda *a: None)
    finally:
        for name, fn in real.items():
            setattr(match, name, fn)
    for rank, value in faces:
        if 0 <= rank < len(shots):
            shots[rank]["face"] = value
    return {"saves": saves, "shots": shots}, fingerprint(trace)[:16]


if __name__ == "__main__":
    start, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(min(19, n)) as pool:
        parts = list(pool.map(one, range(start, start + n)))
    for k, (_, empreinte) in enumerate(parts):
        print(start + k, empreinte)
    data = {"saves": [s for part, _ in parts for s in part["saves"]],
            "shots": [s for part, _ in parts for s in part["shots"]]}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f)
    print(len(data["saves"]), "arrêts", len(data["shots"]), "tirs")
