"""Diagnostic du L100c, jeu INCHANGÉ (avis de Fred du 27/12/2026) : l'attaquant vise-t-il le côté nettement moins bon (Q1), que changerait un
côté choisi au lieu d'être tiré à pile ou face (Q2, en ombre), et quel poids y prendrait Decisions (Q3) ?

Relais autour de `match.draw_shot_error` (départ de tout tir hors penalty), `match.choose_action`, `match._execute` (joueurs
à l'instant du geste) et `gardien.has_read_pass` (heure).
Aucun tirage du moteur n'est rejoué : le hasard de l'ombre vient d'un générateur à elle, sur les options tracées (`Action.audit`).
- v0, v1 : chance de but, contres et dévissés compris, en visant chacun des deux côtés (`shooting.aim_angles`), départ anticipé du
  gardien compris : calcul de `shooting._aimed` avant sa moyenne ; contrôle : leur moyenne est `occasion_quality`.
- Loi essayée : P(côté 0) = Phi((v0 - v1) / (racine(2) x s)), s = `decision.perception_error(tireur, 0)` x max(v0, v1, 0,001), sur la
  vraie place du gardien, temps au sol compris. Loi actuelle : moitié-moitié, place lue sans l'erreur du gardien.
- Q1, au plus un cas par possession : (a) tir VISÉ du côté nettement moins bon, écart d'au moins 0,15 ; (b) seul face au gardien
  (`shooting.one_on_one`, vraie place), il choisit autre chose que tirer alors que le tir vers le meilleur côté vaut au moins 0,15 de
  plus que son choix, et il ne tire pas du tout pendant cette possession. (a) est un proxy : la visée n'est pas la trajectoire (à 14 m,
  environ un tir sur trois visé d'un côté part de l'autre côté de l'axe). Indicateur direct à côté : ballon réellement parti du côté
  nettement moins bon. À part aussi : côté vraiment ouvert (0,50 ou plus) quand l'autre l'est peu (0,25 ou moins).
- (b) est sous-estimé : passes de première et gestes de la tête n'y entrent pas.
- Possession : décisions et tirs de suite du même joueur, têtes comprises.
- Q2 : buts attendus par match. « À tirs égaux » : tirs joués, nouvelle loi contre loi actuelle, toutes deux à la vraie place.
  « Tirs en plus », sans déduire ce qu'aurait donné l'action remplacée : à chaque décision au pied à portée de tir, part de tirs
  rejouée (`DRAWS` tirages, mêmes erreurs pour les deux lois). Une décision n'est vue que s'il n'a pas tiré avant : poids 1 pour la
  loi actuelle, produit des (1 - part essayée) / (1 - part actuelle) d'avant pour la loi essayée.

  python l100c_sonde.py jouer DEBUT N DOSSIER [--processus 4]     python l100c_sonde.py reunir DEBUT N DOSSIER SORTIE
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
from statistics import NormalDist  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import decision, gardien, match, shooting  # noqa: E402
from v2engine.geometry import in_penalty_area  # noqa: E402
from v2engine.possession import pressure  # noqa: E402

AUDIT_SEED, FIRST, COUNT, BARE = 20260923, 5900, 300, 8
MINUTES = float(os.environ.get("L100C_MINUTES", "90"))  # raccourci pour les seuls contrôles techniques
OPEN, DRAWS, NOTES, PHI = 0.15, 64, (60, 85), NormalDist().cdf
FINISHING = (60, 75, 85, 90)  # question du propriétaire : Finishing pèse-t-elle dans le choix de tirer ?


def sides(shooter, goal, keeper, opponents, mates) -> list[tuple[float, float]]:
    """(chance de but, chance d'être contré) en visant chacun des deux côtés : `shooting._aimed` avant sa moyenne."""
    aims = shooting.aim_angles(shooter, goal)
    cases = [(1.0, shooting._flight_shares(shooter, goal, keeper, opponents, aims, mates))]
    fallback = goal + (shooter.position - goal).normalized() * shooting.KEEPER_REFERENCE_M
    screens = shooting._screens(shooter, keeper, opponents, mates) if keeper is not None else ()
    go, right = shooting.keeper_lean_odds(keeper, shooter.position, screens, fallback)
    if go > 0.0:
        cases = [(1.0 - go, cases[0][1])] + [(w, shooting._flight_shares(shooter, goal, keeper, opponents, aims, mates, read))
                                            for w, read in ((go * right, 1), (go * (1.0 - right), -1))]
    out = []
    for i, aim in enumerate(aims):
        kept = 1.0 - shooting._shank_share(shooter, goal, opponents, aim)
        out.append(tuple(kept * sum(w * case[i][k] for w, case in cases) for k in (2, 1)))
    return out


def side_share(shooter, v0: float, v1: float) -> float:
    """Chance de viser le côté 0 selon la loi essayée."""
    return PHI((v0 - v1) / (math.sqrt(2.0) * decision.perception_error(shooter, 0.0) * max(v0, v1, 1e-3)))


def where(player) -> list[float]:
    return [round(player.position.x, 2), round(player.position.y, 2)]


def mixed(pair, p: float) -> tuple[float, float]:
    return tuple(p * a + (1.0 - p) * b for a, b in zip(*pair))


def with_note(player, **notes):
    return replace(player, attributes={**(player.attributes or {}), **{k.replace("_", " "): v for k, v in notes.items()}})


class Spy(tuple):
    """Les deux visées ; retient celle que le moteur prend."""
    def __getitem__(self, k):
        self.taken.append(k)
        return tuple.__getitem__(self, k)


class Probe:
    def __init__(self, seed: int):
        self.now, self.rng = 0.0, random.Random(seed)
        self.players, self.down = [], {}
        self.shots, self.choices, self.last, self.rank, self.header, self.worst = [], [], None, 0, None, 0.0

    def read(self, real):
        def relay(player, ball, now_s):
            self.now, self.down = now_s, ball.down_until_s
            return real(player, ball, now_s)
        return relay

    def execute(self, real):
        def relay(ball, holder, action, players, *args, **kwargs):
            self.players = players
            return real(ball, holder, action, players, *args, **kwargs)
        return relay

    def turn(self, name: str) -> int:
        """Numéro de la possession en cours du joueur `name`."""
        if name != self.last:
            self.last, self.rank = name, self.rank + 1
        return self.rank

    def shot(self, real):
        def relay(shooter, goal, opponents, keeper=None):
            aims = Spy(shooting.aim_angles(shooter, goal))
            aims.taken, law = [], shooting.aim_angles
            shooting.aim_angles = lambda *args: aims
            try:
                out = real(shooter, goal, opponents, keeper)
            finally:
                shooting.aim_angles = law
            self.on_shot(shooter, goal, opponents, keeper, aims.taken, None if out is None else int((out[0] > 0.0) != (tuple(aims)[0] > 0.0)))
            return out
        return relay

    def on_shot(self, shooter, goal, opponents, keeper, taken, gone) -> None:
        assert len(taken) == 1, taken
        mates = [p for p in self.players if p.team == shooter.team and p.name != shooter.name]
        true = gardien.on_the_ground(keeper, self.down, self.now)
        pair = sides(shooter, goal, true, opponents, mates)
        self.worst = max(self.worst, abs(mixed(pair, 0.5)[0] - shooting.occasion_quality(shooter, goal, true, opponents, mates)))
        v0, v1 = pair[0][0], pair[1][0]
        law = lambda who, two: mixed(two, side_share(who, two[0][0], two[1][0]))[0]  # noqa: E731
        by_note = []
        for note in FINISHING:  # même tir, note de tir changée ; côté choisi avec les vraies Decisions
            who = with_note(shooter, Finishing=note, Long_Shots=note)
            by_note.append(law(who, sides(who, goal, true, opponents, mates)))
        self.shots.append({"possession": self.turn(shooter.name), "face": shooting.one_on_one(shooter, goal, opponents), "tête": self.header == shooter.name,
                           "surface": in_penalty_area(shooter.team, shooter.position), "au sol": true is not None and true.down_s > 0.0,
                           "côté": taken[0], "parti": gone, "v": [v0, v1], "minute": round(self.now / 60.0, 2), "joueur": shooter.name, "place": where(shooter),
                           "gardien": None if true is None else where(true), "notes": {k: decision.effective_rating(shooter, k) for k in ("Decisions", "Finishing", "Long Shots", "Composure")}, "p": side_share(shooter, v0, v1),
                           "decisions": [law(with_note(shooter, Decisions=n), pair) for n in NOTES], "tir": by_note})

    def choose(self, real):
        def relay(holder, players, goal, keeper, mode=None, planned=None, felt=None, set_piece=False, seen=None, one_touch=False, *args, **kwargs):
            action = real(holder, players, goal, keeper, mode, planned, felt, set_piece, seen, one_touch, *args, **kwargs)
            if kwargs.get("header"):
                if action is not None:
                    self.turn(holder.name)
                    self.header = holder.name if action.kind == "shot" else None
                return action
            one_touch = one_touch or kwargs.get("one_touch", False)
            if one_touch and action.kind != "pass":
                return action  # il contrôle d'abord : la vraie décision vient ensuite
            rank, self.header = self.turn(holder.name), None
            if not set_piece and not one_touch:
                self.on_choice(rank, holder, players, goal, keeper, mode, seen, action)
            return action
        return relay

    def on_choice(self, rank, holder, players, goal, keeper, mode, seen, action) -> None:
        options = action.audit[3]
        shot = next((o for o in options if o.kind == "shot"), None)
        if shot is None or keeper is None:
            return
        opponents = [p for p in players if p.team != holder.team]
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]
        true = replace(next(p for p in players if p.name == keeper.name), down_s=keeper.down_s)
        gene = pressure(holder, opponents)
        keep = decision.rotation_keep_probability(holder, gene, shot.rotation_s)

        def worth(chances) -> float:
            return decision.with_rotation(decision.shot_value(holder, mode, *chances, goal), holder, mode, keep)

        def values(who, law: int) -> tuple[float, float]:
            """Valeur réelle et perçue du tir : loi actuelle (0, moitié-moitié, gardien lu sans son erreur) ou essayée (1)."""
            out = []
            for rivals in (opponents, seen if seen is not None else opponents):
                pair = sides(who, goal, (keeper, true)[law], rivals, mates)
                out.append(worth(mixed(pair, side_share(who, pair[0][0], pair[1][0]) if law else 0.5)))
            return tuple(out)
        pair = sides(holder, goal, true, opponents, mates)
        new = mixed(pair, side_share(holder, pair[0][0], pair[1][0]))
        notes = FINISHING if in_penalty_area(holder.team, holder.position) else ()  # hors de la surface, Long Shots
        tries = [(shot.value, shot.value if shot.seen_value is None else shot.seen_value), values(holder, 1)]
        self.worst = max(self.worst, *(abs(a - b) for a, b in zip(tries[0], values(holder, 0))))
        tries += [values(with_note(holder, Finishing=n), law) for law in (0, 1) for n in notes]
        old_share, new_share, *by_note = self.replay(holder, options, shot, tries, gene, goal, opponents, seen, mode)
        chosen = action.value  # sa valeur réelle, dans la même monnaie
        self.choices.append({"possession": rank, "face": shooting.one_on_one(holder, goal, opponents), "tir": action.kind == "shot", "geste": action.kind,
                             "ombre": [old_share, new_share], "chance": [keep * mixed(pair, 0.5)[0], keep * new[0]],
                             "gain": max(map(worth, pair)) - chosen, "écart lu": keeper.position.distance_to(true.position), "finition": by_note,
                             "minute": round(self.now / 60.0, 2), "joueur": holder.name, "place": where(holder), "gardien": where(true)})

    def replay(self, holder, options, shot, tries, gene, goal, opponents, seen, mode) -> list[float]:
        """Part de tirs pour chaque valeur (réelle, perçue) du tir dans `tries`, mêmes tirages : règle de `decision.choose_action`, tirages à la sonde ;
        conduites telles qu'il les voit, avec son Anticipation. Dégagements, hors de portée du but, absents."""
        real = decision.dribble_options(holder, opponents, gene, mode, 1.0)
        ahead = decision.dribble_options(holder, opponents if seen is None else seen, gene, mode, decision.anticipation_share(holder))
        viewed = {o.point: v.value for o, v in zip(real, ahead)}
        margin = 0.0 if in_penalty_area(holder.team, holder.position) else decision.LONG_SHOT_MARGIN
        laws = []
        for value, perceived in tries:
            best = max(max((o.value for o in options if o is not shot), default=-math.inf), value - margin)
            sigma = decision.perception_error(holder, gene) * max(abs(best), 1e-3)
            appetite = decision.risk_appetite(holder) * max(abs(best), 1e-3)
            score = [(perceived - margin if o is shot else viewed[o.point] if o.kind == "dribble" else o.value if o.seen_value is None else o.seen_value)
                     + (appetite if decision.is_risky_option(holder, o, goal) else 0.0) for o in options]
            laws.append((sigma, score))
        rank, drives, wins = options.index(shot), [k for k, o in enumerate(options) if o.kind == "dribble"], [0] * len(tries)
        for _ in range(DRAWS):
            felt, fresh = [self.rng.gauss(0.0, 1.0) for _ in options], [self.rng.gauss(0.0, 1.0) for _ in options]
            for law, (sigma, score) in enumerate(laws):
                drive = max(drives, key=lambda k: score[k] + felt[k] * sigma, default=None)
                rivals = [k for k in range(len(options)) if k == drive or k not in drives]
                wins[law] += max(rivals, key=lambda k: score[k] + fresh[k] * sigma) == rank
        return [w / DRAWS for w in wins]


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe(i)
    names = ((gardien, "has_read_pass", probe.read), (match, "draw_shot_error", probe.shot), (match, "choose_action", probe.choose),
             (match, "_execute", probe.execute))
    kept = [getattr(module, name) for module, name, _ in names]
    if not bare:
        for (module, name, relay), real in zip(names, kept):
            setattr(module, name, relay(real))
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=MINUTES)
    finally:
        for (module, name, _), real in zip(names, kept):
            setattr(module, name, real)
    played = [e for e in trace.shots if e.origin != "penalty"]
    if not bare:  # entrées de la sonde contre la qualité inscrite par le moteur (qui lit le gardien debout)
        assert [e.player for e in played] == [t["joueur"] for t in probe.shots]
        probe.worst = max([probe.worst] + [abs(e.quality - sum(t["v"]) / 2.0) for e, t in zip(played, probe.shots) if not t["au sol"]])
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "tirs": len(played),
            "buts": len(trace.goals), "écart de calcul": probe.worst, "tirs lus": probe.shots, "décisions": probe.choices}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def wrong_side(s: dict) -> bool:
    """(a) : tir parti du côté le moins ouvert, écart d'au moins `OPEN`."""
    return s["v"][1 - s["côté"]] - s["v"][s["côté"]] >= OPEN


