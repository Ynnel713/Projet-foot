"""Sonde M2 du L100b, jeu INCHANGÉ (second avis de Fred, 27/12/2026) : d'où vient le gardien trop sorti au tir (origine), et que
ferait-il s'il se déplaçait en face-à-face comme en placement (ombre de la loi) ?

Aucun tirage, aucune écriture dans le jeu : relais autour de `match._step_player` (gardiens), `match.step`, `match.draw_shot_error`.
- Fenêtre : du premier instant d'un gardien en état « face-à-face » devant un porteur, jusqu'au tir de ce porteur, à un autre
  porteur, à une sortie, prise ou relance du gardien, à un plongeon, ou à `GAP_S` sans face-à-face.
- Deux ombres du gardien partent de son état réel au début de la fenêtre et avancent par `evitement.avoid_teammates` puis
  `movement.step`, sur le vrai ballon, sans connaître le tir ; immobiles tant que le vrai gardien est au sol :
  « actuelle » : la loi du moteur (contrôle : doit retrouver la vraie place) ;
  « proposée » : en face-à-face, même point visé plus l'erreur de placement gardée en mémoire (`ball.keeper_errors`), pleine
  allure, puis petits pas quand le porteur arme et qu'il est à 1,5 m de sa place (`gardien.sets_for_the_shot`).
  Hors face-à-face dans la fenêtre : loi du placement pour les deux. Aucun nouveau tirage d'erreur (le moteur en ferait un).
- Chance de but : `shooting.physical_shot_chance` au tir, élan et temps au sol compris, contres non compris.
- Origine : tirs en face-à-face avec le gardien à plus de 1 m au-delà de `face_depth` ; on remonte au dernier instant où il était
  à 1,5 m ou moins de la place demandée (placement ou face-à-face), 60 s au plus.

  python l100b_ombre.py jouer DEBUT N DOSSIER [--processus 4]     python l100b_ombre.py reunir DEBUT N DOSSIER SORTIE
"""
import hashlib
import json
import math
import os
import random
import sys
from collections import deque
from contextlib import redirect_stdout

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import gardien, match, shooting  # noqa: E402
from v2engine.evitement import avoid_teammates  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import step  # noqa: E402

AUDIT_SEED, FIRST, COUNT, BARE = 20260923, 5300, 300, 8
GAP_S, HIGH_M, IN_PLACE_M, HISTORY, MOVED_M = 2.0, 1.0, 1.5, 600, 1.0
NOW, WANTED = "actuelle", "proposée"
STILL = Vec2(0.0, 0.0)


def order(law, state, keeper, ball_at, line, holder, error):
    """(cible, intensité) du gardien `keeper` selon `law`, en face-à-face ou en placement devant un porteur."""
    face = state == gardien.FACE_A_FACE
    if face:
        place = gardien.bisector_point(keeper, ball_at, line, gardien.face_depth(ball_at.distance_to(gardien.own_goal(keeper.team))))
        if law == NOW:
            return place, gardien.face_intensity(ball_at.distance_to(keeper.position))
    else:
        place = gardien.placement(keeper, ball_at, line)
    if error.length() > 0.0:
        place = gardien.in_area(keeper.team, place + error)
    return place, gardien.SET_INTENSITY if gardien.sets_for_the_shot(keeper, holder, place) else 1.0


def origin(history, deep_order: bool) -> str:
    """Cause de sa position haute : ce qui s'est passé depuis le dernier instant où il était à sa place demandée."""
    rows = list(history)
    placed = [k for k, r in enumerate(rows) if r["état"] in (gardien.PLACEMENT, gardien.FACE_A_FACE)
              and r["écart"] <= IN_PLACE_M and not r["sol"] and not r["vol"]]  # au sol ou tir en vol : sa cible est sa propre position
    since = rows[placed[-1] + 1:] if placed else rows
    if placed and not since:
        return "à sa place demandée, haute" if deep_order else "à sa place demandée, visée changée"
    if any(r["sol"] for r in since):
        return "au sol"
    if any(r["état"] == gardien.SORTIE for r in since):
        return "sortie"
    if any(r["état"] in (gardien.RELANCE, gardien.INTERVENTION) for r in since):
        return "avait le ballon"
    return "placement en retard" if all(r["état"] in (gardien.PLACEMENT, gardien.FACE_A_FACE) for r in since) else "ballon mort ou autre"


