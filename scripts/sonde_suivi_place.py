r"""Suivi de sa place par le joueur sans ballon (V2, ticket v2-realisme/L98c, réserve A1 du L98b), moteur inchangé.

Lecture seule, avec les enveloppes de `scripts.sonde_bloc.Probe`. Place = `Bloc.reference` (sans l'erreur de
Positioning, lecture sans tirage).

Relevés (joueurs de champ de l'équipe sans ballon) :
- coulissement sur 2 et 5 s (forme sans ballon, ballon déplacé en largeur d'au moins 5 et 8 m) : part du déplacement
  du ballon suivie par le joueur et par sa place, dans les fenêtres où il n'a changé ni de rôle ni de situation perçue
  (« stables ») et dans les autres ;
- replacement sans ballon (rôle `replacement`, action « se replacer », situation sans ballon, cible à 3 m ou plus),
  toutes les 0,5 s : vitesse réelle, allure visée (vitesse atteignable × intensité), part de sa vitesse dirigée vers
  la cible, vitesse de glissement de sa place sur la dernière demi-seconde, temps depuis le début du rôle ;
- arrêts et départs (vitesse sous 0,5 m/s, puis au-dessus de 1 m/s) par joueur et par minute sans ballon ; vitesse
  1 et 2 s après un départ en replacement (montée en vitesse) ;
- dépassement de sa place : avance du joueur sur sa place dans le sens où elle a glissé pendant la dernière seconde
  (glissement d'au moins 1 m), toutes les 0,5 s, en replacement ;
- changements de sens latéral (vitesse en largeur au-dessus de 1 m/s, de signe opposé en 1 s ou moins) par joueur et
  par minute sans ballon ; pas où la vitesse dépasse la vitesse atteignable (Pace, fatigue) ;
- dans les fenêtres de coulissement : dispersion du suivi entre joueurs d'une même fenêtre, suivi selon Anticipation
  (tiers bas, moyen, haut), côté faible (joueurs du côté opposé au ballon en fin de fenêtre : suivi et distance à leur
  place).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_suivi_place 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_suivi_place --analyse f.json
  comparaison : .venv\Scripts\python.exe -m scripts.sonde_suivi_place --comparer avant.json apres.json"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_bloc import Probe as BlocProbe
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.condition import effective_rating
from v2engine.movement import reachable_speed_mps
from v2engine.geometry import PITCH_WIDTH_M
from v2engine.situation import DEFENSE_PLACEE, TRANSITION_DEFENSIVE

WITHOUT_BALL = (DEFENSE_PLACEE, TRANSITION_DEFENSIVE)
WINDOWS = ((2.0, 5.0), (5.0, 8.0))  # (durée, déplacement minimal du ballon en largeur)
SAMPLE_S = 0.5
MIN_TARGET_M = 3.0
GLIDE_BINS = (0.0, 1.0, 2.0, 3.0, 4.0)  # vitesse de glissement de la place (m/s), bornes basses
STOP_MPS, START_MPS = 0.5, 1.0  # arrêt sous 0,5 m/s, départ au-dessus de 1 m/s (hystérésis de la sonde)
RAMP_S = (1.0, 2.0)  # vitesse relevée 1 et 2 s après un départ
GLIDE_LOOKBACK_S, GLIDE_MIN_M = 1.0, 1.0  # sens du glissement de la place : sur la dernière seconde, 1 m au moins
LATERAL_MPS, REVERSAL_S = 1.0, 1.0  # changement de sens latéral
OVERSPEED_MPS = 0.1  # marge sur la vitesse atteignable
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65


class Probe(BlocProbe):
    def __init__(self) -> None:
        super().__init__()
        self.targets: dict = {}  # joueur -> cible de son intention
        self.state: dict[str, tuple] = {}  # joueur -> (rôle, situation, depuis)
        self.windows = {w: [] for w, _ in WINDOWS}  # (stable, joueur, place)
        self.speeds: list[tuple] = []  # (vitesse, allure visée, part vers la cible, glissement, tenue, situation)
        self.snaps: list[tuple] = []  # (instant, équipe sans ballon, ballon y, {joueur: (y, place y, depuis)})
        self.places: dict[str, tuple] = {}  # joueur -> (instant, place) au relevé précédent
        self.next_snap = 0.0
        self.moving: dict[str, bool] = {}
        self.stops = 0
        self.starts = 0
        self.without_ball_s = 0.0
        self.ramps: list[tuple[str, float, float]] = []  # (joueur, instant du départ, délai) à relever
        self.ramp_rows: list[tuple] = []  # (délai, vitesse, allure visée)
        self.lateral: dict[str, tuple[int, float]] = {}  # joueur -> (signe, instant)
        self.reversals = 0
        self.overspeed = [0, 0]  # pas au-delà de la vitesse atteignable, pas relevés
        self.place_trail: dict[str, list[tuple[float, object]]] = {}
        self.ahead: list[float] = []  # avance sur sa place dans le sens du glissement (m)
        self.last_t: float | None = None
        self.window_id = 0

    def think(self, real):
        probe = self

        def keep(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            probe.targets[player.name] = intention.target
            return intention
        return super().think(keep)

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        if self.bloc is None:
            return
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        field = [p for p in players if p.poste != "GK"]
        for p in field:
            role, action, intensity, situation = self.intent.get(p.name, ("", "", 0.0, None))
            before = self.state.get(p.name)
            if before is None or before[0] != role or before[1] != situation:
                self.state[p.name] = (role, situation, now_s)
            self._motion(p, role, action, intensity, situation, now_s, dt)
        if now_s + 1e-9 >= self.next_snap:
            self.next_snap = now_s + SAMPLE_S
            self._speeds(now_s, field, ball)
            self._snap(now_s, field, ball)

    def _motion(self, p, role, action, intensity, situation, now_s, dt) -> None:
        speed = p.velocity.length()
        self.overspeed[0] += speed > reachable_speed_mps(p) + OVERSPEED_MPS
        self.overspeed[1] += 1
        if situation not in WITHOUT_BALL:
            self.moving.pop(p.name, None)
            self.lateral.pop(p.name, None)
            return
        self.without_ball_s += dt
        moving = self.moving.get(p.name)
        if moving is None:
            moving = speed >= START_MPS
        elif moving and speed < STOP_MPS:
            moving = False
            self.stops += 1
        elif not moving and speed > START_MPS:
            moving = True
            self.starts += 1
            if role == "replacement" and action == "se replacer":
                self.ramps.extend((p.name, now_s, delay) for delay in RAMP_S)
        self.moving[p.name] = moving
        vy = p.velocity.y
        if abs(vy) > LATERAL_MPS:
            sign = 1 if vy > 0.0 else -1
            last = self.lateral.get(p.name)
            if last is not None and last[0] != sign and now_s - last[1] <= REVERSAL_S + 1e-9:
                self.reversals += 1
            self.lateral[p.name] = (sign, now_s)
        due = [r for r in self.ramps if r[0] == p.name and now_s + 1e-9 >= r[1] + r[2]]
        for r in due:
            self.ramps.remove(r)
            if role == "replacement" and action == "se replacer":
                self.ramp_rows.append((r[2], round(speed, 2), round(reachable_speed_mps(p) * intensity, 2)))

    def _speeds(self, now_s, field, ball) -> None:
        for p in field:
            role, action, intensity, situation = self.intent.get(p.name, ("", "", 0.0, None))
            if situation not in WITHOUT_BALL:
                self.places.pop(p.name, None)
                continue
            place = self.bloc.reference(p, ball.position, situation, now_s)
            last = self.places.get(p.name)
            self.places[p.name] = (now_s, place, situation)
            trail = [t for t in self.place_trail.get(p.name, []) if now_s - t[0] <= GLIDE_LOOKBACK_S + 1e-9
                     and t[2] == situation]
            if role == "replacement" and trail and now_s - trail[0][0] >= GLIDE_LOOKBACK_S - 1e-9:
                glide = place - trail[0][1]
                if glide.length() >= GLIDE_MIN_M:
                    offset = p.position - place
                    self.ahead.append(round((offset.x * glide.x + offset.y * glide.y) / glide.length(), 2))
            self.place_trail[p.name] = trail + [(now_s, place, situation)]
            target = self.targets.get(p.name)
            if role != "replacement" or action != "se replacer" or target is None or last is None \
                    or last[2] != situation:
                continue
            to = target - p.position
            distance = to.length()
            if distance < MIN_TARGET_M:
                continue
            speed = p.velocity.length()
            toward = (p.velocity.x * to.x + p.velocity.y * to.y) / distance
            glide = place.distance_to(last[1]) / max(1e-9, now_s - last[0])
            self.speeds.append((round(speed, 2), round(reachable_speed_mps(p) * intensity, 2), round(toward, 2),
                                round(glide, 2), round(now_s - self.state[p.name][2], 1), situation))

    def _snap(self, now_s, field, ball) -> None:
        if self.holder_team is None:
            self.snaps = []
            return
        defending = "away" if self.holder_team == "home" else "home"
        places = {p.name: self.bloc.reference(p, ball.position, DEFENSE_PLACEE, now_s) for p in field
                  if p.team == defending}
        snap = {p.name: (p.position.y, places[p.name].y, self.state.get(p.name, ("", None, now_s))[2],
                         p.position.distance_to(places[p.name]), effective_rating(p, "Anticipation"))
                for p in field if p.team == defending}
        self.snaps = [s for s in self.snaps if s[1] == defending and now_s - s[0] <= max(w for w, _ in WINDOWS) + 1e-9]
        for window, minimum in WINDOWS:
            old = next((s for s in self.snaps if abs(now_s - s[0] - window) < 1e-6), None)
            if old is None or abs(ball.position.y - old[2]) < minimum:
                continue
            sign = 1.0 if ball.position.y > old[2] else -1.0
            moved = abs(ball.position.y - old[2])
            self.window_id += 1
            center = PITCH_WIDTH_M / 2.0
            for name, (y, place_y, since, distance, anticipation) in snap.items():
                if name in old[3]:
                    y0, place_y0 = old[3][name][:2]
                    weak = int((y - center) * (ball.position.y - center) < 0.0)
                    self.windows[window].append((int(since <= old[0] + 1e-9), round(sign * (y - y0) / moved, 3),
                                                 round(sign * (place_y - place_y0) / moved, 3), round(anticipation, 1),
                                                 weak, round(distance, 2), self.window_id))
        self.snaps.append((now_s, defending, ball.position.y, snap))

    def result(self) -> dict:
        return {"coulissement": {f"{w:g}": v for w, v in self.windows.items()}, "replacement": self.speeds,
                "arrêts": self.stops, "départs": self.starts, "minutes sans ballon": round(self.without_ball_s / 60.0, 2),
                "montée": self.ramp_rows, "avance": self.ahead, "changements de sens": self.reversals,
                "au-delà du plafond": self.overspeed}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result()}
    del trace
    return out


def _mean(values) -> float:
    values = list(values)
    return round(statistics.fmean(values), 2) if values else float("nan")


def _speed_block(rows) -> dict:
    return {"relevés": len(rows), "vitesse réelle (m/s)": _mean(r[0] for r in rows),
            "allure visée (m/s)": _mean(r[1] for r in rows),
            "vitesse vers la cible (m/s)": _mean(r[2] for r in rows),
            "glissement de la place (m/s)": _mean(r[3] for r in rows)}


def analyse(results: list[dict]) -> dict:
    out: dict = {"matchs": len(results)}
    for window, _ in WINDOWS:
        rows = [r for m in results for r in m["coulissement"][f"{window:g}"]]
        block = {}
        for stable, label in ((1, "sans changement de rôle ni de situation"), (0, "avec un changement")):
            sel = [r for r in rows if r[0] == stable]
            block[label] = {"part": f"{len(sel) / max(1, len(rows)):.0%}", "joueur": _mean(r[1] for r in sel),
                            "place": _mean(r[2] for r in sel)}
        block["toutes"] = {"joueur": _mean(r[1] for r in rows), "place": _mean(r[2] for r in rows)}
        groups: dict = {}
        for r in rows:
            groups.setdefault(r[6], []).append(r[1])
        spreads = [statistics.pstdev(v) for v in groups.values() if len(v) >= 3]
        block["dispersion du suivi entre joueurs d'une fenêtre (écart type)"] = _mean(spreads)
        cuts = sorted(r[3] for r in rows)
        if cuts:
            low, high = cuts[len(cuts) // 3], cuts[2 * len(cuts) // 3]
            block["suivi selon Anticipation"] = {
                "tiers bas": _mean(r[1] for r in rows if r[3] < low),
                "tiers moyen": _mean(r[1] for r in rows if low <= r[3] < high),
                "tiers haut": _mean(r[1] for r in rows if r[3] >= high)}
        weak = [r for r in rows if r[4]]
        strong = [r for r in rows if not r[4]]
        block["côté faible"] = {"part": f"{len(weak) / max(1, len(rows)):.0%}", "joueur": _mean(r[1] for r in weak),
                                "place": _mean(r[2] for r in weak),
                                "distance à la place en fin de fenêtre (m)": _mean(r[5] for r in weak)}
        block["côté ballon"] = {"joueur": _mean(r[1] for r in strong), "place": _mean(r[2] for r in strong),
                                "distance à la place en fin de fenêtre (m)": _mean(r[5] for r in strong)}
        out[f"coulissement sur {window:g} s"] = block
    rows = [r for m in results for r in m["replacement"]]
    for situation in WITHOUT_BALL:
        sel = [r for r in rows if r[5] == situation]
        block = _speed_block(sel)
        block["par glissement de la place"] = {
            f"{lo:g} m/s et plus" if k == len(GLIDE_BINS) - 1 else f"{lo:g} à {GLIDE_BINS[k + 1]:g} m/s":
                _speed_block([r for r in sel if lo <= r[3] < (GLIDE_BINS[k + 1] if k + 1 < len(GLIDE_BINS) else 1e9)])
            for k, lo in enumerate(GLIDE_BINS)}
        block["par temps depuis le début du rôle"] = {
            f"{lo:g} à {hi:g} s" if hi < 99 else f"{lo:g} s et plus": _speed_block([r for r in sel if lo <= r[4] < hi])
            for lo, hi in ((0.0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 99.0))}
        out[f"replacement à {MIN_TARGET_M:g} m ou plus de sa cible, {situation}"] = block
    minutes = sum(m["minutes sans ballon"] for m in results) or 1.0
    out["sans ballon, par joueur et par minute"] = {
        "arrêts": round(sum(m["arrêts"] for m in results) / minutes, 2),
        "départs": round(sum(m["départs"] for m in results) / minutes, 2),
        "changements de sens latéral": round(sum(m["changements de sens"] for m in results) / minutes, 2)}
    ramp = [r for m in results for r in m["montée"]]
    out["montée en vitesse après un départ en replacement"] = {
        f"après {d:g} s": {"relevés": len(sel), "vitesse (m/s)": _mean(r[1] for r in sel),
                           "allure visée (m/s)": _mean(r[2] for r in sel)}
        for d in RAMP_S for sel in [[r for r in ramp if r[0] == d]]}
    ahead = sorted(a for m in results for a in m["avance"])
    if ahead:
        out["avance sur sa place dans le sens du glissement (replacement)"] = {
            "relevés": len(ahead), "moyenne (m)": _mean(ahead),
            "part à plus de 1 m devant": f"{sum(a > 1.0 for a in ahead) / len(ahead):.1%}",
            "part à plus de 2 m devant": f"{sum(a > 2.0 for a in ahead) / len(ahead):.1%}",
            "90e centile (m)": ahead[int(0.9 * (len(ahead) - 1))]}
    over = [sum(m["au-delà du plafond"][k] for m in results) for k in (0, 1)]
    out["pas au-delà de la vitesse atteignable"] = f"{over[0]} sur {over[1]}"
    return out


def compare(before: list[dict], after: list[dict]) -> dict:
    a, b = analyse(before), analyse(after)
    return {k: {"avant": a[k], "après": b[k]} for k in a if k != "matchs"}


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.comparer:
        _print(compare(_load(args.comparer[0]), _load(args.comparer[1])))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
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
