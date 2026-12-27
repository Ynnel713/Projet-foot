"""Sonde M1 du L100b, jeu INCHANGÉ (avis de Fred du 27/12/2026) : dans les tirs en face-à-face, le gardien avait-il le temps
d'aller ailleurs (Q1), son erreur de placement (Positioning) est-elle encore là (Q2), et combien d'arrêts en plongeon se font
bras au-dessus de l'épaule (Q3) ?

Aucun tirage, aucune écriture dans le jeu : des relais autour de `gardien.has_read_pass`, `face_to_face`, `state`,
`bisector_point`, et de `match.draw_shot_error` (départ de tout tir, dévissés compris) et `match._keeper_reaches`.
- Épisode : instants consécutifs (0,1 s) d'un gardien en état « face-à-face » devant le même porteur.
- Tir en face-à-face : `shooting.one_on_one`, la définition de la frappe ; durée = du premier instant en face-à-face devant ce
  porteur au tir, coupures comprises tant qu'aucun autre joueur n'a eu le ballon (0 si le gardien n'y était pas encore) ;
  « continu » = depuis le début du dernier épisode seulement.
- Meilleure place : grille de 0,5 m autour de la place du gardien à ce premier instant, dans sa surface, atteinte à temps
  (`movement.time_to_reach_s`, un pas de 0,1 s en plus, sans devoir s'arrêter : borne optimiste), chance `physical_shot_chance` gardien arrêté là.
- Cas utile : place à 1 m ou plus de la vraie ET chance réduite d'au moins 0,05.
- Q2 : de côté = perpendiculaire à la bissectrice du tir ; pente de l'écart réel sur l'erreur gardée (`ball.keeper_errors`).
  Témoin : la même pente sur les autres tirs à 25 m ou moins, où l'erreur est lue.

  python l100b_sonde.py jouer DEBUT N DOSSIER [--processus 4]     python l100b_sonde.py reunir DEBUT N DOSSIER SORTIE
"""
import hashlib
import json
import math
import os
import random
import sys
from contextlib import redirect_stdout

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import gardien, match, portee, shooting  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402

AUDIT_SEED, BARE, GAP_S, GRID_M, TOP_MPS = 20260923, 8, 0.15, 0.5, 9.5
AWAY_M, GAIN = 1.0, 0.05


def lateral(direction: Vec2, offset: Vec2) -> float:
    """Composante de `offset` de côté par rapport à `direction` (unitaire), positive à gauche."""
    return direction.x * offset.y - direction.y * offset.x


def best_place(start, seconds, shooter, goal, keeper, opponents, mates):
    """(chance, place) de la meilleure place de la grille que `start` atteint en `seconds`, puis de la meilleure parmi celles
    à `AWAY_M` ou plus de la vraie place du gardien ; `None` si aucune."""
    best, far, reach = None, None, int(min(12.0, TOP_MPS * seconds) / GRID_M)
    others = [p for p in opponents if p.name != keeper.name]
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            spot = start.position + Vec2(i * GRID_M, j * GRID_M)
            if gardien.in_area(keeper.team, spot).distance_to(spot) > 1e-6 or time_to_reach_s(start, spot) > seconds:
                continue
            there = replace(keeper, position=spot, velocity=Vec2(0.0, 0.0))
            chance = shooting.physical_shot_chance(shooter, goal, there, others + [there], mates)
            if best is None or chance < best[0]:
                best = (chance, spot)
            if spot.distance_to(keeper.position) >= AWAY_M and (far is None or chance < far[0]):
                far = (chance, spot)
    return best, far


