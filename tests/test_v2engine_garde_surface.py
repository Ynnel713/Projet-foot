"""Garde derrière le ballon pendant l'attaque de la surface (ticket v2-realisme/31e)."""

from __future__ import annotations

from v2engine import attaque_surface, cerveau, decision
from v2engine.attaque_surface import (GUARD_BEHIND_BALL_M, GUARD_CUSHION_M, BoxGuard, guard_place,
                                      select_box_attackers, select_box_guard)
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.situation import DERNIER_TIERS

from tests.scenes import Scene, player, run, seed_scene


def _team(striker_at: tuple[float, float] = (48.0, 30.0), dc_count: int = 2, with_mdc: bool = True) -> list:
    """Le domicile attaque vers x = 105 ; l'ailier droit AD porte le ballon dans la zone de centre (y = 6). L'avant-centre
    adverse S est resté haut, dans la moitié du domicile."""
    home = [player("AD", x=92.0, y=6.0, poste="AD"), player("BU", x=80.0, y=34.0, poste="BU"),
            player("AG", x=80.0, y=58.0, poste="AG"), player("MOC", x=75.0, y=40.0, poste="MOC"),
            player("MC", x=68.0, y=28.0, poste="MC"),
            player("LB", x=62.0, y=60.0, poste="LB"), player("RB", x=66.0, y=8.0, poste="RB"),
            player("GK", x=5.0, y=34.0, poste="GK")]
    home += [player(f"DC{i}", x=55.0, y=y, poste="DC") for i, y in enumerate((26.0, 42.0)[:dc_count])]
    if with_mdc:
        home.append(player("MDC", x=60.0, y=34.0, poste="MDC"))
    away = [player(f"D{i}", "away", x=x, y=y, poste="DC") for i, (x, y) in enumerate([(97.0, 30.0), (95.0, 40.0)])]
    away += [player("D8", "away", x=88.0, y=12.0, poste="LB"), player("M", "away", x=80.0, y=34.0, poste="MC"),
             player("S", "away", x=striker_at[0], y=striker_at[1], poste="BU"),
             player("G", "away", x=103.0, y=34.0, poste="GK")]
    for p in home:
        if p.name == "MC":
            p.role = "mezzala"
    return home + away


def _ball() -> BallState:
    return BallState(position=Vec2(92.0, 6.0), velocity=Vec2(0.0, 0.0), holder="AD")


def _select(players: list, ball: BallState, now: float = 0.0) -> dict:
    ball.box_attack = select_box_attackers(ball, players, now)
    ball.box_guard = select_box_guard(ball, players, now)
    return ball.box_guard


def _always_stays(monkeypatch) -> None:
    monkeypatch.setattr(attaque_surface, "leave_probability", lambda p: 0.0)


def test_two_central_defenders_and_the_holding_midfielder_form_the_guard(monkeypatch) -> None:
    _always_stays(monkeypatch)
    players, ball = _team(), _ball()
    guard = _select(players, ball)
    assert sorted(guard) == ["DC0", "DC1", "MDC"]
    assert {guard[n].slot for n in ("DC0", "DC1")} == {"défense"} and guard["MDC"].slot == "milieu"
    assert not set(guard) & set(ball.box_attack)  # jamais un attaquant de surface
    assert _select(players, BallState(position=Vec2(50.0, 34.0), velocity=Vec2(0.0, 0.0), holder="MC")) == {}


def test_missing_postes_fall_back_to_the_far_fullback_then_the_deepest_player(monkeypatch) -> None:
    _always_stays(monkeypatch)
    # un seul central : le latéral du côté opposé au ballon (LB, y = 60 ; ballon à y = 6) complète la défense ; sans MDC,
    # le milieu de la garde est le MC (sa catégorie mezzala passe après les rôles défensifs, mais il est seul)
    guard = _select(_team(dc_count=1, with_mdc=False), _ball())
    assert sorted(guard) == ["DC0", "LB", "MC"] and guard["LB"].slot == "défense"


