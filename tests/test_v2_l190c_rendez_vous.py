"""Le receveur garde sa course et prend le ballon dedans, sauf menace (ticket v2-realisme/L190c, DEC-334 et DEC-335)."""

import math
from dataclasses import replace

import pytest

from tests.test_v2_l204_premier_contact import _receiver
from v2engine import anticipation, cerveau, match
from v2engine.anticipation import Course, Meeting, ball_track, first_touch, meeting, pace_to_meet, receiving_point, staying_point
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, step
from v2engine.restart import Restart

DT = 0.1


def _man(name, team, x, y, velocity=Vec2(0.0, 0.0), poste="MC"):
    return replace(_receiver(x, y), name=name, team=team, velocity=velocity, poste=poste)


def _pass(velocity=Vec2(14.0, 0.0), x=40.0, y=34.0, **state):
    return BallState(position=Vec2(x, y), velocity=velocity, receiver="R", last_pass_team="home", **state)


def _course(man, start_s=0.0):
    return Course(man.name, man.position, man.velocity, start_s)


class Memory:
    """Il croit chaque adversaire décalé de `shift`."""

    def __init__(self, shift):
        self.shift, self.asked = shift, []

    def perceived_opponents(self, me, foes, now_s):
        self.asked.append((me.name, [p.name for p in foes], now_s))
        return [replace(p, position=p.position + self.shift) for p in foes]


# --- le point ------------------------------------------------------------------------------------------------------------

def test_seul_a_l_arret_il_attend_dans_les_pieds():
    me = _man("R", "home", 60.0, 34.0)
    found = staying_point(_course(me), 0.0, me, _pass(), [])
    assert found.name == "R" and found.place.distance_to(me.position) < 0.8  # une demi-foulée du ballon
    assert receiving_point(me, _pass()).x < found.place.x - 0.5  # premier contact : plus tôt, vers le passeur


def test_lance_il_prend_le_ballon_dans_sa_course():
    me = _man("R", "home", 58.0, 28.0, Vec2(0.0, 4.0))
    found = staying_point(_course(me), 0.0, me, _pass(), [])
    assert found.place.distance_to(me.position + me.velocity * found.in_s) < 1.0


def test_il_court_encore_quand_le_ballon_le_rejoint():
    """Il s'éloigne à 3 m/s dans l'axe : le ballon le rejoint là où il sera, pas là où il est."""
    me = _man("R", "home", 52.0, 34.0, Vec2(3.0, 0.0))
    found = staying_point(_course(me), 0.0, me, _pass(), [])
    assert found.place.x > 54.0 and found.place.distance_to(me.position + me.velocity * found.in_s) < 1.0


def test_un_adversaire_qui_peut_le_devancer_le_fait_venir():
    me, foe = _man("R", "home", 60.0, 34.0), _man("A", "away", 63.0, 34.0)
    ball = _pass()
    alone, pressed = (staying_point(_course(me), 0.0, me, ball, rivals) for rivals in ([], [foe]))
    limit = first_touch(foe, ball, ball_track(ball))[0]
    assert pressed.in_s < limit <= alone.in_s and pressed.place.x < alone.place.x


def test_le_gardien_adverse_compte_et_sans_point_il_va_au_ballon():
    me = _man("R", "home", 60.0, 34.0)
    assert staying_point(_course(me), 0.0, me, _pass(), [_man("G", "away", 41.0, 34.0, poste="GK")]) is None


def test_la_course_se_lit_au_temps_ecoule_depuis_le_depart():
    """Sa course l'emmène à 1 m/s vers le passeur ; relue après coup, elle n'est pas remise à zéro."""
    me = _man("R", "home", 60.0, 34.0)
    course = Course("R", Vec2(60.0, 34.0), Vec2(-1.0, 0.0))
    assert staying_point(course, 2.0, me, _pass(), []).place.x < staying_point(course, 0.0, me, _pass(), []).place.x - 1.0


def test_a_ecart_egal_le_plus_tot():
    ball = _pass(landed=True)
    first, second = (ball_track(ball).points[k][1] for k in (14, 15))
    me = _man("R", "home", (first.x + second.x) / 2.0, 34.0)
    assert staying_point(_course(me), 0.0, me, ball, []).in_s == pytest.approx(1.4)


