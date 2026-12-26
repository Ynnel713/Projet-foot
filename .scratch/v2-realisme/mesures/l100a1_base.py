"""État des lieux du face-à-face (L100a1), jeu INCHANGÉ, lecture seule, aucun tirage consommé.

Unité : une possession d'un porteur de champ (de sa prise du ballon jusqu'à ce qu'il ne l'ait plus), retenue si le gardien
adverse a été en face-à-face avec lui (`gardien.face_to_face`) ou si le porteur est venu à `NEAR_M` ou moins de lui.
« Franc » : face-à-face avec le porteur à `STRICT_M` ou moins du but (définition de mesure, le moteur va jusqu'à 25 m).

Relevé :
- issue de la possession (`scripts.diagnostic_face_a_face`, mêmes règles) ;
- gardien traversé : le porteur, vu devant ou à hauteur du gardien plus tôt dans la possession, passe plus près de la ligne
  que lui (0,5 m), dans le cadre (3,66 m de l'axe) ou plus près que lui du centre du but (0,5 m) ; écart à cet instant.
  À part : porteur déjà derrière lui dès la première image (sortie perdue). Ancien compte du `L100` (profondeur seule) à côté ;
- porteur collé à la ligne de but : à `LINE_M` ou moins d'elle, ballon tenu (défaut du moteur, compté, pas corrigé ici) ;
- à `NEAR_M` ou moins du gardien : temps, écart ballon-porteur, défenseur de champ à moins de 2 m du porteur, et instants où
  le ballon a quitté le pied (hors de portée de jambe, `RECEIVER_REACH_M`) et se trouve plus près du gardien que du porteur ;
- chance qu'il s'engage avec le taux écrit au ticket (0 à 4,0 m, 6 par seconde à 2,5 m et moins), gardien moyen, le jeu ne
  réagissant pas (1 - exp(-somme du taux)) : à la distance de l'homme, à la distance du ballon, et à la distance du ballon
  seulement quand le ballon a quitté le pied ; chacune en face-à-face seulement, puis pour tout porteur ;
- hésitation : durée des passages du gardien dans l'état « face-à-face », ceux d'un seul pas, et ce qui y met fin ;
- gardien en mouvement (`FACE_STOPPED_MPS` ou plus) au départ d'un tir en face-à-face ; tirs, buts, tirs à 16 m ou moins (D-83).

  python l100a1_base.py DEBUT N SORTIE.json [--processus 18]    python l100a1_base.py --lire SORTIE.json
"""
import hashlib
import json
import math
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.diagnostic_face_a_face import PASSED_MARGIN_M, Episode, FaceDiagnostic, _depth  # noqa: E402
from v2engine import gardien, match, shooting  # noqa: E402

LINE_M, STUCK_S, POST_M = 0.1, 0.5, 3.66
SEED, NEAR_M, STRICT_M, D_COMMIT_M, RAMP_M, RATE_PER_S = 20260923, 4.0, 16.5, 2.5, 1.5, 6.0
RULES = ("homme", "ballon", "ballon hors du pied")


def rate(distance_m: float) -> float:
    return RATE_PER_S * min(1.0, max(0.0, (D_COMMIT_M + RAMP_M - distance_m) / RAMP_M))