def gone_wrong(s: dict) -> bool:
    """Indicateur direct : ballon réellement parti du côté nettement moins bon (dévissés exclus)."""
    return s["parti"] is not None and s["v"][1 - s["parti"]] - s["v"][s["parti"]] >= OPEN


def wide_open(s: dict) -> bool:
    return max(s["v"]) >= 0.5 and min(s["v"]) <= 0.25


def ignored(row: dict) -> tuple[set, set]:
    """Possessions : (a) visée du côté nettement moins bon, (b) seul face au gardien, sans jamais tirer."""
    shot = {s["possession"] for s in row["tirs lus"]} | {c["possession"] for c in row["décisions"] if c["tir"]}
    return ({s["possession"] for s in row["tirs lus"] if wrong_side(s)},
            {c["possession"] for c in row["décisions"] if c["face"] and not c["tir"] and c["gain"] >= OPEN} - shot)


def chained(row: dict, law: int, value, keep=lambda c: True) -> float:
    """Somme sur les décisions au pied à portée de (part de tirs selon `law`) x `value(décision)`, chaque décision pesée par la chance
    d'y arriver sans avoir tiré, relative à la loi actuelle (seule jouée)."""
    total, weight, last = 0.0, 1.0, None
    for c in row["décisions"]:
        if c["possession"] != last:
            weight, last = 1.0, c["possession"]
        old, new = (min(p, 1.0 - 0.5 / DRAWS) for p in c["ombre"])
        if keep(c):
            total += (weight if law else 1.0) * c["ombre"][law] * value(c)
        weight *= (1.0 - new) / (1.0 - old)
    return total


