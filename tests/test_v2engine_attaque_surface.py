"""Attaque de la surface quand un coéquipier peut centrer (ticket v2-realisme/31b1)."""

from __future__ import annotations

from v2engine import cerveau
from v2engine.attaque_surface import (HOLD_S, box_distance, cross_zone_distance, zone_spot,
                                      select_box_attackers, triggered)
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2, in_penalty_area
from v2engine.situation import DERNIER_TIERS

from tests.scenes import Scene, player, run, seed_scene


def _team(holder_at: tuple[float, float] = (92.0, 6.0), bu_at: tuple[float, float] = (80.0, 34.0),
          moc_at: tuple[float, float] = (75.0, 40.0), defenders_in_box: int = 2) -> list:
    """Le domicile attaque vers x = 105 ; l'ailier droit AD porte le ballon côté y = 6 (zone de centre)."""
    home = [player("AD", x=holder_at[0], y=holder_at[1], poste="AD"), player("BU", x=bu_at[0], y=bu_at[1], poste="BU"),
            player("AG", x=80.0, y=58.0, poste="AG"), player("MOC", x=moc_at[0], y=moc_at[1], poste="MOC"),
            player("MC", x=65.0, y=30.0, poste="MC"), player("DC", x=45.0, y=34.0, poste="DC"),
            player("LB", x=55.0, y=60.0, poste="LB"), player("GK", x=5.0, y=34.0, poste="GK")]
    box = [(97.0, 30.0), (95.0, 40.0), (96.0, 34.0)][:defenders_in_box]
    away = [player(f"D{i}", "away", x=x, y=y, poste="DC") for i, (x, y) in enumerate(box)]
    away += [player("D8", "away", x=80.0, y=20.0, poste="LB"), player("G", "away", x=103.0, y=34.0, poste="GK")]
    return home + away


def _ball(holder: str | None = "AD", at: Vec2 = Vec2(92.0, 6.0)) -> BallState:
    return BallState(position=at, velocity=Vec2(0.0, 0.0), holder=holder)


def _names(chosen: dict, team: str = "home") -> list[str]:
    return [n for n, a in sorted(chosen.items(), key=lambda e: e[1].rank) if a.team == team]


def test_zone_box_and_target_geometry() -> None:
    assert cross_zone_distance("home", Vec2(92.0, 6.0)) == 0.0
    assert cross_zone_distance("home", Vec2(60.0, 6.0)) == 10.0
    assert cross_zone_distance("away", Vec2(15.0, 63.0)) == 0.0
    assert box_distance("home", Vec2(100.0, 34.0)) == 0.0
    # zones de course (ticket 31c) : géométrie des zones de la défense (10f), côté du centreur
    assert zone_spot("home", "premier poteau", -1.0) == Vec2(101.0, 31.0)
    assert zone_spot("home", "second poteau", -1.0) == Vec2(100.0, 38.0)
    assert zone_spot("away", "point de penalty", 1.0) == Vec2(11.0, 34.0)
    assert zone_spot("away", "retrait", 1.0) == Vec2(13.0, 40.0)


def test_winger_in_the_cross_zone_sends_the_striker_and_the_far_winger() -> None:
    players, ball = _team(), _ball()
    chosen = select_box_attackers(ball, players, 0.0)
    assert _names(chosen) == ["BU", "AG"]  # avant-centre, puis ailier opposé ; jamais porteur, gardien, défenseur
    assert not _names(chosen, "away")


def test_one_more_when_the_team_has_the_numbers_near_the_box() -> None:
    # BU dans la surface et MOC à la lisière (2 près de la surface) contre 1 défenseur dans sa surface : 3 désignés
    players = _team(bu_at=(92.0, 34.0), moc_at=(85.0, 30.0), defenders_in_box=1)
    assert _names(select_box_attackers(_ball(), players, 0.0)) == ["BU", "AG", "MOC"]


def test_holder_far_from_the_zone_triggers_nothing() -> None:
    players = _team(holder_at=(50.0, 34.0))
    assert select_box_attackers(_ball(at=Vec2(50.0, 34.0)), players, 0.0) == {}