class Probe:
    def __init__(self) -> None:
        self.open, self.done, self.faces, self.runs, self.issues = None, [], {}, [], FaceDiagnostic()
        self.speeds, self.last_s = [], None

    # état du gardien, relayé sans appel ajouté
    def state(self, real):
        def relay(player, *args):
            out = real(player, *args)
            self.faces.setdefault(player.name, {"now": False, "steps": 0})["now"] = out == gardien.FACE_A_FACE
            return out
        return relay

    def tick(self, now_s, players, ball, scoring_team) -> None:
        dt = 0.0 if self.last_s is None else now_s - self.last_s
        self.last_s = now_s
        events = ball.log.events if ball.log is not None else []
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder is not None else None
        live = holder is not None and ball.restart is None and holder.poste != "GK"
        for name, f in self.faces.items():  # passages dans l'état « face-à-face », et ce qui y met fin
            if f["now"]:
                f["steps"] += 1
                f["holder"] = holder.name if holder is not None else f.get("holder")
            elif f["steps"]:
                keeper = next((p for p in players if p.name == name), None)
                if keeper is None or not live or holder.name != f.get("holder"):
                    why = "ballon parti"
                else:
                    goal, field = gardien.own_goal(keeper.team), [p for p in players if p.team == keeper.team]
                    why = ("défenseur sur la ligne de tir" if shooting.block_probability(holder, goal, field) > 0.0 else
                           "défenseur qui le gêne" if shooting.shot_pressure(holder, goal, field) > 0.0 else
                           "trop loin du but" if holder.position.distance_to(goal) > gardien.FACE_RANGE_M else "autre")
                self.runs.append((f["steps"], why))
                f["steps"] = 0
            f["now"] = False
        e = self.open
        if e is not None and (not live or holder.name != e["ep"].holder):
            self.close(events)
            e = None
        if not live:
            return
        keeper = next((p for p in players if p.team != holder.team and p.poste == "GK"), None)
        if keeper is None:
            return
        if e is None:
            e = self.open = {"ep": Episode(holder, keeper, len(events), now_s), "face": False, "strict": False, "near_s": 0.0,
                             "gaps": [], "line_s": 0.0, "ahead": False, "behind": None, "crossed": None, "crossed_on_line": False, "marked": 0, "off": 0, "first": 0, "steps": 0,
                             "sum": {f"{r}, {w}": 0.0 for r in RULES for w in ("face-à-face", "tout porteur")}}
        ep, goal = e["ep"], gardien.own_goal(keeper.team)
        man, to_ball = holder.position.distance_to(keeper.position), ball.position.distance_to(keeper.position)
        gap, face = ball.position.distance_to(holder.position), gardien.face_to_face(keeper, holder, players)
        e["face"] |= face
        ep.last_goal_m = holder.position.distance_to(goal)
        e["strict"] |= face and ep.last_goal_m <= STRICT_M
        ep.last_keeper_m, ep.min_keeper_m = man, min(ep.min_keeper_m, man)
        e["speed"], e["face_now"] = keeper.velocity.length(), face
        if ep.passed_gap_m is None and _depth(keeper.team, holder.position.x) < _depth(keeper.team, keeper.position.x) - PASSED_MARGIN_M:
            ep.passed_gap_m = man
        mine, his = _depth(keeper.team, holder.position.x), _depth(keeper.team, keeper.position.x)
        beyond = mine < his - PASSED_MARGIN_M
        if e["behind"] is None:
            e["behind"] = beyond
        e["ahead"] |= not beyond
        if e["crossed"] is None and beyond and e["ahead"] and (abs(holder.position.y - goal.y) <= POST_M or
                                                              ep.last_goal_m < keeper.position.distance_to(goal) - PASSED_MARGIN_M):
            e["crossed"], e["crossed_on_line"] = man, e["line_s"] > 0.0  # déjà passé par la ligne de but avant cet instant ?
        e["line_s"] += dt * (mine <= LINE_M)
        off = gap > match.RECEIVER_REACH_M
        for rule, distance in zip(RULES, (man, to_ball, to_ball if off else math.inf)):
            e["sum"][f"{rule}, tout porteur"] += rate(distance) * dt
            e["sum"][f"{rule}, face-à-face"] += rate(distance) * dt * face
        if min(man, to_ball) <= NEAR_M:
            e["near_s"] += dt
            e["steps"] += 1
            e["gaps"].append(round(gap, 2))
            e["off"] += off
            e["first"] += off and to_ball < gap
            e["marked"] += any(p.team == keeper.team and p.poste != "GK" and p.position.distance_to(holder.position) < 2.0 for p in players)

    def close(self, events) -> None:
        e, self.open = self.open, None
        ep = e["ep"]
        if e["face"] or e["steps"] or e["line_s"] > 0.0:
            ep.last_event = len(events)
            self.done.append(e)

    def end(self, events) -> list[dict]:
        if self.open is not None:
            self.close(events)
        rows = []
        for e in self.done:
            ep = e["ep"]
            issue, detail = self.issues._issue(ep, events)
            gestures = [x for x in events[ep.first_event:ep.last_event] if x.kind in (match.CONTOURNEMENT, match.CROCHET)
                        and x.player == ep.holder and x.other == ep.keeper]
            rows.append({"porteur": ep.holder, "gardien": ep.keeper, "debut": round(ep.start_s, 1), "face": e["face"], "franc": e["strict"],
                         "issue": issue, "detail": detail, "min_m": round(ep.min_keeper_m, 2), "but_m": round(ep.last_goal_m, 1),
                         "passe_m": None if ep.passed_gap_m is None else round(ep.passed_gap_m, 2), "gestes": len(gestures),
                         "traverse_m": None if e["crossed"] is None else round(e["crossed"], 2), "traverse_sur_ligne": e["crossed_on_line"], "derriere": bool(e["behind"]),
                         "ligne_s": round(e["line_s"], 2),
                         "pres_s": round(e["near_s"], 2), "pas": e["steps"], "hors_pied": e["off"], "gardien_premier": e["first"],
                         "marque": e["marked"], "ecarts": e["gaps"], "vitesse": round(e["speed"], 2), "face_fin": e["face_now"],
                         "chance": {k: round(1.0 - math.exp(-v), 4) for k, v in e["sum"].items()}})
        return rows


