r"""`L187a`, M1 : la gêne lue au temps d'arrivée changerait-elle ce qui se voit ? Mesure seule, moteur inchangé, aucun tirage.
À chaque vraie passe, vrai contrôle, vraie conduite et vrai délai de réception : la gêne actuelle (distance), la gêne en distance
équivalente (loi proposée par Fred, corps de référence commun) et l'issue que les lois du moteur donnent sous chacune. M1 bis : au
contrôle, la place réelle du receveur au temps T de la rencontre, contre celle s'il garde sa vitesse et celle s'il s'arrête net.
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l187a_gene.py valider
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l187a_gene.py jouer 100 --debut 0 --processus 18 --sortie serie.pkl.gz --empreintes e.json
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l187a_gene.py lire serie.pkl.gz"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
sys.path.insert(1, os.path.join(sys.path[0], "src"))
import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul)

import argparse  # noqa: E402
import copy  # noqa: E402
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
from v2engine.decision import _CARRY_SPEED, CONTACT_SLOWDOWN  # noqa: E402
from v2engine import cerveau, match, movement, possession, shooting  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState, accel_tau_s, decel_max_mps2, effective_rating, max_speed_mps  # noqa: E402

RADIUS_M, CONTACT_M = possession.PRESSURE_RADIUS_M, 1.0  # portée de jambe (`portee.LEG_REACH_M`)
LAWS = ("référence 55", "référence 45", "référence 65", "vraies capacités")
STEP_S = 0.01
SWINGS = (0.1, 0.25, 0.5)  # inversion de l'allure : retournement de la gêne d'au moins autant (0,1 = environ 0,1 m/s, voir `lire`)
REAL_PRESSURE = possession.pressure


def body(note: float) -> tuple[float, float, float]:
    return max_speed_mps(note), accel_tau_s(note), decel_max_mps2(note)


def own_body(p) -> tuple[float, float, float]:
    return movement.reachable_speed_mps(p), accel_tau_s(p.acceleration), decel_max_mps2(effective_rating(p, "Agility"))


def equivalent_m(rel, run, velocity, top: float, tau: float, decel: float) -> float:
    """Distance équivalente d'un adversaire : `rel` du joueur gêné vers lui... vu de l'adversaire, `rel` = joueur - adversaire,
    `run` vitesse du joueur, `velocity` la sienne. Temps T de la rencontre à `CONTACT_M`, puis distance couverte arrêté en T."""
    d = math.hypot(*rel)
    if d <= CONTACT_M:
        return d
    speed = math.hypot(*velocity)
    ref_top, horizon = top, _time_from_rest(RADIUS_M - CONTACT_M, top, tau)
    top = max(top, speed)
    if d - CONTACT_M > (top + math.hypot(*run)) * horizon:
        return RADIUS_M
    t = np.arange(0.0, horizon + STEP_S, STEP_S)
    x, y = rel[0] + run[0] * t, rel[1] + run[1] * t
    length = np.maximum(np.hypot(x, y), 1e-9)
    along = (velocity[0] * x + velocity[1] * y) / length
    side = np.abs(velocity[0] * y - velocity[1] * x) / length
    brake = np.where(along < 0.0, -along / decel, 0.0)  # élan contraire freiné (même modèle que `time_to_reach_s`)
    ahead, drift = length - 0.5 * np.minimum(along, 0.0) * brake, side * brake
    after = np.hypot(ahead, drift)
    turned = along < 0.0
    along, side = np.where(turned, -side * drift / after, along), np.where(turned, side * ahead / after, side)
    left = t - brake
    gain = tau * (1.0 - np.exp(-np.maximum(left, 0.0) / tau))
    gap = np.where(left < 0.0, after - top * left, np.hypot(after - along * gain, side * gain) - top * (left - gain)) - CONTACT_M
    inside = np.flatnonzero(gap <= 0.0)
    if not len(inside):
        return RADIUS_M
    k = int(inside[0])
    meet = t[k] if k == 0 else t[k - 1] + STEP_S * gap[k - 1] / (gap[k - 1] - gap[k])
    return CONTACT_M + ref_top * (meet - tau * (1.0 - math.exp(-meet / tau)))


def _time_from_rest(distance: float, top: float, tau: float) -> float:
    low, high = 0.0, distance / top + 2.0 * tau
    for _ in range(40):
        middle = 0.5 * (low + high)
        low, high = (middle, high) if top * (middle - tau * (1.0 - math.exp(-middle / tau))) < distance else (low, middle)
    return high


BODIES = {law: body(float(law.split()[1])) for law in LAWS[:3]}


def _one(player, p, law: str) -> float:
    return equivalent_m((player.position.x - p.position.x, player.position.y - p.position.y), (player.velocity.x, player.velocity.y),
                        (p.velocity.x, p.velocity.y), *(BODIES[law] if law in BODIES else own_body(p)))


def equivalents(player, opponents, laws=LAWS) -> list[float]:
    """Gêne sous chaque loi : 1 − plus petite distance équivalente / 5 m. « vraies capacités » : mêmes calculs, capacités de
    l'adversaire pour la course et corps de référence 55 pour la conversion en distance."""
    out, near = [], [p for p in opponents if player.position.distance_to(p.position) < 25.0]
    for law in laws:
        best = RADIUS_M
        for p in near:
            if law in BODIES:
                best = min(best, _one(player, p, law))
            else:
                best = min(best, _own(player, p))
        out.append(max(0.0, 1.0 - best / RADIUS_M))
    return out


