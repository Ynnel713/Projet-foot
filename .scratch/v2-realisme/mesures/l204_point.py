"""Point de réception, corrigé (`L204`, premier contact réel) contre celui d'avant (`e564b1ac`), avec la sonde du `L203`, sur le
moteur qui la joue : chaque moteur est jugé sur SON point, dans son propre jeu (DEC-326) ; l'autre loi, sur le même état, est une
information. Lecture seule. Colonnes de la sonde : `nouvelle` = point corrigé, `ancienne` = point d'avant. Enveloppe :
`l106_releves.py --sondes point204`."""
import random

from l203_point import Probe, summary
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import anticipation, freinage, hauteur, match
from v2engine.geometry import Vec2, clamp_to_pitch
from v2engine.movement import reaches_by
from v2engine.portee import LEG_REACH_M


def in_reach_by(player, point: Vec2, t_s: float) -> bool:
    """Copie de `anticipation._in_reach_by` à `e564b1ac`."""
    to_point = point - player.position
    distance = to_point.length()
    if distance <= LEG_REACH_M:
        return True
    return reaches_by(player, point - to_point * (LEG_REACH_M / distance), t_s)


def meeting_point(player, ball_position: Vec2, ball_velocity: Vec2) -> Vec2:
    """Copie de `anticipation.meeting_point` à `e564b1ac`."""
    speed = ball_velocity.length()
    horizon = freinage.time_to_slow(speed, 0.0)
    to_player, direction = player.position - ball_position, ball_velocity.normalized()
    along = to_player.x * direction.x + to_player.y * direction.y
    nearest_s = freinage.travel_time_s(along, speed) if along > 0.0 else None
    t = 0.0
    while t < horizon or nearest_s is not None:
        if nearest_s is not None and nearest_s < t:
            instant, nearest_s = nearest_s, None
        else:
            instant, t = t, t + 0.1
        point = freinage.position_after(ball_position, ball_velocity, instant)
        if in_reach_by(player, point, instant):
            return clamp_to_pitch(point)
    return clamp_to_pitch(freinage.stop_position(ball_position, ball_velocity))


def first_contact(player, ball) -> Vec2:
    """Point corrigé, avec les fonctions que les deux moteurs ont en commun depuis le `L101`."""
    track = anticipation.ball_track(ball)
    contact = anticipation.first_touch(player, ball, track)
    return clamp_to_pitch(track.points[-1][1] if contact is None else contact[1])


ENGINE_POINT = anticipation.receiving_point  # celle du moteur mesuré


def law(ground):
    """Même entrée que `receiving_point` ; premier vol : celui du moteur, identique des deux côtés."""
    def point(player, ball) -> Vec2:
        in_flight = not ball.landed and hauteur.time_to_ground(ball.z, ball.vz) > 0.0
        return ENGINE_POINT(player, ball) if in_flight else ground(player, ball)
    return point


CORRECTED, FORMER = law(first_contact), law(lambda player, ball: meeting_point(player, ball.position, ball.velocity))
CORRIGE = not hasattr(anticipation, "meeting_point")  # le moteur mesuré est-il le moteur corrigé ?


class ContactProbe(Probe):
    """La sonde du `L203`, plus trois relevés sans seuil sur les passes suivies : vitesse du receveur au contact, contrôles
    ratés, et ce que devient une passe que le receveur ne touche pas : `adversaire` ou `partenaire` la joue avant lui, sinon
    `personne` (ballon sorti, jeu arrêté, passe abandonnée)."""

    def __init__(self, laws) -> None:
        super().__init__(laws)
        self.speed_mps, self.tried, self.failed, self.expected = 0.0, 0, 0, None
        self.fate, self.team = {"adversaire": 0, "partenaire": 0, "personne": 0}, None  # équipe du receveur suivi

    def lose(self, before: int, player) -> None:
        name = "personne" if player is None else "partenaire" if player.team == self.team else "adversaire"
        self.fate[name] += self.lost - before

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        before = self.lost
        super().__call__(now_s, players, ball, scoring_team)
        self.lose(before, next((p for p in players if p.name == ball.holder), None))
        self.team = next((p.team for p in players if self.current and p.name == self.current["receveur"]), None)

    def touch(self, ball, player) -> None:
        known, before = len(self.passes), self.lost
        super().touch(ball, player)
        self.lose(before, player)
        self.expected = None
        if len(self.passes) > known:
            self.speed_mps += player.velocity.length()
            self.expected = player.name

    def control(self, real):
        def wrapped(player, *args, **kwargs):
            controlled = real(player, *args, **kwargs)
            if self.expected == player.name:
                self.tried, self.failed, self.expected = self.tried + 1, self.failed + (not controlled), None
            return controlled
        return wrapped


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs, probe, foreign = load_clubs(CLUBS_PATH, "Ligue 1"), ContactProbe((CORRECTED, FORMER)), 0
    own = CORRECTED if CORRIGE else FORMER

    def checked(player, ball) -> Vec2:
        nonlocal foreign
        point = ENGINE_POINT(player, ball)
        foreign += point != own(player, ball)
        return point
    real_contacts, real_received, real_origin = match._ball_contacts, match._received_as, match._danger_origin
    match._ball_contacts, match._received_as = probe.contacts(real_contacts), probe.received(real_received)
    match._danger_origin = probe.origin(real_origin)
    real_point, match.receiving_point = match.receiving_point, checked  # la sonde calcule-t-elle bien le point du moteur ?
    real_control, match.attempt_control = match.attempt_control, probe.control(match.attempt_control)
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=duration_minutes,
                                     observer=probe)
    finally:
        match._ball_contacts, match._received_as, match._danger_origin = real_contacts, real_received, real_origin
        match.receiving_point, match.attempt_control = real_point, real_control
    return {"match": i, "empreinte": fingerprint(trace), "corrige": CORRIGE, "points_etrangers": foreign,
            "sans_contact": probe.lost, "suites": probe.fate, "vitesse": probe.speed_mps, "controles": probe.tried, "rates": probe.failed, "genres": summary(probe.passes)}