class Probe:
    def __init__(self):
        self.now, self.open, self.seen, self.depth, self.window = 0.0, {}, {}, {}, {}
        self.episodes, self.shots, self.saves = [], [], []
        self.errors, self.players, self.face_shot, self.z = {}, [], False, None

    def read(self, real):
        def relay(player, ball, now_s):
            self.now, self.errors = now_s, ball.keeper_errors
            return real(player, ball, now_s)
        return relay

    def face(self, real):
        def relay(keeper, holder, players):
            self.seen[keeper.name], self.players = (keeper, holder), players
            w = self.window.get(keeper.name)
            if w is not None and holder is not None and holder.name != w["holder"]:
                del self.window[keeper.name]  # un autre joueur a le ballon : la possession est finie
            return real(keeper, holder, players)
        return relay

    def state(self, real):
        def relay(player, *args):
            out = real(player, *args)
            keeper, holder = self.seen.pop(player.name, (player, None))
            e = self.open.get(player.name)
            if out != gardien.FACE_A_FACE:
                self.close(player.name)
            elif e is None or e["holder"] != holder.name or self.now - e["last"] > GAP_S:
                self.close(player.name)
                self.open[player.name] = {"holder": holder.name, "first": self.now, "last": self.now}
            else:
                e["last"] = self.now
            if out == gardien.FACE_A_FACE and player.name not in self.window:
                self.window[player.name] = {"holder": holder.name, "start": replace(keeper), "first": self.now}
            return out
        return relay

    def point(self, real):
        def relay(player, ball, line_m=None, depth_m=None):
            out = real(player, ball, line_m, depth_m)
            if depth_m is not None:
                self.depth[player.name] = abs(out.x - gardien.own_goal(player.team).x)
            return out
        return relay

    def close(self, name) -> None:
        e = self.open.pop(name, None)
        if e is not None:
            self.episodes.append(round(e["last"] - e["first"] + 0.1, 2))

    def shot(self, real):
        def relay(shooter, goal, opponents, keeper=None):
            self.on_shot(shooter, goal, opponents, keeper)
            return real(shooter, goal, opponents, keeper)
        return relay

    def on_shot(self, shooter, goal, opponents, keeper) -> None:
        self.face_shot = shooting.one_on_one(shooter, goal, opponents)
        distance = shooter.position.distance_to(goal)
        if keeper is None or distance > shooting.ONE_ON_ONE_RANGE_M:
            return
        direction = gardien.bisector_direction(shooter.position, goal)
        error = self.errors.get(keeper.name, (None, 0.0))[0]
        s = {"face": self.face_shot, "distance": distance, "de côté": lateral(direction, keeper.position - shooter.position),
             "erreur de côté": None if error is None or error.length() == 0.0 else lateral(direction, error)}
        if self.face_shot:
            e = self.open.get(keeper.name)
            e = e if e and e["holder"] == shooter.name and self.now - e["last"] <= GAP_S else None
            depth = abs(keeper.position.x - goal.x)
            mates = [p for p in self.players if p.team == shooter.team and p.name != shooter.name]
            real = shooting.physical_shot_chance(shooter, goal, keeper, opponents, mates)
            w = self.window.get(keeper.name)
            w = w if w and w["holder"] == shooter.name else None
            s |= {"durée": 0.0 if w is None else self.now - w["first"], "continu": 0.0 if e is None else self.now - e["first"],
                  "suivi": w is not None, "profondeur": depth, "visée": gardien.face_depth(distance),
                  "visée réelle": None if e is None else self.depth.get(keeper.name), "vitesse": keeper.velocity.length(),
                  "chance": real, "utile": False}
            if w is not None:
                best, far = best_place(w["start"], s["durée"] + 0.1, shooter, goal, keeper, opponents, mates)
                s["meilleure"] = min(real, best[0]) if best is not None else real
                if far is not None:
                    s |= {"ailleurs": far[0], "loin": far[1].distance_to(keeper.position),
                          "profondeur ailleurs": abs(far[1].x - goal.x), "du tireur": far[1].distance_to(shooter.position),
                          "utile": real - far[0] >= GAIN}
        self.shots.append(s)

    def height(self, real):
        def relay(*args, **kwargs):
            out = real(*args, **kwargs)
            if self.z is None:
                self.z = out.z
            return out
        return relay

    def reaches(self, real, step_height):
        """`_keeper_reaches` lit la hauteur au passage du gardien par son premier appel à `hauteur.step_height`."""
        def relay(ball, flight, start, end, dt, players, now_s, shots):
            keeper, self.z = match._goalkeeper("away" if flight.team == "home" else "home", players), None
            match.hauteur.step_height = self.height(step_height)
            try:
                saved = real(ball, flight, start, end, dt, players, now_s, shots)
            finally:
                match.hauteur.step_height = step_height
            if saved:
                self.saves.append({"face": self.face_shot, "réaction": shots[flight.rank].keeper_reaction, "z": self.z,
                                   "épaule": portee.SHOULDER_SHARE * portee.player_height_m(keeper)})
            return saved
        return relay


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    names = ((gardien, "has_read_pass", probe.read), (gardien, "face_to_face", probe.face), (gardien, "state", probe.state),
             (gardien, "bisector_point", probe.point), (match, "draw_shot_error", probe.shot),
             (match, "_keeper_reaches", lambda real: probe.reaches(real, match.hauteur.step_height)))
    kept = [getattr(module, name) for module, name, _ in names]
    if not bare:
        for (module, name, relay), real in zip(names, kept):
            setattr(module, name, relay(real))
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        for (module, name, _), real in zip(names, kept):
            setattr(module, name, real)
    for name in list(probe.open):
        probe.close(name)
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "tirs": len(trace.shots),
            "épisodes": probe.episodes, "tirs lus": probe.shots, "arrêts": probe.saves}


