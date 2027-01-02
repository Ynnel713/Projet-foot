"""Tests du bloc de référence dynamique V2 (ticket v2-collectif/04) : le bloc suit le ballon, change de forme selon
la situation, Positioning règle l'erreur de placement et Teamwork l'écart toléré. Et la hauteur de la ligne défensive
sans ballon (ticket v2-collectif/05)."""

from __future__ import annotations

import dataclasses
import math
import random
import statistics

from v2engine.ball_state import BallState
from v2engine.bloc import (
    BLOCK_SHIFT, LINE_HEIGHT_M, LINE_LAG_MAX_S, LINE_MAX_WITH_BALL_M, LINE_MIN_WITH_BALL_M, PRESSURE_STEP_M,
    GAP_DEF_MID_M, GAP_MID_ATT_M, POSITIONING_REDRAW_S, SHAPE_WITH_BALL, SHAPE_WITHOUT_BALL, Bloc, line_lag_s,
    holds_place, positioning_error_m, return_share, return_time_s, ARRIVAL_M, BUILD_UP_RAMP_S, _build_up_place,
    teamwork_tolerance_m, with_ball_line,
)
from v2engine.cerveau import REPLACEMENT, think
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.offside import TRAP_DEPTH_M
from v2engine.situation import DEFENSE_PLACEE, POSSESSION_INSTALLEE, TRANSITION_OFFENSIVE


def _p(name: str, x: float, y: float, poste: str = "MC", team: str = "home", **attrs: int) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=attrs or None)


# 4-4-2 simplifiée : défense à x = 18, milieu à 32, attaque à 45 ; largeur de 16 à 52 m.
TEAM = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 18, y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
        + [_p(f"M{i}", 32, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 45, y, poste="BU") for i, y in enumerate((28, 40))])
CENTER_BALL = Vec2(52.5, 34.0)


def _dims(bloc: Bloc, ball: Vec2, situation: str) -> tuple[float, float, Vec2]:
    pts = [bloc.reference(p, ball, situation) for p in TEAM if p.poste != "GK"]
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return max(xs) - min(xs), max(ys) - min(ys), Vec2(sum(xs) / len(xs), sum(ys) / len(ys))


def test_the_shape_follows_the_situation() -> None:
    bloc = Bloc.from_players(TEAM)
    length, width, _ = _dims(bloc, CENTER_BALL, DEFENSE_PLACEE)
    assert math.isclose(length, SHAPE_WITHOUT_BALL[0]) and math.isclose(width, SHAPE_WITHOUT_BALL[1])
    length, width, _ = _dims(bloc, CENTER_BALL, POSSESSION_INSTALLEE)
    # avec ballon, 42 m avant le resserrement des écarts entre lignes (ticket v2-realisme/09e) : 14 m puis 13 m de départ,
    # x 42/27, soit 21,8 m ramenés à 15 m et 20,2 m ramenés à 20 m
    scale = SHAPE_WITH_BALL[0] / 27.0
    expected = SHAPE_WITH_BALL[0] - (14.0 * scale - GAP_DEF_MID_M[1]) - (13.0 * scale - GAP_MID_ATT_M[1])
    assert math.isclose(length, expected) and math.isclose(width, SHAPE_WITH_BALL[1])


def test_the_block_slides_with_the_ball_more_in_length_than_in_width() -> None:
    bloc = Bloc.from_players(TEAM)
    _, _, center = _dims(bloc, CENTER_BALL, DEFENSE_PLACEE)
    _, _, moved = _dims(bloc, CENTER_BALL + Vec2(10.0, 10.0), DEFENSE_PLACEE)
    assert math.isclose(moved.x - center.x, 10.0 * BLOCK_SHIFT[0])
    # sans ballon, le coulissement (ticket v2-realisme/10e) tire le bloc plus loin vers le ballon que BLOCK_SHIFT seul ;
    # avec ballon, le décalage en largeur reste BLOCK_SHIFT
    assert moved.y - center.y > 10.0 * BLOCK_SHIFT[1] + 0.5
    # transition offensive : avec ballon, sans la largeur tenue de la possession installée et du dernier tiers (ticket
    # v2-realisme/09b), qui retient le joueur le plus large du côté opposé dans son couloir extérieur
    _, _, center = _dims(bloc, CENTER_BALL, TRANSITION_OFFENSIVE)
    _, _, moved = _dims(bloc, CENTER_BALL + Vec2(10.0, 10.0), TRANSITION_OFFENSIVE)
    assert math.isclose(moved.y - center.y, 10.0 * BLOCK_SHIFT[1])


def test_the_block_slides_toward_the_ball_side_and_the_far_side_tucks_in() -> None:
    # ticket 10e : ballon sur la touche (y = 66) ; D3 (y = 52) est côté ballon, D0 (y = 16) côté opposé
    from v2engine.bloc import SLIDE_BALL_SIDE, SLIDE_FAR_TUCK, slide_offset
    bloc = Bloc.from_players(TEAM)
    ball = Vec2(52.5, 66.0)
    ref = {p.name: bloc.reference(p, ball, DEFENSE_PLACEE) for p in TEAM if p.poste != "GK"}
    lateral = {"D0": -20.0, "D3": 20.0}  # écart au centre du bloc, forme 40 m de large (TEAM : 16 à 52, mise à l'échelle)
    assert math.isclose(slide_offset(lateral["D3"], 32.0), (SLIDE_BALL_SIDE - BLOCK_SHIFT[1]) * 32.0)
    assert math.isclose(slide_offset(lateral["D0"], 34.0), 20.0 * SLIDE_FAR_TUCK)  # ballon sur la touche : rentrée pleine
    assert math.isclose(slide_offset(lateral["D0"], 17.0), 20.0 * SLIDE_FAR_TUCK / 2.0)  # à mi-chemin : moitié
    assert slide_offset(0.0, 32.0) == 0.0 and slide_offset(15.0, 0.0) == 0.0
    plain = {n: ref[n].y - slide_offset(lateral[n], 32.0) for n in lateral}  # place d'avant le 10e
    assert ref["D3"].y > plain["D3"] + 1.0  # latéral côté ballon : plus près du ballon
    assert ref["D3"].y <= ball.y + 1e-9  # mais jamais au-delà du ballon vers la touche (réserve A1 de l'expert)
    near = bloc.reference(next(p for p in TEAM if p.name == "D3"), Vec2(52.5, 50.0), DEFENSE_PLACEE)
    # ballon plus à l'intérieur que sa place d'avant le 10e (34 + 0,3 x 16 + 20 = 58,8) : le coulissement ne l'écarte pas plus
    assert math.isclose(near.y, 34.0 + BLOCK_SHIFT[1] * 16.0 + 20.0)
    assert abs(ref["D0"].y - 34.0) < abs(plain["D0"] - 34.0)  # latéral opposé : plus près de l'axe
    width = max(p.y for p in ref.values()) - min(p.y for p in ref.values())
    assert width < SHAPE_WITHOUT_BALL[1] - 2.0  # bloc compressé côté ballon
    # ballon dans l'axe : rien ne change
    assert all(slide_offset(x, 0.0) == 0.0 for x in (-20.0, 0.0, 20.0))


def test_the_central_midfield_slides_as_one_line_with_the_ball_and_crosses_the_axis() -> None:
    # format-court/1.06 : les milieux axiaux suivent le ballon à `MIDFIELD_SLIDE`, des deux côtés, sans se resserrer
    from v2engine.bloc import MIDFIELD_SLIDE, SLIDING_MIDFIELD
    assert SLIDING_MIDFIELD == {"MDC", "MC", "MOC"}
    for poste in sorted(SLIDING_MIDFIELD):
        team = [dataclasses.replace(p, poste=poste) if p.name.startswith("M") else p for p in TEAM]
        bloc, mids = Bloc.from_players(team), [p for p in team if p.name.startswith("M")]
        centre = [bloc.reference(p, CENTER_BALL, DEFENSE_PLACEE) for p in mids]
        for y in (4.0, 20.0, 48.0, 64.0):
            moved = [bloc.reference(p, Vec2(52.5, y), DEFENSE_PLACEE) for p in mids]
            inside = [(a, b) for a, b in zip(centre[1:3], moved[1:3])]  # les deux du centre : jamais au-delà du ballon ici
            assert all(math.isclose(b.y - a.y, MIDFIELD_SLIDE * (y - 34.0)) for a, b in inside)
        # parti plus loin de l'axe, `BLOCK_SHIFT` seul ne le lui fait pas franchir, et l'ancienne garde le ramènerait à 33 m
        own = [dataclasses.replace(p, home_target=Vec2(32, 22)) if p.name == "M1" else p for p in team]
        wide, mover = Bloc.from_players(own), next(p for p in own if p.name == "M1")
        still, far = (wide.reference(mover, Vec2(52.5, y), DEFENSE_PLACEE).y for y in (34.0, 64.0))
        assert still + BLOCK_SHIFT[1] * 30.0 < 33.0 and math.isclose(far - still, MIDFIELD_SLIDE * 30.0) and far > 34.0  # il franchit l'axe
        near = bloc.reference(mids[3], Vec2(52.5, 56.0), DEFENSE_PLACEE)
        assert math.isclose(near.y, centre[3].y + BLOCK_SHIFT[1] * 22.0)  # déjà au-delà du ballon : le glissement n'ajoute rien
        with_ball = bloc.reference(mids[1], Vec2(52.5, 64.0), TRANSITION_OFFENSIVE).y - bloc.reference(mids[1], CENTER_BALL, TRANSITION_OFFENSIVE).y
        assert math.isclose(with_ball, BLOCK_SHIFT[1] * 30.0)  # avec ballon : inchangé
    away = [dataclasses.replace(p, team="away", home_target=Vec2(105.0 - p.home_target.x, 68.0 - p.home_target.y)) for p in TEAM]
    other, home = Bloc.from_players(away), Bloc.from_players(TEAM)
    for p, q in zip(TEAM, away):  # même loi pour l'équipe à l'extérieur, en miroir
        a, b = home.reference(p, Vec2(52.5, 64.0), DEFENSE_PLACEE), other.reference(q, Vec2(52.5, 4.0), DEFENSE_PLACEE)
        assert p.poste == "GK" or math.isclose(a.y, 68.0 - b.y)
    bloc = Bloc.from_players(TEAM)
    walk = [bloc.reference(TEAM[8], Vec2(52.5, 34.0 + 0.1 * k), DEFENSE_PLACEE).y for k in range(341)]  # aucun saut, limite côté ballon comprise
    assert all(0.0 <= v - u <= 0.1 + 1e-9 for u, v in zip(walk, walk[1:]))
    back = bloc.reference(TEAM[1], Vec2(52.5, 66.0), DEFENSE_PLACEE)
    assert back.y <= 33.0 + 1e-9  # un défenseur du côté opposé garde son côté de l'axe


