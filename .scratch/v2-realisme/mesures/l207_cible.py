"""Stabilité de la cible du premier défenseur (ticket v2-realisme/L207) : tant qu'il garde le même porteur, combien de fois sa cible passe du côté du but au côté
opposé (ou l'inverse), et combien de fois elle saute de plus de 2 m par rapport au porteur en 0,1 s. `DefensiveRoles.update` enveloppée, sans tirage."""
import math
import random

SAUT_M = 2.0


def play(i, duration_minutes=90.0):
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from scripts.mesure_valeur_conduites import AUDIT_SEED
    from v2engine import defense, match
    real, before = defense.DefensiveRoles.update, {}
    out = {"graine": i, "pas": 0, "porteurs": 0, "côté but": 0, "changements de côté": 0, "sauts": 0, "seul présent": 0}

    def update(self, players, ball, *args, **named):
        done = real(self, players, ball, *args, **named)
        order = next(((n, a) for n, a in self.assignments.items() if a.role == defense.PRESSEUR), None)
        held = next((p for p in players if p.name == ball.holder), None)
        if order is None or held is None or order[1].mate != held.name:
            before.pop(id(self), None)
            return done
        name, a = order
        goal = defense.own_goal(next(p.team for p in players if p.name == name))
        off = (a.target.x - held.position.x, a.target.y - held.position.y)
        inside = off[0] * (goal.x - held.position.x) + off[1] * (goal.y - held.position.y) > 0.0
        last = before.get(id(self))
        out["pas"] += 1
        out["côté but"] += inside
        if last is None or last[0] != (name, held.name):
            out["porteurs"] += 1
        else:
            out["changements de côté"] += inside != last[1]
            out["sauts"] += math.hypot(off[0] - last[2][0], off[1] - last[2][1]) > SAUT_M
        before[id(self)] = ((name, held.name), inside, off)
        return done
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    defense.DefensiveRoles.update = update
    try:
        random.seed(AUDIT_SEED + i)
        match.simulate_match(clubs[2 * i % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=duration_minutes)
    finally:
        defense.DefensiveRoles.update = real
    del out["seul présent"]
    return out