class Probe:
    def __init__(self):
        self.history, self.window, self.done, self.shots, self.call, self.ball, self.now = {}, {}, [], [], None, None, 0.0
        self.players = []

    def stepped(self, real):
        def relay(state, dt, target, minute, speed_factor=1.0, target_velocity=STILL, look_at=None, turning=False, posture=None):
            if state.poste == "GK":
                self.call = {"minute": minute, "look_at": look_at, "turning": turning, "posture": posture}
            return real(state, dt, target, minute, speed_factor, target_velocity, look_at=look_at, turning=turning, posture=posture)
        return relay

    def player(self, real):
        def relay(player, ball, dt, minute, players=None, runs=None, intentions=None, situations=None, bloc=None, *args, **kwargs):
            if player.poste != "GK":
                return real(player, ball, dt, minute, players, runs, intentions, situations, bloc, *args, **kwargs)
            before, at, holder_name, flying = replace(player), ball.position, ball.holder, ball.shot_in_flight
            moved = real(player, ball, dt, minute, players, runs, intentions, situations, bloc, *args, **kwargs)
            self.tick(before, moved, ball, at, holder_name, flying, dt, minute * 60.0, players, intentions[player.name],
                      bloc.lines.get(player.team) if bloc else None)
            return moved
        return relay

    def tick(self, before, moved, ball, at, holder_name, flying, dt, now, players, intention, line) -> None:
        name, state = before.name, intention.reason.split(" :", 1)[0]
        down = now < ball.down_until_s.get(name, 0.0)
        self.ball, self.now, self.players = ball, now, players
        goal = gardien.own_goal(before.team)
        self.history.setdefault(name, deque(maxlen=HISTORY)).append(
            {"état": state, "sol": down, "vol": flying, "écart": before.position.distance_to(intention.target), "profondeur": abs(intention.target.x - goal.x)})
        holder = next((p for p in players if p.name == holder_name), None)
        w = self.window.get(name)
        if w is not None and ((holder is not None and holder_name != w["porteur"]) or now - w["vu"] > GAP_S
                              or state not in (gardien.FACE_A_FACE, gardien.PLACEMENT) or (down and not w["sol"])):
            self.close(name)
            w = None
        if w is None:
            if state != gardien.FACE_A_FACE:
                return
            w = self.window[name] = {"porteur": holder_name, "début": now, "vu": now, "sol": down, "fin": None,
                                     "ombres": {NOW: before, WANTED: before}}
        error = ball.keeper_errors.get(name, (STILL, 0.0))[0]
        for law, shadow in w["ombres"].items():
            if down:
                target, intensity = shadow.position, 1.0
            elif holder is None:  # ballon entre deux touches, sans porteur : l'ordre du vrai gardien
                target, intensity = intention.target, intention.intensity
            else:
                target, intensity = order(law, state, shadow, at, line, holder, error)
            avoid = avoid_teammates(shadow, target, intensity, players, ball.holder, now, shadow.avoid_side, shadow.avoid_side_until_s, STILL, False)
            after = step(shadow, dt, avoid.target, self.call["minute"], avoid.intensity, avoid.target_velocity, look_at=self.call["look_at"],
                         turning=self.call["turning"], posture=self.call["posture"])
            w["ombres"][law] = replace(after, avoid_side=avoid.side, avoid_side_until_s=avoid.side_until_s)
        if state == gardien.FACE_A_FACE:
            w["vu"], w["réel"] = now, moved
            w["fin"] = dict(w["ombres"])

    def close(self, name) -> None:
        w = self.window.pop(name, None)
        if w is not None and w["fin"] is not None:
            a, b = w["fin"][NOW], w["fin"][WANTED]
            self.done.append({"durée": round(w["vu"] - w["début"] + 0.1, 2), "déplacé": a.position.distance_to(b.position),
                              "contrôle": a.position.distance_to(w["réel"].position), "sol": w["sol"]})

    def shot(self, real):
        def relay(shooter, goal, opponents, keeper=None):
            self.on_shot(shooter, goal, opponents, keeper)
            return real(shooter, goal, opponents, keeper)
        return relay

    def on_shot(self, shooter, goal, opponents, keeper) -> None:
        if keeper is None or not shooting.one_on_one(shooter, goal, opponents):
            return
        distance, depth = shooter.position.distance_to(goal), abs(keeper.position.x - goal.x)
        mates = [p for p in self.players if p.team == shooter.team and p.name != shooter.name]
        others = [p for p in opponents if p.name != keeper.name]

        def chance(k):
            k = gardien.on_the_ground(k, self.ball.down_until_s, self.now)
            return shooting.physical_shot_chance(shooter, goal, k, others + [k], mates)

        past = self.history.get(keeper.name, ())
        s = {"distance": distance, "profondeur": depth, "visée": gardien.face_depth(distance), "chance": chance(keeper),
             "sol au tir": self.now < self.ball.down_until_s.get(keeper.name, 0.0), "suivi": False,
             "dépassé": depth >= distance - 1.0}
        s["haut"] = depth - s["visée"] > HIGH_M
        if s["haut"]:
            s["origine"] = origin(past, bool(past) and past[-1]["profondeur"] - s["visée"] > HIGH_M)
        w = self.window.get(keeper.name)
        if w is not None and w["porteur"] == shooter.name:
            a, b = w["ombres"][NOW], w["ombres"][WANTED]
            s |= {"suivi": True, "contrôle": a.position.distance_to(keeper.position), "déplacé": a.position.distance_to(b.position),
                  "chance actuelle": chance(a), "chance proposée": chance(b), "vitesse actuelle": a.velocity.length(),
                  "vitesse proposée": b.velocity.length(), "profondeur proposée": abs(b.position.x - goal.x), "durée": self.now - w["début"]}
        self.shots.append(s)


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    names = (("_step_player", probe.player), ("step", probe.stepped), ("draw_shot_error", probe.shot))
    kept = [getattr(match, name) for name, _ in names]
    if not bare:
        for (name, relay), real in zip(names, kept):
            setattr(match, name, relay(real))
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        for (name, _), real in zip(names, kept):
            setattr(match, name, real)
    for name in list(probe.window):
        probe.close(name)
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "fenêtres": probe.done, "tirs": probe.shots}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def show(label, items, value, below=None, verdict=None):
        """Moyenne par match (`below` absent) ou par élément de `below`, tirage des matchs."""
        top = [sum(value(x) for x in items(r)) for r in rows]
        base = [len(below(r)) for r in rows] if below else [1] * n

        def ratio(ix):
            d = sum(base[i] for i in ix)
            return sum(top[i] for i in ix) / d if d else math.nan
        boots = sorted(v for v in map(ratio, samples) if not math.isnan(v)) or [math.nan]
        low, high = boots[int(0.025 * len(boots))], boots[max(0, int(0.975 * len(boots)) - 1)]
        print(f"  {label:<78}{ratio(range(n)):7.3f} [{low:.3f} ; {high:.3f}]" + (f"  -> {verdict(low, high)}" if verdict else ""))
        return low, high

    wins, shots = (lambda r: r["fenêtres"]), (lambda r: r["tirs"])
    tracked = lambda r: [s for s in r["tirs"] if s["suivi"]]  # noqa: E731
    high = lambda r: [s for s in r["tirs"] if s["haut"]]  # noqa: E731
    print("CONTRÔLE : ombre de la loi actuelle contre la vraie place")
    good = {}
    for label, ends in (("fenêtres", [w["contrôle"] for r in rows for w in r["fenêtres"]]), ("tirs", [s["contrôle"] for r in rows for s in tracked(r)])):
        close = 100.0 * sum(c <= 0.1 for c in ends) / max(1, len(ends))
        good[label] = close >= 95.0
        print(f"  {label} à 0,1 m ou moins : {close:.1f} % de {len(ends)}  -> {'ADMIS' if good[label] else 'REFUSÉ'}")
    show("chance de but, ombre actuelle moins vrai gardien, par tir suivi", tracked, lambda s: s["chance actuelle"] - s["chance"], tracked)
    away = lambda r: [s for s in r["tirs"] if not s["suivi"]]  # noqa: E731
    show(f"chance de but des tirs non suivis ({sum(len(away(r)) for r in rows)} tirs)", away, lambda s: s["chance"], away)
    show("tirs en face-à-face par match [base 2,20]", shots, lambda s: 1)
    show("tirs suivis par l'ombre, par match", tracked, lambda s: 1)
    show("tireur au but (m) [base 14,4]", shots, lambda s: s["distance"], shots)
    show("gardien à sa ligne (m) [base 5,4]", shots, lambda s: s["profondeur"], shots)
    print("ORIGINE du gardien trop sorti")
    show("tirs concernés par match [base 0,68]", high, lambda s: 1)
    ground = (0.0, 0.0)
    kinds = sorted({s["origine"] for r in rows for s in high(r)} | {"au sol"})
    for kind in kinds:
        found = show(f"part : {kind}", high, lambda s, kind=kind: s["origine"] == kind, high,
             (lambda lo, hi: "DETTE, PAS DE CODE" if lo > 0.5 else "M2c DÉCIDE") if kind == "au sol" else None)
        ground = found if kind == "au sol" else ground
    show("part encore au sol au moment du tir", high, lambda s: s["sol au tir"], high)
    show("part déjà dépassé", high, lambda s: s["dépassé"], high)
    print("OMBRE DE LA LOI")
    show("fenêtres de face-à-face par match", wins, lambda w: 1)
    v = show("V, fenêtres dont la place finale change de 1 m ou plus, par match", wins, lambda w: w["déplacé"] >= MOVED_M)
    show("   part des fenêtres", wins, lambda w: w["déplacé"] >= MOVED_M, wins)
    show("   tirs dont la place change de 1 m ou plus, par match", tracked, lambda s: s["déplacé"] >= MOVED_M)
    show("chance de but, loi actuelle (ombre)", tracked, lambda s: s["chance actuelle"], tracked)
    show("chance de but, loi proposée (ombre)", tracked, lambda s: s["chance proposée"], tracked)
    gain = lambda s: s["chance proposée"] - s["chance actuelle"]  # noqa: E731
    g = show("G, proposée moins actuelle, par tir suivi", tracked, gain, tracked)
    verdict = "SONDE REFUSÉE" if not good["fenêtres"] else "DETTE, ORIGINE AU SOL" if ground[0] > 0.5 else \
        "G ILLISIBLE, PROPRIÉTAIRE" if not good["tirs"] else "ON CODE (accord du propriétaire d'abord)" if v[0] > 1.0 and g[1] < 0.0 else \
        "DETTE" if v[1] < 1.0 or g[0] > 0.0 else "PROPRIÉTAIRE, AVEC LES CHIFFRES"
    print(f"  LECTURE : {verdict}")
    for label, test in (("trop sorti, devant le tireur", lambda s: s["haut"] and not s["dépassé"]), ("trop sorti, dépassé", lambda s: s["haut"] and s["dépassé"]),
                        ("les autres", lambda s: not s["haut"])):
        some = lambda r, test=test: [s for s in tracked(r) if test(s)]  # noqa: E731
        show(f"   G, {label} (description, {sum(len(some(r)) for r in rows)} tirs)", some, gain, some)
    show("gardien arrêté au tir (moins de 1,5 m/s), loi actuelle", tracked, lambda s: s["vitesse actuelle"] < gardien.FACE_STOPPED_MPS, tracked)
    show("gardien arrêté au tir, loi proposée", tracked, lambda s: s["vitesse proposée"] < gardien.FACE_STOPPED_MPS, tracked)
    show("gardien à sa ligne au tir, loi proposée (m)", tracked, lambda s: s["profondeur proposée"], tracked)


if __name__ == "__main__":
    action, start, count, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seeds = range(start, start + count)
    if action == "jouer":
        from scripts import porte
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else os.cpu_count()
        first = FIRST if FIRST <= start < FIRST + COUNT else start  # témoins sans sonde : une seule fois, au début de la série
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
            print("moteur", engines.pop()[:16], "; graines", start, "à", start + count - 1, ";", n if (n := len(rows)) else 0, "matchs")
            print("empreintes égales avec et sans sonde :", same, "sur", len(twice))
            read(rows)
