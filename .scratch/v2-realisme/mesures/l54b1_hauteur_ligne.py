r"""Hauteur de la dernière ligne selon la distance du ballon, moteur et réel (ticket v2-realisme/L54b1, lecture d'après série,
non déclarée). Médiane des défenseurs de métier, mêmes instants que `scripts/rapport_defensif.py`, par tranche de 5 m du ballon ;
au moteur, aussi la médiane de leurs places (`Bloc.reference`, défense placée, sans tirage) et la part des instants où la
moitié au moins d'entre eux perçoit une défense placée. Usage : .venv\Scripts\python.exe .scratch/v2-realisme/mesures/l54b1_hauteur_ligne.py 18"""

import json
import statistics
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")
import scripts.processus  # noqa: E402,F401
from scripts import rapport_defensif as rd  # noqa: E402

LIVE = []
_init, _instant = rd.EngineProbe.__init__, rd.Reader._instant


def _patched_init(self):
    _init(self)
    LIVE[:] = [self]


def _patched_instant(self, ball, defenders, others):
    _instant(self, ball, defenders, others)
    backs = [d for d in defenders if d.back]
    if len(backs) < 4 or not all(b.seen for b in backs) or ball[0] > 70:
        return
    row = [ball[0], statistics.median(b.depth for b in backs), None, None]
    if LIVE and LIVE[0].bloc is not None:
        probe, names = LIVE[0], {b.key for b in backs}
        mine = [p for p in probe.players if p.name in names]
        ball_pos = next(p.position for p in probe.players if p.name == probe.touches[-1][2])
        row[2] = statistics.median(abs(probe.bloc.reference(p, ball_pos, rd.DEFENSE_PLACEE, probe.now_s).x
                                       - rd.own_goal(p.team).x) for p in mine)
        row[3] = sum(probe.intent.get(p.name, (0, 0, 0, None))[3] == rd.DEFENSE_PLACEE for p in mine) >= len(mine) / 2
    self.__dict__.setdefault("rows", []).append(row)


def engine(i):
    rd.EngineProbe.__init__, rd.Reader._instant = _patched_init, _patched_instant
    out = rd.play(i)
    return LIVE[0].reader.rows, out["sommes"], out["histogrammes"]


def real(match_id):
    LIVE.clear()
    rows = []
    keep = rd.Reader.result
    rd.Reader._instant = _patched_instant
    rd.Reader.result = lambda self, half: rows.extend(self.rows) or keep(self, half)
    try:
        rd.skillcorner(match_id)
    finally:
        rd.Reader.result = keep
    return rows


def show(label, rows):
    bands = defaultdict(list)
    for r in rows:
        bands[int(r[0] // 5) * 5].append(r)
    print(label)
    for b in sorted(bands):
        if b < 10:
            continue
        rs = bands[b]
        text = f"  ballon à {b}-{b + 5} m : ligne {statistics.median(r[1] for r in rs):5.1f} m, ballon moins ligne " \
               f"{statistics.median(r[0] - r[1] for r in rs):5.1f} m, {len(rs)} instants"
        if rs[0][2] is not None:
            text += f" ; places {statistics.median(r[2] for r in rs):5.1f} m ; défense placée perçue {sum(r[3] for r in rs) / len(rs):.0%}"
            placed = [r for r in rs if r[3]]
            if placed:
                text += f", ligne alors {statistics.median(r[1] for r in placed):5.1f} m, places {statistics.median(r[2] for r in placed):5.1f} m"
        print(text)


if __name__ == "__main__":
    n = int(sys.argv[1])
    with ProcessPoolExecutor(18) as pool:
        played = list(pool.map(engine, range(n)))
        actual = [r for rows in pool.map(real, rd.sr.skillcorner_ids()) for r in rows]
    show(f"MOTEUR, {n} matchs", [r for rows, *_ in played for r in rows])
    show("RÉEL, SkillCorner, 20 matchs, ligne entière à l'image", actual)
    first = json.load(open(".scratch/v2-realisme/mesures/L54b1-moteur-100.json", encoding="utf-8"))["matchs"]
    same = sum(json.loads(json.dumps([s, h])) == [first[i]["sommes"], first[i]["histogrammes"]] for i, (_, s, h) in enumerate(played))
    print(f"seconde exécution : {same} matchs sur {n} aux relevés identiques à ceux de la série")
