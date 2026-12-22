"""Lecture seule : possessions individuelles par poste, valeurs des options, suite d'une perte de balle."""
import sys, json, random
sys.path.insert(0, ".")
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
import v2engine.match as m, v2engine.decision as d, v2engine.possession as p
from v2engine.danger import loss_cost, danger
i, mins, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
real_c, real_e = m.choose_action, d.evaluate_options
last, dec, poss, tr = {}, [], [], {}
fx = lambda q: q.position.x if q.team == "home" else 105-q.position.x
def ev(*a, **k):
    o = real_e(*a, **k); last["o"] = o; return o
def ch(h, players, goal, keeper, mode=None, planned=None, felt=None, sp=False):
    a = real_c(h, players, goal, keeper, mode, planned, felt, sp)
    opps = [q for q in players if q.team != h.team]; gene = p.pressure(h, opps); w = d._TRANSITION_WEIGHTS[mode][1]
    opt = []
    for o in last["o"]:
        if o.kind == "shot": opt.append(("shot", o.value, 1, 0, 0)); continue
        if o.kind == "dribble": keep, at = d.keep_ball_probability(h, gene), h.position; dist = 0
        else:
            keep = p.pass_success_probability(h, o.target, opps)*(1-d.PRESSURE_KEEP_SHARE*p.pressure(o.target, opps))
            at = p.Vec2((h.position.x+o.target.position.x)/2, (h.position.y+o.target.position.y)/2); dist = h.position.distance_to(o.target.position)
        opt.append((o.kind, o.value, keep, w*loss_cost(at, h.team), dist))
    cover = sum(1 for q in players if q.team == h.team and q.poste != "GK" and q.name != h.name and fx(q) < fx(h))
    dec.append(dict(n=h.name, poste=h.poste, x=fx(h), gene=gene, kind=a.kind, mode=mode, sp=sp, cover=cover, opt=opt, here=danger(h.position, h.team)))
    if cur: cur["dec"].append(a.kind); cur["gene"].append(gene); cur["end"] = a.kind
    return a
cur = {}
def obs(now, players, ball, scoring):
    global cur
    if cur and (ball.holder != cur["n"]):
        poss.append(cur); cur = {}
    if ball.holder and not cur:
        h = next(q for q in players if q.name == ball.holder)
        cur = dict(n=h.name, poste=h.poste, team=h.team, t0=now, x0=fx(h), dec=[], gene=[], end=None, restart=ball.restart is not None)
    if cur:
        h = next(q for q in players if q.name == cur["n"]); cur["t1"], cur["x1"] = now, fx(h)
        cur["cover"] = sum(1 for q in players if q.team == h.team and q.poste != "GK" and q is not h and fx(q) < fx(h))
        cur["cost"] = loss_cost(h.position, h.team)
m.choose_action, d.evaluate_options = ch, ev
clubs = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923+i)
t = m.simulate_match(clubs[(2*i)%len(clubs)], clubs[(2*i+1)%len(clubs)], duration_minutes=mins, observer=obs)
json.dump(dict(dec=dec, poss=poss, shots=[(s.minute*60, s.team, getattr(s, "xg", 0) or 0, s.outcome) for s in t.shots]), open(out, "w"))
