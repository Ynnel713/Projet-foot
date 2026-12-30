r"""Où va un joueur pendant son contrôle ? La règle candidate contre de vrais joueurs, puis à blanc dans nos matchs (V2, ticket
v2-realisme/L190e, étape 3, DEC-344), moteur inchangé.

`reel` : depuis la place et la vitesse d'un vrai receveur, une seconde de `movement.step` vers trois cibles (le but, la règle, sa course), et l'écart
avec sa vraie place. `jouer` : chaque contrôle de nos matchs est rejoué à côté, vers le but (témoin) et selon la règle, les autres joueurs gardant leur
trajectoire. Contrat, seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_controle reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_controle jouer 36 --debut 12416 --processus 4 --json moteur.json
  uv run python -m scripts.sonde_controle ressemblance --reel reel.json
  uv run python -m scripts.sonde_controle portee --moteur moteur.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_largeur_possession as lp
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import perception_memory
from v2engine.cerveau import OPPONENT_GOAL
from v2engine.danger import danger
from v2engine.decision import DECISION_INTERVAL_S, DRIBBLE_DIRECTIONS_DEG, DRIBBLE_REACH_M, DRIBBLE_STEP_M, arrival_s, free_point
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState, step
from v2engine.possession import RECEPTION_SPEED_FACTOR

DIRECTIONS_DEG = (*DRIBBLE_DIRECTIONS_DEG, 135.0, -135.0, 180.0)
GOAL, RULE, RUN, ONCE = AIMS = ("but", "règle", "course", "règle lue au contact")  # la dernière : sans rien savoir de la suite
HORIZON = 10  # images : 1,0 s
NOTE = 55
CLASSES_M = (2.0, 4.0, 6.0)
CLASS_NAMES = ("moins de 2 m", "2 à 4 m", "4 à 6 m", "6 m et plus")
KNOWN = {"réception": (0.675, 0.972), "contrôle fini": (0.462, None), "fin": (0.454, 0.879)}
KNOWN_TOL, HALF = 0.001, 0.5
MOVED_M, WITNESS_TOL = 0.5, 0.02
LIKE, UNLIKE, UNREADABLE = "la règle ressemble plus au réel que la cible d'aujourd'hui", "pas de code : la règle ne ressemble pas plus au réel", "mesure illisible"
GO, TOO_SMALL = "portée suffisante", "pas de code : portée trop petite"


# --- règle candidate --------------------------------------------------------------------------------------------------------------

def headings(team: str) -> list[Vec2]:
    """Huit directions au pas de 45°, droit vers le but adverse d'abord."""
    forward = 1.0 if team == "home" else -1.0
    out = []
    for angle in DIRECTIONS_DEG:
        rad = math.radians(angle)
        out.append(Vec2(0.0 if abs(angle) == 90.0 else forward * math.cos(rad), 0.0 if abs(angle) == 180.0 else math.sin(rad)))
    return out


def free_along(player: PlayerState, seen: list[PlayerState], heading: Vec2) -> Vec2 | None:
    return free_point(player, seen, heading, 1.0, speed_factor=RECEPTION_SPEED_FACTOR)


def control_heading(player: PlayerState, seen: list[PlayerState], kept: Vec2 | None = None) -> tuple[Vec2, bool]:
    """Cap du porteur pendant son contrôle, et s'il est libre : le cap tenu s'il l'est encore, sinon la direction libre la plus dangereuse ; aucune libre,
    celle que l'adversaire atteint le plus tard. `seen` : les adversaires tels qu'il les perçoit."""
    if kept is not None and free_along(player, seen, kept) is not None:
        return kept, True
    free, closed = [], []
    for heading in headings(player.team):
        first = player.position + heading * DRIBBLE_STEP_M
        if not (0.0 <= first.x <= PITCH_LENGTH_M and 0.0 <= first.y <= PITCH_WIDTH_M):
            continue
        point = free_along(player, seen, heading)
        if point is not None:
            free.append((danger(point, player.team), heading))
        else:
            closed.append((min(arrival_s(o, first) for o in seen), heading))
    if not free and not closed:  # hors du terrain de plus d'un pas (suivi réel) : il revient vers le centre
        return Vec2(PITCH_LENGTH_M / 2.0 - player.position.x, PITCH_WIDTH_M / 2.0 - player.position.y).normalized(), False
    best = max(free or closed, key=lambda c: c[0])
    return best[1], bool(free)


