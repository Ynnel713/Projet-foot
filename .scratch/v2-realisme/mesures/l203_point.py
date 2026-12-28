"""Point de réception, ancienne et nouvelle loi, contre le vrai premier contact du receveur (`L203`, contrôle M2, DEC-325).
Lecture seule. À chaque pas où une passe est en vol vers un receveur désigné, le point est calculé par les deux lois sur le même
état ; la passe compte si ce receveur est le premier à toucher le ballon (contrôle réussi ou non). Erreur : distance entre le
point prévu et la place du ballon à l'entrée de ce contact ; le contact d'un ballon en l'air peut tomber plus tard dans le même pas
(0,1 s), écart commun aux deux lois. Tranches : `fin`, pas de la dernière demi-seconde avant le contact ; `avant`, les autres. `passes` : une ligne par passe ; `centre` : le même point, vu comme centre du pressing."""
import random
from collections import defaultdict

from l203_lecteurs import NEW_POINT, VARIANTE, former_points
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import defense, match

JUMP_M = 1.0  # saut du point d'un pas, même seuil que la trace
LAWS = ("nouvelle", "ancienne")
LAST_S = 0.5  # tranche `fin`


class Probe:
    def __init__(self, laws=None) -> None:
        self.laws = laws or (NEW_POINT, former_points()["receiving_point"])  # ordre de `LAWS`
        self.passes, self.current, self.step = [], None, None
        self.danger = False  # `_received_as` sert aussi à nommer l'origine d'un danger, ballon encore en vol : pas un contact
        self.lost = 0  # passes suivies sans contact du receveur (coupées, sorties, abandonnées)

    def contacts(self, real):
        def wrapped(start, end, dt, players, ball):
            hits = real(start, end, dt, players, ball)
            self.step = start, end, {player.name: entry for entry, _, player in hits}, dt
            return hits
        return wrapped

    def received(self, real):
        def wrapped(ball, player, aerial):
            if not self.danger:
                self.touch(ball, player)
            return real(ball, player, aerial)
        return wrapped

    def origin(self, real):
        def wrapped(ball, player):
            self.danger = True
            try:
                return real(ball, player)
            finally:
                self.danger = False
        return wrapped

    def touch(self, ball, player) -> None:
        current, self.current = self.current, None
        if current is None:
            return
        if ball.receiver != player.name or current["receveur"] != player.name or player.name not in self.step[2]:
            self.lost += 1
            return
        start, end, entries, dt = self.step
        contact = start + (end - start) * entries[player.name]
        steps = len(current["points"])
        left_s = [(steps - 1 - k + entries[player.name]) * dt for k in range(steps)]  # temps de chaque pas au contact
        late = sum(t <= LAST_S for t in left_s)
        row = {"pas": steps, "longue": steps > late, "vol": current["vol"], "gardien": player.poste == "GK"}
        for k, law in enumerate(LAWS):
            points = [p[k] for p in current["points"]]
            errors = [p.distance_to(contact) for p in points]
            moves = [a.distance_to(b) for a, b in zip(points, points[1:])]
            row[law] = {"erreur": sum(errors) / steps, "depart": errors[0],
                        "fin": sum(errors[steps - late:]) / late, "avant": sum(errors[:steps - late]) / max(1, steps - late),
                        "chemin": sum(moves), "sauts": sum(m > JUMP_M for m in moves),
                        "bascules": sum(len(a[k] ^ b[k]) for a, b in zip(current["proches"], current["proches"][1:]))}
        row["ecart_lois"] = sum(p[0].distance_to(p[1]) for p in current["points"]) / steps
        self.passes.append(row)

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        receiver = next((p for p in players if p.name == ball.receiver), None) if ball.receiver and ball.holder is None else None
        if receiver is None or ball.last_pass_team != receiver.team:
            if self.current is not None:
                self.current, self.lost = None, self.lost + 1
            return
        if self.current is None or self.current["receveur"] != receiver.name:
            self.lost += self.current is not None
            self.current = {"receveur": receiver.name, "points": [], "proches": [], "vol": ball.z > 0.0 or ball.vz > 0.0}
        points = tuple(law(receiver, ball) for law in self.laws)
        self.current["points"].append(points)
        self.current["proches"].append(tuple(
            {p.name for p in players if p.team == receiver.team and p.name != receiver.name and p.poste != "GK"
             and p.position.distance_to(point) <= defense.FOLLOW_M} for point in points))


def summary(passes: list[dict]) -> dict:
    """Sommes d'un match, par genre de passe (au sol, en vol au départ) et par loi ; la lecture fait les moyennes."""
    out = {}
    for row in passes:
        kind = out.setdefault("vol" if row["vol"] else "sol", {"passes": 0, "longues": 0, "pas": 0, "ecart_lois": 0.0, "lois_differentes": 0,
                                                               **{law: defaultdict(float) for law in LAWS}})
        kind["passes"] += 1
        kind["longues"] += row["longue"]
        kind["pas"] += row["pas"]
        kind["ecart_lois"] += row["ecart_lois"]
        kind["lois_differentes"] += row["ecart_lois"] > 1e-6
        for law in LAWS:
            for key, value in row[law].items():
                kind[law][key] += value
    return out


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    real_contacts, real_received, real_origin = match._ball_contacts, match._received_as, match._danger_origin
    match._ball_contacts, match._received_as = probe.contacts(real_contacts), probe.received(real_received)
    match._danger_origin = probe.origin(real_origin)
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=duration_minutes,
                                     observer=probe)
    finally:
        match._ball_contacts, match._received_as, match._danger_origin = real_contacts, real_received, real_origin
    return {"match": i, "empreinte": fingerprint(trace), "variante": VARIANTE, "sans_contact": probe.lost, "genres": summary(probe.passes)}