def test_carrying_towards_the_zone_triggers_carrying_away_does_not() -> None:
    players = _team(holder_at=(62.0, 6.0))  # 43 m de la ligne de but : 8 m de la zone
    ball = _ball(at=Vec2(62.0, 6.0))
    ball.dribble = ("AD", Vec2(75.0, 6.0))
    assert triggered("home", ball, players)
    ball.dribble = ("AD", Vec2(50.0, 6.0))
    assert not triggered("home", ball, players)
    far = _team(holder_at=(40.0, 6.0))  # 30 m de la zone : trop loin
    ball = _ball(at=Vec2(40.0, 6.0))
    ball.dribble = ("AD", Vec2(60.0, 6.0))
    assert not triggered("home", ball, far)


def test_a_pass_towards_a_receiver_in_the_zone_triggers_before_the_reception() -> None:
    players = _team()
    ball = BallState(position=Vec2(75.0, 15.0), velocity=Vec2(12.0, -6.0), holder=None)
    ball.receiver, ball.last_pass_team = "AD", "home"
    chosen = select_box_attackers(ball, players, 0.0)
    assert _names(chosen) == ["BU", "AG"] and "AD" not in chosen  # le receveur n'est pas désigné


def test_the_trigger_is_held_two_seconds_then_released_and_dropped_at_once_on_a_loss() -> None:
    players, ball = _team(), _ball()
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    ad = next(p for p in players if p.name == "AD")
    ad.position = ball.position = Vec2(60.0, 34.0)  # le porteur repart au centre, loin de la zone
    ball.box_attack = select_box_attackers(ball, players, HOLD_S - 0.1)
    assert _names(ball.box_attack) == ["BU", "AG"]  # tenu
    assert select_box_attackers(ball, players, HOLD_S + 0.1) == {}  # rendu
    players, ball = _team(), _ball()
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    ball.holder = "D8"  # perte : rendu tout de suite
    assert select_box_attackers(ball, players, 0.1) == {}


def test_the_number_is_fixed_at_the_trigger_and_a_designated_player_keeps_his_place() -> None:
    players = _team() + [player("SA", x=78.0, y=45.0, poste="SA")]
    ball = _ball()
    ball.offside_out_until["SA"] = 1.0  # écarté pour hors-jeu au déclenchement
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    assert _names(ball.box_attack) == ["BU", "AG"]
    # ensuite : le second attaquant redevient éligible (il passerait devant l'ailier), et l'équipe a le nombre près de
    # la surface (BU dans la surface, MOC à la lisière, un seul défenseur dans sa surface) : un nombre recalculé
    # donnerait 3 et un classement refait mettrait SA devant AG
    for p in players:
        if p.name == "BU":
            p.position = Vec2(92.0, 34.0)
        elif p.name == "MOC":
            p.position = Vec2(85.0, 30.0)
        elif p.name == "D0":
            p.position = Vec2(80.0, 30.0)
    ball.box_attack = select_box_attackers(ball, players, 1.5)
    assert _names(ball.box_attack) == ["BU", "AG"]  # nombre fixé, désignés gardés
    ball.box_triggers.clear()  # nouveau déclenchement : nombre et classement refaits
    ball.box_attack = {}
    ball.box_runs.clear()  # sans course déjà faite (la reprise après un effort, ticket 31d, est testée à part)
    assert _names(select_box_attackers(ball, players, 2.0)) == ["BU", "SA", "AG"]


def test_priority_order_second_striker_then_far_winger_then_attacking_midfielder_then_mezzala() -> None:
    # SA dans la surface et MOC à la lisière contre un défenseur dans sa surface : 3 désignés
    players = _team(moc_at=(85.0, 30.0), defenders_in_box=1)
    players = [p for p in players if p.name != "BU"] + [player("SA", x=92.0, y=34.0, poste="SA")]
    for p in players:
        if p.name == "MC":
            p.role = "mezzala"
    assert _names(select_box_attackers(_ball(), players, 0.0)) == ["SA", "AG", "MOC"]
    players = [p for p in players if p.name not in ("SA", "MOC")]  # plus de second attaquant ni de milieu offensif
    assert _names(select_box_attackers(_ball(), players, 0.0)) == ["AG", "MC"]  # la mezzala complète


def test_a_player_sent_off_for_offside_and_a_pass_outside_the_zone() -> None:
    players, ball = _team(), _ball()
    ball.offside_out_until["BU"] = 5.0
    assert "BU" not in select_box_attackers(ball, players, 0.0)
    ball = BallState(position=Vec2(60.0, 34.0), velocity=Vec2(0.0, 8.0), holder=None)
    ball.receiver, ball.last_pass_team = "MC", "home"  # passe vers un milieu au centre, hors de la zone
    assert not triggered("home", ball, players)