class Shadow:
    """Le porteur rejoué à côté du match pendant son contrôle."""

    def __init__(self, player: PlayerState, aim: str) -> None:
        self.player, self.aim, self.heading, self.free, self.next_s, self.changes = player, aim, None, False, 0.0, 0
        speed = player.velocity.length()
        self.run = player.velocity * (1.0 / speed) if speed > 1e-6 else None

    def read(self, now_s: float, seen) -> None:
        """`seen` : fonction qui rend les adversaires perçus ; lue au contact, puis toutes les `DECISION_INTERVAL_S`."""
        if self.aim not in (RULE, ONCE) or now_s + 1e-9 < self.next_s or (self.aim == ONCE and self.heading is not None):
            return
        heading, self.free = control_heading(self.player, seen(self.player), self.heading if self.free else None)
        self.changes += self.heading is not None and heading != self.heading
        self.heading, self.next_s = heading, now_s + DECISION_INTERVAL_S

    def move(self, dt: float, fetch: Vec2 | None = None) -> None:
        """`fetch` : ballon que le porteur du match allait chercher (contrôle un peu long, L27a) ; suivi par le seul témoin."""
        p = self.player
        if self.aim == GOAL and fetch is not None:
            target = fetch
        elif self.aim == GOAL:
            target = OPPONENT_GOAL[p.team]
        else:
            way = self.run if self.aim == RUN else self.heading
            target = p.position if way is None else p.position + way * DRIBBLE_REACH_M
        self.player = step(p, dt, target, 0.0, RECEPTION_SPEED_FACTOR, look_at=None)


# --- moteur -----------------------------------------------------------------------------------------------------------------------

def spot(p) -> list[float]:
    return [round(p.position.x, 2), round(p.position.y, 2)]


class ControlProbe(lp.WidthProbe):
    def __init__(self, seed: int) -> None:
        super().__init__(seed)
        self.memory, self.shadows, self.now_s, self.last_s, self.fetch = None, None, 0.0, 0.0, None

    def install(self):
        restore, real_update, probe = super().install(), perception_memory.PerceptionMemory.update, self

        def update(self, *args, **kwargs):
            probe.memory = self
            return real_update(self, *args, **kwargs)
        perception_memory.PerceptionMemory.update = update

        def undo() -> None:
            perception_memory.PerceptionMemory.update = real_update
            restore()
        return undo

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.last_s, self.now_s = self.now_s, now_s
        super().__call__(now_s, players, ball, scoring_team)

    def shadows_of(self, who: PlayerState) -> list[Shadow]:
        """Le témoin, puis la forme jugée (rangée sous `RULE`)."""
        return [Shadow(who, a) for a in (GOAL, RULE)]

    def _blank(self, *args) -> None:
        """L'essai de largeur est clos."""

    def _follow(self, players, ball) -> None:
        one = self.spell
        if one is not None and ball.holder == one["qui"]:
            who = next(p for p in players if p.name == ball.holder)
            rivals = [p for p in players if p.team != who.team]

            def seen(shadow):
                return self.memory.perceived_opponents(shadow, rivals, self.now_s)
            if "place" not in one:
                field = [p for p in rivals if p.poste != "GK"]
                one["place"], self.shadows = spot(who), None
                one["adversaire"] = spot(min(field, key=lambda p: p.position.distance_to(who.position))) if field else None
                one["domicile"] = who.team == "home"
                if ball.receiving:
                    self.shadows = self.shadows_of(who)
                    self.shadows[1].read(self.now_s, seen)
            elif self.shadows is not None:
                for s in self.shadows:
                    s.move(self.now_s - self.last_s, self.fetch)
                self.shadows[1].read(self.now_s, seen)
            if self.shadows is not None:
                one |= {"vrai": spot(who), GOAL: spot(self.shadows[0].player), RULE: spot(self.shadows[1].player), "caps": self.shadows[1].changes}
                if not ball.receiving:
                    self.shadows = None
        self.fetch = None if ball.long_control is None else ball.long_control[1]
        super()._follow(players, ball)


def play(i: int, duration_minutes: float = 90.0) -> dict:
    probe = ControlProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"fil": probe.spells}


# --- suivi réel -------------------------------------------------------------------------------------------------------------------

