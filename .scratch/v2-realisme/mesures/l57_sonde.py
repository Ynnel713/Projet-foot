"""Sonde du ticket v2-realisme/L57 : dégagements, seconds ballons, ballons laissés descendre ; mesure seule.

Lecture seule, aucun tirage, aucun flux ; empreintes identiques à la référence exigées (`--empreintes`).
D (dégagement) : départ, vitesse, premier toucher suivant (`last_toucher` changé) ou arrêt ; mêmes définitions que
  `l57_reel.py` (reprise = équipe du premier toucher ; arrivée = lieu de ce toucher).
S (second ballon) : après un duel aérien, équipe du premier AUTRE joueur qui touche ; à la première retombée au sol (ou au
  toucher s'il vient avant), joueurs de champ de chaque équipe à 5 et 10 m du ballon.
L (laisser descendre, 43i) : ballon et joueur au choix, né ou non d'une attente du front (L55c), puis premier toucher ;
  à chaque pas, écart du joueur au ballon ; hauteur, premier contact au sol.

  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l57_sonde.py 100 --processus 18 --json F --empreintes REF
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(2, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match, portee  # noqa: E402
from v2engine.anticipation import aerial_attack  # noqa: E402

NAMES = ("_step_ball", "_launch_clearance", "resolve_aerial_duel", "_header_choice", "_head_instant")


def own(p, team):
    """Repère de l'équipe : elle attaque vers x = 105."""
    return (p.x, p.y) if team == "home" else (105.0 - p.x, 68.0 - p.y)


class Probe:
    def __init__(self):
        self.clear, self.second, self.drops, self.open = [], [], [], []
        self.waits, self.now, self.ball, self.players = {}, 0.0, None, []

    def track(self, row, kind, name, team, fresh=True):
        row.update({"fin": None, "sol": None, "_n": name, "_team": team, "_k": kind, "_t": self.now, "_fresh": fresh})
        self.open.append(row)
        return row

    def near(self, team, radius):
        b = self.ball.position
        mine = sum(p.team == team and p.poste != "GK" and p.position.distance_to(b) <= radius for p in self.players)
        return mine, sum(p.team != team and p.poste != "GK" and p.position.distance_to(b) <= radius for p in self.players)

    def step(self, real):
        def wrapped(ball, dt, players, now_s=0.0, *a, **k):
            self.now, self.ball, self.players = now_s, ball, players
            out = real(ball, dt, players, now_s, *a, **k)
            teams = {p.name: p.team for p in players}
            for r in list(self.open):
                who = ball.last_toucher
                touched = who != r["_n"] or (r["_k"] == "L" and (ball.holder == r["_n"] or ball.came_from is not None
                                                                 and ball.last_toucher == r["_n"] and r["_seq"] != r["_n"]))
                me = next((p for p in players if p.name == r["_n"]), None)
                if r["_k"] == "L":
                    touched = who != r["_seq"] or (ball.holder is not None)
                    if me is not None and len(r["pas"]) < 30:
                        r["pas"].append([round(me.position.distance_to(ball.position), 2), round(ball.z, 2),
                                         round(ball.velocity.length(), 1), round(me.velocity.length(), 1)])
                if r["sol"] is None and (ball.landed or touched or ball.restart is not None):
                    r["sol"] = {"dt": round(now_s - r["_t"], 2), "p5": self.near(r["_team"], 5.0),
                                "p10": self.near(r["_team"], 10.0), "rebond": bool(ball.landed) and not touched,
                                "xy": own(ball.position, r["_team"])}
                if ball.restart is not None:
                    r["fin"] = {"q": "arrêt", "type": ball.restart.kind, "nous": ball.restart.team == r["_team"],
                                "dt": round(now_s - r["_t"], 2), "xy": own(ball.restart.spot, r["_team"])}
                elif touched and who is not None:
                    r["fin"] = {"q": "lui" if who == r["_n"] else "nous" if teams.get(who) == r["_team"] else "eux",
                                "nous": teams.get(who) == r["_team"], "dt": round(now_s - r["_t"], 2),
                                "xy": own(ball.position, r["_team"]), "tenu": ball.holder is not None}
                elif now_s - r["_t"] > 20.0 or out is not None:
                    r["fin"] = {"q": "perdu de vue", "nous": False, "dt": 20.0, "xy": own(ball.position, r["_team"])}
                if r["fin"] is not None:
                    self.open.remove(r)
            return out
        return wrapped

    def launch(self, real):
        def wrapped(ball, player, point, players, now_s, fouls, detail, origin):
            incoming = getattr(self, "v_in", 0.0)
            out = real(ball, player, point, players, now_s, fouls, detail, origin)
            x, y = own(player.position, player.team)
            foes = [p.position.distance_to(player.position) for p in players if p.team != player.team]
            self.clear.append(self.track({
                "tete": detail == "tête", "x": round(x, 2), "y": round(y, 2), "v": round(ball.velocity.length(), 2),
                "v_in": incoming, "poste": player.poste, "gene": round(min(foes), 2), "duel": self.duel_t == now_s,
                "heading": float((player.attributes or {}).get("Heading", 50))}, "D", player.name, player.team))
            return out
        return wrapped

    duel_t = None

    def duel(self, real):
        def wrapped(a, b, *args, **k):
            out = real(a, b, *args, **k)
            self.duel_t = self.now
            x, y = own(out.winner.position, out.winner.team)
            self.second.append(self.track({"x": round(x, 2), "y": round(y, 2), "origine": self.ball.aerial_kind},
                                          "S", out.winner.name, out.winner.team))
            return out
        return wrapped

    def instant(self, real):
        def wrapped(player, ceiling, first_s, ball, players, start, end, dt, *a, **k):
            out = real(player, ceiling, first_s, ball, players, start, end, dt, *a, **k)
            if out > dt:
                self.waits[player.name] = self.now
            return out
        return wrapped

    def choice(self, real):
        def wrapped(player, players, now_s, modes, memory, v, *a, **k):
            self.v_in = round(v.length(), 2)
            out = real(player, players, now_s, modes, memory, v, *a, **k)
            if out is None and not any(r["_k"] == "L" and r["_n"] == player.name for r in self.open):
                b = self.ball
                away = (b.position - player.position)
                speed = max(v.length(), 1e-9)
                # peut-il être sous le ballon quand il passe à sa poitrine, avant le sol ? (lecture seule, fin du pas)
                chest = aerial_attack(player, b.position, b.velocity, b.z, b.vz, portee.player_body_ceiling_m(player))
                row = {"attente": 0.0 < now_s - self.waits.get(player.name, -9.0) < 0.11, "z": round(b.z, 2),
                       "vz": round(b.vz, 2), "v": round(speed, 2), "vj": round(player.velocity.length(), 2),
                       "d": round(away.length(), 2), "poitrine": round(portee.player_body_ceiling_m(player), 2),
                       "origine": b.aerial_kind, "rebondi": bool(b.landed), "receveur": b.receiver == player.name,
                       "role": player.name in b.aerial_attackers, "notre": b.last_pass_team == player.team,
                       "a_temps": chest.on_time, "marge": round(chest.margin_s, 2),
                       "ecart": round(player.position.distance_to(chest.point), 2), "pas": [], "_seq": b.last_toucher,
                       "gene": round(min(p.position.distance_to(player.position) for p in players
                                         if p.team != player.team), 2)}
                self.drops.append(self.track(row, "L", player.name, player.team))
            return out
        return wrapped


