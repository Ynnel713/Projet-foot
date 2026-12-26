r"""`L187b` : la gêne lue au temps d'arrivée, dans deux moteurs, mêmes graines.

- K1 et K2 : au geste (contrôle, passe), issue que la loi du moteur donne avec SA gêne, sans rien changer au jeu ; contraste entre
  adversaires qui se rapprochent vite et lentement à distance égale (même définition qu'au `L187a`), net du moteur d'avant.
- Réussite : une passe au pied d'un joueur de champ est réussie quand le premier porteur ou passeur suivant est de son équipe, autre que
  lui ; même comparaison que sur les vrais matchs (`l187a_reel.compare`, adversaire qui se rapproche vite contre lentement).
- G1 : changements de sens de la vitesse RÉELLE du porteur qui conduit (retournement d'au moins 0,5 m/s), par minute de conduite.
Se lance depuis le dossier du moteur à mesurer :
  PYTHONHASHSEED=0 PYTHONIOENCODING=utf-8 <venv>\Scripts\python.exe <mesures>\l187b_sonde.py jouer 100 --sortie apres.pkl.gz [--empreintes E.json]
  ... l187b_sonde.py lire avant.pkl.gz apres.pkl.gz ; allure avant.pkl.gz apres.pkl.gz"""
from __future__ import annotations

import os
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import scripts.processus  # noqa: E402,F401  un processus léger par match
import argparse  # noqa: E402
import gzip  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import cerveau, match, possession  # noqa: E402
from v2engine.decision import DECISION_INTERVAL_S, dribble_loss_probability  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402

SWING_MPS = 0.5  # retournement de la vitesse réelle qui compte (DEC-291)
REACH_M = 1.0  # portée de jambe : la loi du `L187b` y passe à la distance réelle (saut connu, réserve A2 du `L187a`)
CROSSING_S = 0.5  # une inversion est dite née d'un franchissement quand le plus proche a franchi 1 m dans la demi-seconde d'avant
GAP_S = 0.25  # au-delà, la conduite s'est interrompue : le suivi repart de zéro
USES = ("contrôle", "passe", "conduite", "délai")
PREDICTED = {"contrôle": 14.0, "passe": 16.2}  # net du `L187a` ; seuil : la moitié


def closing_mps(player, opponents) -> tuple[float, float]:
    p = min(opponents, key=lambda o: player.position.distance_to(o.position))
    rel, run = player.position - p.position, p.velocity - player.velocity
    d = rel.length()
    return d, 0.0 if d < 1e-9 else (rel.x * run.x + rel.y * run.y) / d