def test_the_block_tightens_at_the_loss_and_hands_over_to_set_defence_without_a_jump() -> None:
    # ticket 10m2 (lot L03) : à la perte (transition défensive), la place de référence est déjà la forme sans ballon avec
    # le coulissement du 10e ; au passage en défense placée, elle ne saute pas (même place, moins de 2 m d'écart)
    from v2engine.situation import TRANSITION_DEFENSIVE
    bloc = Bloc.from_players(TEAM)
    for ball in (CENTER_BALL, Vec2(60.0, 60.0), Vec2(40.0, 8.0)):
        with_ball = _dims(bloc, ball, POSSESSION_INSTALLEE)
        at_loss = _dims(bloc, ball, TRANSITION_DEFENSIVE)
        assert at_loss[1] < with_ball[1] - 4.0  # plus étroit que la forme avec ballon (46 m visés contre 40)
        for p in TEAM:
            if p.poste != "GK":
                jump = bloc.reference(p, ball, TRANSITION_DEFENSIVE).distance_to(bloc.reference(p, ball, DEFENSE_PLACEE))
                assert jump < 2.0


def test_the_far_side_tightens_but_stays_occupied() -> None:
    bloc = Bloc.from_players(TEAM)
    ys = [bloc.reference(p, Vec2(52.5, 0.0), DEFENSE_PLACEE).y for p in TEAM if p.poste != "GK"]
    assert max(ys) > 34.0  # ballon contre la touche du bas : il reste du monde au-delà de l'axe


def test_the_block_never_goes_behind_its_own_goal_line_and_the_keeper_keeps_his_place() -> None:
    bloc = Bloc.from_players(TEAM)
    assert min(bloc.reference(p, Vec2(0.0, 34.0), POSSESSION_INSTALLEE).x for p in TEAM if p.poste != "GK") >= 5.0 - 1e-9
    assert bloc.reference(TEAM[0], Vec2(80.0, 10.0), DEFENSE_PLACEE) == TEAM[0].home_target


def test_positioning_and_teamwork_follow_validated_points() -> None:
    # note médiane (62) -> valeur de base, 55 avant le ticket v2-realisme/24 ; extrêmes inchangés
    for note, error, tolerance in ((99, 0.5, 2.0), (62, 2.0, 5.0), (11, 4.0, 9.0)):
        player = _p("X", 30, 30, Positioning=note, Teamwork=note)
        assert math.isclose(positioning_error_m(player), error) and math.isclose(teamwork_tolerance_m(player), tolerance)


def test_positioning_error_glides_from_one_draw_to_the_next_without_jumping_and_stays_bounded() -> None:
    # ticket v2-realisme/L116 : tirée toutes les 5 s comme avant, mais elle glisse d'un tirage au suivant au lieu de
    # sauter ; en un pas de 0,1 s, la cible bouge de π/10 x 0,1 x √(8² + 8²) ≈ 0,36 m au plus (note 11), sous le seuil
    # de 1 m d'un « saut de cible » ; même borne qu'avant (deux fois l'erreur moyenne, 8 m à la note 11)
    random.seed(1)
    bloc = Bloc.from_players(TEAM)
    player = _p("M0", 32, 16, Positioning=11)
    ref = bloc.reference(player, CENTER_BALL, DEFENSE_PLACEE)
    errors = [bloc.target(player, CENTER_BALL, DEFENSE_PLACEE, 0.0) - ref]
    previous, following, drawn_s = bloc.errors["M0"]  # les deux premiers tirages
    errors += [bloc.target(player, CENTER_BALL, DEFENSE_PLACEE, 0.1 * k) - ref for k in range(1, 51)]
    assert drawn_s == 0.0 and errors[0].distance_to(previous) < 1e-9  # au tirage, l'erreur est le tirage lui-même
    assert errors[50].distance_to(following) < 1e-9  # 5 s plus tard, elle a rejoint le tirage suivant
    assert max(a.distance_to(b) for a, b in zip(errors, errors[1:])) <= math.pi / 10.0 * 0.1 * 8.0 * math.sqrt(2.0) + 1e-9
    later = [bloc.target(player, CENTER_BALL, DEFENSE_PLACEE, 0.1 * k) - ref for k in range(51, 1000)]
    assert all(e.length() <= 8.0 + 1e-9 for e in errors + later)
    assert bloc.errors["M0"][2] == 95.0  # un tirage toutes les 5 s, sans dériver
    assert POSITIONING_REDRAW_S == 5.0


def test_the_glide_keeps_the_size_of_the_error_and_positioning_still_ranks_players() -> None:
    # le carré moyen de l'erreur reste celui des tirages (4/3 de l'erreur moyenne au carré), à la borne près
    # (environ 1 % de moins) : le glissement n'affaiblit pas Positioning (ticket v2-realisme/L116)
    random.seed(3)
    rms = {}
    for note in (99, 62, 11):
        bloc = Bloc.from_players(TEAM)
        values = [bloc.placement_error(player, t).length() ** 2
                  for player in (_p(f"X{i}", 30, 30, Positioning=note) for i in range(1000))
                  for t in (0.0, 1.7, 3.4, 5.1, 6.8)]
        rms[note] = math.sqrt(statistics.fmean(values))
        expected = math.sqrt(4.0 / 3.0) * positioning_error_m(_p("X", 30, 30, Positioning=note))
        assert abs(rms[note] / expected - 1.0) < 0.03
    assert rms[99] < rms[62] < rms[11]


def test_teamwork_decides_whether_he_holds_or_goes_back() -> None:
    random.seed(2)
    bloc = Bloc.from_players(TEAM)
    ball = BallState(position=Vec2(95.0, 34.0), velocity=Vec2(0.0, 0.0), holder=None)
    intensity = {}
    for teamwork, expected in ((99, "se replacer"), (11, "tenir sa place")):
        player = _p("M0", 32, 16, Positioning=99, Teamwork=teamwork)
        ref = bloc.reference(player, ball.position, DEFENSE_PLACEE)
        player.position = ref + Vec2(0.0, 5.0)  # 5 m de sa place : au-delà de 2 m, en deçà de 9 m
        others = [_p("Y", 90.0, 34.0, team="home"), _p("Z", 20.0, 34.0, team="away")]  # plus proches du ballon
        intention = think(player, ball, [player, *others], 1.0, None, DEFENSE_PLACEE, bloc)
        assert intention.role == REPLACEMENT and intention.action == expected
        assert intention.target.distance_to(ref) <= 2.0  # il vise sa place dans les deux cas (L119), erreur comprise
        intensity[teamwork] = intention.intensity
    # L128 : le peu discipliné revient à la même allure (Work Rate) ; Teamwork décide seulement l'étiquette
    assert math.isclose(intensity[99], intensity[11]) and intensity[11] > 0.0


def test_positioning_only_acts_without_the_ball() -> None:  # placement défensif de zone (règle R3)
    bloc = Bloc.from_players(TEAM)
    player = _p("M0", 32, 16, Positioning=11)
    assert bloc.target(player, CENTER_BALL, POSSESSION_INSTALLEE, 0.0) == bloc.reference(player, CENTER_BALL, POSSESSION_INSTALLEE)


def test_the_block_moves_up_when_the_team_has_the_ball() -> None:
    bloc = Bloc.from_players(TEAM)
    _, _, without = _dims(bloc, CENTER_BALL, DEFENSE_PLACEE)
    _, _, with_ball = _dims(bloc, CENTER_BALL, POSSESSION_INSTALLEE)
    assert with_ball.x > without.x
    away = _p("B", 80, 30, team="away")
    away_bloc = Bloc.from_players([away, _p("B2", 70, 40, team="away")])
    assert away_bloc.reference(away, CENTER_BALL, POSSESSION_INSTALLEE).x < away_bloc.reference(away, CENTER_BALL, DEFENSE_PLACEE).x


def test_the_keeper_always_goes_back_to_his_place() -> None:
    bloc = Bloc.from_players(TEAM)
    keeper = _p("GK", 5, 34, poste="GK", Positioning=11, Teamwork=11)
    keeper.position = Vec2(8.0, 34.0)  # 3 m de sa place, bien en deçà de la tolérance de Teamwork 11
    assert bloc.replacement(keeper, CENTER_BALL, DEFENSE_PLACEE, 0.0) == keeper.home_target