def test_un_adversaire_a_terre_ne_menace_pas():
    me, foe = _man("R", "home", 60.0, 34.0), _man("A", "away", 58.0, 34.5)
    down = _pass(down_until_s={"A": 109.0})
    alone = staying_point(_course(me), 0.0, me, down, [])
    assert staying_point(_course(me), 0.0, me, down, [foe], 100.0) == alone
    assert staying_point(_course(me), 0.0, me, down, [foe], 109.0) != alone


# --- le rendez-vous du pas ---------------------------------------------------------------------------------------------------

def test_rendez_vous_face_aux_adversaires_percus():
    me, foe, mate = _man("R", "home", 60.0, 34.0), _man("A", "away", 63.0, 34.0), _man("M", "home", 57.0, 34.0)
    ball = _pass(receiver_course=_course(me, start_s=9.9))
    alone = staying_point(ball.receiver_course, 0.0, me, ball, [])
    seen, memory = meeting(ball, [me, foe, mate], None, 10.0, DT), Memory(Vec2(0.0, 30.0))
    assert seen == staying_point(ball.receiver_course, 0.0, me, ball, [foe]) != alone
    assert meeting(ball, [me, foe, mate], memory, 10.0, DT) == alone and memory.asked == [("R", ["A"], 10.0)]


def test_le_temps_ecoule_compte_le_pas_du_depart():
    me = replace(_man("R", "home", 60.0, 34.0))
    ball = _pass(receiver_course=Course("R", Vec2(60.0, 34.0), Vec2(-3.0, 0.0), 9.0))
    assert meeting(ball, [me], None, 10.1, DT) == staying_point(ball.receiver_course, 1.0, me, ball, [])


def test_le_choix_recoit_le_temps_ecoule_l_instant_et_le_gardien(monkeypatch):
    me, keeper = _man("R", "home", 60.0, 34.0), _man("G", "away", 63.0, 34.0, poste="GK")
    ball, asked = _pass(receiver_course=_course(me, start_s=9.0)), []
    monkeypatch.setattr(anticipation, "staying_point", lambda course, *rest: asked.append((course, rest)))
    meeting(ball, [me, keeper], None, 10.1, DT)
    [(course, (elapsed_s, player, seen_ball, rivals, now_s))] = asked
    assert course is ball.receiver_course and elapsed_s == pytest.approx(1.0) and now_s == 10.1
    assert player is me and seen_ball is ball and rivals == [keeper]


@pytest.mark.parametrize("change", [{"receiver_course": None}, {"holder": "R"}, {"receiver": None}, {"receiver": "M"}])
def test_pas_de_rendez_vous(change):
    me, mate = _man("R", "home", 60.0, 34.0), _man("M", "home", 50.0, 20.0)
    ball = replace(_pass(receiver_course=_course(me)), **change)
    assert meeting(ball, [me, mate], None, 0.1, DT) is None


def test_tous_les_lecteurs_ont_le_meme_point_et_les_autres_joueurs_le_leur():
    me, mate = _man("R", "home", 60.0, 34.0), _man("M", "home", 50.0, 30.0)
    ball = _pass()
    without = receiving_point(mate, ball)
    ball.meeting = Meeting("R", Vec2(59.0, 34.0), 1.0)
    assert receiving_point(me, ball) == Vec2(59.0, 34.0) and receiving_point(mate, ball) == without
    ball.z, ball.vz = 1.5, 2.0  # premier vol : son point d'attaque, jamais le rendez-vous
    assert receiving_point(me, ball) != Vec2(59.0, 34.0)


# --- l'allure ----------------------------------------------------------------------------------------------------------------

def test_allure_pour_arriver_avec_le_ballon():
    me = _man("R", "home", 60.0, 34.0)
    top = anticipation.reachable_speed_mps(me)
    assert pace_to_meet(me, Meeting("R", Vec2(60.0, 34.0), 1.0)) == 0.0
    assert pace_to_meet(me, Meeting("R", Vec2(62.0, 34.0), 1.0)) == pytest.approx(2.0 / top)
    assert pace_to_meet(me, Meeting("R", Vec2(90.0, 34.0), 1.0)) == 1.0
    assert pace_to_meet(me, Meeting("R", Vec2(60.1, 34.0), 0.0)) == pytest.approx(1.0 / top)  # au moins un pas


