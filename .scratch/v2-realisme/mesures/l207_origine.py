"""Origine des face-à-face (ticket v2-realisme/L207, diagnostic) : une ligne par épisode (`gardien.face_to_face`, même définition que la batterie), relevée à
son premier instant. Lecture seule, moteur inchangé. Importé comme sonde `origine` par `l106_releves.py`.

`passe` : ballon pris par le camp du dernier porteur (reprises après un duel ou un contre comprises) ; `autre` : surtout après un arrêt de jeu.

  python .scratch/v2-realisme/mesures/l207_origine.py lire BASE CANDIDAT BANC-BASE BANC-CANDIDAT EMPREINTES-BASE EMPREINTES-CANDIDAT N   (plusieurs fichiers par
      place, séparés par une virgule)"""
import json
import math
import random
import sys

import numpy as np

COLONNES = ("s", "but_m", "gardien_m", "depuis_s", "origine", "dos", "dribble", "avant", "devant", "couloir", "ecart_devant_m", "travers_m", "ecart_m", "duree_s", "fin_but_m", "tir", "passeur_m", "ligne_m")
COULOIR_M = 5.0  # défenseur « entre lui et le but » : plus près du but, à 5 m ou moins de la droite porteur-but
DRIBBLE_S = 3.0


def situation(holder, defenders, goal):
    """(défenseurs plus près du but, dont dans le couloir, écart du plus proche du couloir, son écart à la droite porteur-but, écart du plus proche de tous)."""
    way, reach = goal - holder.position, holder.position.distance_to(goal)
    ahead, corridor = 0, []
    for d in defenders:
        off = d.position - holder.position
        ahead += abs(goal.x - d.position.x) < abs(goal.x - holder.position.x)
        along, side = (off.x * way.x + off.y * way.y) / reach, abs(off.x * way.y - off.y * way.x) / reach
        if 0.0 < along < reach and side <= COULOIR_M:
            corridor.append((off.length(), side))
    near = min(corridor, default=(math.nan, math.nan))
    return ahead, len(corridor), near[0], near[1], min((d.position.distance_to(holder.position) for d in defenders), default=math.nan)


class Origine:
    def __init__(self):
        from v2engine import gardien, shooting
        from v2engine.trace import CONTOURNEMENT, CROCHET, TETE_TIR, TIR
        self.g, self.s, self.gestes, self.tirs = gardien, shooting, (CONTOURNEMENT, CROCHET), (TIR, TETE_TIR)
        self.rows, self.open, self.owner, self.camp, self.how, self.since = [], None, None, None, "autre", 0.0
        self.behind, self.last, self.why, self.entries, self.was = False, {}, "prise de balle", 0, False

    def close(self, events, now_s):
        if self.open is not None:
            row, first, name, end = self.open
            self.rows.append(row + [round(now_s - row[0], 1), end, any(e.kind in self.tirs and e.player == name for e in events[first:]),
                              self.last.get("passeur"), round(self.last.get("ligne", 0.0), 1)])
            self.open = None

    def __call__(self, now_s, players, ball, scoring_team):
        self.tick(now_s, players, ball, scoring_team)
        self.count(players, ball)

    def count(self, players, ball):
        """Entrées dans la définition, oscillations comprises : comparable au compteur de la batterie, qui lit l'état du gardien."""
        now = False
        if self.open is not None:
            me = next(p for p in players if p.name == ball.holder)
            now = self.g.face_to_face(next(p for p in players if p.team != me.team and p.poste == "GK"), me, players)
        self.entries, self.was = self.entries + (now and not self.was), now

    def tick(self, now_s, players, ball, scoring_team):
        events = ball.log.events if ball.log is not None else []
        dead = ball.restart is not None or scoring_team is not None
        if self.open is not None and (dead or ball.holder != self.open[2]):
            self.close(events, now_s)
        if dead:
            self.owner = self.camp = None
            return
        if ball.holder is None:
            if self.owner is not None and self.camp is not None:  # le ballon part : dernière ligne adverse à cet instant
                goal = self.g.own_goal("away" if self.camp == "home" else "home")
                lone = [p for p in players if p.team != self.camp and p.poste != "GK"]
                self.last = {"passeur": min((round(p.position.distance_to(ball.position), 2) for p in lone), default=None), "ligne": min((abs(goal.x - p.position.x) for p in players if p.team != self.camp and p.poste != "GK"), default=0.0)}
            self.owner = None
            return
        me = next(p for p in players if p.name == ball.holder)
        keeper = next((p for p in players if p.team != me.team and p.poste == "GK"), None)
        if me.name != self.owner:
            self.how = "passe" if ball.receiving and self.camp == me.team else "récupération" if self.camp not in (None, me.team) else "autre"
            self.owner, self.camp, self.since, self.why = me.name, me.team, now_s, "prise de balle"
            goal = self.g.own_goal("away" if me.team == "home" else "home")
            self.behind = self.how == "passe" and abs(goal.x - me.position.x) < self.last.get("ligne", 0.0)
        if keeper is None or me.poste == "GK":
            return
        goal, defenders = self.g.own_goal(keeper.team), [p for p in players if p.team == keeper.team and p.poste != "GK"]
        reach = me.position.distance_to(goal)
        if self.open is not None:
            self.open = (*self.open[:3], round(reach, 1))
        elif self.g.face_to_face(keeper, me, players):
            ahead, corridor, near, side, gap = situation(me, defenders, goal)
            dribble = any(e.kind in self.gestes and e.player == me.name and e.detail.startswith("réussi") and now_s - e.minute * 60.0 <= DRIBBLE_S for e in events[-12:])
            self.open = ([round(now_s, 1), round(reach, 1), round(me.position.distance_to(keeper.position), 1), round(now_s - self.since, 1), self.how, self.behind,
                          dribble, self.why, ahead, corridor, *(None if math.isnan(v) else round(v, 2) for v in (near, side, gap))], len(events), me.name, round(reach, 1))
        else:
            self.why = ("trop loin" if reach > self.s.ONE_ON_ONE_RANGE_M else "ligne de tir" if self.s.block_probability(me, goal, defenders) > 0.0 else "pression")