def state(name: str, men: dict[str, se.Man], past: dict[str, se.Man], ball_from: se.Man | None = None) -> PlayerState:
    m = men[name]
    vx, vy = cp.speed(men, past, name)
    look = Vec2(vx, vy) if math.hypot(vx, vy) > 0.5 or ball_from is None else Vec2(ball_from.x - m.x, ball_from.y - m.y)
    notes = {n: NOTE for n in ("Pace", "Acceleration", "Agility", "Stamina")}
    return PlayerState(name=name, team=m.team, poste="GK" if m.keeper else "MC", position=Vec2(m.x, m.y), velocity=Vec2(vx, vy), pace=NOTE, acceleration=NOTE,
                       stamina=NOTE, home_target=Vec2(m.x, m.y), attributes=notes, facing=look.normalized() if look.length() > 1e-6 else Vec2(1.0, 0.0))


def replayed(who: str, passer: str, photos: dict[int, dict[str, se.Man]], first: int) -> dict | None:
    """Une seconde de contrôle d'un vrai joueur ; None s'il manque une image."""
    frames = [photos.get(first + k, {}) for k in range(-cp.SPEED_FRAMES, HORIZON + 1)]
    if any(who not in f for f in frames) or any(not se.rivals(f, f[who].team) for f in frames):
        return None
    now = frames[cp.SPEED_FRAMES:]
    start, end = now[0][who], now[-1][who]
    shadows = {a: Shadow(state(who, now[0], frames[0], now[0].get(passer)), a) for a in AIMS}

    def seen_at(k: int):
        return lambda _: [state(n, now[k], frames[k]) for n, m in now[k].items() if m.team != start.team]
    for s in shadows.values():
        s.read(0.0, seen_at(0))
    for k in range(1, HORIZON + 1):
        for s in shadows.values():
            s.move(1.0 / se.FRAMES_PER_S)
        shadows[RULE].read(k / se.FRAMES_PER_S, seen_at(k))
    near = now[0][se.nearest(start, se.rivals(now[0], start.team))]
    return {"écarts": [round(math.hypot(s.player.position.x - end.x, s.player.position.y - end.y), 3) for s in shadows.values()],
            "place": [round(start.x, 2), round(start.y, 2)], "vrai": [round(end.x, 2), round(end.y, 2)], "adversaire": [round(near.x, 2), round(near.y, 2)],
            "domicile": start.team == "home", "course": [round(v, 2) for v in cp.speed(now[0], frames[0], who)], "vu": all(f[who].seen for f in now),
            RULE: spot(shadows[RULE].player), GOAL: spot(shadows[GOAL].player)}


def real_match(match_id: str) -> dict:
    events = se.possessions(match_id)
    ground = [(passer, who, k) for _, passer, who, k in cp.aimed_passes(events, se.ball_heights(match_id)) if k is not None
              and int(events[k]["frame_end"]) - int(events[k]["frame_start"]) >= HORIZON]
    shifts = [0, -2, 2]
    wanted = {int(events[k]["frame_start"]) + s + j for *_, k in ground for s in shifts for j in range(-cp.SPEED_FRAMES, HORIZON + 1)}
    photos = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
              for f in sr.read_skillcorner(match_id) if f.number in wanted}
    out: dict[str, list] = {n: [] for n in cp.VOTING}
    for passer, who, k in ground:
        first = int(events[k]["frame_start"])
        if photos.get(first, {}).get(who, se.Man("", 0, 0, True)).keeper:
            continue
        for s, name in zip(shifts, cp.VOTING):
            one = replayed(who, passer, photos, first + s)
            if one is not None:
                out[name].append(one)
    return {"match": match_id, "contrôles": out, "fil": lp.real_match(match_id)["fil"]}


# --- lecture ----------------------------------------------------------------------------------------------------------------------

def alike(rows: list[dict], name: str) -> dict:
    """Écart moyen à la vraie place (m) selon la cible, et les deux différences qui votent."""
    sums = np.array([[len(r["contrôles"][name]), *np.sum([c["écarts"] for c in r["contrôles"][name]], axis=0)] for r in rows if r["contrôles"][name]], float)
    every = np.vstack([np.ones(len(sums)), cp.resampled(len(sums))]) @ sums
    e = every[:, 1:] / every[:, :1]
    return {"contrôles": int(sums[:, 0].sum()), **{a: se.interval(e[:, j]) for j, a in enumerate(AIMS)},
            "règle − but": se.interval(e[:, 1] - e[:, 0]), "règle − course": se.interval(e[:, 1] - e[:, 2]),
            "au contact − but": se.interval(e[:, 3] - e[:, 0]), "au contact − course": se.interval(e[:, 3] - e[:, 2])}