def test_his_return_pace_grows_with_his_gap_to_his_place() -> None:  # tickets v2-realisme/L119 et L128
    random.seed(3)
    bloc = Bloc.from_players(TEAM)
    player = _p("M0", 32, 16, Positioning=99, Teamwork=55)
    tolerance = teamwork_tolerance_m(player)
    place = bloc.target(player, CENTER_BALL, DEFENSE_PLACEE, 0.0)
    shares = []
    for gap in (0.0, 0.25, 0.5, ARRIVAL_M, tolerance, tolerance + 3.0):
        player.position = place + Vec2(0.0, gap)
        assert bloc.replacement(player, CENTER_BALL, DEFENSE_PLACEE, 0.0) == place  # toujours sa place, sans seuil
        shares.append(return_share(player, place))
        assert holds_place(player, place) == (gap <= tolerance)  # étiquette seulement (Teamwork)
    # L128 : proportionnelle sur le dernier mètre (`ARRIVAL_M`), pleine allure de retour au-delà
    assert shares[0] == 0.0 and abs(shares[2] - 0.5) < 1e-9 and shares[3] == shares[4] == shares[5] == 1.0
    assert shares[0] < shares[1] < shares[2] < shares[3]


def test_teamwork_no_longer_sets_his_return_pace() -> None:  # ticket v2-realisme/L128 (double comptage du L126)
    place = Vec2(30.0, 20.0)
    for gap in (0.3, 0.8, 1.5, 3.0, 6.0, 12.0):
        shares = set()
        for teamwork in (11, 55, 99):
            player = _p("M0", 30.0, 20.0 + gap, Teamwork=teamwork)
            shares.add(return_share(player, place))
        assert len(shares) == 1  # même écart, même part, quelle que soit sa discipline


def test_work_rate_still_sets_his_return_pace_at_every_gap() -> None:  # ticket v2-realisme/L128 (sens de Work Rate)
    from v2engine.defense import replacement_intensity
    place = Vec2(30.0, 20.0)
    for gap in (0.3, 0.8, 1.5, 3.0, 6.0, 12.0):
        paces = []
        for work_rate in (11, 55, 99):
            player = _p("M0", 30.0, 20.0 + gap, **{"Work Rate": work_rate})
            for with_ball in (False, True):
                paces.append(replacement_intensity(player, with_ball) * return_share(player, place))
        assert paces[0] < paces[2] < paces[4] and paces[1] < paces[3] < paces[5]


def test_he_follows_his_sliding_place_without_holding_a_point() -> None:  # L119 : plus de point tenu (L98)
    random.seed(4)
    lags = {}
    for teamwork in (99, 11):
        bloc = Bloc.from_players(TEAM)
        player = _p("M0", 32, 16, Positioning=99, Teamwork=teamwork)
        player.position = bloc.reference(player, CENTER_BALL, DEFENSE_PLACEE)
        allure_mps, dt = 4.0, 0.1
        for step in range(1, 61):  # sa place glisse en largeur, le ballon change de côté à 3 m/s
            ball = CENTER_BALL + Vec2(0.0, 0.3 * step)
            place = bloc.replacement(player, ball, DEFENSE_PLACEE, dt * step)
            to_place = place - player.position
            run = min(to_place.length(), allure_mps * return_share(player, place) * dt)
            assert run > 0.0  # il suit sa place à chaque pas : ni arrêt ni saut
            player.position = player.position + to_place.normalized() * run
        lags[teamwork] = player.position.distance_to(place)
    # L128 : sa discipline ne règle plus son allure (sa place, elle, dépend encore un peu de Teamwork, L114)
    assert abs(lags[99] - lags[11]) < 0.05
    assert lags[99] < ARRIVAL_M  # il colle à sa place


def test_a_still_place_brings_him_back_without_a_hold() -> None:  # tickets v2-realisme/L119 et L128
    random.seed(5)
    bloc = Bloc.from_players(TEAM)
    player = _p("M0", 32, 16, Positioning=99, Teamwork=11)
    place = bloc.target(player, CENTER_BALL, DEFENSE_PLACEE, 0.0)
    player.position = place + Vec2(0.0, 4.0)  # dans sa tolérance de 9 m : il revient quand même
    assert bloc.replacement(player, CENTER_BALL, DEFENSE_PLACEE, 0.0) == place
    assert holds_place(player, place) and return_share(player, place) == 1.0  # L128 : pleine allure au-delà de 1 m
    player.position = place + Vec2(0.0, 0.4)  # dans le dernier mètre : il ralentit sans s'arrêter
    assert 0.0 < return_share(player, place) < 0.5


def test_his_return_has_no_memory_of_what_he_did_before() -> None:  # L119 : plus de point tenu oublié ni repris
    random.seed(6)
    bloc = Bloc.from_players(TEAM)
    player = _p("M0", 32, 16, Positioning=99, Teamwork=11)
    player.position = bloc.reference(player, CENTER_BALL, DEFENSE_PLACEE) + Vec2(0.0, 3.0)
    first = bloc.replacement(player, CENTER_BALL, DEFENSE_PLACEE, 0.0)
    ball = CENTER_BALL + Vec2(0.0, 6.0)  # sa place a glissé pendant qu'il tenait un autre rôle
    player.position = bloc.reference(player, ball, DEFENSE_PLACEE) + Vec2(0.0, -3.0)
    after = bloc.replacement(player, ball, DEFENSE_PLACEE, 2.0)
    assert after == bloc.target(player, ball, DEFENSE_PLACEE, 2.0) and after != first  # sa place du moment


def test_the_last_line_stays_five_metres_from_goal_whatever_the_shape() -> None:
    lopsided = [_p(f"D{i}", 18, y, poste="DC") for i, y in enumerate((20, 34, 48))] + [
        _p(f"M{i}", 32, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 45, y, poste="BU") for i, y in enumerate((20, 34, 48))]
    bloc = Bloc.from_players(lopsided)
    for ball_x, situation in ((0.0, DEFENSE_PLACEE), (0.0, POSSESSION_INSTALLEE), (105.0, POSSESSION_INSTALLEE)):
        xs = [bloc.reference(p, Vec2(ball_x, 34.0), situation).x for p in lopsided]
        assert min(xs) >= 5.0 - 1e-9 and max(xs) <= 100.0 + 1e-9


def test_a_team_without_outfield_players_keeps_its_places() -> None:
    keeper = _p("GK", 5, 34, poste="GK")
    assert Bloc.from_players([keeper]).reference(keeper, CENTER_BALL, DEFENSE_PLACEE) == keeper.home_target


def test_runs_start_from_the_place_in_the_block() -> None:
    from v2engine.off_ball import choose_space
    random.seed(4)
    player = _p("M0", 32, 16, **{"Off the Ball": 99})
    anchor = Vec2(70.0, 40.0)
    assert choose_space(player, [_p("Z", 0.0, 0.0, team="away")], 1.0, anchor).distance_to(anchor) <= 16.0


def test_the_block_is_wired_in_the_match_and_stays_deterministic() -> None:
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine.match import simulate_match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    traces = []
    for _ in range(2):
        random.seed(20260925)
        traces.append(simulate_match(clubs[4], clubs[5], duration_minutes=2.0))
    actions = {p.intention.action for tick in traces[0].ticks for p in tick.players}
    assert "tenir sa place" in actions
    assert [[(p.position.x, p.position.y) for p in t.players] for t in traces[0].ticks] == \
        [[(p.position.x, p.position.y) for p in t.players] for t in traces[1].ticks]


# --- Hauteur de la ligne défensive sans ballon (ticket v2-collectif/05) ---------------------------------------------
def _line_case(holder_gap: float | None, striker_x: float = 100.0, defender_pace: int = 60, striker_pace: int = 60):
    """Domicile défend (TEAM, ballon au centre tenu par l'extérieur) ; `holder_gap` : distance du défenseur domicile le
    plus proche au porteur (None : ballon en vol)."""
    team = [_p(p.name, p.home_target.x, p.home_target.y, poste=p.poste) for p in TEAM]
    for p in team:
        if p.name.startswith("D"):
            p.pace = defender_pace
        p.position = Vec2(10.0, 5.0) if p.name != "M1" else Vec2(52.5 - (holder_gap or 30.0), 34.0)
    holder = _p("H", 52.5, 34.0, team="away")
    striker = _p("S", striker_x, 34.0, poste="BU", team="away")
    striker.pace = striker_pace
    players = [*team, holder, striker]
    bloc = Bloc.from_players(players)
    bloc.update(players, BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None if holder_gap is None else "H"))
    return bloc, team


def test_line_height_at_the_centre_and_pressure_on_the_passer() -> None:
    assert math.isclose(_line_case(None)[0].lines["home"], LINE_HEIGHT_M)  # ballon en vol : ni pressé ni libre
    assert math.isclose(_line_case(6.0)[0].lines["home"], LINE_HEIGHT_M)  # entre 3 et 9 m : neutre
    assert math.isclose(_line_case(2.0)[0].lines["home"], LINE_HEIGHT_M + PRESSURE_STEP_M)  # pressé : la ligne monte
    assert math.isclose(_line_case(12.0)[0].lines["home"], LINE_HEIGHT_M - PRESSURE_STEP_M)  # libre : elle recule


def test_the_line_can_hold_above_an_isolated_attacker_up_to_the_trap_depth() -> None:
    """Ticket 23 : la ligne n'est plus tenue derrière l'attaquant le plus avancé (c'était le garde-fou du ticket
    05, faute de hors-jeu) ; elle peut se tenir jusqu'à TRAP_DEPTH_M au-dessus de lui."""
    even, _ = _line_case(None, striker_x=30.0)
    assert math.isclose(even.lines["home"], LINE_HEIGHT_M)  # 32 m : 2 m au-dessus de l'attaquant, dans le piège
    slow, _ = _line_case(None, striker_x=30.0, defender_pace=11, striker_pace=99)
    assert slow.lines["home"] < even.lines["home"] - 5.0  # trop lente : elle redescend derrière l'attaquant