def _own(player, p) -> float:
    top, tau, decel = own_body(p)
    d = _one(player, p, "vraies capacités")
    if d <= CONTACT_M or d >= RADIUS_M:
        return d
    meet = _time_from_rest(d - CONTACT_M, top, tau)
    top, tau, _ = BODIES["référence 55"]
    return min(RADIUS_M, CONTACT_M + top * (meet - tau * (1.0 - math.exp(-meet / tau))))


def closing_mps(player, opponents) -> tuple[float, float]:
    """Distance du plus proche, et vitesse à laquelle elle se ferme."""
    p = min(opponents, key=lambda o: player.position.distance_to(o.position))
    rel, run = player.position - p.position, p.velocity - player.velocity
    d = rel.length()
    return d, 0.0 if d < 1e-9 else (rel.x * run.x + rel.y * run.y) / d


class Probe:
    def __init__(self):
        self.kept, self.carry, self.zero = defaultdict(list), [Counter(), Counter()], Counter()
        self.waiting, self.ahead, self.now_s, self.places = [], [], 0.0, None  # M1 bis : receveurs suivis jusqu'à T
        self.track = None  # porteur suivi : (nom, par loi : [dernier extrême, sens])

    def under(self, value: float, law, *args, **kwargs):
        """L'issue de `law` si la gêne valait `value`."""
        possession.pressure = lambda player, opponents: value
        try:
            return law(*args, **kwargs)
        finally:
            possession.pressure = REAL_PRESSURE

    def record(self, use: str, player, opponents, issue) -> None:
        if not opponents:
            return
        now = REAL_PRESSURE(player, opponents)
        values = [now, *equivalents(player, opponents)]
        self.kept[use].append((*closing_mps(player, opponents), *values, *(issue(v) for v in values)))

    def control(self, real):
        def attempt_control(player, ball_velocity=Vec2(0.0, 0.0), opponents=()):
            self.record("contrôle", player, opponents, lambda v: 1.0 - self.under(v, possession.control_probability, player, ball_velocity,
                                                                                  opponents))
            self.follow(player, opponents)
            return real(player, ball_velocity, opponents)
        return attempt_control

    def follow(self, player, opponents) -> None:
        if not opponents or not 1.0 <= player.position.distance_to(min(opponents, key=lambda o: player.position.distance_to(
                o.position)).position) < RADIUS_M:
            return
        top, tau, _ = BODIES["référence 55"]
        eq = min(_one(player, p, "référence 55") for p in opponents if player.position.distance_to(p.position) < 25.0)
        meet = _time_from_rest(min(eq, RADIUS_M) - CONTACT_M, top, tau) if eq > CONTACT_M else 0.0
        if meet < 0.05:
            return
        still = copy.copy(player)
        still.velocity = Vec2(0.0, 0.0)
        self.waiting.append((None, meet, player.name, player.position, player.velocity,
                             (REAL_PRESSURE(player, opponents), equivalents(still, opponents, LAWS[:1])[0], max(0.0, 1.0 - eq / RADIUS_M))))

    def watch(self, now_s, players, ball, scoring_team) -> None:
        """Fin de chaque pas : place des receveurs suivis, interpolée entre deux pas."""
        if not self.waiting:
            self.now_s, self.places = now_s, None
            return
        places, still = {p.name: p.position for p in players}, []
        for start, meet, name, position, velocity, genes in self.waiting:
            start = now_s if start is None else start  # contrôle pendant ce pas : sa place est celle de la fin du pas
            due = start + meet
            if name not in places or now_s < self.now_s:  # sorti
                continue
            if self.places and name in self.places and places[name].distance_to(self.places[name]) > 1.5:  # replacé (pause, but)
                continue
            if now_s < due:
                still.append((start, meet, name, position, velocity, genes))
                continue
            before = self.places[name] if self.places and name in self.places and now_s > start else places[name]
            share = 1.0 if now_s - self.now_s <= 0.0 else min(1.0, max(0.0, (due - self.now_s) / (now_s - self.now_s)))
            real = before + (places[name] - before) * share
            self.ahead.append((meet, real.distance_to(position + velocity * meet), real.distance_to(position), velocity.length(), *genes))
        self.waiting, self.now_s, self.places = still, now_s, places

    def aim(self, real):
        def pass_aim(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False,
                     arrival_mps=possession.IDEAL_ARRIVAL_MPS, through=False, header_cap_mps=None, header_spread=1.0):
            self.record("passe", passer, opponents, lambda v: self.under(
                v, possession.pass_error_sigmas, passer, target, opponents, backheel, one_touch, lofted, cross, through,
                header_cap_mps is not None, header_spread)[0])
            return real(passer, target, opponents, backheel, one_touch, lofted, cross, arrival_mps, through, header_cap_mps, header_spread)
        return pass_aim

    def dribble(self, real):
        def dribble_lost(holder, opponents, *duration):
            self.record("conduite", holder, opponents, lambda v: match_loss(holder, v, *duration))
            return real(holder, opponents, *duration)
        return dribble_lost

    def delay(self, real):
        def reception_delay_s(player, opponents=(), oriented=None, kind=None):
            self.record("délai", player, opponents, lambda v: self.under(v, real, player, opponents, oriented, kind))
            return real(player, opponents, oriented, kind)
        return reception_delay_s

    def shot(self, real):
        def draw_shot_error(shooter, goal, opponents, *args, **kwargs):  # vrai tir : l'écart est tiré ici, une fois
            field = [o for o in opponents if o.poste != "GK"]
            if field:
                d, closing = closing_mps(shooter, field)
                self.kept["tir"].append((d, closing, shooting.shot_pressure(shooter, goal, opponents), REAL_PRESSURE(shooter, field),
                                         *equivalents(shooter, field, LAWS[:1])))
            return real(shooter, goal, opponents, *args, **kwargs)
        return draw_shot_error

    def speed(self, real):
        def pressure(player, opponents):
            now = real(player, opponents)
            new = equivalents(player, opponents, LAWS[:1])[0]
            self.zero[(now == 0.0, new == 0.0)] += 1
            if self.track is None or self.track[0] != player.name:
                self.track = (player.name, [[[now, 0] for _ in SWINGS], [[new, 0] for _ in SWINGS]])
            for value, states, count in zip((now, new), self.track[1], self.carry):
                count["pas"] += 1
                count["gêne"] += value
                for swing, state in zip(SWINGS, states):
                    last, sense = state
                    if sense == 0 and abs(value - last) >= swing:
                        state[:] = [value, 1 if value > last else -1]
                    elif sense != 0 and (value - last) * sense > 0.0:
                        state[0] = value
                    elif sense != 0 and (last - value) * sense >= swing:
                        state[:] = [value, -sense]
                        count[swing] += 1
            return now
        return pressure