def high_dive(a: dict) -> bool:
    """Arrêt en plongeon, bas du ballon au-dessus de l'épaule."""
    return a["réaction"] == shooting.KEEPER_DIVE and a["z"] is not None and a["z"] > a["épaule"]


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def slope(pairs):
    if len(pairs) < 3:
        return math.nan
    mx, my = (sum(p[k] for p in pairs) / len(pairs) for k in (0, 1))
    var = sum((x - mx) ** 2 for x, _ in pairs)
    return sum((x - mx) * (y - my) for x, y in pairs) / var if var else math.nan


def median(values):
    v = sorted(values)
    return math.nan if not v else (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def show(label, value, verdict=None):
        point, boots = value(range(n)), sorted(v for v in map(value, samples) if not math.isnan(v))
        low, high = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]) if boots else (math.nan,) * 2
        print(f"  {label:<74}{point:7.3f} [{low:.3f} ; {high:.3f}]" + (f"  -> {verdict(low, high)}" if verdict else ""))

    face = [[s for s in r["tirs lus"] if s["face"]] for r in rows]
    flat = [s for f in face for s in f]
    held = [s for s in flat if s["suivi"]]
    print(f"{n} matchs ; tirs {sum(r['tirs'] for r in rows) / n:.2f} par match ; en face-à-face {len(flat)} en tout, "
          f"dont {len(held)} avec le gardien déjà en face-à-face")
    print("Durées (s)")
    every = [d for r in rows for d in r["épisodes"]]
    show("épisodes par match", lambda ix: sum(len(rows[i]["épisodes"]) for i in ix) / n)
    show("durée moyenne d'un épisode", lambda ix: sum(sum(rows[i]["épisodes"]) for i in ix) / max(1, sum(len(rows[i]["épisodes"]) for i in ix)))
    print(f"  durée d'un épisode : médiane {median(every):.2f} ; plus de 1 s : {100 * sum(d > 1.0 for d in every) / max(1, len(every)):.0f} %")
    show("du premier instant au tir, moyenne (0 si non suivi)", lambda ix: sum(s["durée"] for i in ix for s in face[i]) / max(1, sum(len(face[i]) for i in ix)))
    print(f"  du premier instant au tir : médiane {median([s['durée'] for s in flat]):.2f} ; plus de 1 s : "
          f"{100 * sum(s['durée'] > 1.0 for s in flat) / max(1, len(flat)):.0f} %")
    print("Q1 PLACE")
    show("tirs en face-à-face par match [base 2,01]", lambda ix: sum(len(face[i]) for i in ix) / n)
    show("CAS UTILES par match", lambda ix: sum(s["utile"] for i in ix for s in face[i]) / n,
         lambda lo, hi: "DETTE" if hi < 0.5 else "RETOUR À FRED ET AU PROPRIÉTAIRE" if lo > 1.0 else "PROPRIÉTAIRE")
    mean = lambda key: lambda ix: sum(key(s) for i in ix for s in face[i]) / max(1, sum(len(face[i]) for i in ix))  # noqa: E731
    show("profondeur au tir moins profondeur du face-à-face, signée (m)", mean(lambda s: s["profondeur"] - s["visée"]))
    cut = sum(s["suivi"] and s["durée"] - s["continu"] > 0.05 for s in flat)
    print(f"  tirs précédés d'une coupure du face-à-face : {cut}")
    show("tireur au but (m) [base 14,5]", mean(lambda s: s["distance"]))
    show("écart à la profondeur du face-à-face, valeur absolue (m) [base 2,0]", mean(lambda s: abs(s["profondeur"] - s["visée"])))
    show("gardien à sa ligne (m) [base 5,3]", mean(lambda s: s["profondeur"]))
    show("chance de but, place réelle", mean(lambda s: s["chance"]))
    show("chance de but, meilleure place atteignable (réelle si meilleure)", mean(lambda s: s.get("meilleure", s["chance"])))
    useful = [s for s in flat if s["utile"]]
    if useful:
        print(f"  cas utiles : {len(useful)} ; plus sorti que la vraie place {sum(s['profondeur ailleurs'] > s['profondeur'] for s in useful)} ; "
              f"à moins de 2 m du tireur {sum(s['du tireur'] < 2.0 for s in useful)} ; gain médian {median([s['chance'] - s['ailleurs'] for s in useful]):.3f}")
    print("Q2 POSITIONING, part de l'erreur de côté encore là au tir")
    pairs = {f: [[(s["erreur de côté"], s["de côté"]) for s in r["tirs lus"] if s["face"] is f and s["erreur de côté"] is not None]
                 for r in rows] for f in (True, False)}
    print(f"  tirs lus : {sum(map(len, pairs[True]))} en face-à-face, {sum(map(len, pairs[False]))} autres (témoin)")
    show("PENTE, tirs en face-à-face", lambda ix: slope([p for i in ix for p in pairs[True][i]]),
         lambda lo, hi: "DÉJÀ LÀ, AUCUN CODE" if lo > 0.5 else "CORRECTIF À SOUMETTRE" if hi < 0.5 else "AUCUN CODE, DETTE")
    long = [[(s["erreur de côté"], s["de côté"]) for s in f if s["erreur de côté"] is not None and s["continu"] >= 0.45] for f in face]
    print(f"  dont gardien en face-à-face sans coupure depuis 0,5 s ou plus : {sum(map(len, long))} tirs")
    show("pente, ces tirs-là (description)", lambda ix: slope([p for i in ix for p in long[i]]))
    show("pente, autres tirs à 25 m ou moins (témoin)", lambda ix: slope([p for i in ix for p in pairs[False][i]]))
    print("Q3 HAUTEUR, arrêts en plongeon avec le ballon au-dessus de l'épaule")
    high = [[a for a in r["arrêts"] if high_dive(a)] for r in rows]
    show("tous tirs, par match", lambda ix: sum(len(high[i]) for i in ix) / n,
         lambda lo, hi: "DETTE ORDINAIRE" if hi < 1.0 else "SIGNALÉE EN TÊTE À LA PORTE 3")
    show("en face-à-face, par match", lambda ix: sum(a["face"] for i in ix for a in high[i]) / n)
    show("arrêts par match", lambda ix: sum(len(rows[i]["arrêts"]) for i in ix) / n)


