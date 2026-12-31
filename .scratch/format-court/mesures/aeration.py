"""Essais « aérer le jeu » (`format-court/03a`), posés dans le seul processus de mesure.
contenir=M : hors de ses 35 m (fondu 25-45 m), le presseur se tient M mètres de plus du porteur (jamais en reculant)
controle=1 : pendant son contrôle il garde sa course ; controle=2 : il s'éloigne de l'adversaire le plus proche à 6 m, sinon garde sa course ; controle=3 : comme 2, mais avance droit devant lui (jamais vers l'axe) et vers le but à moins de 25 m
laisse=1 : receveur que personne ne gêne : il prend le ballon au plus près de sa place au lieu d'aller à sa rencontre
marque=D : distance au but où les attaquants sont marqués (25)   couvre=D : couverture seulement si le porteur est à D m ou moins du but"""
import math
R = {'evite': 6.0, 'finir': 25.0, 'pres': 25.0}  # rayon où il évite l'adversaire ; distance au but où il va droit au but ; distance au but où le presseur serre
POSES = {}  # un même processus joue plusieurs matchs : chaque réglage ne se pose qu'une fois, sinon il s'ajouterait à lui-même
def poser(nom, v):
    if nom in POSES:
        assert POSES[nom] == v, nom; return True
    if nom in R:
        R[nom] = POSES[nom] = v; return True
    from v2engine import anticipation, attaque_surface, cerveau, defense, gardien, match
    from v2engine.geometry import PITCH_LENGTH_M, Vec2, clamp_to_pitch
    from v2engine.movement import time_to_reach_s
    if nom == "contenir":
        vrai = defense.standoff_margin_m
        def marge(presser, holder, ball, goal):
            d = holder.position.distance_to(goal)
            return vrai(presser, holder, ball, goal) + v * min(1.0, max(0.0, (d - R['pres']) / 20.0))
        defense.standoff_margin_m = marge
    elif nom == "controle":
        vrai_d = cerveau.decide
        def decide(player, role, ball, seen, players, *a, **k):
            i = vrai_d(player, role, ball, seen, players, *a, **k)
            if role != cerveau.PORTEUR or not ball.receiving or player.poste == "GK": return i
            from dataclasses import replace
            avant = Vec2(1.0 if player.team == 'home' else -1.0, 0.0)
            if v >= 3 and player.position.distance_to(cerveau.OPPONENT_GOAL[player.team]) < R['finir']: return i
            u = player.velocity; cap = avant if v >= 3 else u.normalized() if u.length() > 0.5 else None
            if v >= 2:
                o = min((p for p in players if p.team != player.team), key=lambda p: p.position.distance_to(player.position))
                w = player.position - o.position; d = w.length()
                if 0.1 < d < R['evite']:
                    s = w.normalized() * (1.5 * (1 - d / R['evite']) + 0.5) + (cap if cap else Vec2(0.0, 0.0)); cap = s.normalized() if s.length() > 1e-6 else cap
            aim = player.position if cap is None else clamp_to_pitch(player.position + cap * 10.0)
            return replace(i, target=aim)
        cerveau.decide = decide
    elif nom == "laisse":
        vrai_r = anticipation.receiving_point; vu = {"joueurs": []}
        maj = defense.DefensiveRoles.update
        def update(self, players, *a, **k):
            vu["joueurs"] = players; return maj(self, players, *a, **k)
        defense.DefensiveRoles.update = update
        def point(player, ball):
            premier = vrai_r(player, ball)
            if player.poste == "GK" or ball.z > 0.0 or ball.vz > 0.0 or ball.through_pass or ball.velocity.length() < 1.0 or ball.receiver != player.name: return premier
            track = anticipation.ball_track(ball); contact = anticipation.first_touch(player, ball, track)
            if contact is None: return premier
            adv = [p for p in vu["joueurs"] if p.team != player.team and p.position.distance_to(player.position) < 20.0]
            best, bd = premier, premier.distance_to(player.position)
            for t, p, _ in track.points[::3]:
                if t < contact[0] or t > contact[0] + 1.2: continue
                d = p.distance_to(player.position)
                if d < bd and all(time_to_reach_s(o, p) > t + 0.6 for o in adv): best, bd = p, d
            return clamp_to_pitch(best)
        for m in (anticipation, attaque_surface, cerveau, defense, gardien, match): m.receiving_point = point
    elif nom == "marque": defense.DANGER_M = v
    elif nom == "couvre":
        # au-delà de D m du but, le point de couverture n'est pas attribué : on retire l'affectation après coup
        maj2 = defense.DefensiveRoles.update
        def update2(self, players, ball, *a, **k):
            r = maj2(self, players, ball, *a, **k)
            h = self.pressed_holder
            if h is not None:
                g = defense.own_goal("away" if h.team == "home" else "home")
                if h.position.distance_to(g) > v:
                    self.assignments = {n: s for n, s in self.assignments.items() if s.role != defense.COUVERTURE}
            return r
        defense.DefensiveRoles.update = update2
    else: return False
    POSES[nom] = v
    return True
