"""Sonde du ticket v2-realisme/L57b : dégagements (tête et pied), mesure seule ; prolonge `l57_sonde.py` (mêmes définitions).

En plus : hauteur et vitesse verticale au départ, instant, angle départ-arrivée, tirs adverses dans les 10 s.
Lecture seule, aucun tirage. Critères du contrat (C1 à C3) imprimés avec leur intervalle.

  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l57b_sonde.py 100 --processus 18 --json F [--empreintes REF]
  ... l57b_sonde.py --analyse F
Depuis DEC-250 : `--debut 100` (graines 100 à 199), départs de la tête à vitesse nulle, « aucun geste possible » séparé de
« laisse descendre par choix », duels répétés de la même paire sur un même vol après « aucun geste ».
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor

import l57_sonde as s  # en premier : pose les chemins et importe scripts.processus


LOWEST = 4.85  # m/s : plus basse vitesse non nulle relevée avant DEC-250 (`L57b-nuls.log`)
NAMES = s.NAMES + ("choose_action", "_head")


class Probe(s.Probe):
    def __init__(self):
        super().__init__()
        self.none, self.remises, self.no_action = [], [], False

    def act(self, real):
        def wrapped(*a, **k):
            out = real(*a, **k)
            self.no_action = out is None
            return out
        return wrapped

    def choice(self, real):
        real = super().choice(real)

        def wrapped(player, players, now_s, modes, memory, v, *a, **k):
            before = len(self.drops)
            out = real(player, players, now_s, modes, memory, v, *a, **k)
            if out is None and self.no_action:  # aucun geste possible : ni dégagement, ni remise
                if len(self.drops) > before:
                    self.drops[-1]["aucun"] = True
                duel = getattr(self, "pair", None) if self.duel_t == now_s else None
                self.none.append({"t": now_s, "duel": duel is not None, "repete": 0, "_pair": duel,
                                  "_seq": self.ball.last_toucher, "x": round(s.own(player.position, player.team)[0], 1)})
            return out
        return wrapped

    def duel(self, real):
        real = super().duel(real)

        def wrapped(a, b, *args, **k):
            out = real(a, b, *args, **k)
            self.pair = {a.name, b.name}
            for r in self.none:  # même paire, même vol : même dernier toucheur, pas encore retombé
                if r["_pair"] == self.pair and self.now > r["t"] and self.now - r["t"] <= 5.0 and not self.ball.landed \
                        and self.ball.last_toucher == r["_seq"]:
                    r["repete"] += 1
            return out
        return wrapped

    def head(self, real):
        def wrapped(ball, player, action, *a, **k):
            out = real(ball, player, action, *a, **k)
            if action.kind == "pass":
                d = action.target.position - player.position
                self.remises.append({"v": round(math.hypot(ball.velocity.length(), ball.vz), 2), "d": round(d.length(), 1),
                                     "avant": (d.x > 0) == (player.team == "home"),
                                     "x": round(s.own(player.position, player.team)[0], 1)})
            return out
        return wrapped

    def launch(self, real):
        def wrapped(ball, player, point, players, now_s, fouls, detail, origin, *a, **k):
            out = real(ball, player, point, players, now_s, fouls, detail, origin, *a, **k)
            x, y = s.own(player.position, player.team)
            foes = [p.position.distance_to(player.position) for p in players if p.team != player.team]
            self.clear.append(self.track({
                "tete": detail == "tête", "x": round(x, 2), "y": round(y, 2), "v": round(ball.velocity.length(), 2),
                "z": round(ball.z, 2), "vz": round(ball.vz, 2), "v_in": getattr(self, "v_in", 0.0), "t": now_s,
                "camp": player.team, "gene": round(min(foes), 2), "duel": self.duel_t == now_s,
                "heading": float((player.attributes or {}).get("Heading", 50))}, "D", player.name, player.team))
            return out
        return wrapped


def play(i):
    clubs = s.load_clubs(s.CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = {n: getattr(s.match, n) for n in NAMES}
    for n, f in zip(NAMES, (probe.step, probe.launch, probe.duel, probe.choice, probe.instant, probe.act, probe.head)):
        setattr(s.match, n, f(real[n]))
    try:
        random.seed(s.AUDIT_SEED + i)
        trace = s.match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        for n, f in real.items():
            setattr(s.match, n, f)

    def clean(rows):
        return [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows if r["fin"] is not None]
    clear = clean(probe.clear)
    for r in clear:
        r["tir10"] = sum(e.team != r["camp"] and 0.0 <= e.minute * 60.0 - r["t"] <= 10.0 for e in trace.shots)
    return {"match": i, "empreinte": s.fingerprint(trace), "clear": clear, "second": clean(probe.second),
            "tetes": {g: sum(h.gesture == g for h in trace.headers) for g in {h.gesture for h in trace.headers}},
            "aucun": [{k: v for k, v in r.items() if not k.startswith("_")} for r in probe.none], "remises": probe.remises,
            "drops": clean(probe.drops), "buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}


def angle(r):
    """Angle (degrés) du départ vers le premier toucher par rapport à l'axe du terrain."""
    return abs(math.degrees(math.atan2(r["fin"]["xy"][1] - r["y"], r["fin"]["xy"][0] - r["x"])))


