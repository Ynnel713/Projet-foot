"""Lecture ajoutée après le verdict du `L27c`, sans vote : autour des mêmes passes vers l'avant, le ballon avance-t-il plus chez nous qu'au réel, et par quoi (vol,
porteur) ? Avance du ballon depuis le départ, vers le but adverse ; durée entre la prise du ballon par le passeur et sa passe, et son avance pendant ce temps.

  python l27c_ballon.py DEBUT N   (nos matchs) puis 20 vrais matchs ; moyennes, intervalles par matchs entiers"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_montee_partenaires as mp
from scripts import sonde_passe_et_va as g
from scripts import suivi_reel as sr

NOMS = ("- 2 s", "réception", "+ 2 s", "+ 4 s", "gain de la passe", "porteur : durée avant la passe (s)", "porteur : avance avant la passe", "receveur : avance dans la seconde du contrôle",
        "de - 2 s à + 2 s : ballon", "de - 2 s à + 2 s : partenaires")
AVANCE = [mp.N["+ 2 s"], mp.N["- 2 s"]]


class Ballon(mp.RiseProbe):
    def __init__(self, seed):
        super().__init__(seed)
        self.ball, self.lines, self.took, self.owner = {}, [], {}, None

    def __call__(self, now_s, players, ball, scoring_team):
        k = round(now_s * 10)
        self.ball[k] = ball.position.x
        if ball.holder is not None and ball.holder != self.owner:
            self.took[ball.holder] = k
        self.owner = ball.holder or self.owner
        super().__call__(now_s, players, ball, scoring_team)
        for one in self.follow:
            one.setdefault("pris", self.took.get(one["passeur"]))  # lue au départ : il peut reprendre le ballon ensuite

    def close(self, one):
        rows = len(self.table)
        super().close(one)
        if len(self.table) == rows:
            return
        s, r = round(one["départ"] * 10), round(one["reçu"] * 10)
        way, x0 = g.way(one["équipe"]), self.frames[s][one["passeur"]].x
        dead = None if one["mort"] is None else round(one["mort"] * 10)
        self.lines.append(ligne(lambda k: self.ball.get(k) if dead is None or k < dead else None, way, x0, s, r, one["pris"],
                                lambda k: self.frames.get(k, {}).get(one["receveur"]), self.table[-1]))


def ligne(ball, way, x0, s, r, took, receiver, row):
    rise = lambda k: np.nan if ball(k) is None else way * (ball(k) - x0)
    here, then = receiver(r), receiver(r + 10)
    held = (np.nan, np.nan) if took is None or not 0 <= s - took <= 100 or ball(took) is None else ((s - took) / 10.0, way * (x0 - ball(took)))
    return [rise(s - 20), rise(r), rise(s + 20), rise(s + 40), rise(r), *held, np.nan if here is None or then is None else way * (then.x - here.x),
            rise(s + 20) - rise(s - 20), row[AVANCE[0]] - row[AVANCE[1]] if np.isfinite(rise(s + 20) - rise(s - 20)) else np.nan]


def nous(i):
    probe = Ballon(i)
    se.play(i, 90.0, collector=probe)
    return np.array(probe.lines, float).reshape(-1, len(NOMS))


def vrai(match_id):
    events = se.possessions(match_id)
    frames = {f.number: (f.ball, {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}) for f in sr.read_skillcorner(match_id)}
    out = []
    for start, passer, who, k in cp.aimed_passes(events, se.ball_heights(match_id)):
        if k is None or se.after_stoppage(events[k - 1]):
            continue
        dead, _ = g.dead_and_back(events, k, passer, start)
        dead_s, caught = None if dead is None else (dead - start) / 10.0, int(events[k]["frame_start"])
        row = mp.reading(passer, who, lambda j: frames.get(start + j, (None, None))[1], (caught - start) / 10.0, dead_s, True)
        if row is None:
            continue
        me = frames[start][1][passer]
        ball = lambda n: None if n not in frames or frames[n][0] is None or (dead is not None and n >= dead) else frames[n][0][0]
        out.append(ligne(ball, g.way(me.team), me.x, start, caught, int(events[k - 1]["frame_start"]), lambda n: frames.get(n, (None, {}))[1].get(who), row))
    return np.array(out, float).reshape(-1, len(NOMS))


def lu(games, column):
    s = np.array([(np.nansum(t[:, column]), np.isfinite(t[:, column]).sum()) for t in games])
    d = np.vstack([np.ones(len(s)), cp.resampled(len(s), 5)]) @ s
    return cp.shown(se.interval(d[:, 0] / d[:, 1]))


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        ours, real = list(pool.map(nous, range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])))), list(pool.map(vrai, sr.skillcorner_ids()))
    print(f"{len(ours)} de nos matchs ({sum(map(len, ours))} passes), {len(real)} vrais ({sum(map(len, real))}) ; sans repesage, sans vote : moteur | réel")
    for c, name in enumerate(NOMS):
        print(f"  {name:48s} {lu(ours, c)} | {lu(real, c)} ; passes lues {sum(np.isfinite(t[:, c]).sum() for t in ours)} | {sum(np.isfinite(t[:, c]).sum() for t in real)}")
    both = []
    for games in (ours, real):
        s = np.array([(np.nansum(t[:, -1]), np.nansum(np.where(np.isfinite(t[:, -1]), t[:, -2], np.nan))) for t in games])
        d = np.vstack([np.ones(len(s)), cp.resampled(len(s), 5)]) @ s
        both.append(cp.shown(se.interval(d[:, 0] / d[:, 1])))
    print(f"  {'partenaires : mètres par mètre de ballon':48s} {both[0]} | {both[1]}")