def play(i: int, bare: bool = False) -> dict:
    clubs, probe, state = load_clubs(CLUBS_PATH, "Ligue 1"), Probe(), gardien.state
    if not bare:
        gardien.state = probe.state(state)
    try:
        random.seed(SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                     **({} if bare else {"observer": probe.tick}))
    finally:
        gardien.state = state
    def near(s):
        return min(math.dist((s.x, s.y), (g.x, g.y)) for g in (gardien.own_goal("home"), gardien.own_goal("away"))) <= 16.0
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "possessions": probe.end(trace.events),
            "etats": probe.runs, "tirs": len(trace.shots), "tirs_pres": sum(map(near, trace.shots)),
            "buts": trace.home_goals + trace.away_goals}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]

    def line(label, num, den=None, scale=1.0, unit=""):
        a, b = [num(r) for r in rows], [1 if den is None else den(r) for r in rows]
        def value(idx):
            d = sum(b[i] for i in idx)
            return scale * sum(a[i] for i in idx) / d if d else math.nan
        boots = sorted(v for v in map(value, samples) if not math.isnan(v))
        low, high = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]) if boots else (math.nan, math.nan)
        print(f"  {label:<72} {value(range(n)):7.2f}{unit} [{low:.2f} ; {high:.2f}]")

    def many(test):
        return lambda r: sum(bool(test(p)) for p in r["possessions"])
    def total(key, test=lambda p: True):
        return lambda r: sum(p[key] for p in r["possessions"] if test(p))
    near, strict = (lambda p: p["pas"] > 0), (lambda p: p["franc"])
    print(f"{n} matchs, par match [intervalle à 95 %]")
    line("possessions en face-à-face (moteur, 25 m)", many(lambda p: p["face"]))
    line("face-à-face francs (16,5 m ou moins)", many(strict))
    line("porteur à 4 m ou moins du gardien", many(near))
    line("dont en face-à-face pendant la possession", many(lambda p: near(p) and p["face"]))
    line("Q3 : jamais en face-à-face, parmi les porteurs à 4 m ou moins", many(lambda p: near(p) and not p["face"]), many(near), 100.0, " %")
    through = lambda p: p["traverse_m"] is not None and p["traverse_m"] < 3.0 and not p["gestes"]  # noqa: E731
    stuck = lambda p: p["ligne_s"] >= STUCK_S  # noqa: E731
    line("Q1 : gardien traversé à moins de 3 m, sans geste, avant la ligne de but", many(lambda p: through(p) and not p["traverse_sur_ligne"]))
    line("à côté : toutes les traversées", many(through))
    line("à côté : traversées sans aucun porteur collé à la ligne", many(lambda p: through(p) and not stuck(p)))
    line("porteur déjà derrière le gardien dès la prise du ballon", many(lambda p: p["derriere"]))
    line("ancien compte du L100, moins de 3 m (profondeur seule)", many(lambda p: p["passe_m"] is not None and p["passe_m"] < 3.0 and not p["gestes"]))
    line("porteur collé à la ligne de but au moins 0,5 s", many(stuck))
    line("secondes collé à la ligne de but, ballon tenu", total("ligne_s"))
    line("tirs", lambda r: r["tirs"])
    line("tirs à 16 m ou moins", lambda r: r["tirs_pres"])
    line("buts", lambda r: r["buts"])
    line("buts par tir", lambda r: r["buts"], lambda r: r["tirs"], 100.0, " %")
    for label, test in (("face-à-face francs", strict), ("porteur à 4 m ou moins", near)):
        print(f"issue des {label}")
        for issue in sorted({p["issue"] for r in rows for p in r["possessions"] if test(p)}):
            line(issue, many(lambda p: test(p) and p["issue"] == issue), many(test), 100.0, " %")
    print("à 4 m ou moins du gardien (part du temps)")
    line("secondes par match", total("pres_s"))
    line("ballon hors de portée du pied du porteur", total("hors_pied"), total("pas"), 100.0, " %")
    line("ballon hors du pied et plus près du gardien que du porteur", total("gardien_premier"), total("pas"), 100.0, " %")
    line("un défenseur à moins de 2 m du porteur", total("marque"), total("pas"), 100.0, " %")
    line("possessions où le ballon hors du pied est plus près du gardien", many(lambda p: p["gardien_premier"]))
    print("engagements attendus par match, taux du ticket, gardien moyen, jeu qui ne réagit pas")
    for key in rows[0]["possessions"][0]["chance"]:
        line(key, lambda r: sum(p["chance"][key] for p in r["possessions"]))
    print("hésitation : passages dans l'état « face-à-face »")
    line("passages", lambda r: len(r["etats"]))
    line("passages d'un seul pas", lambda r: sum(s == 1 for s, _ in r["etats"]))
    line("passages d'un seul pas, part", lambda r: sum(s == 1 for s, _ in r["etats"]), lambda r: len(r["etats"]), 100.0, " %")
    line("Q4 : un seul pas, fin due à un défenseur, part", lambda r: sum(s == 1 and w.startswith("défenseur") for s, w in r["etats"]),
         lambda r: sum(s == 1 for s, _ in r["etats"]), 100.0, " %")
    for why, k in Counter(w for r in rows for s, w in r["etats"] if s == 1).most_common():
        print(f"    un seul pas, fin : {why:<34} {k / n:.2f} par match")
    shot = lambda p: p["face_fin"] and p["issue"].startswith("tir")  # noqa: E731
    line("gardien en mouvement au départ d'un tir en face-à-face", many(lambda p: shot(p) and p["vitesse"] >= gardien.FACE_STOPPED_MPS), many(shot), 100.0, " %")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "--lire":
        read(json.load(open(args[1], encoding="utf-8")))
    else:
        start, count, out = int(args[0]), int(args[1]), args[2]
        with ProcessPoolExecutor(int(args[args.index("--processus") + 1]) if "--processus" in args else 1) as pool:
            rows = list(pool.map(play, range(start, start + count)))
        json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        read(rows)