def test_throw_in_and_corner_takers_do_not_trigger_but_a_free_kick_taker_does() -> None:
    from v2engine.restart import CORNER, FREE_KICK, THROW_IN, Restart
    for kind, expected in ((THROW_IN, []), (CORNER, []), (FREE_KICK, ["BU", "AG"])):
        players, ball = _team(), _ball(holder=None)
        ball.restart = Restart(kind, "home", Vec2(92.0, 6.0), "AD", 0.0, 0.0)
        assert select_box_attackers(ball, players, 0.0) == {}  # ballon mort : personne
        ball.restart, ball.holder = None, "AD"  # le tireur garde le ballon dans la zone
        assert _names(select_box_attackers(ball, players, 0.1)) == expected
    ball.holder = "BU"  # un coéquipier a le ballon : le tireur redevient un porteur ordinaire
    select_box_attackers(ball, players, 0.2)
    assert ball.box_restart_taker is None


def test_role_after_the_call_delay_and_counted_apart_from_the_callers() -> None:
    # porteur à 30 m de la ligne de but (zone de centre) ; trois appelants possibles devant le ballon ; l'avant-centre,
    # désigné, est plus près du ballon qu'eux : compté parmi les appelants, il prendrait une des trois places
    players = _team(holder_at=(75.0, 6.0), bu_at=(82.0, 20.0), moc_at=(80.0, 40.0)) \
        + [player("MC2", x=85.0, y=25.0, poste="MC")]
    ball = _ball(at=Vec2(75.0, 6.0))
    for p in players:
        if p.name == "MC":
            p.role, p.position = "mezzala", Vec2(78.0, 28.0)
        elif p.name == "MC2":
            p.role = "box to box"
    roles: dict[str, str] = {}
    runs: dict = {}
    for i in range(16):  # 2,4 s : plus que tout délai d'appel
        now = 60.0 + i * 0.15
        ball.box_attack = select_box_attackers(ball, players, now)
        roles = {p.name: cerveau.think(p, ball, players, now / 60.0, runs, DERNIER_TIERS).role
                 for p in players if p.team == "home" and p.name not in ("AD", "GK")}
        if i == 0:  # désignés, pas encore partis : délai d'Off the Ball
            assert roles["BU"] == cerveau.TENIR and roles["AG"] == cerveau.TENIR
    assert roles["BU"] == cerveau.ATTAQUE_SURFACE and roles["AG"] == cerveau.ATTAQUE_SURFACE
    assert sorted(n for n, r in roles.items() if r == cerveau.APPEL) == ["MC", "MC2", "MOC"]  # 3 appelants en plus


def test_the_run_goes_into_the_box_or_stops_at_a_high_line(monkeypatch) -> None:
    players, ball = _team(), _ball()
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    bu = next(p for p in players if p.name == "BU")
    monkeypatch.setattr(cerveau, "respects_the_line", lambda p: True)
    seen = cerveau.perceive(bu, ball, players)
    intention = cerveau.decide(bu, cerveau.ATTAQUE_SURFACE, ball, seen, players, 1.0, {}, DERNIER_TIERS)
    assert in_penalty_area("home", intention.target) and intention.action == "attaquer la surface"
    # ligne haute : porteur à 30 m, avant-dernier défenseur à 25 m de la ligne de but ; cible ramenée à la ligne - 1 m
    players, ball = _team(holder_at=(75.0, 6.0)), _ball(at=Vec2(75.0, 6.0))
    for p in players:
        if p.name in ("D0", "D1"):
            p.position = Vec2(80.0, p.position.y)
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    bu = next(p for p in players if p.name == "BU")
    decide = lambda: cerveau.decide(bu, cerveau.ATTAQUE_SURFACE, ball, cerveau.perceive(bu, ball, players),  # noqa: E731
                                    players, 1.0, {}, DERNIER_TIERS)
    assert decide().target.x <= 80.0 - 1.0 + 1e-9 and ball.box_onside["BU"] is True
    # un seul tirage par désignation : gardé tant qu'il est désigné, même si le tirage changerait
    monkeypatch.setattr(cerveau, "respects_the_line", lambda p: False)
    assert decide().target.x <= 80.0 - 1.0 + 1e-9
    # nouvelle désignation : nouveau tirage ; s'il ne respecte pas la ligne, il va dans la surface (hors-jeu possible)
    ball.box_attack, ball.box_triggers = {}, {}
    ad = next(p for p in players if p.name == "AD")
    ad.position = ball.position = Vec2(50.0, 34.0)
    select_box_attackers(ball, players, 5.0)  # plus de déclenchement : tirage oublié
    assert "BU" not in ball.box_onside
    ad.position = ball.position = Vec2(75.0, 6.0)
    ball.box_attack = select_box_attackers(ball, players, 6.0)
    assert in_penalty_area("home", decide().target) and ball.box_onside["BU"] is False


