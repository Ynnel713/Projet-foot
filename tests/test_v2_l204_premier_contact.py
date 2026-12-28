"""Point de réception au vrai premier contact (ticket v2-realisme/L204, DEC-326) : le receveur vise l'endroit où il touchera le
ballon au passage, par le calcul du gardien qui sort (`anticipation.first_touch`), et non plus un point précis à 1 m du ballon."""

from __future__ import annotations

import importlib
import json
import math
import random
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from tests.scenes import play_reception, player
from v2engine import anticipation, freinage, gardien, hauteur, portee
from v2engine.anticipation import ball_track, first_touch, receiving_point
from v2engine.ball_state import BallState
from v2engine.condition import PlayerCondition
from v2engine.geometry import PITCH_LENGTH_M, Vec2

sys.path.insert(0, str(Path(__file__).parents[1] / ".scratch/v2-realisme/mesures"))
sonde = importlib.import_module("l204_point")
STARTS = Path(__file__).parent / "fixtures/l204_departs_de_passes.json"
DT = 0.1


def _receiver(x: float, y: float, velocity: Vec2 = Vec2(0.0, 0.0), poste: str = "MC", **attributes):
    p = player("R", x=x, y=y, poste=poste, **attributes)
    p.velocity = velocity
    return p


def _ball(x: float, y: float, velocity: Vec2, z: float = 0.0, vz: float = 0.0, landed: bool = True) -> BallState:
    return BallState(position=Vec2(x, y), velocity=velocity, receiver="R", z=z, vz=vz, landed=landed)


def _passes(count: int, seed: int):
    """Passes au sol tirées à graine fixe : ballon de 8 à 22 m/s, receveur à 8 à 25 m, lancé dans n'importe quel sens."""
    rng = random.Random(seed)
    for _ in range(count):
        ahead, aside = rng.uniform(8.0, 25.0), rng.uniform(-6.0, 6.0)
        heading, pace = rng.uniform(-math.pi, math.pi), rng.uniform(0.0, 7.0)
        yield (_receiver(40.0 + ahead, 34.0 + aside, Vec2(pace * math.cos(heading), pace * math.sin(heading))),
               _ball(40.0, 34.0, Vec2(rng.uniform(8.0, 22.0), 0.0)))


def test_the_target_is_the_first_real_contact_on_the_ground_and_after_a_bounce() -> None:
    for z, vz in ((0.0, 0.0), (0.0, 4.0), (0.9, -2.0)):
        receiver, ball = _receiver(58.0, 38.0, Vec2(0.0, -4.0)), _ball(40.0, 34.0, Vec2(16.0, 0.0), z, vz)
        assert receiving_point(receiver, ball) == first_touch(receiver, ball, ball_track(ball))[1]


def test_a_running_receiver_is_not_late_at_the_last_moment() -> None:
    """Lancé en travers de la ligne, il aura le ballon à sa portée au passage. Avant : le moteur lui demandait un point précis,
    le jugeait en retard et visait des mètres plus loin."""
    receiver, ball = _receiver(44.5, 32.6, Vec2(0.0, 5.5)), _ball(40.0, 34.0, Vec2(14.0, 0.0))
    seconds, _, _ = play_reception(receiver, ball, receiving_point)
    assert seconds is not None and seconds <= 0.4
    contact = freinage.position_after(ball.position, ball.velocity, seconds)
    assert receiving_point(receiver, ball).distance_to(contact) < 1.5
    assert sonde.FORMER(receiver, ball).x > receiving_point(receiver, ball).x + 1.0


def _compared(scenes, seconds: float = 7.0) -> dict:
    """Mêmes départs joués avec le point d'avant (`e564b1ac`) et le point du moteur, receveur seul qui court droit au point."""
    out = {"avant": 0, "corrigé": 0, "perdus": 0, "gagnés": 0, "plus tard": 0, "plus tôt": 0, "retard": 0.0, "sauts avant": 0, "sauts": 0}
    for receiver, ball in scenes:
        old_s, _, old_aim = play_reception(receiver, ball, sonde.FORMER, seconds)
        new_s, _, new_aim = play_reception(receiver, ball, receiving_point, seconds)
        out["avant"] += old_s is not None
        out["corrigé"] += new_s is not None
        out["perdus"] += old_s is not None and new_s is None
        out["gagnés"] += old_s is None and new_s is not None
        if old_s is not None and new_s is not None:
            out["retard"] += new_s - old_s
            out["plus tard"] += new_s > old_s + 0.25
            out["plus tôt"] += new_s < old_s - 0.25
        for name, aim in (("sauts avant", old_aim), ("sauts", new_aim)):
            out[name] += sum(a.distance_to(b) > 1.0 for a, b in zip(aim, aim[1:]))
    return out


