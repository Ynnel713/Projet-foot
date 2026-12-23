"""L57 : repère réel des dégagements et des seconds ballons, StatsBomb (Ligue 1 2015/16, 60 matchs déjà sur le PC, L93b).

Lecture seule, sans téléchargement. Repère du terrain ramené à 105 x 68 m, équipe qui dégage attaquant vers x = 105.
Unité 1 : événement `Clearance` hors gardien, dans les 35 m de son but ; tête (`body_part` Head) ou pied.
  Reprise : équipe du premier événement suivant avec le ballon (`TOUCH`), mort si période finie ou jeu arrêté avant.
  Arrivée : lieu de cet événement (proxy de la retombée : le ballon a pu rouler). Touche : cet événement est une touche.
Unité 2 : duel aérien (`Duel` type Aerial Lost, ou `aerial_won` sur le geste du gagnant). Second ballon : équipe du premier
  événement avec le ballon après le geste du gagnant.
"""
import json
import math
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path("data/externe/statsbomb/events")
TOUCH = {"Pass", "Carry", "Shot", "Dribble", "Clearance", "Interception", "Ball Recovery", "Miscontrol", "Block",
         "Goal Keeper", "Dispossessed"}


def xy(e, team):
    x, y = e["location"][0] * 105 / 120, e["location"][1] * 68 / 80
    return (x, y) if e["team"]["id"] == team else (105 - x, 68 - y)


def secs(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def following(ev, i, same_ok=True):
    e = ev[i]
    for x in ev[i + 1:i + 25]:
        if x["period"] != e["period"]:
            return None
        if x["type"]["name"] in TOUCH and "location" in x and not (x.get("player") == e.get("player") and secs(x) == secs(e)):
            if x["type"]["name"] == "Ball Recovery" and x.get("ball_recovery", {}).get("recovery_failure"):
                continue
            return x
    return None


def one(path):
    ev = json.loads(Path(path).read_text(encoding="utf-8"))
    ev.sort(key=lambda e: e["index"])
    clear, second = [], []
    for i, e in enumerate(ev):
        kind = e["type"]["name"]
        team = e["team"]["id"]
        detail = e.get(kind.lower().replace(" ", "_"), {})
        if kind == "Clearance" and e.get("position", {}).get("name") != "Goalkeeper":
            x, y = xy(e, team)
            n = following(ev, i)
            if x > 35 or n is None:
                continue
            nx, ny = xy(n, team)
            sub = n.get("pass", {}).get("type", {}).get("name")
            clear.append({"tete": detail.get("body_part", {}).get("name") == "Head", "x": x, "y": y, "nx": nx, "ny": ny,
                          "surface": x <= 16.5 and abs(y - 34) <= 20.16, "nous": n["team"]["id"] == team,
                          "touche": sub == "Throw-in", "corner": sub == "Corner",
                          "arret": sub in ("Throw-in", "Corner", "Free Kick", "Goal Kick", "Kick Off"),
                          "dt": secs(n) - secs(e), "presse": bool(e.get("under_pressure"))})
        if detail.get("aerial_won") or (kind == "Pass" and e["pass"].get("aerial_won")):
            n = following(ev, i)
            if n is not None:
                sub = n.get("pass", {}).get("type", {}).get("name")
                second.append({"nous": n["team"]["id"] == team, "arret": sub in ("Throw-in", "Corner", "Free Kick", "Goal Kick"),
                               "dt": secs(n) - secs(e), "geste": kind})
    return {"clear": clear, "second": second}


def ci(ms, key, keep=lambda r: True, which="clear"):
    rows = [[float(key(r)) for r in m[which] if keep(r)] for m in ms]
    rows = [r for r in rows if r]
    n = sum(map(len, rows))
    if not n:
        return "n = 0"
    rng, vals = random.Random(20261223), []
    for _ in range(1000):
        pick = [rows[rng.randrange(len(rows))] for _ in rows]
        vals.append(sum(map(sum, pick)) / sum(map(len, pick)))
    vals.sort()
    return f"{sum(map(sum, rows)) / n:.3f} [{vals[25]:.3f} ; {vals[974]:.3f}] (n = {n})"


def side(r):
    """Angle (degrés) du départ vers l'arrivée par rapport à l'axe du terrain, positif vers la touche du côté du ballon."""
    out = 1.0 if r["y"] >= 34 else -1.0
    return math.degrees(math.atan2(out * (r["ny"] - r["y"]), r["nx"] - r["x"]))


def report(ms, tag=""):
    for label, keep in (("tête, surface", lambda r: r["tete"] and r["surface"]), ("tête, 35 m", lambda r: r["tete"]),
                        ("pied, surface", lambda r: not r["tete"] and r["surface"]), ("pied, 35 m", lambda r: not r["tete"])):
        k = keep
        live = lambda r, k=k: k(r) and not r["arret"]  # noqa: E731
        central = lambda r, k=k: k(r) and abs(r["y"] - 34) <= 9.16  # noqa: E731
        print(f"{tag}{label} : {sum(k(r) for m in ms for r in m['clear']) / len(ms):.2f} par match")
        print("  repris par son équipe, jeu courant", ci(ms, lambda r: r["nous"], live))
        print("  repris par son équipe, remises comprises", ci(ms, lambda r: r["nous"], k))
        print("  sorti en touche", ci(ms, lambda r: r["touche"], k), "; en corner", ci(ms, lambda r: r["corner"], k))
        print("  distance (m), jeu courant", ci(ms, lambda r: math.hypot(r["nx"] - r["x"], r["ny"] - r["y"]), live))
        print("  gain vers l'avant (m)", ci(ms, lambda r: r["nx"] - r["x"], k))
        print("  arrivée dans l'axe (à 9,16 m du milieu), départ dans l'axe",
              ci(ms, lambda r: abs(r["ny"] - 34) <= 9.16, central))
        print("  écart latéral moyen vers sa touche (m)",
              ci(ms, lambda r: (r["ny"] - r["y"]) * (1 if r["y"] >= 34 else -1), k))
        print("  angle à plus de 30° de l'axe, toutes directions", ci(ms, lambda r: abs(side(r)) > 30, k))
        print("  durée jusqu'à la reprise (s)", ci(ms, lambda r: r["dt"], live))


if __name__ == "__main__":
    with ProcessPoolExecutor(10) as pool:
        games = list(pool.map(one, sorted(str(p) for p in ROOT.glob("*.json"))))
    print(len(games), "matchs")
    report(games)
    print("second ballon après un duel aérien, au gagnant du duel, jeu courant",
          ci(games, lambda r: r["nous"], lambda r: not r["arret"], "second"))
    for g in ("Pass", "Clearance", "Miscontrol", "Shot"):
        print("  geste", g, ci(games, lambda r: r["nous"], lambda r, g=g: not r["arret"] and r["geste"] == g, "second"))