def first_verdict(cases: list[dict]) -> str:
    return LIKE if all(c[f"{r} − but"][2] < 0.0 and c[f"{r} − course"][1] <= 0.0 for c in cases for r in ("règle", "au contact")) else UNLIKE


def away(place, end, foe) -> bool:
    """Son propre déplacement l'a-t-il éloigné de l'adversaire, laissé où il était ?"""
    return math.dist(end, foe) > math.dist(place, foe)


def leaves(controls: list[list[dict]], key: str, seed: int) -> list[tuple]:
    """Part des contrôles où il s'éloigne de l'adversaire le plus proche, par distance au départ."""
    out = []
    for c in range(len(CLASS_NAMES)):
        pairs = []
        for one in controls:
            mine = [x for x in one if x.get(key) and x["adversaire"] and np.searchsorted(CLASSES_M, math.dist(x["place"], x["adversaire"]), side="right") == c]
            pairs.append((sum(away(x["place"], x[key], x["adversaire"]) for x in mine), len(mine)))
        out.append(se.interval(lp.ratio(pairs, seed)))
    return out


def motion(controls: list[list[dict]], key: str, seed: int) -> dict[str, tuple]:
    """Sens du déplacement (parts) ; vers le but adverse : gagne du terrain de 0,5 m au moins ; vers l'axe : se rapproche de l'axe de 0,5 m au moins."""
    def share(test):
        return se.interval(lp.ratio([(sum(test(x) for x in one if x.get(key)), sum(bool(x.get(key)) for x in one)) for one in controls], seed))
    def ahead(x):
        return (x[key][0] - x["place"][0]) * (1.0 if x["domicile"] else -1.0)
    def inward(x):
        return abs(x["place"][1] - PITCH_WIDTH_M / 2.0) - abs(x[key][1] - PITCH_WIDTH_M / 2.0)
    return {"avance": share(lambda x: ahead(x) >= MOVED_M), "recule": share(lambda x: ahead(x) <= -MOVED_M), "rentre vers l'axe": share(lambda x: inward(x) >= MOVED_M),
            "va vers sa touche": share(lambda x: inward(x) <= -MOVED_M), "déplacement moyen (m)": share(lambda x: math.dist(x["place"], x[key]))}


def alike_report(rows: list[dict]) -> str:
    cases, out = {n: alike(rows, n) for n in cp.VOTING}, [f"{len(rows)} vrais matchs : écart (m) à la vraie place après 1,0 s, selon la cible"]
    for n, c in cases.items():
        out.append(f"  {n} ({c['contrôles']} contrôles) : " + " ; ".join(f"{a} {cp.shown(c[a], 3)}" for a in AIMS))
        out.append(f"    règle − but {cp.shown(c['règle − but'], 3)} ; règle − course {cp.shown(c['règle − course'], 3)} ; au contact − but {cp.shown(c['au contact − but'], 3)} ; au contact − course {cp.shown(c['au contact − course'], 3)}")
    out.append(f"\n=> VERDICT : {first_verdict(list(cases.values()))}\n\nSans vote (image 0)")
    every = [r["contrôles"]["0"] for r in rows]
    wing = [[c for c in one if lp.on_wing(c["place"][1] - PITCH_WIDTH_M / 2.0)] for one in every]
    for label, controls in (("tous", every), ("sur une aile", wing), ("vus par la caméra", [[c for c in one if c["vu"]] for one in every])):
        for key in ("vrai", GOAL, RULE):
            out.append(f"  {label}, {key} : " + " ; ".join(f"{k} {cp.shown(v)}" for k, v in motion(controls, key, 190).items()))
            out.append("    s'éloigne de l'adversaire : " + " ; ".join(f"{n} {cp.shown(v)}" for n, v in zip(CLASS_NAMES, leaves(controls, key, 190))))
    return "\n".join(out)