class Probe:
    def __init__(self):
        self.kept, self.count, self.now_s, self.track, self.crossed, self.side, self.pending = defaultdict(list), Counter(), 0.0, None, -9.0, None, None

    def record(self, use, player, opponents, issue) -> None:
        if opponents:
            self.kept[use].append((*closing_mps(player, opponents), possession.pressure(player, opponents), issue))

    def drawn(self, use, opponents, value: float) -> None:
        """Issue tirée par le moteur pour le geste qui vient d'être relevé (information, sans décision)."""
        if opponents:
            self.kept[use][-1] += (value,)

    def watch(self, now_s, players, ball, scoring_team) -> None:
        self.now_s = now_s
        if self.pending is not None and ball.holder is not None and ball.holder != self.pending[0]:
            self.settle(next((p.team for p in players if p.name == ball.holder), None))

    def settle(self, team) -> None:
        """Première prise de balle après la passe suivie : par `team`."""
        if self.pending is not None and team is not None:
            _, mine, distance, closing, length = self.pending
            self.kept["réussite"].append((distance, closing, length, float(team == mine)))
        self.pending = None

    def control(self, real):
        def attempt_control(player, ball_velocity=Vec2(0.0, 0.0), opponents=()):
            self.record("contrôle", player, opponents, 1.0 - possession.control_probability(player, ball_velocity, opponents))
            done = real(player, ball_velocity, opponents)
            self.count["contrôles"] += 1
            self.count["contrôles ratés"] += not done
            self.drawn("contrôle", opponents, float(not done))
            return done
        return attempt_control

    def aim(self, real):
        def pass_aim(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False,
                     arrival_mps=possession.IDEAL_ARRIVAL_MPS, through=False, header_cap_mps=None, header_spread=1.0):
            self.record("passe", passer, opponents, possession.pass_error_sigmas(
                passer, target, opponents, backheel, one_touch, lofted, cross, through, header_cap_mps is not None, header_spread)[0])
            if self.pending is not None and self.pending[0] != passer.name:  # rejouée en une touche : elle est arrivée
                self.settle(passer.team)
            self.pending = None
            if opponents and passer.poste != "GK" and header_cap_mps is None:
                self.pending = (passer.name, passer.team, *closing_mps(passer, opponents), passer.position.distance_to(target.position))
            self.count["passes"] += 1
            self.count["passes en une touche"] += bool(one_touch)
            aim = real(passer, target, opponents, backheel, one_touch, lofted, cross, arrival_mps, through, header_cap_mps, header_spread)
            got, wanted = aim - passer.position, target.position - passer.position
            self.drawn("passe", opponents, abs(math.atan2(got.x * wanted.y - got.y * wanted.x, got.x * wanted.x + got.y * wanted.y)))
            return aim
        return pass_aim

    def dribble(self, real):
        def dribble_lost(holder, opponents, *duration):
            self.record("conduite", holder, opponents, dribble_loss_probability(
                holder, possession.pressure(holder, opponents), *(duration or (DECISION_INTERVAL_S,))))
            return real(holder, opponents, *duration)
        return dribble_lost

    def delay(self, real):
        def reception_delay_s(player, opponents=(), oriented=None, kind=None):
            out = real(player, opponents, oriented, kind)
            self.record("délai", player, opponents, out)
            return out
        return reception_delay_s

    def speed(self, real):
        def pressure(player, opponents):  # lue par `cerveau` à chaque pas de conduite, une fois
            value, speed = real(player, opponents), player.velocity.length()
            self.count["pas"] += 1
            self.count["gêne"] += value
            near = opponents and min(player.position.distance_to(o.position) for o in opponents) <= REACH_M
            if self.side is not None and self.side[0] == player.name and self.side[1] != near:
                self.crossed = self.now_s
                self.count["franchissements de 1 m"] += 1
            self.side = (player.name, near)
            if self.track is None or self.track[0] != player.name or self.now_s - self.track[1] > GAP_S:
                self.track = [player.name, self.now_s, speed, 0]
                return value
            _, _, last, sense = self.track
            self.track[1] = self.now_s
            if sense == 0 and abs(speed - last) >= SWING_MPS:
                self.track[2:] = [speed, 1 if speed > last else -1]
            elif sense != 0 and (speed - last) * sense > 0.0:
                self.track[2] = speed
            elif sense != 0 and (last - speed) * sense >= SWING_MPS:
                self.track[2:] = [speed, -sense]
                self.count["inversions"] += 1
                self.count["inversions après un franchissement"] += 0.0 <= self.now_s - self.crossed <= CROSSING_S
            return value
        return pressure


def play(i: int) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    patches = [(match, "attempt_control", probe.control), (possession, "pass_aim", probe.aim), (match, "dribble_lost", probe.dribble),
               (match, "reception_delay_s", probe.delay), (cerveau, "pressure", probe.speed)]
    saved = [(where, name, getattr(where, name)) for where, name, _ in patches]
    for where, name, wrap in patches:
        setattr(where, name, wrap(getattr(where, name)))
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0,
                                     observer=probe.watch)
    finally:
        for where, name, real in saved:
            setattr(where, name, real)
    return {"match": i, "empreinte": fingerprint(trace), "comptes": dict(probe.count),
            "relevés": {k: np.array(v, dtype=np.float32) for k, v in probe.kept.items()}}


def load(path: str) -> list:
    with gzip.open(path) as f:
        return pickle.load(f)