def test_the_guard_is_kept_while_the_trigger_lasts_and_dropped_on_a_loss(monkeypatch) -> None:
    _always_stays(monkeypatch)
    players, ball = _team(), _ball()
    _select(players, ball)
    for p in players:  # le latéral opposé recule, plus bas que le central DC1 : la garde ne change pas pour autant
        if p.name == "LB":
            p.position = Vec2(40.0, 60.0)
    assert sorted(_select(players, ball, 0.5)) == ["DC0", "DC1", "MDC"]
    ball.holder = "D8"  # perte : plus de déclenchement, plus de garde
    assert _select(players, ball, 0.6) == {}


def test_teamwork_one_draw_per_designation_the_undisciplined_one_goes_up(monkeypatch) -> None:
    players, ball = _team(), _ball()
    monkeypatch.setattr(attaque_surface, "leave_probability", lambda p: 1.0)  # indiscipliné : il monte quand même
    guard = _select(players, ball)
    assert all(not g.stays for g in guard.values())
    monkeypatch.setattr(attaque_surface, "leave_probability", lambda p: 0.0)  # tirage gardé tant qu'il est désigné
    assert all(not g.stays for g in _select(players, ball, 0.1).values())


def test_guards_never_call_and_the_far_fullback_stays_during_the_box_attack(monkeypatch) -> None:
    _always_stays(monkeypatch)
    players, ball = _team(), _ball()
    for p in players:  # le milieu défensif pourrait appeler (relayeur), le latéral opposé aussi (ballon de l'autre côté)
        if p.name == "MDC":
            p.role = "milieu relayeur"
    roles: dict[str, str] = {}
    for i in range(16):  # 2,4 s : plus que tout délai d'appel
        now = 60.0 + i * 0.15
        _select(players, ball, now)
        roles = {p.name: cerveau.think(p, ball, players, now / 60.0, {}, DERNIER_TIERS).role
                 for p in players if p.team == "home" and p.name not in ("AD", "GK")}
    assert roles["DC0"] == roles["DC1"] == roles["MDC"] == cerveau.GARDE
    assert roles["LB"] == cerveau.TENIR  # pas d'appel du latéral opposé pendant l'attaque de la surface
    # le latéral opposé n'est retiré du classement des appelants que pendant le déclenchement
    lb = next(p for p in players if p.name == "LB")
    lb.position = Vec2(94.0, 60.0)  # devant le ballon, côté opposé
    assert cerveau._call_rank(lb, ball, {}, 62.4, 1.0) is None
    ball.box_triggers.clear()
    assert cerveau._call_rank(lb, ball, {}, 62.4, 1.0) is not None


def test_guard_place_behind_the_ball_and_goal_side_of_the_striker_left_high() -> None:
    players, ball = _team(), _ball()
    by = {p.name: p for p in players}
    ball.box_guard = {"DC0": BoxGuard("home", "défense", True), "DC1": BoxGuard("home", "défense", True),
                      "MDC": BoxGuard("home", "milieu", True)}
    # DC0 (y = 26) est le plus proche de S (48, 30) : il se place entre lui et son but ; DC1 descend à la même hauteur
    target, covered = guard_place(by["DC0"], Vec2(55.0, 26.0), ball, players)
    assert covered == "S" and target.x <= 48.0 - GUARD_CUSHION_M + 1e-9 and abs(target.y - 30.0) < 1.0
    target, covered = guard_place(by["DC1"], Vec2(55.0, 42.0), ball, players)
    assert covered is None and target == Vec2(48.0 - GUARD_CUSHION_M, 42.0)
    # le milieu de la garde ne suit pas l'attaquant : seulement 10 m au moins derrière le ballon
    assert guard_place(by["MDC"], Vec2(60.0, 34.0), ball, players) == (Vec2(60.0, 34.0), None)
    assert guard_place(by["MDC"], Vec2(88.0, 34.0), ball, players)[0].x == 92.0 - GUARD_BEHIND_BALL_M
    # adversaire le plus avancé dans sa propre moitié : personne ne le marque, la garde reste 3 m côté but
    players = _team(striker_at=(70.0, 30.0))
    by = {p.name: p for p in players}
    assert guard_place(by["DC0"], Vec2(55.0, 26.0), ball, players) == (Vec2(55.0, 26.0), None)
    assert guard_place(by["DC0"], Vec2(75.0, 26.0), ball, players)[0].x == 70.0 - GUARD_CUSHION_M


