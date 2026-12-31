"""Essais du lot pressing (`format-court/03c`), posés dans le seul processus de mesure, une fois chacun.
sortie=F : à chaque réception adverse, le presseur sort au contact au lieu de contenir, chance F x celle des vrais matchs (vers l'avant
0,88, de côté 0,70, en retrait 0,59 ; + 0,08 dans un couloir, - 0,12 dans l'axe) ; duree=D : pendant D s après la prise de balle, puis il contient
retrait=0 : une passe en retrait ne lance plus le pressing d'équipe ; avant=1 : une passe vers l'avant à un receveur gêné le lance"""
import math
POSES, R, E = {}, {"duree": 2.0, "retrait": 1.0, "avant": 0.0, "sortie": 0.0}, {}
def poser(nom, v):
    if nom not in R: return False
    R[nom] = v
    if POSES: return True
    POSES["ok"] = 1
    from v2engine import defense as d
    from v2engine.flux import DEFENSE
    vrai, maj, voir = d.contain_margin_m, d.DefensiveRoles.update, d.DefensiveRoles._watch_triggers
    def marge(presser, holder, goal):
        e = E.get("sorti")
        return 0.0 if e and e[0] == holder.name and e[1] and (e[2] is None or E["now"] - e[2] < R["duree"]) else vrai(presser, holder, goal)
    d.contain_margin_m = marge
    def update(self, players, ball, bloc, now_s, *a, **k):
        E["now"] = now_s
        h = next((p for p in players if p.name == ball.holder), None) if ball.holder else next((p for p in players if p.name == ball.receiver), None) if ball.receiver else None
        if h is not None:
            e = E.get("sorti")
            if e is None or e[0] != h.name:
                de = E.get("de"); s = 1.0 if h.team == "home" else -1.0
                p = 0.70
                if de is not None and de[1] == h.team:
                    dx, dy = s * (h.position.x - de[0].x), h.position.y - de[0].y; l = math.hypot(dx, dy) or 1.0
                    p = 0.88 if dx > 0.5 * l else 0.59 if dx < -0.5 * l else 0.70
                y = abs(h.position.y - 34.0); p += 0.08 if y > 20.16 else -0.12 if y < 9.16 else 0.0
                E["sorti"] = e = (h.name, DEFENSE.random() < min(1.0, R["sortie"] * p), None)
            if ball.holder:
                if e[2] is None: E["sorti"] = (e[0], e[1], now_s)
                E["de"] = (h.position, h.team)
        return maj(self, players, ball, bloc, now_s, *a, **k)
    d.DefensiveRoles.update = update
    def watch(self, players, ball, holder, now_s, situations=None):
        prec = self.last_holder; avant = dict(self.trigger_until)
        voir(self, players, ball, holder, now_s, situations)
        if holder is None or prec is None or prec[0] == holder.name or prec[1] != holder.team: return
        eq = "away" if holder.team == "home" else "home"
        if R["retrait"] == 0.0 and self.trigger_until.get(eq, 0.0) > avant.get(eq, 0.0): self.trigger_until[eq] = avant.get(eq, 0.0)
        g = d.own_goal(holder.team)
        if R["avant"] and abs(holder.position.x - g.x) > prec[2] + 3.0 and d.pressure(holder, [p for p in players if p.team != holder.team and p.poste != "GK"]) > 0.0:
            self.start_team_press(eq, players, now_s)
    d.DefensiveRoles._watch_triggers = watch
    return True
