"""Lecture seule : options, erreur de perception et choix du porteur, pour etudier les passes en retrait."""
import sys, json, random
sys.path.insert(0, ".")
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
import v2engine.match as m, v2engine.decision as d, v2engine.possession as p
i, mins, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
rc, re_ = m.choose_action, d.evaluate_options
last, rows, st = {}, [], {"h": None, "pid": 0}
fx = lambda q: q.position.x if q.team == "home" else 105-q.position.x
def ev(*a, **k):
    last["o"] = re_(*a, **k); return last["o"]
def ch(h, players, goal, keeper, mode=None, planned=None, felt=None, sp=False):
    a = rc(h, players, goal, keeper, mode, planned, felt, sp)
    if sp: return a
    opps = [q for q in players if q.team != h.team]; gene = p.pressure(h, opps); L = last["o"]
    opt = [(o.kind, o.value, (fx(o.target)-fx(h)) if o.target else 0, h.position.distance_to(o.target.position) if o.target else 0,
            o.target.poste if o.target else "", p.pass_success_probability(h, o.target, opps) if o.target else 0) for o in L]
    c = next((j for j, o in enumerate(L) if o.kind == a.kind and (o.target is a.target)), 0)
    rows.append(dict(pid=st["pid"], n=h.name, poste=h.poste, x=fx(h), gene=gene, dec=d.effective_rating(h, "Decisions"), err=d.perception_error(h, gene),
                     mode=mode, opt=opt, c=c, gap=a.gap, plan=a.plan))
    return a
def obs(now, players, ball, sc):
    if ball.holder != st["h"]:
        st["h"] = ball.holder; st["pid"] += 1
m.choose_action, d.evaluate_options = ch, ev
clubs = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923+i)
m.simulate_match(clubs[(2*i)%len(clubs)], clubs[(2*i+1)%len(clubs)], duration_minutes=mins, observer=obs)
json.dump(rows, open(out, "w"))