def _guarded(scene: Scene) -> tuple[int, int]:
    """Joueurs de champ du domicile derrière le ballon (porteur exclu), et derrière l'adversaire de champ le plus avancé."""
    field = [p for p in scene.players if p.team == "home" and p.poste != "GK" and p.name != scene.ball.holder]
    deepest = min(p.position.x for p in scene.players if p.team == "away" and p.poste != "GK")
    return (sum(1 for p in field if p.position.x < scene.ball.position.x),
            sum(1 for p in field if p.position.x < deepest))


def test_in_a_full_scene_the_guard_holds_and_covers_the_striker_deterministically(monkeypatch) -> None:
    # ticket v2-realisme/43g : le centreur ne lit pas les coureurs qui arrivent (horizon nul), pour que le déclenchement
    # dure toute la scène (4 s) : ce test porte sur la garde, pas sur le moment du centre (centre plus tôt : scène écourtée)
    monkeypatch.setattr(decision, "CROSS_RUNNER_HORIZON_S", 0.0)

    def play() -> tuple[list[tuple[int, int]], list[float], list[str]]:
        scene = Scene.full(_team(), holder="AD", start_s=60.0)
        # 7 avant le lot v2-realisme/L42b, 4 avant le L195 (point de réception : le centre part plus tôt, 33 pas) ; la garde
        # tient de même sur les graines 0 à 19, avant comme après. format-court/03a : l'ailier, moins harcelé, centre plus tôt ; sur 40
        # graines, la garde tient autant de fois qu'avant, mais 7 scènes durent les 40 pas (23 avant), dont la graine 0
        # format-court/03b : la graine 0 n'en fait plus partie ; sur 40 graines, 6 scènes entières (7 avant), et la garde tient pareil
        # (trois derrière 40 fois, centraux côté but 40 fois, deux couvrent 33 fois contre 32)
        # format-court/1.13 (ligne adverse plus basse, attaquants en jeu) : 18 scènes entières sur 40, sans la 6, avec la 0 (14 avant) ;
        # trois derrière 40 fois, centraux côté but 40 fois, deux couvrent 33 fois contre 29
        seed_scene(0)
        counts: list[tuple[int, int]] = []
        gaps: list[float] = []  # cible des deux centraux moins (adversaire le plus avancé - 3 m), à chaque pas

        def watch(s: Scene) -> bool:
            if s.ball.box_triggers.get("home") is not None:
                counts.append(_guarded(s))
                deepest = min(p.position.x for p in s.players if p.team == "away" and p.poste != "GK")
                gaps.extend([s.intentions[n].target.x - (deepest - GUARD_CUSHION_M) for n in ("DC0", "DC1")
                             if s.intentions[n].role == cerveau.GARDE])
            return False

        run(scene, 4.0, watch)
        return counts, gaps, scene.log

    first, second = play(), play()
    assert first[2] == second[2]  # mêmes empreintes à graine fixée
    assert len(first[0]) == 40 and all(behind >= 3 for behind, _ in first[0])  # jamais moins de 3 derrière le ballon
    # les deux centraux de la garde visent toujours le côté but de l'attaquant resté haut (positions du pas précédent :
    # l'attaquant recule pendant le pas, d'où la marge de 0,5 m)
    assert len(first[1]) == 80 and max(first[1]) <= 0.5
    assert all(covering >= 2 for _, covering in first[0][25:])  # en 2,5 s, deux joueurs au moins le couvrent
