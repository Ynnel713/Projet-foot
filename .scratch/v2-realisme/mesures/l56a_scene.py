"""Scène du L56a, avant toute série (critères A1 à A5 du ticket, écrits avant le code) et prévision de A8. À lancer depuis la racine du
moteur jugé, ancien ou nouveau ; les situations sont les photos de `l56_sonde.py`, relevées sur le moteur d'avant.

- A1 (`pied`) : tir au pied, 20 places x 200 tirs, défenseurs et écran compris : valeurs jugées et issues, une empreinte ; la même sur
  les deux moteurs.
- A2 : 20 photos réparties également parmi celles où le tir existe, 4 000 tirs chacune : chance jugée (`shooting.occasion_quality`, contres
  compris) contre part de buts.
- A3, A5 : tir de la tête forcé à chaque contact où il existe, 20 tirages : vitesse moyenne de vol jusqu'à la ligne, buts, cadrés, contrés.
- A4 : mêmes contacts, même hasard, Heading puis Finishing à 60 et à 85 : écart de cadrés et de buts, intervalle par situation. Un tir que
  le choc ne permet pas compte comme ni cadré ni but.
- A8 (`choix`) : le choix du geste rejoué 20 fois par contact (`match._header_choice`), part de tirs.
Les joueurs gardent leur vitesse pendant le vol, comme `scripts/shot_calibration._scene`. Le hasard est semé par (photo, tirage).

  python l56a_scene.py pied | scene PHOTOS.json | choix PHOTOS.json
Hors critères : L56_BALLON=1.8 multiplie la vitesse du ballon reçu ; L56_TIRS change le nombre de tirs de A2.
"""
import copy
import hashlib
import json
import math
import os
import random
import statistics
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l56_sonde  # noqa: E402
from scripts import porte  # noqa: E402
from v2engine import decision, freinage, match, shooting  # noqa: E402
from v2engine.ball_state import BallState  # noqa: E402
from v2engine.flux import seed_streams  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import PlayerState  # noqa: E402

DRAWS, LONG, PLACES, DT = 20, int(os.environ.get("L56_TIRS", 4000)), 20, match.TICK_SECONDS
ON_TARGET = ("but", shooting.HELD, shooting.PARRIED, shooting.TIPPED)
REAL_SPEED, REAL_GOALS = (8.1, 13.1), 0.097


def seed(*key) -> None:
    value = int(hashlib.sha256(repr(key).encode()).hexdigest()[:12], 16)
    random.seed(value)
    seed_streams(value)


def fly(ball, players, shots, now_s=0.0) -> str:
    """Le tir jusqu'à son issue ; les joueurs gardent leur vitesse."""
    for tick in range(1, 120):
        if ball.shot_flight is None:
            break
        for p in players:
            p.position = p.position + p.velocity * DT
        if match._step_ball(ball, DT, players, now_s + tick * DT, shots=shots) is not None:
            return "but"
    return shots[0].outcome


def twin(photo, player):
    return decision.header_twin(player, photo["cou"], photo["ballon"], photo["z"]) if hasattr(shooting, "shot_launch") else \
        decision.header_twin(player, photo["cou"])


def cast(photo, name=None, note=None):
    players = copy.deepcopy(photo["joueurs"])
    me = next(p for p in players if p.name == photo["joueur"])
    if name:
        me.attributes = {**(me.attributes or {}), name: note}
    return players, me


def possible(photo, me) -> bool:
    return not hasattr(shooting, "shot_launch") or shooting.shot_launch(twin(photo, me), match._OPPONENT_GOAL[me.team]) is not None


def headed(photo, key, name=None, note=None):
    """(issue, vitesse moyenne de vol jusqu'à la ligne) d'un tir forcé ; `None` si le choc ne le permet pas."""
    players, me = cast(photo, name, note)
    if not possible(photo, me):
        return None
    seed(*key)
    ball, shots = BallState(position=me.position, velocity=photo["ballon"], down_until_s=dict(photo["au sol"])), []
    match._head(ball, me, decision.Action("shot", 1.0), players, photo["s"], None, shots, None, "centre", photo["z"], photo["cou"])
    speed = ball.velocity.length()
    pace = None
    if ball.shot_flight is not None and abs(ball.velocity.x) > 1e-9:
        away = (match._OPPONENT_GOAL[me.team].x - me.position.x) / ball.velocity.x * speed
        time = freinage.stepped_travel_time_s(away, speed, DT, airborne=True) if away > 0.0 else None
        pace = away / time if time else None
    return fly(ball, players, shots, photo["s"]), pace