def test_the_block_sits_on_its_line_for_both_teams() -> None:
    bloc, team = _line_case(None)
    xs = [bloc.reference(p, CENTER_BALL, DEFENSE_PLACEE).x for p in team if p.poste != "GK"]
    assert math.isclose(min(xs), LINE_HEIGHT_M)
    away = [_p(f"B{i}", 105.0 - p.home_target.x, p.home_target.y, poste=p.poste, team="away") for i, p in enumerate(TEAM)]
    rivals = [_p("R", 52.5, 34.0, team="home"), _p("R2", 5.0, 34.0, poste="BU", team="home")]
    bloc = Bloc.from_players([*away, *rivals])
    bloc.update([*away, *rivals], BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None))
    xs = [bloc.reference(p, CENTER_BALL, DEFENSE_PLACEE).x for p in away if p.poste != "GK"]
    assert math.isclose(max(xs), 105.0 - LINE_HEIGHT_M)


def test_with_the_ball_the_line_rule_does_not_apply() -> None:
    bloc, team = _line_case(2.0)
    free = Bloc.from_players(team)
    player = next(p for p in team if p.name == "D0")
    assert bloc.reference(player, CENTER_BALL, POSSESSION_INSTALLEE) == free.reference(player, CENTER_BALL, POSSESSION_INSTALLEE)


def test_the_line_follows_an_off_centre_ball_for_both_teams() -> None:
    ball = BallState(position=Vec2(72.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None)
    players = [*_line_case(None)[1], _p("H", 52.5, 34.0, team="away"), _p("S", 100.0, 34.0, poste="BU", team="away")]
    home = Bloc.from_players(players)
    home.update(players, ball)
    assert math.isclose(home.lines["home"], LINE_HEIGHT_M + 20.0 * BLOCK_SHIFT[0])  # ballon 20 m plus haut : la ligne monte
    away = [_p(f"B{i}", 105.0 - p.home_target.x, p.home_target.y, poste=p.poste, team="away") for i, p in enumerate(TEAM)]
    rivals = [_p("R", 72.5, 34.0, team="home"), _p("R2", 5.0, 34.0, poste="BU", team="home")]
    for p in away:
        p.position = Vec2(95.0, 5.0)
    bloc = Bloc.from_players([*away, *rivals])
    bloc.update([*away, *rivals], BallState(position=Vec2(72.5, 34.0), velocity=Vec2(0.0, 0.0), holder="R"))
    # extérieur : ballon 20 m plus près de son but, porteur libre (défenseur le plus proche à plus de 9 m)
    assert math.isclose(bloc.lines["away"], LINE_HEIGHT_M - 20.0 * BLOCK_SHIFT[0] - PRESSURE_STEP_M)
    rivals[1].position = Vec2(80.0, 34.0)  # attaquant à 25 m du but extérieur, même vitesse
    bloc.update([*away, *rivals], BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None))
    assert math.isclose(bloc.lines["away"], 25.0 + TRAP_DEPTH_M)  # le piège la laisse monter au-dessus de lui


def test_the_margin_uses_the_slowest_defender_of_the_last_line_only() -> None:
    from v2engine.movement import max_speed_mps
    _, team = _line_case(None, striker_x=30.0)
    for p in team:  # un milieu très lent ne compte pas ; deux défenseurs de vitesses différentes : le plus lent compte
        p.pace = {"M0": 1, "D0": 40, "D1": 80}.get(p.name, 60)
    players = [*team, _p("H", 52.5, 34.0, team="away"), _p("S", 30.0, 34.0, poste="BU", team="away")]
    players[-1].pace = 90
    bloc = Bloc.from_players(players)
    bloc.update(players, BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None))
    gain = (1.0 - max_speed_mps(40) / max_speed_mps(90)) * 30.0
    assert math.isclose(bloc.lines["home"], 30.0 + TRAP_DEPTH_M - gain)


def test_a_slow_line_follows_the_rise_with_a_delay() -> None:
    """Ticket 23, directive « piège collectif » : la ligne monte en bloc, mais un défenseur au Teamwork faible la
    suit avec du retard -- la faille qui laisse l'attaquant en jeu."""
    # extrêmes inchangés ; entre les deux, le retard dérive de l'écart toléré (ticket v2-realisme/L114)
    for note, lag in ((99, 0.0), (11, 1.5)):
        assert math.isclose(line_lag_s(_p("D", 18, 20, Positioning=note, Teamwork=note)), lag, abs_tol=1e-9)
    assert 0.6 < line_lag_s(_p("D", 18, 20, Teamwork=62)) < 0.7
    assert math.isclose(line_lag_s(_p("D", 18, 20, Positioning=99, Teamwork=11)), LINE_LAG_MAX_S)  # le maillon faible
    bloc, team = _line_case(None)
    slow = next(p for p in team if p.name == "D0")
    for p in team:
        p.attributes = {"Positioning": 99, "Teamwork": 99}
    slow.attributes = {"Positioning": 11, "Teamwork": 11}
    low = BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None)
    bloc.update([*team, _p("H", 52.5, 34.0, team="away"), _p("S", 40.0, 34.0, poste="BU", team="away")], low, 0.0)
    high = BallState(position=Vec2(85.0, 34.0), velocity=Vec2(0.0, 0.0), holder=None)
    bloc.update([*team, _p("H", 85.0, 34.0, team="away"), _p("S", 40.0, 34.0, poste="BU", team="away")], high, 1.0)
    lagging = bloc.reference(slow, high.position, DEFENSE_PLACEE, 1.0).x
    alert = bloc.reference(next(p for p in team if p.name == "D1"), high.position, DEFENSE_PLACEE, 1.0).x
    assert lagging < alert - 1.0  # le retardataire est resté plus près de son but : il joue l'attaquant en jeu


# --- Place avec ballon propre au rôle (ticket v2-realisme/02d) ---

def _with_roles(roles: dict[str, str], team: list[PlayerState] = TEAM) -> list[PlayerState]:
    return [dataclasses.replace(p, role=roles.get(p.name, p.role)) for p in team]


def test_every_role_has_a_place_with_the_ball() -> None:
    from v2engine.bloc import ROLE_PLACE_WITH_BALL
    from v2engine.roles import ROLES
    assert set(ROLES) == set(ROLE_PLACE_WITH_BALL)  # 0 explicite plutôt qu'oubli


def test_an_attacking_full_back_stands_higher_than_a_defensive_one_with_the_ball() -> None:
    team = _with_roles({"D0": "piston", "D3": "latéral défensif"})
    bloc = Bloc.from_players(team)
    high = bloc.reference(next(p for p in team if p.name == "D0"), CENTER_BALL, POSSESSION_INSTALLEE)
    low = bloc.reference(next(p for p in team if p.name == "D3"), CENTER_BALL, POSSESSION_INSTALLEE)
    assert high.x - low.x >= 12.0  # 15 m de décalage de départ, un peu comprimés par le bloc


def test_roles_redistribute_inside_the_block_without_moving_or_resizing_it() -> None:
    plain = Bloc.from_players(TEAM)
    team = _with_roles({"D0": "piston", "D3": "latéral défensif", "M1": "récupérateur", "M2": "box to box",
                        "A0": "pivot", "A1": "buteur axial"})
    bloc = Bloc.from_players(team)
    # transition offensive : la forme avec ballon des rôles, sans la largeur tenue (ticket 09b)
    pts = [bloc.reference(p, CENTER_BALL, TRANSITION_OFFENSIVE) for p in team if p.poste != "GK"]
    ref = [plain.reference(p, CENTER_BALL, TRANSITION_OFFENSIVE) for p in TEAM if p.poste != "GK"]
    # depuis le ticket v2-realisme/09j, le bloc avec ballon se cale sur sa dernière ligne (et non plus sur son centre) :
    # les rôles ne déplacent pas cette ligne
    assert math.isclose(min(p.x for p in pts), min(p.x for p in ref), abs_tol=1e-6)
    assert math.isclose(min(p.x for p in pts), with_ball_line("home", CENTER_BALL.x), abs_tol=1e-6)
    assert math.isclose(max(p.x for p in pts) - min(p.x for p in pts), SHAPE_WITH_BALL[0], abs_tol=1e-6)
    assert math.isclose(max(p.y for p in pts) - min(p.y for p in pts), SHAPE_WITH_BALL[1], abs_tol=1e-6)


def test_an_inverted_winger_cuts_inside_and_a_touchline_winger_stays_wide() -> None:
    team = _with_roles({"M0": "ailier de couloir", "M3": "ailier intérieur"})
    bloc = Bloc.from_players(team)
    wide = bloc.reference(next(p for p in team if p.name == "M0"), CENTER_BALL, POSSESSION_INSTALLEE)
    inside = bloc.reference(next(p for p in team if p.name == "M3"), CENTER_BALL, POSSESSION_INSTALLEE)
    assert abs(wide.y - 34.0) > abs(inside.y - 34.0) + 8.0


def test_a_role_without_a_place_does_not_change_anything() -> None:
    # un rôle absent de la table, ou vide, garde la place d'avant 02d / 02e, avec ou sans ballon
    team = _with_roles({"D0": "rôle inconnu", "M1": ""})
    plain, roled = Bloc.from_players(TEAM), Bloc.from_players(team)
    for situation in (DEFENSE_PLACEE, POSSESSION_INSTALLEE):
        for p, q in zip(TEAM, team):
            assert roled.reference(q, CENTER_BALL, situation) == plain.reference(p, CENTER_BALL, situation)