def read(rows: list[dict]) -> None:
    n, rng = len(rows), random.Random(1)
    samples = [[rng.randrange(n) for _ in range(n)] for _ in range(4000)]

    def show(label, value, verdict=None):
        point, boots = value(rows), sorted(v for v in (value([rows[i] for i in ix]) for ix in samples) if not math.isnan(v))
        low, high = (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]) if boots else (math.nan,) * 2
        print(f"  {label:<78}{point:7.3f} [{low:.3f} ; {high:.3f}]" + (f"  => {verdict(low, high)}" if verdict else ""))
        return low, high

    def per_match(f):  # une valeur par match, calculée une fois
        values = {id(r): f(r) for r in rows}
        return lambda some: sum(values[id(r)] for r in some) / len(some)

    def share(top, bottom):
        up, down = ({id(r): f(r) for r in rows} for f in (top, bottom))
        return lambda some: sum(up[id(r)] for r in some) / d if (d := sum(down[id(r)] for r in some)) else math.nan
    flat, choices = [s for r in rows for s in r["tirs lus"]], [c for r in rows for c in r["décisions"]]
    print(f"{n} matchs ; {len(flat)} tirs, {len(choices)} décisions au pied à portée de tir")
    print("VALIDITÉ")
    worst = max(r["écart de calcul"] for r in rows)
    print(f"  moyenne des deux côtés contre la valeur et la qualité du moteur, plus grand écart : {worst:.1e}  => {'BON' if worst < 1e-9 else 'SONDE REFUSÉE'}")
    show("tirs en face-à-face par match [L100b : 2,1 ; têtes comprises]", per_match(lambda r: sum(s["face"] for s in r["tirs lus"])))
    show("tirs partis du côté 0 (moitié attendue)", share(lambda r: sum(s["côté"] == 0 for s in r["tirs lus"]), lambda r: len(r["tirs lus"])))
    for name, keep in (("toutes", lambda c: True), ("en face-à-face", lambda c: c["face"])):
        show(f"part de tirs des décisions, {name}, jouée", share(lambda r: sum(c["tir"] for c in r["décisions"] if keep(c)), lambda r: sum(map(keep, r["décisions"]))))
        show(f"part de tirs des décisions, {name}, ombre de la loi actuelle", share(lambda r: sum(c["ombre"][0] for c in r["décisions"] if keep(c)), lambda r: sum(map(keep, r["décisions"]))))
    show("  ombre moins jouée, toutes (écart d'au plus 0,01)",
         share(lambda r: sum(c["ombre"][0] - c["tir"] for c in r["décisions"]), lambda r: len(r["décisions"])))
    show("  ombre moins jouée, en face-à-face", share(lambda r: sum(c["ombre"][0] - c["tir"] for c in r["décisions"] if c["face"]), lambda r: sum(c["face"] for c in r["décisions"])))
    show("tirs choisis au pied par match, joués", per_match(lambda r: sum(c["tir"] for c in r["décisions"])))
    show("tirs choisis au pied par match, `chained`, loi actuelle", per_match(lambda r: chained(r, 0, lambda c: 1.0)))
    print(f"  tirs contre un gardien au sol, en tout : {sum(s['au sol'] for s in flat)}")
    print("Q1 CÔTÉ NETTEMENT MOINS BON OU TIR IGNORÉ, possessions par match")
    show("(a) ou (b)", per_match(lambda r: len(set.union(*ignored(r)))),
         lambda lo, hi: "POSITIF : visée du côté nettement moins bon, ou tir ignoré ; correctif proposé" if lo > 0.5 else "NÉGATIF : dette" if hi < 0.2 else "AMBIGU : propriétaire")
    show("(a) visée du côté nettement moins bon", per_match(lambda r: len(ignored(r)[0])))
    show("    dont seul face au gardien", per_match(lambda r: sum(wrong_side(s) and s["face"] for s in r["tirs lus"])))
    show("    dont de la tête", per_match(lambda r: sum(wrong_side(s) and s["tête"] for s in r["tirs lus"])))
    show("    moitié des tirs à côtés nettement inégaux (contrôle de (a))", per_match(lambda r: sum(abs(s["v"][0] - s["v"][1]) >= OPEN for s in r["tirs lus"]) / 2.0))
    show("DIRECT : ballon réellement parti du côté nettement moins bon", per_match(lambda r: sum(map(gone_wrong, r["tirs lus"]))))
    show("côté vraiment ouvert (0,50 ou plus ; l'autre 0,25 ou moins), tirs par match", per_match(lambda r: sum(map(wide_open, r["tirs lus"]))))
    show("    dont visés de l'autre côté", per_match(lambda r: sum(wide_open(s) and wrong_side(s) for s in r["tirs lus"])))
    show("(b) seul face au gardien, ne tire pas", per_match(lambda r: len(ignored(r)[1])))
    for least in (0.05, 0.10, 0.15):
        show(f"    décisions seul face au gardien, autre choix, tir valant {least:.2f} de plus", per_match(lambda r, least=least: sum(c["face"] and not c["tir"] and c["gain"] >= least for c in r["décisions"])))
    uneven = lambda s: abs(s["v"][0] - s["v"][1]) >= OPEN  # noqa: E731
    show("tirs avec un côté nettement plus ouvert, par match", per_match(lambda r: sum(map(uneven, r["tirs lus"]))))
    show("sur ces tirs, part du côté ouvert, jouée", share(lambda r: sum(uneven(s) and not wrong_side(s) for s in r["tirs lus"]), lambda r: sum(map(uneven, r["tirs lus"]))))
    show("sur ces tirs, part du côté ouvert, loi essayée", share(lambda r: sum(s["p"] if s["v"][0] > s["v"][1] else 1.0 - s["p"] for s in r["tirs lus"] if uneven(s)),
                                                               lambda r: sum(map(uneven, r["tirs lus"]))))
    print("Q2 BUTS ATTENDUS PAR MATCH, loi essayée moins loi actuelle")
    now, new, top = (lambda s: sum(s["v"]) / 2.0), (lambda s: s["p"] * s["v"][0] + (1.0 - s["p"]) * s["v"][1]), (lambda s: max(s["v"]))
    show("base : buts attendus, loi actuelle, tirs joués", per_match(lambda r: sum(map(now, r["tirs lus"]))))
    show("base : buts joués, penaltys compris", per_match(lambda r: r["buts"]))
    for name, keep in (("tous", lambda s: True), ("en face-à-face", lambda s: s["face"]), ("autres", lambda s: not s["face"]), ("de la tête", lambda s: s["tête"])):
        show(f"à tirs égaux, {name}", per_match(lambda r: sum(new(s) - now(s) for s in r["tirs lus"] if keep(s))))
    show("à tirs égaux, lecture parfaite (borne haute)", per_match(lambda r: sum(top(s) - now(s) for s in r["tirs lus"])))
    for name, keep in (("toutes décisions", lambda c: True), ("en face-à-face", lambda c: c["face"])):
        show(f"part due aux tirs en plus, {name}", per_match(lambda r: chained(r, 1, lambda c: c["chance"][1], keep) - chained(r, 0, lambda c: c["chance"][1], keep)))
    extra = per_match(lambda r: sum(new(s) - now(s) for s in r["tirs lus"]) + chained(r, 1, lambda c: c["chance"][1]) - chained(r, 0, lambda c: c["chance"][1]))
    show("TOTAL : tirs égaux et tirs en plus, sans déduction", extra, lambda lo, hi: "AVERTIR LE PROPRIÉTAIRE (haut de l'intervalle au-dessus de 0,34)" if hi > 0.34 else "sous 0,34")
    for law, name in enumerate(("loi actuelle", "loi essayée")):
        show(f"part de tirs des décisions en face-à-face, ombre, {name}", share(lambda r: sum(c["ombre"][law] for c in r["décisions"] if c["face"]), lambda r: sum(c["face"] for c in r["décisions"])))
    print("Q3 CHANCE DE BUT PAR TIR, note 60 -> 85, mêmes tirs au pied, loi essayée")
    gap = lambda key, a=0, b=1: lambda r: sum(s[key][b] - s[key][a] for s in r["tirs lus"] if not s["tête"])  # noqa: E731
    size = lambda r: sum(not s["tête"] for s in r["tirs lus"])  # noqa: E731
    show("Decisions, par le côté", share(gap("decisions"), size))
    show("note de tir (Finishing ou Long Shots)", share(gap("tir", 0, 2), size))
    show("note de tir, 75 -> 90 (description)", share(gap("tir", 1, 3), size))
    show("note de tir moins Decisions", share(lambda r: gap("tir", 0, 2)(r) - gap("decisions")(r), size), lambda lo, hi: "Decisions pèse moins" if lo > 0.0 else "PROPRIÉTAIRE")
    print("FINISHING ET CHOIX DE TIRER, décisions dans la surface, ombre (description, sans verdict)")
    for name, keep in (("toutes", lambda c: True), ("seul face au gardien", lambda c: c["face"])):
        inside = lambda r, keep=keep: [c["finition"] for c in r["décisions"] if c["finition"] and keep(c)]  # noqa: E731
        for law, start in (("loi actuelle", 0), ("loi essayée", len(FINISHING))):
            for k, note in enumerate(FINISHING):
                show(f"{law}, part de tirs, {name}, Finishing {note}", share(lambda r, k=start + k: sum(f[k] for f in inside(r)), lambda r: len(inside(r))))
            for a, b in ((start, start + 2), (start + 1, start + 3)):
                show(f"  écart {FINISHING[a - start]} -> {FINISHING[b - start]}", share(lambda r, a=a, b=b: sum(f[b] - f[a] for f in inside(r)), lambda r: len(inside(r))))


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
            json.dump(json.loads(json.dumps(rows), parse_float=lambda x: round(float(x), 5)), f, ensure_ascii=False)
        with open(sys.argv[5] + ".log", "w", encoding="utf-8") as f, redirect_stdout(f):
            print("moteur", engines.pop()[:16], "; graines", start, "à", start + count - 1)
            print("empreintes égales avec et sans sonde :", same, "sur", len(twice))
            read(rows)