def test_box_attack_changes_are_traced() -> None:
    from v2engine.match import _record_box_attack
    players, ball, records, last = _team(), _ball(), [], {}
    chosen = select_box_attackers(ball, players, 0.0)
    _record_box_attack(chosen, 1.0, last, records)
    _record_box_attack(chosen, 1.1, last, records)  # pas de changement : rien de plus
    _record_box_attack({}, 1.2, last, records)  # fin du déclenchement
    assert [(r.minute, r.team, r.players) for r in records] == [(1.0, "home", ("BU", "AG")), (1.2, "home", ())]


def test_in_a_full_scene_the_two_designated_players_attack_the_box_deterministically() -> None:
    def play() -> tuple[set[str], float, list[str]]:
        scene = Scene.full(_team(), holder="AD", start_s=60.0)
        seed_scene(7)
        run(scene, 0.1)
        first = {n for n, i in scene.intentions.items() if i.role == cerveau.ATTAQUE_SURFACE}
        before = box_distance("home", scene.get("AG").position)
        run(scene, 1.5)  # l'ailier a passé à l'avant-centre (receveur : remplacé par le milieu offensif, règle 31b1)
        return first, before - box_distance("home", scene.get("AG").position), scene.log

    first, second = play(), play()
    assert first[2] == second[2]  # mêmes empreintes à graine fixée
    assert first[0] == {"BU", "AG"}  # dans le pipeline réel : les deux désignés, et eux seuls
    # l'ailier opposé court vers la surface ; à l'allure de soutien tant que le centre n'est pas lancé (ticket
    # v2-realisme/L108a : 0,55 de sa vitesse max au lieu de la courbe Off the Ball, ≈ 2,5 m en 1,5 s depuis l'arrêt)
    assert first[1] > 2.0


# --- Cibles de course dans la surface (ticket v2-realisme/31c) ------------------------------------------------------
def _zones(chosen: dict, team: str = "home") -> dict[str, str]:
    return {n: a.zone for n, a in chosen.items() if a.team == team}


def test_each_attacker_gets_a_distinct_zone_by_poste_on_the_crosser_side() -> None:
    from v2engine.attaque_surface import FAR_POST, NEAR_POST, PENALTY_SPOT
    players = _team(bu_at=(92.0, 34.0), moc_at=(85.0, 30.0), defenders_in_box=1)  # surnombre : 3 désignés
    ball = _ball()
    chosen = select_box_attackers(ball, players, 0.0)
    assert _zones(chosen) == {"BU": NEAR_POST, "AG": FAR_POST, "MOC": PENALTY_SPOT}
    assert ball.box_triggers["home"].side == -1.0  # centreur côté y = 6
    # deux attaquants axiaux : ils se partagent les poteaux ; en surnombre, l'ailier opposé prend le point de penalty
    for in_box, expected in ((2, {"BU": NEAR_POST, "SA": FAR_POST}),
                             (1, {"BU": NEAR_POST, "SA": FAR_POST, "AG": PENALTY_SPOT})):
        players = [p for p in _team(defenders_in_box=in_box) if p.name != "MOC"] + [player("SA", x=88.0, y=45.0, poste="SA")]
        for p in players:
            if p.name == "BU":
                p.position = Vec2(88.0, 34.0)
        assert _zones(select_box_attackers(_ball(), players, 0.0)) == expected


def test_zones_are_kept_while_designated_and_the_side_survives_the_cross_flight() -> None:
    players, ball = _team(), _ball()
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    first = _zones(ball.box_attack)
    # centre en vol vers l'autre côté de l'axe : plus de déclenchement vrai, côté du centreur gardé (maintien de 2 s)
    ball.holder, ball.receiver, ball.last_pass_team = None, "MOC", "home"  # centre vers un non-désigné, dans la surface
    # receveur à 1 m de la trajectoire (2 m avant le L164b) : parti arrêté, au temps d'arrivée commun, il ne rattrapait
    # plus nulle part un centre à 20 m/s et visait son point d'arrêt, au bord du terrain (dans la zone de centre)
    next(p for p in players if p.name == "MOC").position = Vec2(98.0, 42.0)
    ball.position, ball.velocity = Vec2(96.0, 30.0), Vec2(2.0, 20.0)
    ball.box_attack = select_box_attackers(ball, players, 0.5)
    assert _zones(ball.box_attack) == first and ball.box_triggers["home"].side == -1.0