def test_every_role_has_a_place_without_the_ball() -> None:
    from v2engine.bloc import ROLE_PLACE_WITHOUT_BALL
    from v2engine.roles import ROLES
    assert set(ROLES) == set(ROLE_PLACE_WITHOUT_BALL)


def test_a_touchline_winger_drops_and_a_centre_forward_stays_high_without_the_ball() -> None:
    # ticket 02e, critère 1 : même joueur, deux rôles, même scène
    def height(role: str) -> float:
        team = _with_roles({"M0": role})
        return Bloc.from_players(team).reference(next(p for p in team if p.name == "M0"), CENTER_BALL, DEFENSE_PLACEE).x
    assert height("avant-centre") - height("ailier de couloir") >= 8.0


def test_a_wing_back_tracks_back_to_the_defensive_line_without_the_ball() -> None:
    # critère 2 : piston placé au milieu contre latéral défensif ; il rejoint la ligne des défenseurs sans la dépasser
    team = _with_roles({"M0": "piston", "M3": "latéral défensif"})
    bloc = Bloc.from_players(team)
    xs = {p.name: bloc.reference(p, CENTER_BALL, DEFENSE_PLACEE).x for p in team}
    assert xs["M3"] - xs["M0"] >= 8.0
    assert xs["M0"] >= min(xs[f"D{i}"] for i in range(4)) - 1e-9  # jamais derrière la dernière ligne


def _deep_defence(roles: dict[str, str]) -> tuple[Bloc, list[PlayerState], BallState]:
    """Ticket 09f : domicile défend dans son camp, porteur adverse libre à 10 m de notre but, ligne au plancher."""
    team = _with_roles(roles)
    bloc = Bloc.from_players(team)
    ball = BallState(position=Vec2(10.0, 34.0), velocity=Vec2(0.0, 0.0), holder="H")
    bloc.update([*team, _p("H", 10.0, 34.0, team="away"), _p("S", 6.0, 30.0, poste="BU", team="away")], ball, 0.0)
    return bloc, team, ball


def test_the_lead_striker_stays_high_when_the_team_defends_deep() -> None:
    from v2engine.bloc import STAY_HIGH_MIN_M
    from v2engine.geometry import PITCH_LENGTH_M
    assert STAY_HIGH_MIN_M <= PITCH_LENGTH_M / 2.0  # dans sa moitié : jamais hors jeu (Loi 11)
    bloc, team, ball = _deep_defence({"A0": "avant-centre", "A1": "second attaquant"})
    assert bloc.outlets == {"home": "A0"}
    xs = {p.name: bloc.reference(p, ball.position, DEFENSE_PLACEE).x for p in team}
    assert xs["A0"] >= STAY_HIGH_MIN_M - 1e-9
    assert xs["A1"] < STAY_HIGH_MIN_M - 3.0  # le second attaquant reste dans le bloc, plus bas
    # même scène sans attaquant de pointe : il serait descendu sous la hauteur ; la ligne et les autres ne bougent pas
    plain, _, _ = _deep_defence({"A0": "avant-centre", "A1": "second attaquant"})
    plain.outlets = {}
    striker = next(p for p in team if p.name == "A0")
    assert plain.reference(striker, ball.position, DEFENSE_PLACEE).x < STAY_HIGH_MIN_M - 3.0
    assert bloc.lines == plain.lines
    for p in team:
        if p is not striker:
            assert bloc.reference(p, ball.position, DEFENSE_PLACEE) == plain.reference(p, ball.position, DEFENSE_PLACEE)
    # avec ballon, rien ne change ; bloc haut (ballon au centre) : la hauteur minimale ne joue pas
    assert bloc.reference(striker, ball.position, POSSESSION_INSTALLEE) == \
        plain.reference(striker, ball.position, POSSESSION_INSTALLEE)
    high, high_plain = Bloc.from_players(team), Bloc.from_players(team)
    high_plain.outlets = {}
    assert high.reference(striker, CENTER_BALL, DEFENSE_PLACEE) == high_plain.reference(striker, CENTER_BALL, DEFENSE_PLACEE)
    assert high.reference(striker, CENTER_BALL, DEFENSE_PLACEE).x > STAY_HIGH_MIN_M


def test_one_striker_stays_high_per_team_the_most_advanced_one() -> None:
    from v2engine.bloc import STAY_HIGH_MIN_M
    team = [dataclasses.replace(p, home_target=Vec2(47.0, p.home_target.y)) if p.name == "A1" else p
            for p in _with_roles({"A0": "pivot", "A1": "buteur axial"})]
    bloc = Bloc.from_players(team)
    assert bloc.outlets == {"home": "A1"}
    # même hauteur : l'ordre des noms départage
    assert Bloc.from_players(_with_roles({"A0": "pivot", "A1": "buteur axial"})).outlets == {"home": "A0"}
    # un milieu au rôle d'avant-centre n'est pas retenu (poste BU ou ATT seulement)
    assert Bloc.from_players(_with_roles({"M1": "avant-centre"})).outlets == {}
    # équipe extérieure : symétrique
    away = [dataclasses.replace(p, team="away", position=Vec2(105.0 - p.position.x, p.position.y),
                                home_target=Vec2(105.0 - p.home_target.x, p.home_target.y),
                                role="avant-centre" if p.name == "A0" else "") for p in TEAM]
    bloc = Bloc.from_players(away)
    ball = BallState(position=Vec2(87.0, 34.0), velocity=Vec2(0.0, 0.0), holder="H")
    bloc.update([*away, _p("H", 87.0, 34.0), _p("S", 93.0, 30.0, poste="BU")], ball, 0.0)
    assert bloc.reference(away[9], ball.position, DEFENSE_PLACEE).x <= 105.0 - STAY_HIGH_MIN_M + 1e-9


def test_roles_redistribute_inside_the_low_block_without_moving_or_resizing_it() -> None:
    # critère 3 : 32 x 40 m, centre conservé
    plain = Bloc.from_players(TEAM)
    team = _with_roles({"D0": "piston", "D3": "latéral défensif", "M0": "ailier de couloir", "M1": "récupérateur",
                        "M2": "ailier intérieur", "A0": "pivot", "A1": "buteur axial"})
    bloc = Bloc.from_players(team)
    pts = [bloc.reference(p, CENTER_BALL, DEFENSE_PLACEE) for p in team if p.poste != "GK"]
    ref = [plain.reference(p, CENTER_BALL, DEFENSE_PLACEE) for p in TEAM if p.poste != "GK"]
    assert math.isclose(sum(p.x for p in pts), sum(p.x for p in ref), abs_tol=1e-6)
    assert math.isclose(sum(p.y for p in pts), sum(p.y for p in ref), abs_tol=1e-6)
    assert math.isclose(max(p.x for p in pts) - min(p.x for p in pts), SHAPE_WITHOUT_BALL[0], abs_tol=1e-6)
    assert math.isclose(max(p.y for p in pts) - min(p.y for p in pts), SHAPE_WITHOUT_BALL[1], abs_tol=1e-6)


def test_the_low_block_keeps_the_defensive_line_for_both_teams() -> None:
    # critère 4 : la dernière ligne sans ballon reste celle des défenseurs, équipe visiteuse en miroir
    roles = {"M0": "piston", "M1": "récupérateur", "M2": "ailier de couloir", "M3": "sentinelle"}
    home = _with_roles(roles)
    away = [dataclasses.replace(p, team="away", home_target=Vec2(105.0 - p.home_target.x, p.home_target.y),
                                position=Vec2(105.0 - p.position.x, p.position.y)) for p in home]
    for team, deep in ((home, min), (away, max)):
        bloc = Bloc.from_players(team)
        xs = {p.name: bloc.reference(p, CENTER_BALL, DEFENSE_PLACEE).x for p in team if p.poste != "GK"}
        defenders = [xs[f"D{i}"] for i in range(4)]
        assert math.isclose(deep(xs.values()), deep(defenders), abs_tol=1e-9)


def test_the_away_team_is_mirrored() -> None:
    away = [dataclasses.replace(p, team="away", role="piston" if p.name == "D0" else "",
                                home_target=Vec2(105.0 - p.home_target.x, p.home_target.y),
                                position=Vec2(105.0 - p.position.x, p.position.y)) for p in TEAM]
    bloc = Bloc.from_players(away)
    piston = next(p for p in away if p.name == "D0")
    plain = Bloc.from_players([dataclasses.replace(p, role="") for p in away])
    roleless = dataclasses.replace(piston, role="")
    assert bloc.reference(piston, CENTER_BALL, POSSESSION_INSTALLEE).x < plain.reference(roleless, CENTER_BALL, POSSESSION_INSTALLEE).x


def _last_line(bloc: Bloc, team: list[PlayerState], ball: Vec2, situation: str, now_s: float = 0.0) -> float:
    """Dernière ligne de référence (joueur de champ le plus bas), depuis le but de l'équipe."""
    xs = [bloc.reference(p, ball, situation, now_s).x for p in team if p.poste != "GK"]
    return min(xs) if team[0].team == "home" else 105.0 - max(xs)


def test_with_the_ball_the_block_sits_on_a_line_that_follows_the_ball() -> None:
    # Ticket v2-realisme/09j, recalé au format-court/03a : H = 47 + 0,65 x (ballon - 52,5), depuis son but, à 0,5 m près.
    away_team = [_p(p.name + "x", 105.0 - p.position.x, p.position.y, poste=p.poste, team="away") for p in TEAM]
    for ball_m, expected in ((17.0, 23.9), (47.0, 43.4), (60.0, 51.9), (92.0, 55.0)):
        for team, ball_x in ((TEAM, ball_m), (away_team, 105.0 - ball_m)):
            bloc = Bloc.from_players(team)
            holder = team[6]  # un milieu porteur, pas le gardien
            ball = BallState(position=Vec2(ball_x, 30.0), velocity=Vec2(0.0, 0.0), holder=holder.name)
            bloc.update(team, ball, 0.0)  # pas d'adversaire : la ligne sans ballon n'est pas calculée, celle avec ballon oui
            assert abs(_last_line(bloc, team, ball.position, POSSESSION_INSTALLEE) - expected) <= 0.5, (ball_m, team[0].team)