def test_intention_du_receveur():
    me = _man("R", "home", 60.0, 34.0)
    ball = _pass(meeting=Meeting("R", Vec2(62.0, 34.0), 1.0))
    calm = cerveau.think(me, ball, [me], 1.0, {})
    assert (calm.role, calm.action, calm.target) == (cerveau.RECEVEUR, "venir au ballon", Vec2(62.0, 34.0))
    assert calm.intensity == pace_to_meet(me, ball.meeting) and "garde sa course" in calm.reason
    ball.meeting = None
    hurried = cerveau.think(me, ball, [me], 1.0, {})
    assert hurried.intensity == 1.0 and "à sa rencontre" in hurried.reason and hurried.target == receiving_point(me, ball)


# --- le départ de la passe -------------------------------------------------------------------------------------------------------

def _launch(poste="MC", **action):
    passer, me = _man("P", "home", 40.0, 34.0), _man("R", "home", 60.0, 34.0, Vec2(0.0, 2.0), poste)
    ball = BallState(position=passer.position, velocity=Vec2(0.0, 0.0), holder="P", meeting=Meeting("R", Vec2(1.0, 1.0), 1.0),
                     receiver_course=Course("X", Vec2(0.0, 0.0), Vec2(0.0, 0.0)))
    match._execute(ball, passer, Action("pass", 1.0, target=me, **action), [passer, me], [], Vec2(105.0, 34.0), None, 7.0, False,
                   None, None, False)
    return ball


def test_passe_au_sol_sa_course_du_depart_est_retenue():
    ball = _launch()
    assert ball.receiver_course == Course("R", Vec2(60.0, 34.0), Vec2(0.0, 2.0), 7.0) and ball.meeting is None


@pytest.mark.parametrize("change", [{"poste": "GK"}, {"lofted": True}, {"cross": True, "lofted": True}, {"through": True, "spot": Vec2(70.0, 34.0)}])
def test_gardien_passe_en_l_air_ou_en_profondeur_inchanges(change):
    ball = _launch(**change)
    assert ball.receiver == "R" and ball.receiver_course is None and ball.meeting is None


def test_remise_au_sol_meme_regle(monkeypatch):
    taker, me = _man("P", "home", 40.0, 0.0), _man("R", "home", 50.0, 8.0, Vec2(1.0, 0.0))
    ball = BallState(position=taker.position, velocity=Vec2(0.0, 0.0), through_pass=True)  # reste de la passe d'avant
    ball.restart = Restart("touche", "home", taker.position, taker.name, until_s=0.0, minute=10.0)
    monkeypatch.setattr(match, "restart_target", lambda *a, **k: me)
    calls = []
    monkeypatch.setattr(match, "_launch_course", lambda *a, **k: calls.append((a[1], a[3], k["through"])))
    match._play_restart(ball, [taker, me], 1.0, None)
    assert calls == [("R", 1.0, False)]


# --- dans le match ---------------------------------------------------------------------------------------------------------------

def test_joue_pas_a_pas_il_touche_le_ballon_sans_foncer():
    """Receveur seul, ballon de 20 m : pris près de sa place, à petite allure."""
    me, ball = _man("R", "home", 60.0, 34.0), _pass(landed=True)
    ball.receiver_course = _course(me, start_s=-DT)
    for k in range(60):
        ball.meeting = meeting(ball, [me], None, k * DT, DT)
        plan = cerveau.think(me, ball, [me], 0.0, {})
        me = step(me, DT, plan.target, 0.0, plan.intensity, look_at=ball.position)
        ball.position = ball.position + ball.velocity * DT
        if ball.position.distance_to(me.position) <= 1.0:
            break
        ball.velocity = anticipation.freinage.step_velocity(ball.velocity, DT)
    assert k < 59 and me.position.distance_to(Vec2(60.0, 34.0)) < 1.0 and me.velocity.length() < 1.5


def test_le_point_est_choisi_avant_la_defense_et_remis_a_chaque_pas(monkeypatch):
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    import random
    seen, real, chosen, remembered = [], match.meeting, [], []
    monkeypatch.setattr(match, "meeting", lambda *a: remembered.append(a[2] is not None) or chosen.append(real(*a)) or chosen[-1])
    update = match.DefensiveRoles.update
    monkeypatch.setattr(match.DefensiveRoles, "update", lambda self, players, ball, *a, **k: seen.append((ball.meeting, chosen[-1])) or update(self, players, ball, *a, **k))
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(3)
    match.simulate_match(clubs[0], clubs[1], duration_minutes=1.0)
    assert len(seen) == len(chosen) and all(a is b for a, b in seen) and sum(m is not None for m in chosen) > 20
    assert all(remembered)  # les adversaires qu'il croit voir, jamais les vrais
    assert all(m is None or math.isfinite(m.in_s) for m in chosen)
