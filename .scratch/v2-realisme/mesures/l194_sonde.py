r"""L194 (diagnostic de D-77, mesure seule) : chaque possession individuelle, de la réception à sa fin.

Sonde du `L193` (mêmes enveloppes, aucun tirage) et suivi du porteur à chaque pas (observateur du match). Réception :
premier pas où il est porteur. Fin par une passe, un tir ou un dégagement : places à l'exécution du geste, avant l'appel
réel ; sinon dernier pas où il était porteur (ballon perdu, faute, arrêt). `trace` : distance de l'adversaire le plus
proche, un relevé par pas de 0,1 s depuis la réception. Un porteur qui
rejoint sa propre touche longue, sans contact d'un autre ni arrêt entre-temps, garde la même possession (`fusion`).

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l194_sonde.py 100 --processus 18 --json <f.json>"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l193_sonde as S  # noqa: E402  (importe scripts.processus en premier)

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402


def places(holder, players):
    """Place du porteur, places de tous les adversaires dans l'ordre des joueurs, distance du plus proche."""
    opp = [[round(p.position.x, 2), round(p.position.y, 2)] for p in players if p.team != holder.team]
    h = [round(holder.position.x, 2), round(holder.position.y, 2)]
    return h, opp, round(min(p.position.distance_to(holder.position) for p in players if p.team != holder.team), 2)


class Probe(S.Probe):
    last = None

    def __init__(self):
        super().__init__()
        self.eps, self.ep, self.who, self.t0 = [], None, None, 0.0
        self.lost, self.gap, self.cpa = None, [], False  # porteur qui vient de perdre sa touche, relevés sans ballon
        Probe.last = self

    def end(self, how, now_s, at=None):
        ep = self.ep
        if ep is None:
            return
        ep["fin"] = how
        if at is not None:
            ep["T"], ep["h1"], ep["o1"] = round(now_s - self.t0, 2), at[0], at[1]
        else:
            ep["T"], ep["h1"], ep["o1"] = round((len(ep["trace"]) - 1) * 0.1, 2), *self.seen
        self.eps.append(ep)
        self.lost, self.gap = (self.who, self.t0) if how == "perte" else None, []
        self.ep = self.who = None

    def execute(self, real):
        inner = super().execute(real)

        def wrapped(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, *args, **kwargs):
            at, n = places(holder, players), len(self.rows)
            mine = self.ep is not None and self.who == holder.name
            lost = kwargs.get("lost", args[2] if len(args) > 2 else False)
            out = inner(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, *args, **kwargs)
            if mine and ball.holder is None:
                row = self.rows[-1] if len(self.rows) > n else None
                if row is not None:
                    self.ep.update({"une_touche": row["une_touche"], "mains": row["mains"], "gk": row["gk"]})
                self.end("passe au sol" if row is not None else "perte" if lost else action.kind, now_s, at)
            return out
        return wrapped

    def control(self, real):
        inner = super().control(real)

        def wrapped(player, *args, **kwargs):
            if self.lost is not None and player.name != self.lost[0]:
                self.lost = None
            return inner(player, *args, **kwargs)
        return wrapped

    def play_restart(self, real):
        inner = super().play_restart(real)

        def wrapped(*args, **kwargs):
            self.cpa = True
            return inner(*args, **kwargs)
        return wrapped

    def observe(self, now_s, players, ball, scoring_team):
        cpa, self.cpa = self.cpa, False
        super().observe(now_s, players, ball, scoring_team)
        if self.ep is not None and (ball.holder != self.who or ball.restart is not None):
            self.end("arrêt" if ball.restart is not None else "perte", now_s)
        if ball.restart is not None or (self.lost is not None and ball.last_toucher != self.lost[0]):
            self.lost = None
        if ball.holder is None or ball.restart is not None:
            if self.lost is not None:
                self.gap.append(places(next(p for p in players if p.name == self.lost[0]), players)[2])
            return
        holder = next(p for p in players if p.name == ball.holder)
        h, opp, near = places(holder, players)
        if self.ep is None and self.lost is not None and self.lost[0] == holder.name:
            self.ep, (self.who, self.t0) = self.eps.pop(), self.lost
            self.ep["trace"] += self.gap
            self.ep["fusion"] = True
        elif self.ep is None:
            self.who, self.t0 = holder.name, now_s
            self.ep = {"h0": h, "o0": opp, "gk": holder.poste == "GK", "mains": bool(holder.in_hands), "trace": [],
                       "une_touche": False, "nom": holder.name, "t0": round(now_s, 1), "réception_s": 0.0, "fusion": False,
                       "cpa": cpa or ball.box_restart_taker == holder.name, "poste": holder.poste,
                       "x": round(h[0] if holder.team == "home" else 105.0 - h[0], 1),
                       "origine": ball.came_from[1] if ball.came_from and ball.came_from[0] == holder.name
                       and ball.came_from[2].distance_to(holder.position) < 1.5 else "autre"}
        self.lost = None
        self.ep["trace"].append(near)
        self.ep["réception_s"] = round(self.ep["réception_s"] + 0.1 * bool(ball.receiving), 1)
        self.seen = (h, opp)


def play(i):
    S.Probe = Probe
    res = S.play(i)
    n = sum(not p["mains"] for p in res["passes"])
    return {"match": i, "empreinte": res["empreinte"], "n193": n, "possessions": Probe.last.eps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("matchs", type=int)
    ap.add_argument("--debut", type=int, default=0)
    ap.add_argument("--processus", type=int, default=1)
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    t0 = time.time()
    with ProcessPoolExecutor(min(a.processus, a.matchs)) as pool:
        res = list(pool.map(play, range(a.debut, a.debut + a.matchs)))
    ref = {}
    with open(os.path.join(HERE, "L192-empreintes.log"), encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if len(p) == 3 and p[0].isdigit():
                ref[int(p[0])] = p[1]
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False)
    sol = sum(e["fin"] == "passe au sol" and not e["mains"] for r in res for e in r["possessions"])
    print(f"{a.matchs} matchs en {time.time() - t0:.0f} s ; empreintes du L191 identiques "
          f"{sum(ref.get(r['match']) == r['empreinte'] for r in res)} sur {sum(r['match'] in ref for r in res)} ; "
          f"possessions {sum(len(r['possessions']) for r in res)}, dont passes au sol {sol}, sur "
          f"{sum(r['n193'] for r in res)} passes de la sonde du L193")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