def play(i):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = {n: getattr(match, n) for n in NAMES}
    for n, f in zip(NAMES, (probe.step, probe.launch, probe.duel, probe.choice, probe.instant)):
        setattr(match, n, f(real[n]))
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        for n, f in real.items():
            setattr(match, n, f)

    def clean(rows):
        return [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows if r["fin"] is not None]
    return {"match": i, "empreinte": fingerprint(trace), "clear": clean(probe.clear), "second": clean(probe.second),
            "drops": clean(probe.drops), "buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}


def ci(ms, which, key, keep=lambda r: True):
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


def analyse(ms, ref):
    if ref:
        with open(ref, encoding="utf-8") as f:
            data = json.load(f)
        prints = {r["match"]: r["empreinte"] for r in data["matchs"]}
        print(f"empreintes égales : {sum(prints.get(m['match']) == m['empreinte'] for m in ms)} sur {len(ms)}")
    box = lambda r: r["x"] <= 16.5 and abs(r["y"] - 34) <= 20.16  # noqa: E731
    live = lambda r: r["fin"]["q"] != "arrêt"  # noqa: E731
    for label, k in (("tête, partout", lambda r: r["tete"]), ("tête, surface", lambda r: r["tete"] and box(r)),
                     ("tête, 35 m", lambda r: r["tete"] and r["x"] <= 35), ("pied, 35 m", lambda r: not r["tete"] and r["x"] <= 35)):
        print(f"{label} : {sum(k(r) for m in ms for r in m['clear']) / len(ms):.2f} par match")
        print("  repris par son équipe, jeu courant", ci(ms, "clear", lambda r: r["fin"]["nous"], lambda r: k(r) and live(r)))
        print("  sorti (arrêt)", ci(ms, "clear", lambda r: not live(r), k))
        print("  distance (m), jeu courant", ci(ms, "clear", lambda r: math.dist((r["x"], r["y"]), r["fin"]["xy"]),
                                                lambda r: k(r) and live(r)))
        print("  gain vers l'avant (m)", ci(ms, "clear", lambda r: r["fin"]["xy"][0] - r["x"], k))
        print("  retombée ou toucher : distance (m)", ci(ms, "clear", lambda r: math.dist((r["x"], r["y"]), r["sol"]["xy"]), k))
        print("  arrivée dans l'axe, départ dans l'axe", ci(ms, "clear", lambda r: abs(r["fin"]["xy"][1] - 34) <= 9.16,
                                                          lambda r: k(r) and abs(r["y"] - 34) <= 9.16))
        print("  écart latéral vers sa touche (m)", ci(ms, "clear", lambda r: (r["fin"]["xy"][1] - r["y"]) * (1 if r["y"] >= 34 else -1), k))
        print("  vitesse de départ (m/s)", ci(ms, "clear", lambda r: r["v"], k), "; disputé", ci(ms, "clear", lambda r: r["duel"], k))
        print("  durée jusqu'au toucher (s)", ci(ms, "clear", lambda r: r["fin"]["dt"], lambda r: k(r) and live(r)))
    print(f"seconds ballons : {sum(len(m['second']) for m in ms) / len(ms):.2f} duels par match")
    print("  au gagnant, jeu courant", ci(ms, "second", lambda r: r["fin"]["nous"], live))
    print("  durée (s)", ci(ms, "second", lambda r: r["fin"]["dt"], live))
    for rad in ("p5", "p10"):
        print(f"  joueurs à {rad[1:]} m à la retombée : gagnant", ci(ms, "second", lambda r: r["sol"][rad][0]),
              "; perdant", ci(ms, "second", lambda r: r["sol"][rad][1]))
        print(f"  personne à {rad[1:]} m : gagnant", ci(ms, "second", lambda r: r["sol"][rad][0] == 0),
              "; perdant", ci(ms, "second", lambda r: r["sol"][rad][1] == 0), "; aucun des deux",
              ci(ms, "second", lambda r: sum(r["sol"][rad]) == 0))
    print(f"laisser descendre : {sum(len(m['drops']) for m in ms) / len(ms):.2f} par match")
    for label, k in (("tous", lambda r: True), ("nés d'une attente", lambda r: r["attente"]), ("autres", lambda r: not r["attente"])):
        print(f" {label} : touché d'abord par lui", ci(ms, "drops", lambda r: r["fin"]["q"] == "lui", k), "; coéquipier",
              ci(ms, "drops", lambda r: r["fin"]["q"] == "nous", k), "; adversaire", ci(ms, "drops", lambda r: r["fin"]["q"] == "eux", k),
              "; arrêt", ci(ms, "drops", lambda r: r["fin"]["q"] == "arrêt", k))
        for name in ("v", "vj", "z", "vz", "d", "gene", "a_temps", "ecart", "marge", "rebondi", "receveur", "role", "notre"):
            print(f"    {name} : repris", ci(ms, "drops", lambda r: r[name], lambda r: k(r) and r["fin"]["q"] == "lui"),
                  "; non repris", ci(ms, "drops", lambda r: r[name], lambda r: k(r) and r["fin"]["q"] != "lui"))
        for flag in (True, False):
            print(f"    à temps à la poitrine {flag} : repris par lui", ci(ms, "drops", lambda r: r["fin"]["q"] == "lui",
                                                                       lambda r: k(r) and r["a_temps"] == flag))
        for lo, hi in ((0, 5), (5, 8), (8, 11), (11, 40)):
            print(f"    ballon {lo}-{hi} m/s : repris par lui", ci(ms, "drops", lambda r: r["fin"]["q"] == "lui",
                                                                 lambda r: k(r) and lo <= r["v"] < hi))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("matchs", type=int, nargs="?", default=2)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--processus", type=int, default=1)
    p.add_argument("--json")
    p.add_argument("--analyse")
    p.add_argument("--empreintes")
    a = p.parse_args()
    if a.analyse:
        with open(a.analyse, encoding="utf-8") as f:
            return analyse(json.load(f)["matchs"], a.empreintes)
    t0, seeds = time.time(), list(range(a.debut, a.debut + a.matchs))
    if a.processus > 1:
        with ProcessPoolExecutor(min(a.processus, len(seeds))) as pool:
            ms = list(pool.map(play, seeds))
    else:
        ms = [play(i) for i in seeds]
    print(f"durée : {(time.time() - t0) / 60:.1f} min")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": ms}, f, ensure_ascii=False)
    analyse(ms, a.empreintes)


if __name__ == "__main__":
    main()