def test_the_run_targets_the_zone_and_stops_at_the_line_while_the_cross_has_not_left(monkeypatch) -> None:
    from v2engine.attaque_surface import zone_spot
    players, ball = _team(), _ball()
    ball.box_attack = select_box_attackers(ball, players, 0.0)
    monkeypatch.setattr(cerveau, "respects_the_line", lambda p: True)
    for name in ("BU", "AG"):
        p = next(q for q in players if q.name == name)
        intention = cerveau.decide(p, cerveau.ATTAQUE_SURFACE, ball, cerveau.perceive(p, ball, players), players, 1.0,
                                   {}, DERNIER_TIERS)
        line = cerveau.offside_line("home", ball.position, [q for q in players if q.team == "away"])
        spot = zone_spot("home", ball.box_attack[name].zone, -1.0)
        assert intention.target == cerveau.clamp_to_onside("home", spot, line)
        assert ball.box_attack[name].zone in intention.reason


def test_in_a_full_scene_three_attackers_reach_three_distinct_zones_onside(monkeypatch) -> None:
    from v2engine import attaque_surface
    from v2engine.attaque_surface import ZONE_REACHED_M, zone_spot
    # zones par défaut des postes : le choix de la zone libre (Off the Ball, ticket 31d) est testé à part ; course
    # directe, sans attente en retrait
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)
    monkeypatch.setattr(attaque_surface, "timing_probability", lambda note: 0.0)

    def play():
        players = _team(bu_at=(90.0, 34.0), moc_at=(84.0, 30.0), defenders_in_box=1)
        scene = Scene.full(players, holder="AD", start_s=60.0)
        scene.ball.next_decision_s = 62.5  # le centreur garde le ballon 2,5 s (tête levée, il attend ses appels)
        seed_scene(7)
        offside: list[str] = []
        respecting: set[str] = set()

        def watch(s: Scene) -> bool:  # tant que le porteur n'a pas joué (le hors-jeu se juge au départ du ballon)
            if s.ball.holder != "AD":
                return False
            respecting.update(n for n, kept in s.ball.box_onside.items() if kept)
            line = cerveau.offside_line("home", s.ball.position, [p for p in s.players if p.team == "away"])
            for name in s.ball.box_attack:
                p = s.get(name)
                if line is not None and s.ball.box_onside.get(name) and p.position.x > line + 0.05:
                    offside.append(name)
            return False

        seen: dict = {}

        def follow(s: Scene) -> bool:  # dernier état connu de l'attaque de la surface, et distance de chacun à sa zone
            watch(s)
            trigger = s.ball.box_triggers.get("home")
            if trigger is not None and s.ball.box_attack:
                zones = _zones(s.ball.box_attack)
                seen.setdefault("zones", zones)  # à la désignation
                gaps = {n: s.get(n).position.distance_to(zone_spot("home", z, trigger.side)) for n, z in zones.items()}
                seen.setdefault("start", gaps)
                best = seen.setdefault("best", {})
                best.update({n: min(g, best.get(n, g)) for n, g in gaps.items()})
            return False

        # 4 s : en pleine course, le centreur joue à la touche qui suit sa décision, le ballon à portée de pied (lot L17)
        run(scene, 4.0, follow)
        progress = {n: seen["start"][n] - g for n, g in seen["best"].items()}
        return seen["zones"], progress, offside, scene.log, respecting, scene.ball.holder

    first, second = play(), play()
    assert first[3] == second[3]  # mêmes empreintes à graine fixée
    zones, progress, offside, _, respecting, holder = first
    assert sorted(zones.values()) == ["point de penalty", "premier poteau", "second poteau"]  # jamais deux sur une zone
    assert set(progress) == {"BU", "AG", "MOC"} and all(gain > ZONE_REACHED_M for gain in progress.values())
    assert not offside  # qui respecte la ligne ne la dépasse pas tant que le centre n'est pas parti
    assert respecting and holder != "AD"  # au moins un respecte la ligne, et le ballon est parti (réserve A2 du 31c)