def _real_passes():
    for x, y, vx, vy, pace, acceleration, stamina, agility, energy, sprint, fx, fy, bx, by, bvx, bvy in json.loads(STARTS.read_text(encoding="utf-8"))["départs"]:
        receiver = _receiver(x, y, Vec2(vx, vy), Pace=pace, Acceleration=acceleration, Stamina=stamina, Agility=agility)
        receiver.condition, receiver.facing = PlayerCondition(energy=energy, sprint_energy=sprint), Vec2(fx, fy)
        yield receiver, _ball(bx, by, Vec2(bvx, bvy))


def test_on_real_passes_the_target_hardly_jumps_and_the_balance_is_the_known_one() -> None:
    """2 583 vraies passes au sol. Critère du ticket : au moins autant de ballons touchés qu'avant ; **manqué d'une passe**
    (2 perdues, 1 gagnée : receveur lancé de travers, il court droit au point et son élan le déporte). Le propriétaire a demandé
    la série malgré cela (28/12/2026) ; ici, l'état connu : il ne doit pas empirer."""
    got = _compared(_real_passes())
    assert got["avant"] == 2580 and got["corrigé"] >= 2579 and got["perdus"] <= 2
    assert got["retard"] <= 0.0 and got["plus tard"] <= got["plus tôt"]
    assert got["sauts"] < 0.05 * got["sauts avant"]


def test_on_random_passes_the_known_losses_do_not_grow() -> None:
    """Témoin, pas un critère : receveur lancé dans n'importe quel sens jusqu'à 7 m/s, bien plus dur que le jeu."""
    got = _compared(_passes(1500, seed=7), seconds=6.0)
    assert got["avant"] == 1423 and got["corrigé"] >= 1416 and got["perdus"] <= 11
    assert got["retard"] / got["avant"] < 0.065 and got["sauts"] < 0.3 * got["sauts avant"]


def test_a_ball_that_leaves_before_him_is_chased_to_its_last_place_on_the_pitch() -> None:
    receiver, ball = _receiver(60.0, 60.0), _ball(98.0, 5.0, Vec2(22.0, 0.0))
    track = ball_track(ball)
    assert first_touch(receiver, ball, track) is None
    point = receiving_point(receiver, ball)
    assert point == track.points[-1][1] and ball.position.x < point.x <= PITCH_LENGTH_M
    # un pas plus tard, le même point : il ne glisse pas
    later = _ball(98.0 + 2.2, 5.0, freinage.step_velocity(ball.velocity, DT))
    assert receiving_point(receiver, later).distance_to(point) < 1e-6


def test_a_bounce_above_his_head_is_taken_further_on() -> None:
    """Ballon qui rebondit au-dessus de lui : il le joue une fois redescendu, plus loin que sa place."""
    receiver, ball = _receiver(50.0, 34.0), _ball(45.0, 34.0, Vec2(12.0, 0.0), 0.0, 9.0)
    over = freinage.travel_time_s(5.0, 12.0, airborne=True)
    assert hauteur.height_at(0.0, 9.0, over)[0] > portee.player_ceiling_m(receiver)
    point = receiving_point(receiver, ball)
    when, _ = first_touch(receiver, ball, ball_track(ball))
    assert point.x > 51.0 and hauteur.height_at(0.0, 9.0, when)[0] <= portee.player_ceiling_m(receiver) + 0.05


def test_a_ball_at_rest_is_its_own_place() -> None:
    assert receiving_point(_receiver(60.0, 40.0), _ball(50.0, 30.0, Vec2(0.0, 0.0))) == Vec2(50.0, 30.0)


@pytest.mark.parametrize("attribute", ["Pace", "Acceleration"])
def test_a_faster_receiver_meets_the_ball_sooner(attribute: str) -> None:
    def meets(value: int) -> float:
        ball = _ball(30.0, 34.0, Vec2(15.0, 0.0))
        return first_touch(_receiver(55.0, 46.0, **{attribute: value}), ball, ball_track(ball))[0]
    assert meets(99) < meets(55) < meets(11)


def test_the_probe_compares_the_two_points_and_knows_the_engine() -> None:
    """Sonde du `L204` : `CORRECTED` est le point du moteur, `FORMER` celui de `e564b1ac` ; en premier vol, les deux sont celui
    du moteur."""
    assert sonde.CORRIGE and not hasattr(anticipation, "meeting_point")
    different = 0
    for receiver, ball in _passes(60, seed=1):
        assert sonde.CORRECTED(receiver, ball) == receiving_point(receiver, ball)
        different += sonde.FORMER(receiver, ball) != receiving_point(receiver, ball)
    assert different > 40
    receiver, flying = _receiver(65.0, 36.0), _ball(30.0, 34.0, Vec2(20.0, 0.0), 0.5, 8.0, landed=False)
    assert sonde.CORRECTED(receiver, flying) == sonde.FORMER(receiver, flying) == receiving_point(receiver, flying)


def test_the_former_variants_of_the_l203_refuse_the_corrected_engine() -> None:
    """L'ancien contrôle ne peut pas passer en silence pour l'ancienne loi sur le moteur corrigé."""
    with pytest.raises(AttributeError):
        importlib.import_module("l203_lecteurs").former_points()


