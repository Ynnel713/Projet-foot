r"""Recevoir serré ne coûte presque rien chez nous : par où se perd le ballon, contrôles ratés compris, et ce que rendrait un contrôle un peu long
(V2, ticket v2-realisme/L27a, second changement, DEC-346, D-139), moteur inchangé.

Une réception = le premier contact d'un joueur de champ sur une passe au sol de son équipe, réussi ou raté. Perte dans les 5 s et sa voie : le suivi du
L190d. À blanc : chaque contrôle réussi laisse le ballon à un écart tiré autour du pied ; un adversaire strictement plus près que le receveur, avant
qu'il l'ait rejoint, le rend libre. Contrat, seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_controle_serre reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_controle_serre jouer 36 --debut N --processus 4 --json moteur.json
  uv run python -m scripts.sonde_controle_serre lire --moteur neuf.json --connu ancien.json --reel reel.json
  uv run python -m scripts.sonde_controle_serre juger --avant avant.json --apres apres.json --reel reel.json     # série, mêmes graines"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import conduite, match
from v2engine.geometry import Vec2, clamp_to_pitch
from v2engine.match import CONTROL_RADIUS_M, RECEIVER_REACH_M
from v2engine.movement import step
from v2engine.possession import RECEPTION_SPEED_FACTOR, control_probability

CLASSES = ("0-3", "3-5", "5-8", "8-12", "12 et plus")  # adversaire le plus proche à la réception, tranches de `cp.FREE_M`
TIGHT, OPEN = 0, 4
KNOWN_SELF, KNOWN_TOL = (0.025, 0.021, 0.017, 0.015, 0.016), 0.00051  # L190d, graines 12380 à 12415 : perdu par lui-même, adversaire au départ
HALF = 0.5
UNREADABLE, NO_PREMISE, NOTHING, TOO_SMALL, GO = "mesure illisible", "pas de code : écart non établi", "pas de code : rien à combler à 0-3 m", "pas de code : portée trop petite", "calcul à blanc tenu"


def spread_m(p: float) -> float:
    """Écart-type du contrôle : la chance de rester à portée de jambe est celle de réussir le contrôle."""
    return RECEIVER_REACH_M / math.sqrt(-2.0 * math.log(1.0 - p)) if 0.0 < p < 1.0 else 0.0


def touch_offset(p: float, u: float, angle: float) -> Vec2:
    """Où va le ballon autour du pied, pour le tirage `u` du contrôle ; `u` < `p` : à portée de jambe."""
    d = spread_m(p) * math.sqrt(-2.0 * math.log(1.0 - u))
    return Vec2(d * math.cos(angle), d * math.sin(angle))


# --- moteur -----------------------------------------------------------------------------------------------------------------------

class TightProbe(cp.ChoiceProbe):
    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.draw = random.Random(f"L27a-{seed}")  # tirages à blanc, hors du match
        self.contacts: list[dict] = []
        self.fresh: list[tuple[dict, str, str]] = []  # contacts du pas en cours : cas, équipe, joueur
        self.done: tuple | None = None  # passe dont le premier contact est déjà relevé
        self.loose: dict | None = None
        self.last_s = 0.0

    def install(self):
        restore, real = super().install(), match.attempt_control

        def attempt(player, ball_velocity=Vec2(0.0, 0.0), opponents=()):
            good = real(player, ball_velocity, opponents)
            here = self.open
            if here is not None and here is not self.done and player.name != here[0] and player.name in here[2]:
                self.done = here
                foes = [o for o in opponents if o.poste != "GK"]
                if here[2][player.name].team == here[2][here[0]].team and player.poste != "GK" and foes:
                    one = {"réussi": good, "p": round(control_probability(player, ball_velocity, opponents), 4), "perdue": False, "comment": None, "libre": False,
                           "adversaire": round(min(o.position.distance_to(player.position) for o in foes), 2), "touche": round(player.attributes["First Touch"])}
                    self.contacts.append(one)
                    self.fresh.append((one, player.team, player.name))
            return good
        match.attempt_control = attempt

        def undo() -> None:
            match.attempt_control = real
            restore()
        return undo

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        for one, team, who in self.fresh:
            self.follow.append([one, team, now_s, who, cp.SELF])
            self.loose = {"cas": one, "qui": who} if one["réussi"] else None
        self.fresh = []
        super().__call__(now_s, players, ball, scoring_team)
        self._long_touch(now_s, now_s - self.last_s, players, ball)
        self.last_s = now_s

    def _long_touch(self, now_s: float, dt: float, players, ball) -> None:
        """Contrôle un peu long, joué à côté : le receveur va chercher le ballon, les autres gardent leur trajectoire."""
        long = self.loose
        if long is None:
            return
        if ball.holder != long["qui"]:
            self.loose = None
            return
        if ball.one_touch is not None:  # il pense à jouer de première : pas encore de contrôle
            return
        if "ballon" not in long:
            if not ball.receiving:  # joué en une touche
                self.loose = None
                return
            who = next(p for p in players if p.name == long["qui"])
            p = long["cas"]["p"]
            foot = who.position + conduite.heading(who) * CONTROL_RADIUS_M
            long["ballon"] = clamp_to_pitch(foot + touch_offset(p, self.draw.uniform(0.0, p), self.draw.uniform(0.0, 2.0 * math.pi)))
            long["double"] = who
        else:
            long["double"] = step(long["double"], dt, long["ballon"], 0.0, RECEPTION_SPEED_FACTOR, look_at=None)
        mine, spot = long["double"], long["ballon"]
        gap = mine.position.distance_to(spot)
        if gap <= CONTROL_RADIUS_M:
            self.loose = None
        elif any(p.team != mine.team and p.position.distance_to(spot) < gap and able(p.name, ball, now_s) for p in players):
            long["cas"]["libre"], self.loose = True, None


def able(name: str, ball, now_s: float) -> bool:
    """Peut-il jouer le ballon ? Mêmes exclusions que `match._touch_intercepted`."""
    return all(until.get(name, 0.0) <= now_s for until in (ball.control_ban_until_s, ball.tackle_ban_until_s, ball.unsettled_until_s, ball.offside_out_until))


def play(i: int, duration_minutes: float = 90.0) -> dict:
    probe = TightProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    old = [[next(c[cp.C["adversaire"]] for c in one["candidats"] if c[0] == 1.0), one["comment"]] for one in probe.passes if one["reçue"]]
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"contacts": probe.contacts, "ancien": old}


# --- suivi réel -------------------------------------------------------------------------------------------------------------------

def real_match(match_id: str) -> dict:
    events = se.possessions(match_id)
    ground = [(start, who, k) for start, _, who, k in cp.aimed_passes(events, se.ball_heights(match_id)) if k is not None]
    shifts = dict(zip(cp.VOTING, (0, -2, 2)))
    wanted = {int(events[k]["frame_start"]) + s for *_, k in ground for s in shifts.values()}
    photos = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
              for f in sr.read_skillcorner(match_id) if f.number in wanted}
    out: dict[str, list] = {n: [] for n in shifts}
    for _, who, k in ground:
        for name, s in shifts.items():
            men = photos.get(int(events[k]["frame_start"]) + s, {})
            if who not in men or men[who].keeper or not men[who].seen:
                continue
            foes = se.rivals(men, men[who].team)
            if foes:
                out[name].append({"adversaire": round(se.gap(men[who], foes[se.nearest(men[who], foes)]), 2), "comment": cp.how_lost(events, k)})
    return {"match": match_id, "contacts": out}


# --- lecture ----------------------------------------------------------------------------------------------------------------------

def tranche(distance: float) -> int:
    return int(np.searchsorted(cp.FREE_M, distance, side="right"))


def shares(matches: list[list[dict]], test, seed: int) -> np.ndarray:
    """[tirage, classe] : part des réceptions qui passent `test`, par distance de l'adversaire."""
    table = np.zeros((len(matches), 2, len(CLASSES)))
    for m, ones in enumerate(matches):
        for one in ones:
            k = tranche(one["adversaire"])
            table[m, 0, k] += bool(test(one))
            table[m, 1, k] += 1
    every = np.tensordot(np.vstack([np.ones(len(matches)), cp.resampled(len(matches), seed)]), table, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return every[:, 0] / every[:, 1]


def lost_by(way: str):
    return lambda one: one["comment"] == way


def excess(v: np.ndarray) -> np.ndarray:
    return v[:, TIGHT] - v[:, OPEN]


def verdict(gaps: list[tuple[float, float, float]], freed: float, lack: float) -> str:
    """`gaps` : excès réel − moteur, un par image du réel ; `freed` : ballons rendus libres en plus à 0-3 m ; `lack` : écart restant à 0-3 m."""
    if not all(g[1] > 0.0 for g in gaps):
        return NO_PREMISE
    if lack <= 0.0:
        return NOTHING
    return GO if freed >= HALF * lack else TOO_SMALL


def known(old: list[dict]) -> list[float]:
    """Perdu par lui-même selon l'adversaire au départ, ancienne définition, sur les graines du L190d."""
    rows = [[{"adversaire": d, "comment": c} for d, c in r["ancien"]] for r in old]
    return shares(rows, lost_by(cp.SELF), 191)[0].tolist()


def report(ours: list[dict], old: list[dict], real: list[dict]) -> str:
    got = known(old)
    out = [f"{len(ours)} matchs neufs, {len(old)} du L190d, {len(real)} vrais", "\nValidité, ancienne définition : " + " ; ".join(f"{g:.4f} (attendu {k})" for g, k in zip(got, KNOWN_SELF))]
    if any(abs(g - k) > KNOWN_TOL for g, k in zip(got, KNOWN_SELF)):
        return "\n".join([*out, f"\n=> VERDICT : {UNREADABLE}"])
    mine = [r["contacts"] for r in ours]
    out.append(f"\nRéceptions du moteur par classe : {[sum(tranche(o['adversaire']) == k for m in mine for o in m) for k in range(5)]} ; réel : "
               f"{[sum(tranche(o['adversaire']) == k for r in real for o in r['contacts']['0']) for k in range(5)]}")
    for way in cp.WAYS:
        a, b = shares(mine, lost_by(way), 191), shares([r["contacts"]["0"] for r in real], lost_by(way), 190)
        out.append(f"  perdu {way} : " + " ; ".join(f"{c} {cp.shown(se.interval(a[:, k]), 3)} | {cp.shown(se.interval(b[:, k]), 3)}" for k, c in enumerate(CLASSES)))
    self_ours, gaps = shares(mine, lost_by(cp.SELF), 191), []
    for n in cp.VOTING:
        truth = shares([r["contacts"][n] for r in real], lost_by(cp.SELF), 190)
        gaps.append(se.interval(excess(truth) - excess(self_ours)))
        out.append(f"  excès par lui-même (0-3 moins 12 et plus), réel {n} − moteur : {cp.shown(gaps[-1], 3)}")
        if n == "0":
            lack = float(truth[0, TIGHT] - self_ours[0, TIGHT])
            missing = se.interval(truth[:, TIGHT] - self_ours[:, TIGHT])
    freed = shares(mine, lambda o: o["libre"] and o["comment"] != cp.SELF, 191)
    out.append("  à blanc, rendus libres et pas déjà perdus par lui-même : " + " ; ".join(f"{c} {cp.shown(se.interval(freed[:, k]), 3)}" for k, c in enumerate(CLASSES)))
    out.append(f"  à 0-3 m il reste {lack:.4f} à combler ({cp.shown(missing, 3)}) ; il en faut {HALF * lack:.4f}")
    out.append(f"\n=> VERDICT : {verdict(gaps, float(freed[0, TIGHT]), lack)}\n\nSans vote")
    missed = shares(mine, lambda o: not o["réussi"], 191)
    out.append("  contrôle raté : " + " ; ".join(f"{c} {cp.shown(se.interval(missed[:, k]), 3)}" for k, c in enumerate(CLASSES)))
    for label, low, high in (("First Touch sous 60", 0, 60), ("60 à 74", 60, 75), ("75 et plus", 75, 100)):
        some = [[o for o in m if low <= o["touche"] < high] for m in mine]
        for what, test in (("rendus libres", lambda o: o["libre"]), ("perdu par lui-même", lost_by(cp.SELF))):
            out.append(f"  {label}, {what} à 0-3 m : {cp.shown(se.interval(shares(some, test, 191)[:, TIGHT]), 3)}")
    return "\n".join(out)


def pooled(matches: list[list[dict]], test, classes: tuple[int, ...], seed: int) -> np.ndarray:
    """Part des réceptions qui passent `test` dans ces classes de distance réunies ; point, puis tirages par matchs."""
    s = np.array([[sum(bool(test(o)) for o in m if tranche(o["adversaire"]) in classes), sum(tranche(o["adversaire"]) in classes for o in m)] for m in matches], float)
    every = np.vstack([np.ones(len(s)), cp.resampled(len(s), seed)]) @ s
    return every[:, 0] / every[:, 1]


def lost_at_all(one: dict) -> bool:
    return one["comment"] is not None


def judge(before: list[dict], after: list[dict], real: list[dict]) -> str:
    """C1 à C3 et la garde des contrôles ratés : mêmes graines avant et après, mêmes tirages de matchs ; le réel est tiré à part."""
    key = {r["graine"]: r["contacts"] for r in before}
    assert sorted(key) == sorted(r["graine"] for r in after), "graines différentes"
    a, b = [key[r["graine"]] for r in after], [r["contacts"] for r in after]
    truth = [r["contacts"]["0"] for r in real]

    def both(test, classes):
        return pooled(a, test, classes, 191), pooled(b, test, classes, 191), pooled(truth, test, classes, 190)
    out, held = [f"{len(after)} matchs appariés, {len(real)} vrais ; avant -> après | réel"], []

    def line(label, x, y, z, ok) -> None:
        held.append(ok)
        out.append(f"  {label} : {cp.shown(se.interval(x), 3)} -> {cp.shown(se.interval(y), 3)} | {cp.shown(se.interval(z), 3)} ; écart {cp.shown(se.interval(y - x), 4)} => {'tenu' if ok else 'MANQUÉ'}")
    x, y, z = both(lost_by(cp.SELF), (TIGHT,))
    line("C1, perdu par lui-même à 0-3 m, au moins la moitié de l'écart", x, y, z, se.interval(y - x)[1] > 0.0 and y[0] >= x[0] + HALF * (z[0] - x[0]))
    held.append(se.interval(y - z)[1] <= 0.0)
    out.append(f"  C2, à 0-3 m, après − réel {cp.shown(se.interval(y - z), 4)} => {'tenu' if held[-1] else 'MANQUÉ'}")
    x, y, z = both(lost_by(cp.SELF), (3, OPEN))
    line("C2, perdu par lui-même à 8 m et plus, pas de hausse établie", x, y, z, se.interval(y - x)[1] <= 0.0)
    (x0, y0, z0), (x1, y1, z1) = both(lost_at_all, (TIGHT,)), both(lost_at_all, (OPEN,))
    x, y, z = x0 - x1, y0 - y1, z0 - z1
    line("C3, ballon gardé 5 s, écart entre 12 m et plus et 0-3 m", x, y, z, se.interval(y - x)[1] > 0.0 and abs(z[0] - y[0]) < abs(z[0] - x[0]))
    missed = [np.array([np.mean([not o["réussi"] for o in m]) for m in side]) for side in (a, b)]
    gap = missed[1] - missed[0]
    band = max(0.05 * missed[0].mean(), 1.96 * gap.std(ddof=1) / math.sqrt(len(gap)))
    held.append(abs(gap.mean()) <= band)
    out.append(f"  garde, contrôles ratés : {missed[0].mean():.4f} -> {missed[1].mean():.4f}, écart {gap.mean():+.4f}, bande ± {band:.4f} => {'tenu' if held[-1] else 'MANQUÉ'}")
    out.append(f"\n=> {'C1 à C3 et la garde tenus' if all(held) else 'UN POINT MANQUÉ'}\n\nSans vote")
    for k, label in enumerate(CLASSES):
        for way in cp.WAYS:
            x, y, z = both(lost_by(way), (k,))
            out.append(f"  {label}, perdu {way} : {x[0]:.3f} -> {y[0]:.3f} | {z[0]:.3f} ; écart {cp.shown(se.interval(y - x), 3)}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    truth, playing, reader, judging = (sub.add_parser(n) for n in ("reel", "jouer", "lire", "juger"))
    for name in ("--avant", "--apres"):
        judging.add_argument(name, required=True)
    judging.add_argument("--reel", required=True)
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=90.0)
    reader.add_argument("--moteur", nargs="+", required=True)
    reader.add_argument("--connu", nargs="+", required=True)
    reader.add_argument("--reel", required=True)
    for p in (truth, playing):
        p.add_argument("--json", required=True)
        p.add_argument("--processus", type=int, default=4)
    args = parser.parse_args(argv)
    start = time.time()
    if args.commande == "juger":
        print(judge(se.load([args.avant]), se.load([args.apres]), se.load([args.reel])))
        return
    if args.commande == "lire":
        print(report(se.load(args.moteur), se.load(args.connu), se.load([args.reel])))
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