def analyse(ms, ref):
    if ref:
        with open(ref, encoding="utf-8") as f:
            prints = {r["match"]: r["empreinte"] for r in json.load(f)["matchs"]}
        print(f"empreintes égales : {sum(prints.get(m['match']) == m['empreinte'] for m in ms)} sur {len(ms)}")

    def live(r):
        return r["fin"]["q"] != "arrêt"

    def d(r):
        return math.dist((r["x"], r["y"]), r["fin"]["xy"])
    groups = (("tête, 35 m", lambda r: r["tete"] and r["x"] <= 35), ("tête, partout", lambda r: r["tete"]),
              ("pied, 35 m", lambda r: not r["tete"] and r["x"] <= 35))
    for label, k in groups:
        print(f"{label} : {sum(k(r) for m in ms for r in m['clear']) / len(ms):.2f} par match")
        for name, f, keep in (
                ("C1 distance au premier toucher, jeu courant (m)", d, live),
                ("C2 touché en 0,2 s ou moins (part)", lambda r: r["fin"]["dt"] <= 0.201, live),
                ("C3 touché en 0,3 s ou moins (part)", lambda r: r["fin"]["dt"] <= 0.301, live),
                ("distance à la retombée ou au toucher (m)", lambda r: math.dist((r["x"], r["y"]), r["sol"]["xy"]), None),
                ("vitesse horizontale (m/s)", lambda r: r["v"], None), ("vitesse totale (m/s)", lambda r: math.hypot(r["v"], r["vz"]), None),
                ("hauteur de départ (m)", lambda r: r["z"], None), ("ballon reçu (m/s)", lambda r: r["v_in"], None),
                ("angle de plus de 30° de l'axe (part)", lambda r: angle(r) > 30, None), ("angle (degrés)", angle, None),
                ("dans l'axe, départ dans l'axe (part)", lambda r: abs(r["fin"]["xy"][1] - 34) <= 9.16, lambda r: abs(r["y"] - 34) <= 9.16),
                ("écart vers sa touche (m)", lambda r: (r["fin"]["xy"][1] - r["y"]) * (1 if r["y"] >= 34 else -1), None),
                ("repris par son équipe, jeu courant (part)", lambda r: r["fin"]["nous"], live),
                ("sorti (part)", lambda r: not live(r), None),
                ("suivi d'un tir adverse en 10 s (part)", lambda r: r["tir10"] > 0, None)):
            print("  " + name, s.ci(ms, "clear", f, lambda r, k=k, keep=keep: k(r) and (keep is None or keep(r))))
    shots = [sum(r["tir10"] > 0 for r in m["clear"]) for m in ms]
    print(f"dégagements suivis d'un tir adverse en 10 s, par match : {sum(shots) / len(ms):.2f}")
    print("second ballon au gagnant du duel, jeu courant", s.ci(ms, "second", lambda r: r["fin"]["nous"], live))
    if "remises" in ms[0]:
        n = len(ms)
        heads = [math.hypot(r["v"], r["vz"]) for m in ms for r in m["clear"] if r["tete"]]
        rem, none = [r for m in ms for r in m["remises"]], [r for m in ms for r in m["aucun"]]
        print(f"DEC-250 : dégagements de la tête à vitesse nulle {sum(v < 1e-9 for v in heads)} sur {len(heads)}, sous {LOWEST} m/s "
              f"{sum(v < LOWEST for v in heads)} ; remises à vitesse nulle {sum(r['v'] < 1e-9 for r in rem)} sur {len(rem)}, "
              f"sous {LOWEST} m/s {sum(r['v'] < LOWEST for r in rem)}")
        long = [r for r in rem if r["d"] > 20.0]
        print(f"  remises de dernier recours (plus de 20 m) {len(long) / n:.2f} par match, dans sa moitié {sum(r['x'] < 52.5 for r in long) / n:.2f}, "
              f"vers son but {sum(not r['avant'] for r in long) / n:.2f}")
        print(f"  aucun geste possible {len(none)} ({len(none) / n:.2f} par match), après un duel {sum(r['duel'] for r in none)}, "
              f"duels répétés sur le même vol {sum(r['repete'] for r in none)} ; laissés descendre par choix "
              f"{sum(not r.get('aucun') for m in ms for r in m['drops']) / n:.2f} par match")
    for g in sorted({g for m in ms for g in m["tetes"]}):
        print(f"têtes, {g} : {sum(m['tetes'].get(g, 0) for m in ms) / len(ms):.2f} par match")
    print(f"buts {sum(m['buts'] for m in ms) / len(ms):.2f} ; tirs {sum(m['tirs'] for m in ms) / len(ms):.2f} ; duels aériens "
          f"{sum(len(m['second']) for m in ms) / len(ms):.2f} ; laissés descendre {sum(len(m['drops']) for m in ms) / len(ms):.2f}")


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
    t0 = time.time()
    with ProcessPoolExecutor(min(a.processus, a.matchs)) as pool:
        ms = list(pool.map(play, range(a.debut, a.debut + a.matchs)))
    print(f"durée : {(time.time() - t0) / 60:.1f} min ; moteur {s.match.__file__}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": ms}, f, ensure_ascii=False)
    analyse(ms, a.empreintes)


if __name__ == "__main__":
    main()