def match_loss(holder, gene: float, *duration) -> float:
    from v2engine.decision import DECISION_INTERVAL_S, dribble_loss_probability
    return dribble_loss_probability(holder, gene, *(duration or (DECISION_INTERVAL_S,)))


def play(job: tuple) -> dict:
    i, minutes = job
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    patches = [(match, "attempt_control", probe.control), (possession, "pass_aim", probe.aim), (match, "dribble_lost", probe.dribble),
               (match, "reception_delay_s", probe.delay), (match, "draw_shot_error", probe.shot), (cerveau, "pressure", probe.speed)]
    saved = [(where, name, getattr(where, name)) for where, name, _ in patches]
    for where, name, wrap in patches:
        setattr(where, name, wrap(getattr(where, name)))
    started = time.time()
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=minutes,
                                     observer=probe.watch)
    finally:
        for where, name, real in saved:
            setattr(where, name, real)
    return {"match": i, "empreinte": fingerprint(trace), "secondes": time.time() - started, "zéro": dict(probe.zero),
            "allure": [dict(c) for c in probe.carry], "élan": np.array(probe.ahead, dtype=np.float32),
            "relevés": {k: np.array(v, dtype=np.float32) for k, v in probe.kept.items()}}


# --- lecture -----------------------------------------------------------------------------------------------------------
def contrast(tables: list, column: int, rng, base: int | None = None, draws: int = 2000) -> tuple[float, float, float]:
    """Hausse relative (%) de l'issue `column` entre le tiers d'adversaires qui se rapprochent le plus vite et le plus lent, à
    distance égale (tranches de 1 m, de 1 à 5 m ; bornes des tiers communes à la série). `base` : hausse nette de celle de cette
    colonne (composition des groupes). Intervalle : tirages par match."""
    every = np.concatenate(tables)
    cells = np.zeros((len(tables), 4, 2, 3))  # match, tranche, (lent, rapide), (n, somme, somme de base)
    for k in range(4):
        near = every[(every[:, 0] >= k + 1) & (every[:, 0] < k + 2)]
        low, high = np.quantile(near[:, 1], (1 / 3, 2 / 3))
        for m, table in enumerate(tables):
            part = table[(table[:, 0] >= k + 1) & (table[:, 0] < k + 2)]
            for side, rows in enumerate((part[part[:, 1] <= low], part[part[:, 1] >= high])):
                cells[m, k, side] = len(rows), rows[:, column].sum(), rows[:, base].sum() if base is not None else 0.0

    def value(total) -> float:
        weight = total[:, :, 0].sum(1)
        means = total[:, :, 1] / total[:, :, 0]
        ratio = (weight @ means[:, 1]) / (weight @ means[:, 0])
        if base is not None:
            means = total[:, :, 2] / total[:, :, 0]
            ratio /= (weight @ means[:, 1]) / (weight @ means[:, 0])
        return 100.0 * (ratio - 1.0)
    drawn = [value(cells[rng.integers(0, len(tables), len(tables))].sum(0)) for _ in range(draws)]
    return (value(cells.sum(0)), *np.quantile(drawn, (0.025, 0.975)))