def cells(tables: list, column: int = 3) -> np.ndarray:
    """(match, tranche de 1 m, lent ou rapide, (n, somme des issues)) ; tiers des vitesses de rapprochement de la série."""
    every, out = np.concatenate(tables), np.zeros((len(tables), 4, 2, 2))
    for k in range(4):
        near = every[(every[:, 0] >= k + 1) & (every[:, 0] < k + 2)]
        low, high = np.quantile(near[:, 1], (1 / 3, 2 / 3))
        for m, t in enumerate(tables):
            part = t[(t[:, 0] >= k + 1) & (t[:, 0] < k + 2)]
            for side, rows in enumerate((part[part[:, 1] <= low], part[part[:, 1] >= high])):
                out[m, k, side] = len(rows), rows[:, column].sum()
    return out


def ratio(total: np.ndarray) -> float:
    means, weight = total[:, :, 1] / total[:, :, 0], total[:, :, 0].sum(1)
    return (weight @ means[:, 1]) / (weight @ means[:, 0])


def net_contrast(a: list, b: list, use: str, column: int, rng) -> tuple[float, float, float, float, float]:
    """Contraste d'élan avant et après, et leur rapport (%) avec son intervalle à 95 % (mêmes matchs tirés des deux côtés)."""
    old, new = (cells([g["relevés"][use] for g in games], column) for games in (a, b))
    nets = [100.0 * (ratio(new[p].sum(0)) / ratio(old[p].sum(0)) - 1.0) for p in rng.integers(0, len(a), (2000, len(a)))]
    was, now = ratio(old.sum(0)), ratio(new.sum(0))
    return was, now, 100.0 * (now / was - 1.0), *np.quantile(nets, (0.025, 0.975))


def paired(a: list, b: list, value) -> tuple[float, float, float, float]:
    x, y = np.array([value(g) for g in a]), np.array([value(g) for g in b])
    return x.mean(), y.mean(), (y - x).mean(), 1.96 * (y - x).std(ddof=1) / math.sqrt(len(x))


def per_minute(g: dict) -> float:
    return 600.0 * g["comptes"].get("inversions", 0) / g["comptes"]["pas"]  # pas de 0,1 s


def pace(a: list, b: list) -> None:
    x, y, gap, half = paired(a, b, per_minute)
    band = max(0.05 * x, half)
    print(f"vitesse réelle du porteur, inversions d'au moins {SWING_MPS} m/s par minute de conduite : {x:.2f} -> {y:.2f} ({gap:+.2f} ± {half:.2f}, "
          f"{100 * gap / x:+.1f} %) ; bande ± {band:.2f} : {'HORS BANDE' if abs(gap) > band else 'dans la bande'}")
    x, y, gap, half = paired(a, b, lambda g: 600.0 * g["comptes"].get("inversions après un franchissement", 0) / g["comptes"]["pas"])
    total = [sum(g["comptes"].get(k, 0) for g in b) for k in ("inversions après un franchissement", "inversions")]
    print(f"  dont dans les {CROSSING_S} s qui suivent un franchissement de {REACH_M:.0f} m : {x:.2f} -> {y:.2f} ({gap:+.2f} ± {half:.2f}) ; "
          f"part après {100 * total[0] / total[1]:.0f} %")
    x, y, gap, half = paired(a, b, per_minute)
    print(f"essai (hausse au-delà de + 5 % dont l'intervalle exclut 0) : {'PAS DE SÉRIE' if gap > 0.05 * x and gap - half > 0.0 else 'SÉRIE'}")