def one(args) -> dict:
    rank, photo = args
    players, me = cast(photo)
    goal = match._OPPONENT_GOAL[me.team]
    row = {"distance": me.position.distance_to(goal), "possible": possible(photo, me)}
    shots = [headed(photo, (rank, k)) for k in range(DRAWS)] if row["possible"] else []
    row["issues"], row["vitesses"] = [s[0] for s in shots], [s[1] for s in shots if s[1]]
    for name in ("Heading", "Finishing"):
        for note in (60, 85):
            found = [headed(photo, (rank, k), name, note) for k in range(DRAWS)]
            row[f"{name} {note}"] = [sum(f is not None and f[0] in kind for f in found) / DRAWS for kind in (ON_TARGET, ("but",))]
    return row


def many(args) -> tuple:
    rank, photo, first, count = args
    return rank, sum(headed(photo, ("A2", rank, k))[0] == "but" for k in range(first, first + count))


def judged(photo) -> float:
    players, me = cast(photo)
    goal = match._OPPONENT_GOAL[me.team]
    keeper = match._goalkeeper("away" if me.team == "home" else "home", players)
    return shooting.occasion_quality(twin(photo, me), goal, match.gardien.on_the_ground(keeper, photo["au sol"], photo["s"]),
                                     [p for p in players if p.team != me.team],
                                     [p for p in players if p.team == me.team and p.name != me.name])


def choose(args) -> tuple:
    rank, photo = args

    class Seen:
        def perceived_opponents(self, *_):
            return photo["vus"]
    shots = 0
    for k in range(DRAWS):
        players, me = cast(photo)
        seed("choix", rank, k)
        action = match._header_choice(me, players, photo["s"], {me.team: photo["mode"]}, Seen() if photo["vus"] is not None else None,
                                      photo["ballon"], cushion=photo["amorti"], down_until_s=photo["au sol"], neck=photo["cou"],
                                      z_contact=photo["z"])
        shots += action is not None and action.kind == "shot"
    return photo["match"], shots / DRAWS, photo["geste"] == "shot"


def foot() -> None:
    def make(name, team, poste, at, velocity=Vec2(0.0, 0.0), **notes):
        return PlayerState(name=name, team=team, poste=poste, position=at, velocity=velocity, pace=60, acceleration=60, stamina=60,
                           home_target=at, attributes=notes)
    rng, lines, goal = random.Random(56), [], match._OPPONENT_GOAL["home"]
    for place in range(PLACES):
        at = Vec2(goal.x - rng.uniform(1.0, 28.0), goal.y + rng.uniform(-14.0, 14.0))
        spots = [Vec2(at.x + rng.uniform(0.3, 1.0) * (goal.x - at.x) * 0.9, at.y + rng.uniform(-3.0, 3.0)) for _ in range(4)]
        keeper_at = goal + (at - goal).normalized() * rng.uniform(0.5, 6.0)
        for k in range(200):
            me = make("B", "home", "BU", at, Finishing=40 + place * 2, **{"Long Shots": 50 + place})
            field = [make(f"P{i}", "away" if i < 3 else "home", "DC", p, Vec2(rng.uniform(-3, 3), rng.uniform(-3, 3))) for i, p in enumerate(spots)]
            keeper = make("K", "away", "GK", keeper_at, Vec2(rng.uniform(-1, 1), rng.uniform(-1, 1)), Reflexes=70)
            players, shots = [me, keeper, *field], []
            seed(place, k)
            ball = BallState(position=at, velocity=Vec2(0.0, 0.0), holder="B")
            ended = match._execute(ball, me, decision.Action("shot", 1.0), players, [p for p in players if p.team == "away"], goal, keeper,
                                   0.0, False, None, shots, lost=False, memory=None)
            lines.append(repr((ended, ball.velocity, ball.vz, fly(ball, players, shots) if ball.shot_flight else shots[0].outcome, shots[0], ball.position,
                               ball.velocity)))
    outcomes = [line for line in lines if "'but'" in line]
    print(f"A1 : {len(lines)} tirs au pied, {len(outcomes)} buts, empreinte {hashlib.sha256(''.join(lines).encode()).hexdigest()[:16]}, "
          f"moteur {porte.engine_fingerprint('.')[:16]}")


def spread(values, matches) -> str:
    """Moyenne par situation, intervalle par match (2 000 rééchantillonnages des matchs entiers)."""
    by = {}
    for value, m in zip(values, matches):
        by.setdefault(m, []).append(value)
    groups, rng, means = list(by.values()), random.Random(56), []
    for _ in range(2000):
        drawn = [v for g in rng.choices(groups, k=len(groups)) for v in g]
        means.append(statistics.mean(drawn))
    means.sort()
    return f"{100 * statistics.mean(values):+.2f} points [{100 * means[50]:+.2f} ; {100 * means[1949]:+.2f}]"