def read(path: str) -> None:
    with gzip.open(path) as f:
        games = pickle.load(f)
    rng = np.random.default_rng(1)
    print(f"{len(games)} matchs")
    verdict = {}
    for use, label in (("contrôle", "chance de contrôle raté"), ("passe", "écart de direction de la passe"),
                       ("conduite", "chance de perte en conduite"), ("délai", "délai de réception")):
        tables = [g["relevés"][use] for g in games]
        every = np.concatenate(tables)
        n = len(LAWS) + 1
        print(f"\n== {use} : {len(every) / len(games):.0f} par match, {np.mean((every[:, 0] >= 1) & (every[:, 0] < 5)):.0%} "
              "avec le plus proche entre 1 et 5 m")
        print(f"  {'loi':18s} gêne moyenne   issue moyenne   contraste d'élan (%)          net de la loi actuelle (%)")
        for k, law in enumerate(("actuelle", *LAWS)):
            c = contrast(tables, 2 + n + k, rng)
            net = contrast(tables, 2 + n + k, rng, base=2 + n) if k else (0.0, 0.0, 0.0)
            print(f"  {law:18s} {every[:, 2 + k].mean():.4f} ({100 * (every[:, 2 + k].mean() / every[:, 2].mean() - 1):+5.1f} %) "
                  f"{every[:, 2 + n + k].mean():.4f} ({100 * (every[:, 2 + n + k].mean() / every[:, 2 + n].mean() - 1):+5.1f} %)  "
                  f"{c[0]:+6.1f} [{c[1]:+6.1f} ; {c[2]:+6.1f}]   {net[0]:+6.1f} [{net[1]:+6.1f} ; {net[2]:+6.1f}]")
            if k == 1:
                verdict[use] = net
        close, far = (np.concatenate([t[(t[:, 0] >= a) & (t[:, 0] < b)] for t in tables])[:, 2 + n].mean() for a, b in ((1, 2), (4, 5)))
        print(f"  contrôle de l'instrument : loi actuelle, 1 à 2 m contre 4 à 5 m {100 * (close / far - 1):+.1f} %")
    print("\n== allure du porteur (chaque pas)")
    for name, k in (("actuelle", 0), ("référence 55", 1)):
        print(f"  {name:18s} gêne moyenne {sum(g['allure'][k]['gêne'] for g in games) / sum(g['allure'][k]['pas'] for g in games):.4f}")
    for swing in SWINGS:
        old, new = (np.array([600.0 * g["allure"][k].get(swing, 0) / g["allure"][k]["pas"] for g in games]) for k in (0, 1))
        half = 1.96 * (new - old).std(ddof=1) / math.sqrt(len(old)) if len(old) > 1 else math.nan
        speed = swing * CONTACT_SLOWDOWN * _CARRY_SPEED[0] * BODIES["référence 55"][0]
        print(f"  inversions d'au moins {swing} de gêne ({speed:.2f} m/s d'allure demandée), par minute de conduite {old.mean():.2f} -> {new.mean():.2f} "
              f"({(new - old).mean():+.2f} ± {half:.2f}, bande ± {max(0.05 * old.mean(), half):.2f})")
    zero = Counter()
    for g in games:
        zero.update(g["zéro"])
    total = sum(zero.values())
    print("  gêne nulle, actuelle puis en temps : " + " ; ".join(
        f"{'nulle' if a else 'non nulle'} -> {'nulle' if b else 'non nulle'} {zero[(a, b)] / total:.1%}" for a in (True, False) for b in (True, False)))
    shots = np.concatenate([g["relevés"]["tir"] for g in games if "tir" in g["relevés"]])
    print(f"\n== tir : {len(shots) / len(games):.1f} par match ; pression au tir {shots[:, 2].mean():.3f}, nulle {np.mean(shots[:, 2] == 0):.1%} ; "
          f"gêne commune {shots[:, 3].mean():.3f} -> en temps {shots[:, 4].mean():.3f} ; pression au tir nulle alors que la gêne en temps "
          f"dépasse 0,3 : {np.mean((shots[:, 2] == 0) & (shots[:, 4] > 0.3)):.1%} (gêne actuelle : {np.mean((shots[:, 2] == 0) & (shots[:, 3] > 0.3)):.1%})")
    a, b = verdict["contrôle"], verdict["passe"]
    raw = [contrast([g["relevés"][use] for g in games], 3 + len(LAWS) + 1, rng) for use in ("contrôle", "passe")]
    if any(r[2] < 0.0 for r in raw):  # brut de signe contraire établi
        word = "AMBIGUË"
    elif (a[1] >= 15.0 and b[1] > 0.0) or (b[1] >= 15.0 and a[1] > 0.0):
        word = "POSITIVE"
    elif a[2] < 15.0 and b[2] < 15.0:
        word = "NÉGATIVE"
    else:
        word = "AMBIGUË"
    seen = [g["élan"] for g in games if len(g["élan"])]
    every = np.concatenate(seen)
    gap = np.median(every[:, 1]) - np.median(every[:, 2])
    pair = np.median(every[:, 1] - every[:, 2])
    picks = [np.concatenate([seen[k] for k in rng.integers(0, len(seen), len(seen))]) for _ in range(1000)]
    low, high = np.quantile([np.median(p[:, 1] - p[:, 2]) for p in picks], (0.025, 0.975))
    print(f"\n== M1 bis, élan du receveur : {len(every) / len(games):.0f} contrôles par match, T médian {np.median(every[:, 0]):.2f} s, vitesse "
          f"{np.median(every[:, 3]):.1f} m/s\n  écart à sa vraie place, s'il garde sa vitesse {np.median(every[:, 1]):.2f} m, s'il s'arrête net "
          f"{np.median(every[:, 2]):.2f} m (écart des médianes {gap:+.2f})\n  gêne moyenne : distance {every[:, 4].mean():.3f}, élan de l'adversaire "
          f"seul {every[:, 5].mean():.3f}, les deux élans {every[:, 6].mean():.3f}\n  médiane des écarts (i) - (ii) {pair:+.2f} m [{low:+.2f} ; {high:+.2f}] : "
          f"{'LOI GARDÉE' if high < 0.0 else 'PAS DE L187b EN L ÉTAT' if low > 0.0 else 'loi gardée, doute écrit'}")
    near = every[every[:, 6] > 0.0]
    print(f"  en information, seulement si la gêne en temps n'est pas nulle : médiane des écarts {np.median(near[:, 1] - near[:, 2]):+.2f} m ({len(near) / len(every):.0%} des cas)")
    print(f"\nM1 : contrôle {a[0]:+.1f} [{a[1]:+.1f} ; {a[2]:+.1f}] %, passe {b[0]:+.1f} [{b[1]:+.1f} ; {b[2]:+.1f}] % ; seuil 15 % : {word}")