def test_the_line_with_the_ball_keeps_its_floor_and_ceiling() -> None:
    assert with_ball_line("home", 0.0) == LINE_MIN_WITH_BALL_M == 15.0  # ballon sur sa ligne de but : 12,9 -> 15
    assert with_ball_line("home", 105.0) == LINE_MAX_WITH_BALL_M == 55.0
    assert with_ball_line("away", 105.0) == 15.0 and with_ball_line("away", 0.0) == 55.0
    assert with_ball_line("home", 65.0) == 55.0 and with_ball_line("home", 64.0) < 55.0
    bloc = Bloc.from_players(TEAM)
    assert abs(_last_line(bloc, TEAM, Vec2(2.0, 34.0), POSSESSION_INSTALLEE) - 15.0) <= 1e-9
    assert abs(_last_line(bloc, TEAM, Vec2(103.0, 34.0), POSSESSION_INSTALLEE) - 55.0) <= 1e-9


def test_with_the_ball_the_line_ignores_pressure_and_the_deepest_rival() -> None:
    # 09j : ni pression sur le porteur ni attaquant adverse le plus avancé ; la ligne sans ballon, elle, les lit encore
    rival = _p("R", 30.0, 34.0, poste="BU", team="away")  # attaquant adverse bas : il tirerait la ligne sans ballon vers lui
    players = TEAM + [rival]
    bloc = Bloc.from_players(players)
    ball = BallState(position=Vec2(60.0, 34.0), velocity=Vec2(0.0, 0.0), holder="M1")
    bloc.update(players, ball, 0.0)
    assert math.isclose(bloc.lines_ball["home"], 47.0 + 7.5 * 0.65)
    assert bloc.lines["home"] < bloc.lines_ball["home"]


def test_a_low_teamwork_player_follows_the_line_with_the_ball_late() -> None:
    bloc = Bloc.from_players(TEAM)
    slow = dataclasses.replace(TEAM[1], attributes={"Teamwork": 11})  # retard 1,5 s
    quick = dataclasses.replace(TEAM[1], attributes={"Teamwork": 99})
    for k in range(16):  # le ballon avance de 2 m par dixième de seconde pendant 1,5 s
        ball = BallState(position=Vec2(40.0 + 2.0 * k, 34.0), velocity=Vec2(0.0, 0.0), holder="M1")
        bloc.update(TEAM, ball, 0.1 * k)
    now, where = 1.5, ball.position
    assert math.isclose(bloc.reference(quick, where, POSSESSION_INSTALLEE, now).x, with_ball_line("home", where.x))
    assert bloc.reference(slow, where, POSSESSION_INSTALLEE, now).x < bloc.reference(quick, where, POSSESSION_INSTALLEE, now).x - 10.0


def _line_levels(team: list[PlayerState], ball: Vec2 = CENTER_BALL) -> tuple[float, float, float, float]:
    """Hauteurs des lignes avec ballon (centraux, milieux axiaux, avant-centres) et longueur du bloc (ticket 09e)."""
    bloc = Bloc.from_players(team)
    ref = {p.name: bloc.reference(p, ball, POSSESSION_INSTALLEE).x for p in team if p.poste != "GK"}
    mean = lambda postes: sum(ref[p.name] for p in team if p.poste in postes) / sum(1 for p in team if p.poste in postes)  # noqa: E731
    return mean({"DC"}), mean({"MDC", "MC", "MOC"}), mean({"BU"}), max(ref.values()) - min(ref.values())


def test_a_stretched_shape_brings_its_line_gaps_back_to_the_nearest_bound() -> None:
    # Ticket v2-realisme/09e : forme très étirée (30 m entre chaque ligne, 21 m après mise à l'échelle) : défense-milieu
    # ramené à 15 m, milieu-attaque à 20 m ; la dernière ligne reste sur H, le bloc raccourcit.
    team = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 10, y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"M{i}", 40, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 70, y, poste="BU") for i, y in enumerate((28, 40))])
    d, m, a, length = _line_levels(team)
    assert math.isclose(d, with_ball_line("home", CENTER_BALL.x))
    assert math.isclose(m - d, GAP_DEF_MID_M[1]) and math.isclose(a - m, GAP_MID_ATT_M[1])
    assert math.isclose(length, 35.0)


def test_a_compact_shape_opens_its_gaps_to_the_lower_bound_and_a_gap_inside_the_bounds_does_not_move() -> None:
    team = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 18, y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"M{i}", 22, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 45, y, poste="BU") for i, y in enumerate((28, 40))])
    d, m, a, _ = _line_levels(team)  # 4 m puis 23 m de départ, x 42/27 : 6,2 puis 35,8 m
    assert math.isclose(m - d, GAP_DEF_MID_M[0]) and math.isclose(a - m, GAP_MID_ATT_M[1])
    inside = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 18, y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
              + [_p(f"M{i}", 26, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 45, y, poste="BU") for i, y in enumerate((28, 40))])
    d, m, a, length = _line_levels(inside)  # 8 m puis 19 m, x 42/27 : 12,4 m (dans 10-15) puis 29,6 m (ramené à 20)
    assert math.isclose(m - d, 8.0 * 42.0 / 27.0) and math.isclose(a - m, GAP_MID_ATT_M[1])


def test_players_between_two_lines_keep_their_order_and_the_away_team_is_mirrored() -> None:
    team = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 10, y, poste="DC") for i, y in enumerate((28, 40))]
            + [_p("LB", 25, 10, poste="LB"), _p("RB", 25, 58, poste="RB")]
            + [_p(f"M{i}", 40, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 70, y, poste="BU") for i, y in enumerate((28, 40))])
    bloc = Bloc.from_players(team)
    x = {p.name: bloc.reference(p, CENTER_BALL, POSSESSION_INSTALLEE).x for p in team if p.poste != "GK"}
    assert x["D0"] < x["LB"] < x["M0"]  # latéral à mi-chemin des deux lignes : il y reste
    assert math.isclose(x["LB"] - x["D0"], (x["M0"] - x["D0"]) / 2.0)
    away = [_p(p.name, 105.0 - p.position.x, p.position.y, poste=p.poste, team="away") for p in team]
    away_bloc = Bloc.from_players(away)
    mirrored = {p.name: away_bloc.reference(p, Vec2(105.0 - CENTER_BALL.x, 34.0), POSSESSION_INSTALLEE).x for p in away if p.poste != "GK"}
    assert all(math.isclose(mirrored[n], 105.0 - x[n]) for n in x)


def test_a_team_without_a_centre_forward_only_constrains_defence_to_midfield() -> None:
    team = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 10, y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"M{i}", 40, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 70, y, poste="AG") for i, y in enumerate((28, 40))])
    bloc = Bloc.from_players(team)
    x = {p.name: bloc.reference(p, CENTER_BALL, POSSESSION_INSTALLEE).x for p in team if p.poste != "GK"}
    assert math.isclose(x["M0"] - x["D0"], GAP_DEF_MID_M[1])
    assert math.isclose(x["A0"] - x["M0"], 30.0 * 42.0 / 60.0)  # pas d'avant-centre : l'attaque garde son écart


# --- Placement de construction (ticket v2-realisme/25b) -------------------------------------------------------------
# 4-3-3 avec rôles : centraux à 25 et 43 m (18 m d'écart, comme mesuré en match avant 25b), latéraux à 12 et 56 m, sentinelle dans l'axe, deux relayeurs.
def _r(name: str, x: float, y: float, poste: str, role: str, team: str = "home") -> PlayerState:
    return dataclasses.replace(_p(name, x, y, poste=poste, team=team), role=role)


BUILD_TEAM = [_r("GK", 5, 34, "GK", "gardien"), _r("CB1", 18, 25, "DC", "défenseur central"),
              _r("CB2", 18, 43, "DC", "défenseur central"), _r("LB", 20, 12, "LB", "latéral"),
              _r("RB", 20, 56, "RB", "latéral"), _r("DM", 28, 34, "MDC", "sentinelle"),
              _r("CM1", 34, 24, "MC", "milieu relayeur"), _r("CM2", 34, 44, "MC", "mezzala"),
              _r("LW", 46, 12, "AG", "ailier de couloir"), _r("RW", 46, 56, "AD", "ailier intérieur"),
              _r("ST", 50, 34, "BU", "avant-centre")]
_SPOT = Vec2(5.5, 34.0)


def _goal_kick(rivals: list[PlayerState] = ()) -> tuple[Bloc, list[PlayerState], BallState]:
    from v2engine.restart import GOAL_KICK, Restart
    players = BUILD_TEAM + list(rivals)
    bloc = Bloc.from_players(players)
    ball = BallState(position=_SPOT, velocity=Vec2(0.0, 0.0),
                     restart=Restart(GOAL_KICK, "home", _SPOT, "GK", 25.0, 0.0))
    bloc.update(players, ball, 0.0)
    bloc.update(players, ball, BUILD_UP_RAMP_S)  # forme de relance installée (ticket v2-realisme/L133)
    return bloc, players, ball


def _ref(bloc: Bloc, name: str, ball: Vec2 = _SPOT, team: list[PlayerState] = BUILD_TEAM) -> Vec2:
    player = next(p for p in team if p.name == name)
    return bloc.reference(player, ball, POSSESSION_INSTALLEE)


