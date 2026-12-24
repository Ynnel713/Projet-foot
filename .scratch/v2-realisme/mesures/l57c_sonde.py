"""Sonde du ticket v2-realisme/L57c : seconds ballons, têtes sans descente possible, ballons laissés descendre ; mesure seule.

Prolonge `l57b_sonde.py` (mêmes définitions). Lecture seule, aucun tirage : fonctions pures appelées sur des copies.
S (second ballon) : à la résolution du duel aérien (t0), photo des joueurs de champ ; trajectoire du ballon pas à pas ;
  au premier toucher d'un autre joueur (t1, P = place de ce joueur), chaque joueur pouvait-il avoir P à son rayon de
  contact, délai de réaction compris ? `a` : à t1 - 0,1 s, t1, t1 + 0,1 s ; `traj` : en un point jouable de la
  trajectoire (ballon sous son plafond) avant t1 ; `nul` : sans délai, à t1 + 0,1 s, au rayon que le toucheur avait.
T (tête sans descente possible) : tête d'un joueur seul dont `_chest_instant` ne rend rien ; premier toucher suivant.
L (laissé descendre) : au choix, instant de la poitrine et premier instant où un adversaire peut jouer (`_opponent_instant`).

  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l57c_sonde.py 100 --processus 18 --json F
Lecture : `l57c_lecture.py F`. Sans sonde : `l57_sans_sonde.py F`.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor

import l57_sonde as s  # en premier : pose les chemins et importe scripts.processus
import l57b_sonde as b57
from v2engine import portee
from v2engine.anticipation import reaction_delay_s
from v2engine.movement import time_to_reach_s

match = s.match
RADIUS = match.CONTROL_RADIUS_M
NAMES = b57.NAMES + ("_chest_instant",)


def reaches(p, point, available, delay, radius=RADIUS):
    """`p` (photo à t0) a-t-il `point` à `radius` en `available` s, élan gardé pendant `delay` puis course droite ?"""
    if available <= delay:  # il n'a pas encore réagi : seul son élan compte
        return (p.position + p.velocity * max(available, 0.0)).distance_to(point) <= radius
    away = p.position + p.velocity * delay - point
    return away.length() <= radius or \
        time_to_reach_s(p, point + away.normalized() * radius, delay) <= available + 1e-9


class Probe(b57.Probe):
    def __init__(self):
        super().__init__()
        self.lone, self.chest, self.pending = [], None, None

    def step(self, real):
        inner = super().step(real)

        def wrapped(ball, dt, players, now_s=0.0, *a, **k):
            follow = [r for r in self.open if r["_k"] == "S"]
            self.chest = self.pending = None
            before, self.reach = len(self.second), {p.name: match._reach_radius(p, ball) for p in players}
            out = inner(ball, dt, players, now_s, *a, **k)
            for r in follow + self.second[before:]:
                if r["fin"] is None or r["fin"]["q"] != "arrêt":
                    r["_path"].append((now_s - r["_t"], ball.position, ball.z))
                chasers = ball.chasers.values()
                r["_chasse"].update(chasers)
                if r["fin"] is not None:
                    self.close(r, ball, players)
            return out
        return wrapped

    def close(self, r, ball, players):
        r["qui"] = ball.last_toucher if r["fin"]["q"] in ("lui", "nous", "eux") else None
        now = {p.name: p for p in players}
        if r["qui"] is None:
            return
        point, t1 = now[r["qui"]].position, r["fin"]["dt"]
        r["P"], r["gardien"] = s.own(point, r["_team"]), now[r["qui"]].poste == "GK"
        for p in r["_photo"]:
            if p.poste == "GK" or p.name == r["_n"] or p.name not in now:
                continue
            delay, ceiling = reaction_delay_s(p), portee.player_ceiling_m(p)
            at = [reaches(p, point, t1 + d, delay) for d in (-0.1, 0.0, 0.1)]
            r["joueurs"].append({
                "gagnant": p.team == r["_team"], "perdant_duel": p.name == r["_loser"], "a": at,
                "traj": at[1] or any(reaches(p, pos, t, delay) for t, pos, z in r["_path"][:-1] if t > 0.0 and z <= ceiling),
                "nul": reaches(p, point, t1 + 0.1, 0.0, max(RADIUS, self.reach.get(p.name, RADIUS))),
                "d0": round(p.position.distance_to(point), 2), "d1": round(now[p.name].position.distance_to(point), 2),
                "delai": round(delay, 2), "chasse": p.name in r["_chasse"], "touche": p.name == r["qui"]})

    def duel(self, real):
        real = super().duel(real)

        def wrapped(a, c, *args, **k):
            photo = copy.deepcopy(self.players)
            out = real(a, c, *args, **k)
            self.second[-1].update({"geste": "contrôle", "cible": None, "joueurs": [], "_photo": photo, "_path": [],
                                    "_chasse": set(), "_loser": out.loser.name})
            return out
        return wrapped

    def chest_at(self, real):
        def wrapped(player, ball, start, end, dt, z0, vz0, contact_s):
            out = real(player, ball, start, end, dt, z0, vz0, contact_s)
            foe = match._opponent_instant(player, ball, self.players, start, end, dt, z0, vz0, self.now)
            self.chest = {"n": player.name, "poitrine": out, "contact": contact_s, "eux": None if math.isinf(foe) else foe}
            return out
        return wrapped

    def choice(self, real):
        real = super().choice(real)

        def wrapped(player, players, now_s, modes, memory, v, *a, **k):
            chest, self.chest, n = self.chest, None, len(self.drops)
            alone = chest is not None and chest["n"] == player.name
            mine = {"notre": self.ball.last_pass_team == player.team, "receveur": self.ball.receiver == player.name}
            out = real(player, players, now_s, modes, memory, v, *a, **k)
            if out is None and self.duel_t == now_s and self.second and self.second[-1]["_n"] == player.name:
                self.second[-1]["geste"] = "aucun"
            if len(self.drops) > n and alone:
                self.drops[-1].update({"s_poitrine": chest["poitrine"], "s_eux": chest["eux"], "s_contact": chest["contact"]})
            self.pending = {**mine, "eux_s": chest["eux"], "contact": chest["contact"]} \
                if alone and out is not None and chest["poitrine"] is None else None
            return out
        return wrapped

    def head(self, real):
        real = super().head(real)

        def wrapped(ball, player, action, *a, **k):
            lone, self.pending = self.pending, None
            out = real(ball, player, action, *a, **k)
            target = action.target.name if action.kind == "pass" and action.target is not None else None
            if self.duel_t == self.now and self.second and self.second[-1]["_n"] == player.name:
                self.second[-1].update({"geste": action.kind, "cible": target})
            if lone is not None:
                x, y = s.own(player.position, player.team)
                self.lone.append(self.track({**lone, "geste": action.kind, "x": round(x, 2), "y": round(y, 2)},
                                            "T", player.name, player.team))
            return out
        return wrapped


def play(i):
    clubs = s.load_clubs(s.CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = {n: getattr(match, n) for n in NAMES}
    for n, f in zip(NAMES, (probe.step, probe.launch, probe.duel, probe.choice, probe.instant, probe.act, probe.head,
                            probe.chest_at)):
        setattr(match, n, f(real[n]))
    try:
        random.seed(s.AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        for n, f in real.items():
            setattr(match, n, f)

    def clean(rows):
        return [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows if r["fin"] is not None]
    return {"match": i, "empreinte": s.fingerprint(trace), "second": clean(probe.second), "lone": clean(probe.lone),
            "drops": clean(probe.drops), "clear": clean(probe.clear), "duels": len(trace.aerial_duels),
            "buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("matchs", type=int, nargs="?", default=2)
    ap.add_argument("--debut", type=int, default=0)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json", required=True)
    o = ap.parse_args()
    t0 = time.time()
    with ProcessPoolExecutor(min(o.processus, o.matchs)) as pool:
        ms = list(pool.map(play, range(o.debut, o.debut + o.matchs)))
    print(f"durée : {(time.time() - t0) / 60:.1f} min ; moteur {match.__file__} ; {len(ms)} matchs ; duels tracés "
          f"{sum(m['duels'] for m in ms)}, relevés {sum(len(m['second']) for m in ms)} ; têtes sans descente possible "
          f"{sum(len(m['lone']) for m in ms)} ; laissés descendre {sum(len(m['drops']) for m in ms)} ; buts "
          f"{sum(m['buts'] for m in ms) / len(ms):.2f}")
    with open(o.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": ms}, f, ensure_ascii=False)
