"""Lecture seule du depot : etat defensif toutes les 0,5 s quand l'adversaire tient le ballon. args: affiche minutes sortie variante"""
import sys, json, random
sys.path.insert(0, ".")
import scripts.measure_v2 as M, v2engine.match as m, v2engine.defense as D, v2engine.bloc as B
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
i, mins, out, var = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]
ELITE = ["Positioning", "Marking", "Tackling", "Anticipation", "Teamwork", "Work Rate", "Concentration"]
if "elite" in var:   # equipe domicile seulement, adversaire inchange
    for name, mod in list(sys.modules.items()):
        if name.startswith("v2engine") and hasattr(mod, "player_attribute"):
            def f(p, a, _r=mod.player_attribute):
                return 99 if a in ELITE and getattr(p, "team", None) == "home" else _r(p, a)
            mod.player_attribute = f
if "marq40" in var: D.DANGER_M = 40.0
if "sprint" in var: D._REPLACE_INTENSITY = (0.85, 0.10, 0.75, 0.95)
if "exact" in var: B._POSITIONING_ERROR_M = (0.0, 0.0, 0.0, 0.0)
if "ligne" in var:   # derniere ligne jamais devant le ballon (8 m) ni au-dessus de l'attaquant le plus avance
    ru = B.Bloc.update
    def up(self, players, ball, now_s=0.0, *a, **k):
        ru(self, players, ball, now_s, *a, **k)
        for t in list(self.lines):
            deep = min(B._progress(t, p.position.x) for p in players if p.team != t and p.poste != "GK")
            v = max(5.0, min(self.lines[t], B._progress(t, ball.position.x) - 8.0, deep))
            self.lines[t] = v; self.line_history[t][-1] = (now_s, v)
    B.Bloc.update = up
st, rows, shots, tr = {}, [], [], {}
real = m._step_player
def sp(p, ball, dt, minute, players=None, runs=None, intentions=None, situations=None, bloc=None, defense=None, *a, **k):
    st.update(i=intentions, s=situations, b=bloc, d=defense)
    return real(p, ball, dt, minute, players, runs, intentions, situations, bloc, defense, *a, **k)
m._step_player = sp
def rel(team, v): return (v.x, v.y) if team == "home" else (105 - v.x, v.y)
def obs(now, players, ball, sc):
    n = len(tr["t"].shots)
    if n > len(shots):
        s = tr["t"].shots[-1]; sh = next((p for p in players if p.name == s.player), None)
        if sh:
            t = "away" if sh.team == "home" else "home"; g = D.own_goal(t)
            ds = [p for p in players if p.team == t and p.poste != "GK"]
            shots.append([t, sh.position.distance_to(g), min(p.position.distance_to(sh.position) for p in ds), sum(p.position.distance_to(g) < sh.position.distance_to(g) for p in ds), s.quality, s.outcome])
        else: shots.append(None)
    if round(now * 10) % 5 or not ball.holder or ball.restart is not None or "i" not in st: return
    h = next(p for p in players if p.name == ball.holder); t = "away" if h.team == "home" else "home"
    if h.poste == "GK": return
    df = []
    for p in players:
        if p.team != t or p.poste == "GK": continue
        it = st["i"].get(p.name); sit = st["s"].perceived(p, now)
        ref = rel(t, st["b"].reference(p, ball.position, "défense placée" if sit is None else D.DEFENSE_PLACEE, now))
        df.append([p.name, p.poste, *rel(t, p.position), it.role if it else "", it.mate if it else None, *ref, p.velocity.length(), it.intensity if it else 0])
    at = [[p.name, p.poste, *rel(t, p.position), p.velocity.length()] for p in players if p.team == h.team and p.poste != "GK"]
    rows.append(dict(t=now, team=t, h=h.name, sit=st["s"].current.get(t), line=st["b"].lines.get(t), df=df, at=at))

import v2engine.decision as d, v2engine.possession as pp
rc, re_ = m.choose_action, d.evaluate_options
last, dec, cs = {}, [], {"h": None, "pid": 0}
fx = lambda q: q.position.x if q.team == "home" else 105-q.position.x
def ev(*a, **k):
    last["o"] = re_(*a, **k); return last["o"]
SET = d.choose_action.__code__.co_varnames.index("set_piece") - 4
HEAD = d.choose_action.__code__.co_varnames.index("header") - 4
def ch(h, players, goal, keeper, *a, **k):
    last.pop("o", None); act = rc(h, players, goal, keeper, *a, **k)
    arg = lambda n, i: k.get(n, a[i] if len(a) > i else False)
    if arg("set_piece", SET) or arg("header", HEAD) or "o" not in last: return act
    opps = [q for q in players if q.team != h.team]; gene = pp.pressure(h, opps); L = last["o"]
    opt = [(o.kind, o.value, (fx(o.target)-fx(h)) if o.target else 0, h.position.distance_to(o.target.position) if o.target else 0, o.target.poste if o.target else "") for o in L]
    c = next((j for j, o in enumerate(L) if o.kind == act.kind and getattr(o.target, "name", None) == getattr(act.target, "name", None)), None)
    if c is None: cs["perdu"] = cs.get("perdu", 0) + 1; return act
    dec.append(dict(pid=cs["pid"], n=h.name, poste=h.poste, x=fx(h), gene=gene, dec=d.effective_rating(h, "Decisions"), err=d.perception_error(h, gene), mode=a[0] if a else None, opt=opt, c=c, gap=act.gap, plan=act.plan))
    return act
m.choose_action, d.evaluate_options = ch, ev
poss, cur = [], {}
def obs2(now, players, ball, sc):
    global cur
    if ball.holder != cs["h"]: cs["h"] = ball.holder; cs["pid"] += 1
    if cur and ball.holder != cur["n"]: poss.append(cur); cur = {}
    if ball.holder:
        h = next(q for q in players if q.name == ball.holder)
        if not cur: cur = dict(n=h.name, poste=h.poste, t0=now, x0=fx(h))
        cur["t1"], cur["x1"] = now, fx(h)
    obs(now, players, ball, sc)
c = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923 + i)
m.simulate_match(c[(2*i) % len(c)], c[(2*i+1) % len(c)], duration_minutes=mins, observer=obs2, on_start=lambda t: tr.update(t=t))
json.dump(dict(rows=rows, shots=[s for s in shots if s], dec=dec, poss=poss, perdu=cs.get('perdu', 0)), open(out, "w"))