def _cb_gap(bloc: Bloc) -> float:
    return abs(_ref(bloc, "CB2").y - _ref(bloc, "CB1").y)


def test_every_build_up_role_is_a_known_role() -> None:
    from v2engine.bloc import ROLE_PLACE_BUILD_UP
    from v2engine.roles import ROLES
    assert set(ROLE_PLACE_BUILD_UP) <= set(ROLES)


def test_on_a_goal_kick_without_pressing_the_centre_backs_split_and_the_holding_midfielder_drops() -> None:
    bloc, _, _ = _goal_kick()
    assert bloc.build_up == {"home": 1.0}
    plain = Bloc.from_players(BUILD_TEAM)  # même scène, sans phase de construction
    assert _cb_gap(bloc) >= 32.0 and math.isclose(_cb_gap(bloc), _cb_gap(plain) + 16.0)
    assert _ref(bloc, "DM").distance_to(BUILD_TEAM[0].position) <= 18.0
    assert math.isclose(_ref(bloc, "DM").x, _ref(plain, "DM").x - 6.0)
    for name in ("LB", "RB"):  # les latéraux montent de 6 m et s'ouvrent, jamais à moins de 2 m de la touche
        assert math.isclose(_ref(bloc, name).x, _ref(plain, name).x + 6.0)
        assert 2.0 - 1e-9 <= _ref(bloc, name).y <= 66.0 + 1e-9
        assert abs(_ref(bloc, name).y - 34.0) > abs(_ref(plain, name).y - 34.0)
    for name in ("CM1", "CM2"):  # demi-espaces : 4 m plus loin de l'axe
        assert math.isclose(abs(_ref(bloc, name).y - 34.0), abs(_ref(plain, name).y - 34.0) + 4.0)
    for name in ("LW", "RW", "ST"):  # rôles hors de la table : rien ne change
        assert _ref(bloc, name) == _ref(plain, name)


def test_under_a_high_press_the_same_players_stay_closer_to_the_holder() -> None:
    free, _, _ = _goal_kick()
    rivals = [_p(f"R{i}", 25.0, y, poste="BU", team="away") for i, y in enumerate((20, 30, 40, 50))]
    pressed, _, _ = _goal_kick(rivals)
    assert pressed.build_up == {"home": 0.5}
    assert _cb_gap(pressed) <= _cb_gap(free) - 6.0
    three, _, _ = _goal_kick(rivals[:3])  # entre 2 et 4 adversaires : écartement intermédiaire
    assert three.build_up == {"home": 0.75} and _cb_gap(pressed) < _cb_gap(three) < _cb_gap(free)


def test_the_build_up_phase_follows_the_holder_and_lasts_through_the_pass() -> None:
    bloc = Bloc.from_players(BUILD_TEAM)
    def tick(holder: str | None, x: float) -> None:  # le porteur est placé sur le ballon
        players = [dataclasses.replace(p, position=Vec2(x, 30.0)) if p.name == holder else p for p in BUILD_TEAM]
        bloc.update(players, BallState(position=Vec2(x, 30.0), velocity=Vec2(0.0, 0.0), holder=holder), 0.0)
    tick("CB1", 18.0)
    assert bloc.in_build_up("home")
    tick(None, 25.0)  # passe en vol : la phase continue jusqu'au contrôle suivant
    assert bloc.in_build_up("home")
    tick("CM1", 34.0)  # un milieu contrôle : fin de la construction
    assert not bloc.in_build_up("home")
    tick(None, 40.0)
    assert not bloc.in_build_up("home")
    tick("CB1", 36.0)  # défenseur au-delà de 35 m de son but : pas de construction
    assert not bloc.in_build_up("home")
    tick("GK", 5.0)
    assert bloc.in_build_up("home") and not bloc.in_build_up("away")


def test_the_build_up_place_only_applies_with_the_ball_and_is_mirrored_for_the_away_team() -> None:
    bloc, _, _ = _goal_kick()
    plain = Bloc.from_players(BUILD_TEAM)
    cb = BUILD_TEAM[1]
    assert bloc.reference(cb, _SPOT, DEFENSE_PLACEE) == plain.reference(cb, _SPOT, DEFENSE_PLACEE)
    from v2engine.restart import GOAL_KICK, Restart
    away = [dataclasses.replace(p, team="away", position=Vec2(105.0 - p.position.x, p.position.y),
                                home_target=Vec2(105.0 - p.home_target.x, p.home_target.y)) for p in BUILD_TEAM]
    spot = Vec2(105.0 - _SPOT.x, _SPOT.y)
    mirrored = Bloc.from_players(away)
    mirrored.update(away, BallState(position=spot, velocity=Vec2(0.0, 0.0),
                                    restart=Restart(GOAL_KICK, "away", spot, "GK", 25.0, 0.0)), 0.0)
    mirrored.update(away, BallState(position=spot, velocity=Vec2(0.0, 0.0),
                                    restart=Restart(GOAL_KICK, "away", spot, "GK", 25.0, 0.0)), BUILD_UP_RAMP_S)
    for name in ("CB1", "CB2", "LB", "DM", "CM2"):
        home_ref, away_ref = _ref(bloc, name), _ref(mirrored, name, spot, away)
        assert math.isclose(away_ref.x, 105.0 - home_ref.x) and math.isclose(away_ref.y, home_ref.y)


def _kick_ball() -> BallState:
    from v2engine.restart import GOAL_KICK, Restart
    return BallState(position=_SPOT, velocity=Vec2(0.0, 0.0), restart=Restart(GOAL_KICK, "home", _SPOT, "GK", 25.0, 0.0))


def _open_ball() -> BallState:  # un milieu de l'équipe contrôle : fin de la phase de construction
    return BallState(position=BUILD_TEAM[6].position, velocity=Vec2(0.0, 0.0), holder="CM1")


def test_the_build_up_place_settles_in_the_ramp_time_without_a_jump() -> None:
    """Ticket v2-realisme/L133 (DEC-021) : la forme de relance s'installe en `BUILD_UP_RAMP_S` ; d'un pas de 0,1 s à
    l'autre, la place ne bouge que d'un trentième du décalage complet."""
    plain = Bloc.from_players(BUILD_TEAM)
    bloc = Bloc.from_players(BUILD_TEAM)
    steps = round(BUILD_UP_RAMP_S / 0.1)
    places = []
    for i in range(steps + 1):
        bloc.update(BUILD_TEAM, _kick_ball(), i * 0.1)
        places.append(_ref(bloc, "LB"))
    settled, _, _ = _goal_kick()
    full = _ref(settled, "LB").distance_to(_ref(plain, "LB"))
    assert full >= 6.0 and places[0] == _ref(plain, "LB") and places[-1].distance_to(_ref(settled, "LB")) < 1e-9
    assert max(a.distance_to(b) for a, b in zip(places, places[1:])) <= full * 0.1 / BUILD_UP_RAMP_S + 1e-9


def test_a_short_flicker_of_the_build_up_phase_moves_the_place_only_a_fraction_of_the_way() -> None:
    """Ticket v2-realisme/L133 : une phase allumée 0,5 s puis éteinte ne déplace la place que de 0,5 / 3 du décalage,
    puis elle revient d'elle-même."""
    plain = Bloc.from_players(BUILD_TEAM)
    settled, _, _ = _goal_kick()
    full = _ref(settled, "LB").distance_to(_ref(plain, "LB"))
    bloc = Bloc.from_players(BUILD_TEAM)
    for i in range(6):
        bloc.update(BUILD_TEAM, _kick_ball(), i * 0.1)
    flicker = _ref(bloc, "LB").distance_to(_ref(plain, "LB"))
    assert math.isclose(flicker, full * 0.5 / BUILD_UP_RAMP_S, rel_tol=1e-9)
    bloc.update(BUILD_TEAM, _open_ball(), 0.6)
    assert not bloc.in_build_up("home") and _ref(bloc, "LB").distance_to(_ref(plain, "LB")) < flicker
    bloc.update(BUILD_TEAM, _open_ball(), 0.6 + BUILD_UP_RAMP_S)
    witness = Bloc.from_players(BUILD_TEAM)  # même ballon au même instant, jamais en construction
    witness.update(BUILD_TEAM, _open_ball(), 0.6 + BUILD_UP_RAMP_S)
    assert _ref(bloc, "LB") == _ref(witness, "LB") and "home" not in bloc.build_up_share


def test_the_build_up_spread_glides_when_the_press_arrives() -> None:
    """Ticket v2-realisme/L133 (DEC-023) : quand le pressing arrive, l'écartement glisse de 1 à 0,5 à la vitesse de la
    part, 1 / `BUILD_UP_RAMP_S` par seconde."""
    bloc, _, ball = _goal_kick()
    rivals = [_p(f"R{i}", 25.0, y, poste="BU", team="away") for i, y in enumerate((20, 30, 40, 50))]
    players = BUILD_TEAM + rivals
    bloc.update(players, ball, BUILD_UP_RAMP_S + 0.25 * BUILD_UP_RAMP_S)
    assert bloc.build_up == {"home": 0.5} and math.isclose(bloc.build_up_spread["home"], 0.75)
    bloc.update(players, ball, BUILD_UP_RAMP_S + 0.25 * BUILD_UP_RAMP_S)  # même instant : rien n'avance
    assert math.isclose(bloc.build_up_spread["home"], 0.75)
    bloc.update(players, ball, BUILD_UP_RAMP_S + 0.5 * BUILD_UP_RAMP_S)
    assert math.isclose(bloc.build_up_spread["home"], 0.5)


