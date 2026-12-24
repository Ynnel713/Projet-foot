"""Lecture seule : pour chaque decision du porteur dans sa moitie, valeur de la meilleure passe longue contre le reste."""
import sys, json, random
sys.path.insert(0, ".")
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
import v2engine.match as m, v2engine.decision as d, v2engine.possession as p
from v2engine.danger import danger, loss_cost
from v2engine.offside import is_clearly_offside
from v2engine.geometry import Vec2
i, mins, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
rows, real = [], m.choose_action
def val(h, r, mode, opps, air, loss, second):
    diff = p.pass_difficulty(h, r, opps)
    if air: diff -= p._LANE_DIFFICULTY * p._lane_opponents(h.position, r.position, opps)
    s = p.duel_probability(p.effective_rating(h, "Passing"), diff, **p._SUCCESS)
    keep = s * (1 - d.PRESSURE_KEEP_SHARE * p.pressure(r, opps))
    here, there = danger(h.position, h.team), danger(r.position, h.team)
    at = r.position if air else Vec2((h.position.x+r.position.x)/2, (h.position.y+r.position.y)/2)
    keep += (1-keep)*second
    g, l = d._TRANSITION_WEIGHTS[mode]
    return keep*(here+g*(there-here)) - (1-keep)*l*loss*loss_cost(at, h.team), s, keep
def hook(h, players, goal, keeper, mode=None, planned=None, felt=None, sp=False):
    a = real(h, players, goal, keeper, mode, planned, felt, sp)
    x = h.position.x if h.team == "home" else 105-h.position.x
    if x > 52.5 or sp: return a
    opps = [q for q in players if q.team != h.team]
    gene = p.pressure(h, opps); vis = d.vision_range_m(d.effective_rating(h, "Vision"))
    mates = [q for q in players if q.team == h.team and q.name != h.name and not is_clearly_offside(h.team, q.position, h.position, opps)]
    dist = {q.name: h.position.distance_to(q.position) for q in mates}
    fwd = 1 if h.team == "home" else -1
    longs = [q for q in mates if dist[q.name] > 32 and (q.position.x-h.position.x)*fwd > 0]
    shorts = [q for q in mates if dist[q.name] <= min(32, vis)]
    r = dict(poste=h.poste, x=x, gene=gene, passing=d.effective_rating(h, "Passing"), vis=vis, kind=a.kind,
             d=dist.get(a.target.name) if a.target else None, nlong=len(longs), nseen=sum(dist[q.name] <= vis for q in longs))
    for name, air, loss, sec, lim in (("base",0,1,0,1),("vision",0,1,0,0),("air",1,1,0,0),("air2nd",1,1,.4,0),
                                      ("air2nd20",1,1,.2,0),("vis2nd20",0,1,.2,0),("perte3_base",0,3,0,1),("perte3",0,3,0,0),("perte3_air",1,3,0,0),("perte3_air2nd",1,3,.4,0)):
        L = [val(h,q,mode,opps,air,loss,sec) for q in longs if not lim or dist[q.name] <= vis]
        S = [val(h,q,mode,opps,0,loss,0) for q in shorts]
        kb = d.keep_ball_probability(h, gene); g, l = d._TRANSITION_WEIGHTS[mode]; here = danger(h.position, h.team)
        D = max(kb*(here+g*(danger(o.point if d.free_point(h,opps,(o.point-h.position).normalized(),1.0,d.dribble_speed_factor(h,gene)) else h.position,h.team)-here))
                for o in d.dribble_options(h, opps, gene, mode, 1.0)) - (1-kb)*l*loss*loss_cost(h.position, h.team)
        r[name] = [max(L) if L else None, max(S) if S else None, D]
    rows.append(r); return a
m.choose_action = hook
clubs = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923+i)
m.simulate_match(clubs[(2*i)%len(clubs)], clubs[(2*i+1)%len(clubs)], duration_minutes=mins)
json.dump(rows, open(out, "w"))