def play(i, duration_minutes=90.0):
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
    from v2engine import match
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Origine()
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[2 * i % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=duration_minutes, observer=probe)
    probe.close(trace.events, duration_minutes * 60.0)
    return {"graine": i, "empreinte": fingerprint(trace), "entrées": probe.entries, "episodes": probe.rows}


def reunis(places, cle=None):
    docs = [json.load(open(p, encoding="utf-8")) for p in places.split(",")]
    if cle is None:
        return {m["graine"]: m for d in docs for m in d["matchs"]}
    if cle == "empreintes":
        return {int(g): e for d in docs for g, e in d["empreintes"].items()}
    return {g: v for d in docs for g, v in zip(d["matchs"], d["par match"][cle], strict=True)}


def categories():
    C = {n: k for k, n in enumerate(COLONNES)}
    g = lambda n: (lambda r: bool(r[C[n]]))
    devant = lambda r: r[C["couloir"]] > 0
    et = lambda *tests: (lambda r: all(t(r) for t in tests))
    seul, est = (lambda r: not devant(r)), (lambda n, v: (lambda r: r[C[n]] == v))
    proche = lambda r: devant(r) and r[C["ecart_devant_m"]] <= 5.0
    out = [("tous", lambda r: True), ("H1. défenseur devant (couloir de 5 m)", devant), ("  dont à 5 m ou moins", proche),
           ("  dont à 5 m ou moins, 3 m de travers au plus", lambda r: proche(r) and r[C["travers_m"]] <= 3.0), ("H2. vraiment seul", seul),
           ("finis par un tir", g("tir")), ("  H1, tir", et(devant, g("tir"))), ("  H2, tir", et(seul, g("tir")))]
    for o in ("passe", "récupération", "autre"):
        out += [(f"origine : {o}", est("origine", o)), ("  vraiment seul", et(seul, est("origine", o)))]
    out += [("reçu dans le dos de la ligne", g("dos")), ("  vraiment seul", et(seul, g("dos"))), ("dribble réussi dans les 3 s", g("dribble")), ("  vraiment seul", et(seul, g("dribble")))]
    for w in ("prise de balle", "trop loin", "ligne de tir", "pression"):
        out += [(f"instant d'avant : {w}", est("avant", w)), ("  vraiment seul", et(seul, est("avant", w)))]
    return out + [("durée 0,2 s ou moins", lambda r: r[C["duree_s"]] <= 0.2), ("durée plus de 1 s", lambda r: r[C["duree_s"]] > 1.0)]


def lire(base, candidat, banc_b, banc_c, emp_b, emp_c, n, tirages=4000):
    games, bancs, marks = [reunis(p) for p in (base, candidat)], [(reunis(p, "passes par match"), reunis(p, "gardien : face-à-face par match")) for p in (banc_b, banc_c)], \
        [reunis(p, "empreintes") for p in (emp_b, emp_c)]
    seeds = list(range(int(n)))
    for one, mark in zip(games, marks):
        assert sorted(one) == seeds, "série incomplète"
        assert all(one[s]["empreinte"] == mark[s] for s in seeds), "match différent de la série du L206"
    passes = [np.array([b[0][s] for s in seeds], float) for b in bancs]
    for name, one, b in zip(("base", "candidat"), games, bancs):
        print(f"validité, {name} : entrées {np.mean([one[s]['entrées'] for s in seeds]):.2f}, batterie {np.mean([b[1][s] for s in seeds]):.2f} par match")
    print(f"passes par match : {passes[0].mean():.0f} -> {passes[1].mean():.0f}")
    pick, rise = np.random.default_rng(207).integers(0, len(seeds), (tirages, len(seeds))), None
    print(f"{len(seeds)} matchs ; par match : base -> candidat, écart ; part de la hausse ; écart pour 1 000 passes (intervalles à 95 %, graines rééchantillonnées)")
    for name, keep in categories():
        a, b = (np.array([sum(keep(r) for r in one[s]["episodes"]) for s in seeds], float) for one in games)
        rise = b - a if rise is None else rise
        gap, total = (b - a)[pick].mean(1), rise[pick].mean(1)
        rate = 1000.0 * (b[pick].sum(1) / passes[1][pick].sum(1) - a[pick].sum(1) / passes[0][pick].sum(1))
        said = [np.percentile(v, (2.5, 97.5)) for v in (gap, 100.0 * gap / total, rate)]
        point = ((b - a).mean(), 100.0 * (b - a).mean() / rise.mean(), 1000.0 * (b.sum() / passes[1].sum() - a.sum() / passes[0].sum()))
        print(f"{name:48s} {a.mean():6.2f} -> {b.mean():6.2f}  {point[0]:+6.2f} [{said[0][0]:+.2f} ; {said[0][1]:+.2f}]  {point[1]:4.0f} % [{said[1][0]:.0f} ; {said[1][1]:.0f}]"
              f"  {point[2]:+.2f} [{said[2][0]:+.2f} ; {said[2][1]:+.2f}]")


if __name__ == "__main__":
    lire(*sys.argv[2:9])