# --- validation ----------------------------------------------------------------------------------------------------------
def _player(x: float, vx: float = 0.0, vy: float = 0.0, note: int = 55, y: float = 34.0) -> PlayerState:
    notes = {k: note for k in ("Pace", "Acceleration", "Agility", "Stamina")}
    return PlayerState(name=f"{x}{y}", team="away", poste="DC", position=Vec2(x, y), velocity=Vec2(vx, vy), pace=note, acceleration=note,
                       stamina=60, home_target=Vec2(x, y), attributes=notes)


def validate() -> int:
    ok, target = True, _player(50.0)
    worst = max(abs(equivalents(target, [_player(50.0 + d / 10)], LAWS[:1])[0] - max(0.0, 1 - d / 50)) for d in range(0, 80))
    worst = max(worst, max(abs(a - b) for d in range(80) for a, b in zip(equivalents(target, [_player(50.0 + d / 10)])[:3], [max(0.0, 1 - d / 50)] * 3)))
    print(f"planté devant un joueur arrêté, 0 à 8 m : écart au plus {worst:.5f} (attendu : moins de 0,001)")
    ok &= worst < 1e-3
    print("scènes (gêne actuelle -> en temps ; valeur de Fred) :")
    for label, player, rival, fred in (
            ("3 m, fonce à 5 m/s", target, _player(53.0, -5.0), 0.71), ("5 m, fonce à 5 m/s", target, _player(55.0, -5.0), 0.52),
            ("8 m, fonce à 7 m/s", target, _player(58.0, -7.0), 0.31), ("3 m, s'éloigne à 3 m/s", target, _player(53.0, 3.0), 0.0),
            ("poursuite à égalité à 5 m/s, 1,3 m derrière", _player(50.0, -5.0), _player(51.3, -5.0), 0.65),
            ("idem, 2 m", _player(50.0, -5.0), _player(52.0, -5.0), 0.32), ("idem, 3 m", _player(50.0, -5.0), _player(53.0, -5.0), 0.0),
            ("au contact, recule à 3 m/s", target, _player(50.8, 3.0), 0.84)):
        got = equivalents(player, [rival], LAWS[:1])[0]
        ok &= abs(got - fred) <= 0.01
        print(f"  {label:46s} {REAL_PRESSURE(player, [rival]):.2f} -> {got:.2f}  ({fred:.2f}) {'' if abs(got - fred) <= 0.01 else 'ÉCART'}")
    # contre le temps commun du moteur : même premier instant à 1 m qu'un balayage fin par la course réelle de la cible fixe
    rng, gaps = random.Random(3), []
    for _ in range(300):
        rival = _player(50.0 + rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(-6, 6), y=34.0 + rng.uniform(-6, 6))
        d = rival.position.distance_to(target.position)
        if d <= CONTACT_M:
            continue
        eq = _one(target, rival, "référence 55")
        if eq >= RADIUS_M:
            continue
        top, tau, _ = BODIES["référence 55"]
        meet = _time_from_rest(eq - CONTACT_M, top, tau)
        full, near = movement.time_to_reach_s(rival, target.position), rival.position + (target.position - rival.position) * ((d - 1.0) / d)
        gaps.append((meet - movement.time_to_reach_s(rival, near), meet - full))
    print(f"contre le temps commun du moteur (cible fixe, {len(gaps)} cas) : contact à 1 m moins point à 1 m, de {min(g[0] for g in gaps):+.3f} à "
          f"{max(g[0] for g in gaps):+.3f} s ; jamais après l'arrivée sur la cible : {all(g[1] <= 1e-3 for g in gaps)}")
    ok &= all(g[1] <= 1e-3 for g in gaps) and max(g[0] for g in gaps) <= 0.02
    # dans les deux sens, élan de côté et cible en mouvement compris : premier instant, par pas de 2 ms, où l'écart du moteur
    # (`movement._gap_m`, note 55, corps frais) tombe à 1 m
    worst, checked = 0.0, 0
    for _ in range(400):
        rival = _player(50.0 + rng.uniform(-6, 6), rng.uniform(-5, 5), rng.uniform(-5, 5), y=34.0 + rng.uniform(-6, 6), note=55)
        moving = _player(50.0, rng.uniform(-5, 5), rng.uniform(-5, 5))
        eq = _one(moving, rival, "référence 55")
        if rival.position.distance_to(moving.position) <= CONTACT_M or eq >= RADIUS_M:
            continue
        top, tau, _ = BODIES["référence 55"]
        swept = next(k * 0.002 for k in range(2000) if movement._gap_m(rival, moving.position + moving.velocity * (k * 0.002), k * 0.002) <= CONTACT_M)
        worst, checked = max(worst, abs(_time_from_rest(eq - CONTACT_M, top, tau) - swept)), checked + 1
    print(f"contre un balayage par l'écart du moteur (cible et adversaire en mouvement, élan de côté, {checked} cas) : au plus {worst:.4f} s "
          f"d'écart, dans les deux sens (attendu : moins de 0,02)")
    ok &= checked > 100 and worst < 0.02
    slow, fast = (equivalents(target, [_player(53.0, -3.0, note=n)])for n in (11, 99))
    print(f"Pace 11 contre 99, même place, même élan : référence {slow[0]:.3f} et {fast[0]:.3f} ; vraies capacités {slow[3]:.3f} et {fast[3]:.3f}")
    ok &= slow[0] == fast[0] and fast[3] > slow[3]
    print("VALIDATION", "RÉUSSIE" if ok else "EN ÉCHEC")
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("valider")
    p = sub.add_parser("jouer")
    p.add_argument("matchs", type=int)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--processus", type=int, default=18)
    p.add_argument("--minutes", type=float, default=90.0)
    p.add_argument("--sortie", required=True)
    p.add_argument("--empreintes", required=True)
    sub.add_parser("lire").add_argument("serie")
    args = parser.parse_args()
    if args.action == "valider":
        return validate()
    if args.action == "lire":
        read(args.serie)
        return 0
    t0 = time.time()
    with ProcessPoolExecutor(min(args.processus, args.matchs)) as pool:
        games = list(pool.map(play, [(i, args.minutes) for i in range(args.debut, args.debut + args.matchs)]))
    with gzip.open(args.sortie, "wb", compresslevel=5) as f:
        pickle.dump(games, f)
    with open(args.empreintes, encoding="utf-8") as f:
        known = {m["match"]: m["empreinte"] for m in json.load(f)}
    same = sum(known.get(g["match"]) == g["empreinte"] for g in games)
    print(f"{len(games)} matchs en {time.time() - t0:.0f} s ; empreintes identiques {same} sur {len(games)}")
    return 0 if same == len(games) else 1


if __name__ == "__main__":
    sys.exit(main())