def test_the_probe_reads_contact_speed_and_missed_controls_of_the_followed_passes_only() -> None:
    probe, receiver, other = sonde.ContactProbe((sonde.CORRECTED, sonde.FORMER)), _receiver(41.0, 34.0, Vec2(3.0, 4.0)), player("A")
    ball = _ball(40.0, 34.0, Vec2(10.0, 0.0))
    ball.last_pass_team = "home"
    tries = probe.control(lambda *_: False)
    tries(receiver, ball.velocity)  # aucune passe suivie : pas compté
    probe(0.1, [receiver, other], ball, None)
    probe.contacts(lambda *_: [(0.0, 0.0, receiver)])(ball.position, Vec2(41.0, 34.0), 0.1, [receiver], ball)
    probe.received(lambda *_: "passe")(ball, receiver, False)
    tries(receiver, ball.velocity)
    tries(receiver, ball.velocity)
    assert (len(probe.passes), probe.speed_mps, probe.tried, probe.failed) == (1, 5.0, 1, 1)


def test_the_rules_of_the_ticket_are_read_as_written() -> None:
    lire = importlib.import_module("l204_lire")
    base = {i: 1.0 + 0.01 * (i % 5) for i in range(100)}

    def moved(by: float, noise: float = 0.001) -> dict:
        return {i: v + by + noise * (-1) ** i for i, v in base.items()}
    assert [lire.rise(base, moved(by))[2] for by in (0.08, 0.04, -0.20)] == [True, False, False]
    assert not lire.rise(base, moved(0.08, noise=0.6))[2]  # hausse noyée dans le bruit : la bande s'élargit
    assert lire.below([0.40, 0.41] * 50, 0.43)[1] and not lire.below([0.30, 0.55] * 50, 0.43)[1]
    match = {"corrige": True, "sans_contact": 1, "genres": {"sol": {"passes": 3}}}
    assert lire.own(match) == "nouvelle" and lire.own({"corrige": False}) == "ancienne" and lire.no_contact(match) == 0.25


def test_the_probe_names_what_becomes_of_a_pass_the_receiver_does_not_touch() -> None:
    receiver, mate, rival = _receiver(41.0, 34.0), player("A"), player("B", team="away")

    def follow(end) -> dict:
        probe, ball = sonde.ContactProbe((sonde.CORRECTED, sonde.FORMER)), _ball(40.0, 34.0, Vec2(10.0, 0.0))
        ball.last_pass_team = "home"
        probe(0.1, [receiver, mate, rival], ball, None)
        end(probe, ball)
        probe(0.2, [receiver, mate, rival], ball, None)
        assert sum(probe.fate.values()) == probe.lost
        return {k: v for k, v in probe.fate.items() if v}

    def played_by(who):
        def end(probe, ball) -> None:
            probe.contacts(lambda *_: [(0.0, 0.0, who)])(ball.position, Vec2(41.0, 34.0), 0.1, [who], ball)
            probe.received(lambda *_: "passe")(ball, who, False)
            ball.receiver = None
        return end

    def held(probe, ball) -> None:
        ball.holder = rival.name

    def gone(probe, ball) -> None:
        ball.receiver = None
    assert follow(played_by(rival)) == follow(held) == {"adversaire": 1}
    assert follow(played_by(mate)) == {"partenaire": 1} and follow(gone) == {"personne": 1} and follow(played_by(receiver)) == {}


def test_the_bench_is_plugged_first_or_refused() -> None:
    """Branché après `trace` ou `ligne`, il leur faisait compter deux fois le calcul du bloc (série du `L204`)."""
    releves = importlib.import_module("l106_releves")
    with pytest.raises(AssertionError, match="le banc se branche en premier"):
        releves.together(300, ["trace", "banc"])


def test_the_keeper_decides_to_come_out_as_before_and_only_his_place_follows_the_new_point(monkeypatch) -> None:
    """Sortir ou non (`gardien.race`) ne lit pas le point du receveur : même décision avec le point d'avant. Sa place pendant une
    passe d'approche (`gardien.approach_anchor`) le lit, et suit donc le point corrigé."""
    keeper = player("G", "home", 3.0, 34.0, "GK")
    running = replace(player("A", "away", 15.0, 37.0, "BU"), velocity=Vec2(0.0, -5.0))
    players = [keeper, player("P", "away", 36.0, 34.0, "MC"), running]
    ball = BallState(position=Vec2(34.0, 34.0), velocity=Vec2(-15.0, 0.0), receiver="A", released_by="P", last_pass_team="away",
                     landed=True)
    race, place = gardien.race(keeper, ball, players), gardien.approach_anchor(keeper, ball, players)
    monkeypatch.setattr(gardien, "receiving_point", sonde.FORMER)
    assert race.keeper_s < math.inf and gardien.race(keeper, ball, players) == race
    assert place is not None and place.distance_to(gardien.approach_anchor(keeper, ball, players)) > 0.01