def test_a_quick_recovery_restarts_from_what_is_left_of_the_build_up_shape() -> None:
    """Ticket v2-realisme/L133 : la phase s'éteint 1 s, puis se rallume ; la forme repart des deux tiers qui restent,
    sans revenir à zéro (pas de demi-tour à la récupération)."""
    bloc, _, _ = _goal_kick()
    bloc.update(BUILD_TEAM, _open_ball(), BUILD_UP_RAMP_S + 1.0)
    assert math.isclose(bloc.build_up_share["home"], 1.0 - 1.0 / BUILD_UP_RAMP_S)
    bloc.update(BUILD_TEAM, _kick_ball(), BUILD_UP_RAMP_S + 1.1)
    assert math.isclose(bloc.build_up_share["home"], 1.0 - 0.9 / BUILD_UP_RAMP_S)


def test_a_centre_back_pushed_across_the_axis_still_opens_towards_his_own_touchline() -> None:
    """Ticket v2-realisme/L133 (DEC-022) : le côté de l'écart est celui de sa place de départ, pas celui de sa place du
    moment : le central gauche que le bloc a fait passer à droite de l'axe s'écarte quand même vers la gauche."""
    cb = BUILD_TEAM[1]  # départ à y = 25, à gauche de l'axe
    _, y = _build_up_place(cb, 18.0, 36.0, 1.0)
    assert math.isclose(y, 36.0 - 8.0)
    centred = dataclasses.replace(cb, home_target=Vec2(18.0, 34.5))  # parti dans l'axe : pas d'écart
    assert _build_up_place(centred, 18.0, 40.0, 1.0)[1] == 40.0


def test_the_build_up_place_stays_continuous_when_the_ball_crosses_the_axis() -> None:
    """Ticket v2-realisme/L133 : ballon en vol d'une touche à l'autre, la place de chaque joueur suit sans saut (plus
    de changement de côté à l'axe)."""
    bloc, _, _ = _goal_kick()
    for name in ("CB1", "CB2", "LB", "RB", "CM1", "CM2"):
        places = [_ref(bloc, name, Vec2(20.0, y / 2.0)) for y in range(4, 133)]  # ballon tous les 0,5 m
        assert max(a.distance_to(b) for a, b in zip(places, places[1:])) <= 0.5


def test_the_build_up_phase_is_written_in_the_traced_reason() -> None:
    bloc, players, ball = _goal_kick()
    intention = think(BUILD_TEAM[1], ball, players, 0.0, {}, POSSESSION_INSTALLEE, bloc)
    assert intention.reason.endswith("(construction)") and intention.target == bloc.target(
        BUILD_TEAM[1], _SPOT, POSSESSION_INSTALLEE, 0.0)
    plain = Bloc.from_players(BUILD_TEAM)
    assert "construction" not in think(BUILD_TEAM[1], ball, players, 0.0, {}, POSSESSION_INSTALLEE, plain).reason


def test_the_line_lag_derives_from_the_tolerated_gap() -> None:
    """Ticket v2-realisme/L114 (décision du propriétaire) : Teamwork n'est lu qu'une fois, pour l'écart toléré ; le
    retard à suivre la ligne lui est proportionnel, de 0 s à l'écart minimal à `LINE_LAG_MAX_S` à l'écart maximal."""
    tolerances = [teamwork_tolerance_m(_p("D", 18, 20, Teamwork=note)) for note in range(1, 100)]
    low, high = min(tolerances), max(tolerances)
    # bornes de l'écart toléré atteintes sur la plage des notes : 2 m (Teamwork haut) et 9 m (Teamwork bas)
    assert math.isclose(low, 2.0, abs_tol=1e-9) and math.isclose(high, 9.0, abs_tol=1e-9)
    for note in range(1, 100):
        player = _p("D", 18, 20, Teamwork=note)
        expected = (teamwork_tolerance_m(player) - low) / (high - low) * LINE_LAG_MAX_S
        assert math.isclose(line_lag_s(player), expected, abs_tol=1e-9)


def test_his_return_time_follows_the_pace_he_really_runs() -> None:  # tickets v2-realisme/L105 et L128
    for teamwork in (11, 99):  # L128 : sa discipline ne règle plus son allure de retour
        player = _p("M0", 30, 20, Teamwork=teamwork)
        assert return_time_s(player, ARRIVAL_M, 4.0) == 0.0
        # pleine allure de retour jusqu'à `ARRIVAL_M` de sa place
        assert math.isclose(return_time_s(player, 5.0, 4.0), (5.0 - ARRIVAL_M) / 4.0)
        assert math.isclose(return_time_s(player, 15.0, 4.0), (15.0 - ARRIVAL_M) / 4.0)


def test_the_urgency_estimate_matches_his_simulated_return() -> None:  # L105 : critère d'arrêt (a), à 10 % près
    from v2engine.condition import effective_rating
    from v2engine.defense import replacement_intensity
    from v2engine.movement import max_speed_mps, step
    player = _p("M0", 30, 20, Teamwork=11)
    place = Vec2(30.0, 25.0)  # à 5 m de sa place, dans sa tolérance de 9 m
    calm = replacement_intensity(player, False, False)
    speed = calm * max_speed_mps(effective_rating(player, "Pace"))
    estimate = return_time_s(player, 5.0, speed)
    player.velocity, player.facing = Vec2(0.0, speed * return_share(player, place)), Vec2(0.0, 1.0)  # déjà en route
    elapsed, dt = 0.0, 0.1
    while player.position.distance_to(place) > ARRIVAL_M and elapsed < 30.0:
        player = step(player, dt, place, 0.0, calm * return_share(player, place), look_at=place)
        elapsed += dt
    assert abs(estimate / elapsed - 1.0) <= 0.10
    assert estimate < 5.0 / speed  # L128 : pleine allure jusqu'à 1 m de sa place, plus de décroissance lente


def _standing_return(acceleration: int, distance_m: float) -> tuple[float, float]:
    """Retour d'un joueur arrêté à `distance_m` de sa place : (estimation `return_time_s`, temps simulé par `step`)."""
    from v2engine.condition import effective_rating
    from v2engine.defense import replacement_intensity
    from v2engine.movement import max_speed_mps, step
    player = dataclasses.replace(_p("M0", 30, 20), acceleration=acceleration)
    player.facing = Vec2(0.0, 1.0)  # tourné vers sa place, vitesse nulle : départ arrêté
    place = Vec2(30.0, 20.0 + distance_m)
    calm = replacement_intensity(player, False, False)
    estimate = return_time_s(player, distance_m, calm * max_speed_mps(effective_rating(player, "Pace")))
    elapsed, dt = 0.0, 0.1
    while player.position.distance_to(place) > ARRIVAL_M and elapsed < 30.0:
        player = step(player, dt, place, 0.0, calm * return_share(player, place), look_at=place)
        elapsed += dt
    return estimate, elapsed


def test_the_urgency_estimate_ignores_acceleration_from_a_standing_start() -> None:
    """Ticket v2-realisme/L127 (dette n° 9 de `docs/agents/portes.md`) : limite connue du L105 (« A1 corrige la
    vitesse, pas l'accélération », décision du propriétaire du 11/12/2026). Parti arrêté, il revient plus tard que
    `return_time_s`, qui ignore sa montée en vitesse. Cas variés par Acceleration, l'attribut qui règle cette montée
    (décision du propriétaire du 13/12/2026 : Teamwork ne règle plus l'allure de retour depuis le L128). Sous-estimation
    mesurée au L127 (PC, 13/12/2026) : à 5 m, 52,9 % / 50,6 % / 45,4 % pour Acceleration 11 / 55 / 99 ; à 15 m,
    28,9 % pour Acceleration 11. Bornée à 3 points de ces valeurs : un changement de l'accélération ou de l'estimation
    fait échouer ce test, qui se met alors à jour avec la nouvelle mesure."""
    measured = {(11, 5.0): 0.529, (55, 5.0): 0.506, (99, 5.0): 0.454, (11, 15.0): 0.289}
    gaps = {}
    for (acceleration, distance), expected in measured.items():
        estimate, elapsed = _standing_return(acceleration, distance)
        gaps[acceleration, distance] = 1.0 - estimate / elapsed
        assert abs(gaps[acceleration, distance] - expected) <= 0.03, (acceleration, distance, gaps[acceleration, distance])
    # la limite est bien celle de l'accélération : plus il accélère vite, moins l'estimation se trompe
    assert gaps[11, 5.0] > gaps[55, 5.0] > gaps[99, 5.0] > 0.0
    # et elle pèse moins sur un long retour, où la montée en vitesse compte pour une part plus faible du trajet
    assert gaps[11, 15.0] < gaps[11, 5.0]


def test_he_follows_a_sliding_place_closely_and_smoothly() -> None:  # ticket v2-realisme/L128 (scène du contrat)
    from v2engine.defense import replacement_intensity
    from v2engine.movement import step
    for teamwork in (11, 99):
        player = _p("M0", 30, 20, Teamwork=teamwork)
        player.facing = Vec2(0.0, 1.0)
        dt, previous, lag = 0.1, 0.0, 0.0
        for k in range(1, 101):  # sa place glisse en largeur à 1 m/s pendant 10 s
            place = Vec2(30.0, 20.0 + 0.1 * k)
            pace = replacement_intensity(player, False) * return_share(player, place)
            player = step(player, dt, place, 0.0, pace, look_at=place)
            speed = player.velocity.length()
            assert abs(speed - previous) < 1.0  # ni arrêt brusque ni départ sec d'un pas à l'autre
            previous, lag = speed, player.position.distance_to(place)
        assert lag < 1.5  # il colle à sa place, quelle que soit sa discipline