if __name__ == "__main__":
    action, start, count, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seeds = range(start, start + count)
    if action == "jouer":
        from scripts import porte
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else os.cpu_count()
        first = 5000 if 5000 <= start < 5300 else start  # témoins sans sonde : une seule fois, au début de la série
        with ProcessPoolExecutor(workers) as pool:
            played = [pool.submit(play, i) for i in seeds]
            alone = {i: pool.submit(bare, i) for i in seeds if i < first + BARE}
            for i, job in zip(seeds, played):
                row = job.result() | {"moteur": porte.engine_fingerprint(".")}
                if i in alone:
                    row["sans sonde"] = alone[i].result()
                with open(os.path.join(folder, f"{i}.json"), "w", encoding="utf-8") as f:
                    json.dump(row, f, ensure_ascii=False)
    else:
        rows = [json.load(open(os.path.join(folder, f"{i}.json"), encoding="utf-8")) for i in seeds]
        engines, twice = {r["moteur"] for r in rows}, [r for r in rows if "sans sonde" in r]
        assert [r["graine"] for r in rows] == list(seeds) and len(engines) == 1
        same = sum(r["empreinte"] == r["sans sonde"] for r in twice)
        assert same == len(twice) == min(BARE, count), f"sonde non neutre ou témoins manquants : {same} sur {len(twice)}"
        with open(sys.argv[5] + ".json", "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False)
        with open(sys.argv[5] + ".log", "w", encoding="utf-8") as f, redirect_stdout(f):
            print("moteur", engines.pop()[:16], "; graines", start, "à", start + count - 1)
            print("empreintes égales avec et sans sonde :", same, "sur", len(twice))
            read(rows)