def scene(found: list[dict], pool) -> None:
    rows = list(pool.map(one, enumerate(found), chunksize=4))
    kept = [k for k, r in enumerate(rows) if r["possible"]]
    print(f"{len(found)} contacts à 16 m ou moins ; tir possible sur {len(kept)} ({len(kept) / len(found):.0%})")
    picked = [kept[int((k + 0.5) * len(kept) / PLACES)] for k in range(PLACES)] if len(kept) >= PLACES else kept
    goals = {k: 0 for k in picked}
    for k, count in pool.map(many, [(k, found[k], first, LONG // 20) for k in picked for first in range(0, LONG, LONG // 20)]):
        goals[k] += count
    gaps = []
    for k in picked:
        value, got = judged(found[k]), goals[k] / LONG
        gaps.append(abs(value - got))
        print(f"  A2, contact {k:4d} à {rows[k]['distance']:4.1f} m : jugé {100 * value:5.1f} %, joué {100 * got:5.1f} %")
    print(f"A2 : écart moyen {100 * statistics.mean(gaps):.2f} points (2 au plus), plus grand {100 * max(gaps):.2f} (5 au plus)  => "
          f"{'TENU' if statistics.mean(gaps) <= 0.02 and max(gaps) <= 0.05 else 'MANQUÉ'}")
    speeds = sorted(v for r in rows for v in r["vitesses"])
    middle = statistics.median(speeds)
    print(f"A3 : vitesse moyenne de vol, médiane {middle:.1f} m/s, quartiles {speeds[len(speeds) // 4]:.1f} et {speeds[3 * len(speeds) // 4]:.1f} "
          f"(médiane entre 8,1 et 13,1)  => {'TENU' if REAL_SPEED[0] <= middle <= REAL_SPEED[1] else 'MANQUÉ'}")
    for name in ("Heading", "Finishing"):
        for j, kind in enumerate(("cadrés", "buts")):
            print(f"A4 : {name} 60 à 85, {kind} : {spread([r[f'{name} 85'][j] - r[f'{name} 60'][j] for r in rows], [p['match'] for p in found])}")
    issues = [i for r in rows for i in r["issues"]]
    share = lambda kinds, among=issues: sum(i in kinds for i in among) / len(among)  # noqa: E731
    print(f"A5 : buts {share(('but',)):.1%} des tirs forcés (entre 4,9 et 19,4)  => "
          f"{'TENU' if REAL_GOALS / 2 <= share(('but',)) <= 2 * REAL_GOALS else 'MANQUÉ'} ; cadrés {share(ON_TARGET):.1%} (réel 31,3), contrés "
          f"{share(('contré',)):.1%} (réel 10,2), au-dessus {share((shooting.OVER,)):.1%}, à côté {share((shooting.WIDE,)):.1%}")
    for low, high in ((0, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 16.01)):
        band = [r for r in rows if r["possible"] and low <= r["distance"] < high]
        every = sum(low <= r["distance"] < high for r in rows)
        if band:
            print(f"     {low}-{high:.0f} m : {len(band)} situations sur {every}, buts {share(('but',), [i for r in band for i in r['issues']]):.1%}, "
                  f"vitesse {statistics.median([v for r in band for v in r['vitesses']] or [0]):.1f} m/s")


def main() -> None:
    if sys.argv[1] == "pied":
        return foot()
    with open(sys.argv[2], encoding="utf-8") as f:
        rows = json.load(f)
    found = [p | {"match": r["graine"]} for r in rows for p in l56_sonde.photos(r)]
    factor = float(os.environ.get("L56_BALLON", "1"))  # calcul d'essai : vitesse du ballon reçu multipliée
    for p in found:
        p["ballon"] = p["ballon"] * factor
    print(f"moteur {porte.engine_fingerprint('.')[:16]} ; photos : {len(rows)} matchs, moteur {rows[0]['moteur'][:16]}"
          + (f" ; ballon reçu multiplié par {factor}" if factor != 1.0 else ""))
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        if sys.argv[1] == "scene":
            return scene(found, pool)
        got = list(pool.map(choose, enumerate(found), chunksize=4))
    print(f"A8 : tirs de la tête par match, choix rejoués {sum(g[1] for g in got) / len(rows):.3f} ; joués par le moteur des photos "
          f"{sum(g[2] for g in got) / len(rows):.3f}")
    by = {r["graine"]: 0.0 for r in rows}
    for seed_, value, _ in got:
        by[seed_] += value
    print("par match :", json.dumps(by))


if __name__ == "__main__":
    main()
