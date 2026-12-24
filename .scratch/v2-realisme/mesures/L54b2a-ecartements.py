r"""Écart en largeur entre deux défenseurs voisins, par paire de postes, au réel (SkillCorner) et dans les places du moteur
(ticket v2-realisme/L54b2a, descriptif, ajouté après la série : ne décide rien). Réel : mêmes instants que la sonde (0,5 s, ballon tenu, à 25-40 m du but,
défenseurs tous vus) ; « axe » : ballon à 10 m ou moins de l'axe. Moteur : places du bloc au premier pas, ballon à 30 m, dans l'axe ; joueurs : graines 0 à 17, 45 min, mêmes instants que la sonde.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54b2a-ecartements.py"""
import os
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
import scripts.processus  # noqa: E402, F401
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import rapport_defensif as rd  # noqa: E402
from scripts import sonde_derniere_ligne as sl  # noqa: E402
from scripts import suivi_reel as sr  # noqa: E402
from scripts.sonde_alignement_ligne import BACKS  # noqa: E402
from v2engine import bloc as B  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.situation import DEFENSE_PLACEE  # noqa: E402


def pairs(line, cells, where):
    """`line` : (y, central ?) ; écarts par paire, selon le nombre de centraux."""
    line = sorted(line)
    kind = f"{sum(c for _, c in line)} centraux"
    for (a, ca), (b, cb) in zip(line, line[1:]):
        cell = cells[(where, kind, "central-central" if ca and cb else "central-latéral" if ca or cb else "latéral-latéral")]
        cell[0] += 1
        cell[1] += b - a
    cell = cells[(where, kind, f"largeur des {len(line)} défenseurs")]
    cell[0] += 1
    cell[1] += line[-1][0] - line[0][0]


def real(match_id):
    pitch, cells, following, period = sr.skillcorner_match(match_id), defaultdict(lambda: [0, 0.0]), 0.0, None
    for f in sr.read_skillcorner(match_id):
        if f.period != period:
            period, following = f.period, 0.0
        holder = next((p for p in f.players if p.id == f.holder), None) if f.holder else None
        if holder is None or holder.role == "GK" or f.ball is None or f.phase in (None, "set_play") or f.time_s < following:
            continue
        following = f.time_s + 0.5
        team = rd._other(holder.team)
        depth = f.ball[0] if team == sr.HOME else pitch.length_m - f.ball[0]
        backs = [p for p in f.players if p.team == team and p.role in rd.REAL_BACKS]
        if not 25.0 <= depth < 40.0 or len(backs) < 4 or not all(p.detected for p in backs):
            continue
        line = [(p.y, "CB" in p.role) for p in backs]
        pairs(line, cells, "réel, tout")
        if abs(f.ball[1] - pitch.width_m / 2.0) <= 10.0:
            pairs(line, cells, "réel, axe")
    return dict(cells)


class Stop(Exception):
    pass


def places():
    cells, clubs, update = defaultdict(lambda: [0, 0.0]), load_clubs(CLUBS_PATH, "Ligue 1"), B.Bloc.update

    def first(self, players, *args, **kwargs):
        update(self, players, *args, **kwargs)
        for team, x in (("home", 30.0), ("away", 75.0)):
            pairs([(self.reference(p, Vec2(x, 34.0), DEFENSE_PLACEE, 0.0).y, p.poste == "DC") for p in players
                   if p.team == team and p.poste in BACKS], cells, "places du moteur, axe")
        raise Stop
    B.Bloc.update = first
    try:
        for i in range(0, len(clubs) - 1, 2):
            random.seed(1)
            try:
                match.simulate_match(clubs[i], clubs[i + 1], duration_minutes=1.0)
            except Stop:
                pass
    finally:
        B.Bloc.update = update
    return cells


def played(i):
    cells, split = defaultdict(lambda: [0, 0.0]), sl.LineProbe.split

    def seen(self, team, names):
        if 25.0 <= abs(self.ball_position.x - rd.own_goal(team).x) < 40.0:
            line = [(p.position.y, p.poste == "DC") for p in self.players if p.name in names]
            pairs(line, cells, "joueurs du moteur, tout")
            if abs(self.ball_position.y - 34.0) <= 10.0:
                pairs(line, cells, "joueurs du moteur, axe")
        return split(self, team, names)
    sl.LineProbe.split = seen
    try:
        sl.play(i, 45.0)
    finally:
        sl.LineProbe.split = split
    return dict(cells)


if __name__ == "__main__":
    total = defaultdict(lambda: [0, 0.0])
    with ProcessPoolExecutor(18) as pool:
        for cells in [places(), *pool.map(real, sr.skillcorner_ids()), *pool.map(played, range(18))]:
            for k, (n, x) in cells.items():
                total[k][0] += n
                total[k][1] += x
    for k, (n, x) in sorted(total.items()):
        print(f"{' | '.join(k)} : {x / n:.1f} m ({n})")