def side_at(one: dict, key: str) -> float:
    """Écart à l'axe : relevé tel quel, ou lu sur une place rejouée ; sans contrôle (jeu en une touche), sa place à la réception."""
    if key in (GOAL, RULE):
        return one[key][1] - PITCH_WIDTH_M / 2.0 if key in one else one["réception"]
    return one[key]


def held(rows: list[dict], key: str, seed: int) -> np.ndarray:
    """R : parmi les joueurs sur une aile à la réception, part encore sur l'aile à `key`."""
    mine = [[s for s in r["fil"] if lp.on_wing(s["réception"])] for r in rows]
    return lp.ratio([(sum(lp.on_wing(side_at(s, key)) for s in one), len(one)) for one in mine], seed)


def second_verdict(base: float, rule: float, real: float) -> str:
    return GO if rule >= base + HALF * (real - base) else TOO_SMALL


def reach_report(ours: list[dict], real: list[dict]) -> str:
    out, good = [f"{len(ours)} matchs du moteur, {len(real)} vrais", "\nValidité (joueur servi sur l'aile)"], True
    a = {k: v for k, v in zip(KNOWN, (lp.path(ours, 191)[f"encore sur l'aile {s}"][0] for s in lp.STAGES))}
    b = lp.path(real, 190)
    truth = {"réception": b[f"encore sur l'aile {lp.STAGES[0]}"][0], "contrôle fini": None, "fin": b[f"encore sur l'aile {lp.STAGES[2]}"][0]}
    for k, wanted in KNOWN.items():
        for value, w in zip((a[k], truth[k]), wanted):
            if w is not None:
                good &= abs(value - w) <= KNOWN_TOL
                out.append(f"  {k} : {value:.4f} (attendu {w})")
    gaps = [math.dist(s["vrai"], s[GOAL]) for r in ours for s in r["fil"] if GOAL in s]
    out.append(f"  témoin : le contrôle rejoué vers le but tombe à {np.mean(gaps):.3f} m du vrai en moyenne ({np.mean(np.array(gaps) <= MOVED_M):.3f} à {MOVED_M} m ou moins)")
    witness = held(ours, GOAL, 191)[0] - held(ours, "contrôle fini", 191)[0]
    out.append(f"  témoin : part encore sur l'aile, rejoué moins vrai {witness:+.4f} (± {WITNESS_TOL})")
    if not good or abs(witness) > WITNESS_TOL:
        return "\n".join([*out, f"\n=> VERDICT : {UNREADABLE}"])
    base, rule, true = held(ours, "contrôle fini", 191), held(ours, RULE, 191), held(real, "fin", 190)
    out += ["\nSur l'aile à la réception, encore sur l'aile", f"  moteur, contrôle fini : {cp.shown(se.interval(base), 3)}", f"  à blanc, règle : {cp.shown(se.interval(rule), 3)} ; écart {cp.shown(se.interval(rule - base), 3)}",
            f"  réel, quand il rend le ballon : {cp.shown(se.interval(true), 3)} ; il faut {base[0] + HALF * (true[0] - base[0]):.3f}",
            f"\n=> VERDICT : {second_verdict(base[0], rule[0], true[0])}\n\nSans vote"]
    every = [[s for s in r["fil"] if RULE in s] for r in ours]
    for key in ("vrai", RULE):
        out.append(f"  {'moteur' if key == 'vrai' else 'règle'} : " + " ; ".join(f"{k} {cp.shown(v)}" for k, v in motion(every, key, 191).items()))
        out.append("    s'éloigne de l'adversaire : " + " ; ".join(f"{n} {cp.shown(v)}" for n, v in zip(CLASS_NAMES, leaves(every, key, 191))))
    out.append(f"  changements de cap par contrôle : {np.mean([s['caps'] for one in every for s in one]):.3f}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, first, second = (sub.add_parser(n) for n in ("reel", "jouer", "ressemblance", "portee"))
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=90.0)
    second.add_argument("--moteur", nargs="+", required=True)
    for p in (first, second):
        p.add_argument("--reel", required=True)
    for p in (truth, playing):
        p.add_argument("--json", required=True)
        p.add_argument("--processus", type=int, default=4)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "ressemblance":
        print(alike_report(se.load([args.reel])))
        return
    if args.commande == "portee":
        print(reach_report(se.load(args.moteur), se.load([args.reel])))
        return
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        if args.commande == "reel":
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        else:
            check_series(args.debut, args.matchs)
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
    print(f"{(time.time() - start) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