def read(a: list, b: list) -> None:
    assert [g["match"] for g in a] == [g["match"] for g in b]
    n, rng = len(a), np.random.default_rng(187)
    print(f"{n} matchs appariés")
    for use in USES:
        was, now, net, low, high = net_contrast(a, b, use, 3, rng)
        verdict = ""
        if use in PREDICTED:
            verdict = f" ; seuil {PREDICTED[use] / 2:.1f} : {'TENU' if low >= PREDICTED[use] / 2 else 'MANQUÉ'}"
        print(f"{use:9s} contraste d'élan {100 * (was - 1):+.1f} % -> {100 * (now - 1):+.1f} %, net {net:+.1f} [{low:+.1f} ; {high:+.1f}]{verdict}")
        if use in PREDICTED:
            was, now, net, low, high = net_contrast(a, b, use, 4, rng)
            print(f"          issue tirée, sans décision : {100 * (was - 1):+.1f} % -> {100 * (now - 1):+.1f} %, net {net:+.1f} [{low:+.1f} ; {high:+.1f}]")
        for name, column in (("gêne", 2), ("issue", 3)):
            x, y, gap, half = paired(a, b, lambda g, c=column: float(g["relevés"][use][:, c].mean()))
            print(f"          {name} moyenne {x:.4f} -> {y:.4f} ({100 * gap / x:+.1f} % ± {100 * half / x:.1f})")
    for name, value in (("contrôles ratés, part tirée", lambda g: g["comptes"]["contrôles ratés"] / g["comptes"]["contrôles"]),
                        ("passes en une touche, part", lambda g: g["comptes"]["passes en une touche"] / g["comptes"]["passes"]),
                        ("passes par match", lambda g: g["comptes"]["passes"]), ("contrôles par match", lambda g: g["comptes"]["contrôles"]),
                        ("pas de conduite par match", lambda g: g["comptes"]["pas"]),
                        ("gêne du porteur qui conduit", lambda g: g["comptes"]["gêne"] / g["comptes"]["pas"])):
        x, y, gap, half = paired(a, b, value)
        print(f"{name:32s} {x:9.4f} -> {y:9.4f} ({100 * gap / x:+.1f} % ± {100 * half / x:.1f})")
    from l187a_reel import compare
    for label, games in (("avant", a), ("après", b)):
        rows = np.concatenate([np.column_stack((np.full(len(t), g["match"]), t[:, 0], t[:, 1], t[:, 0], t[:, 0], t[:, 2], t[:, 3]))
                               for g in games for t in [g["relevés"]["réussite"].astype(float)]])
        mean, low, high, kept = compare(rows, np.unique(rows[:, 0]), 0.5, np.append(np.arange(0.0, 60.0, 5.0), 200.0))
        print(f"réussite des passes au pied, {label} : {100 * rows[:, 6].mean():.1f} % ; adversaire qui se rapproche vite moins lentement "
              f"{mean:+.1f} points [{low:+.1f} ; {high:+.1f}], {kept:.0f} passes comparées (vrais matchs : -1.1 [-2.9 ; +1.0], 85.8 %)")
    pace(a, b)


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("jouer")
    p.add_argument("matchs", type=int)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--processus", type=int, default=18)
    p.add_argument("--sortie", required=True)
    p.add_argument("--empreintes")
    for name in ("lire", "allure"):
        p = sub.add_parser(name)
        p.add_argument("avant")
        p.add_argument("apres")
    args = parser.parse_args()
    if args.action != "jouer":
        (read if args.action == "lire" else pace)(load(args.avant), load(args.apres))
        return 0
    assert os.path.abspath(match.__file__).startswith(os.getcwd()), "moteur du dossier courant"
    t0 = time.time()
    with ProcessPoolExecutor(min(args.processus, args.matchs)) as pool:
        games = list(pool.map(play, range(args.debut, args.debut + args.matchs)))
    with gzip.open(args.sortie, "wb") as f:
        pickle.dump(games, f)
    print(f"{len(games)} matchs en {time.time() - t0:.0f} s, moteur {os.getcwd()}")
    with open(args.sortie.replace(".pkl.gz", "-empreintes.json"), "w", encoding="utf-8") as f:
        json.dump([{"match": g["match"], "empreinte": g["empreinte"]} for g in games], f)
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            known = {m["match"]: m["empreinte"] for m in json.load(f)}
        print(f"empreintes identiques {sum(known.get(g['match']) == g['empreinte'] for g in games)} sur {len(games)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
