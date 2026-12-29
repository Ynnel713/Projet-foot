"""Calcul à blanc de la course du receveur : rester sur sa course, sauf menace (ticket v2-realisme/L190c, étape 1)."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from functools import lru_cache

import numpy as np
import pytest

from scripts import sonde_course_receveur as sc
from scripts import sonde_espace_receveur as se
from scripts import sonde_receveur_a_blanc as b
from tests.scenes import player
from tests.test_sonde_course_receveur import real_scene, row
from tests.test_sonde_espace_receveur import Scene, event
from v2engine import anticipation, match
from v2engine.anticipation import ball_track, first_touch, receiving_point
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.portee import CONTROL_RADIUS_M, LEG_REACH_M

STILL = {name: {} for name in b.HELD}


def flight(receiver, rivals=(), seen=None, start=(40.0, 34.0), speed=(14.0, 0.0), readers=(), frames=60, held=STILL):
    """Passe le long de x ; adversaires relevés à chaque pas, à leur vitesse."""
    seen = rivals if seen is None else seen
    return b.Flight(receiver, Vec2(*start), Vec2(*speed), 100.0,
                    [b.Frame(b.moved(list(rivals), k * b.DT), b.moved(list(seen), k * b.DT), held, frozenset(readers)) for k in range(frames)])


def point(f, elapsed=0.0):
    ball = b.loose_ball(f, f.position, f.velocity, f.frames[0])
    return b.staying_point(b.Course(f.receiver.position, f.receiver.velocity), elapsed, f.receiver, ball, f.frames[0].seen, f.start_s)


def runner(x, y, vx=0.0, vy=0.0, **more):
    return replace(player("r", x=x, y=y, **more), velocity=Vec2(vx, vy))


# --- le point choisi --------------------------------------------------------------------------------------------------

def test_libre_et_arrete_il_laisse_venir_le_ballon_jusqu_a_lui():
    f = flight(runner(60, 34))
    place, t = point(f)
    assert place.distance_to(f.receiver.position) < 0.8  # une demi-foulée du ballon : 14 m/s, un point tous les 0,1 s
    ball = b.loose_ball(f, f.position, f.velocity, f.frames[0])
    assert receiving_point(f.receiver, ball).x < place.x - 2.0 and t > first_touch(f.receiver, ball, ball_track(ball))[0]


def test_lance_il_prend_le_ballon_la_ou_sa_course_le_mene():
    """Il fuit à 4 m/s le long de la passe : le point est celui de sa course au même instant, pas sa place du départ."""
    f = flight(runner(52, 34, vx=4.0))
    place, t = point(f)
    assert abs(place.x - (52 + 4.0 * t)) < 0.8 and place.x > 55


def test_passe_molle_il_vient_au_ballon():
    f = flight(runner(60, 34), speed=(7.0, 0.0))
    place, _ = point(f)
    last = ball_track(b.loose_ball(f, f.position, f.velocity, f.frames[0])).points[-1][1]
    assert last.x < 59 and place.x == pytest.approx(last.x, abs=0.5)


def test_menace_il_avance_juste_assez_et_strictement_avant():
    foe = player("a", "away", 60, 41)
    f = flight(runner(60, 34), [foe])
    place, t = point(f)
    free, _ = point(flight(runner(60, 34)))
    ball = b.loose_ball(f, f.position, f.velocity, f.frames[0])
    track, theirs = ball_track(ball), first_touch(foe, ball, ball_track(ball))[0]
    earliest = first_touch(f.receiver, ball, track)[0]
    assert earliest < t < theirs and place.x < free.x and t + b.DT >= theirs - 1e-9  # le dernier point du ballon avant l'adversaire


def test_adversaire_mal_vu_la_menace_est_celle_qu_il_croit():
    far, close = player("a", "away", 80, 60), player("a", "away", 60, 41)
    f = flight(runner(60, 34), [close], seen=[far])
    assert point(f) == point(flight(runner(60, 34)))
    assert point(flight(runner(60, 34), [far], seen=[close])) == point(flight(runner(60, 34), [close]))


def test_gardien_adverse_compte_et_adversaire_a_terre_pas_avant_d_etre_releve():
    keeper = player("k", "away", 60, 41, poste="GK")
    assert point(flight(runner(60, 34), [keeper]))[0].x < point(flight(runner(60, 34)))[0].x
    held = STILL | {"down_until_s": {"a": 105.0}, "unsettled_until_s": {"a": 105.0}}
    assert point(flight(runner(60, 34), [player("a", "away", 60, 41)], held=held)) == point(flight(runner(60, 34)))


def test_devance_partout_aucun_point():
    assert point(flight(runner(70, 60), [player("a", "away", 45, 34)])) is None


def test_course_figee_au_depart_et_non_relue():
    """Une seconde plus tard, le même ballon se compare à la place que sa course aurait atteinte à ce moment-là."""
    f = flight(runner(52, 34, vx=4.0))
    later, t = point(f, elapsed=1.0)
    sooner, t0 = point(f)
    assert abs(later.x - (56 + 4.0 * t)) < abs(sooner.x - (56 + 4.0 * t0)) and later.x != sooner.x


# --- le rejeu ---------------------------------------------------------------------------------------------------------

def test_allure_necessaire_et_plafonnee():
    man = runner(50, 34)
    top = b.reachable_speed_mps(man)
    assert b.pace(man, Vec2(54, 34), 2.0) == pytest.approx(2.0 / top) and b.pace(man, Vec2(90, 34), 1.0) == 1.0 and b.pace(man, Vec2(50, 34), 0.0) == 0.0


def test_rejeu_libre_il_bouge_peu_et_touche_a_portee_de_jambe():
    f = flight(runner(60, 34))
    rule, witness = b.replay(f, "relevée"), b.replay(f, None)
    assert rule.place.distance_to(f.receiver.position) < 0.8 < 2.0 < f.receiver.position.x - witness.place.x
    assert rule.steps > witness.steps and rule.speed_mps < 1.0 < witness.speed_mps and not rule.cut
    ball = f.position
    velocity = f.velocity
    for _ in range(rule.steps):
        before, ball = ball, ball + velocity * b.DT
        velocity = b.freinage.step_velocity(velocity, b.DT)
    assert b.crossed(before, ball, rule.place, LEG_REACH_M)


def test_a_ecart_egal_le_plus_tot():
    """Ballon presque arrêté à mi-chemin de deux instants : une course immobile, deux places à même distance."""
    track = b.ball_track(BallState(position=Vec2(40, 34), velocity=Vec2(14, 0), receiver="r", landed=True))
    first, second = track.points[14][1], track.points[15][1]
    f = flight(runner((first.x + second.x) / 2.0, 34))
    assert point(f)[1] == pytest.approx(1.4)


def test_ce_que_la_regle_lit_a_chaque_pas(monkeypatch):
    foe = replace(player("a", "away", 80, 60), velocity=Vec2(0.0, 1.0))
    f, asked, steps = flight(runner(60, 34), [player("b", "away", 58, 35)], seen=[foe]), [], []
    staying, moving = b.staying_point, b.step
    monkeypatch.setattr(b, "staying_point", lambda *a: asked.append(a) or staying(*a))
    monkeypatch.setattr(b, "step", lambda *a, **k: steps.append(a) or moving(*a, **k))
    assert b.replay(f, "relevée") is not None
    course, elapsed, _, _, rivals, now = asked[5]
    assert (course.place, elapsed, now) == (Vec2(60, 34), pytest.approx(0.5), pytest.approx(100.5))
    assert [p.name for p in rivals] == ["a"] and rivals[0].position.y == pytest.approx(60.5)
    assert steps[0][4] < 0.2  # il a le temps : presque à l'arrêt
    asked.clear(), steps.clear()
    b.replay(f, None)
    assert not asked and {a[4] for a in steps} == {1.0}


def test_rejeu_sans_point_valable_il_court_comme_aujourd_hui():
    f = flight(runner(70, 60), [player(f"a{x}", "away", x, 34) for x in range(41, 80)])  # un adversaire à chaque mètre de la ligne
    assert b.replay(f, "relevée") == b.replay(f, None)


def test_passe_coupee_par_un_adversaire_non_vu():
    foe = player("a", "away", 50, 34 + CONTROL_RADIUS_M + 0.2)
    f = flight(runner(60, 34), [foe], seen=[])
    assert not b.replay(f, "relevée").cut  # trop loin d'un pied non tendu
    assert b.replay(f._replace(frames=[x._replace(readers=frozenset("a")) for x in f.frames]), "relevée").cut  # il a lu la passe : jambe tendue
    behind = flight(runner(60, 34), [player("a", "away", 66, 34)], seen=[])
    assert not b.replay(behind, "relevée").cut


def test_il_regarde_le_ballon_en_courant():
    """Il recule devant un ballon derrière lui : le cap suit le ballon, donc sa vitesse à reculons est réduite."""
    f = flight(replace(runner(50, 34, vx=3.0), facing=Vec2(1.0, 0.0)), start=(46.0, 34.0), speed=(9.0, 0.0))
    looking, seen = b.step, []
    try:
        b.step = lambda *a, **k: seen.append(k["look_at"]) or looking(*a, **k)
        b.replay(f, None)
    finally:
        b.step = looking
    assert seen[0] == Vec2(46, 34) and seen[1].x == pytest.approx(46.9)


def test_ballon_jamais_touche():
    assert b.replay(flight(runner(20, 5), speed=(30.0, 0.0)), None) is None


def test_adversaires_au_dela_du_releve_gardent_leur_vitesse():
    foe = replace(player("a", "away", 50, 40), velocity=Vec2(1.0, -2.0))
    f = flight(runner(60, 34), [foe], frames=4)
    assert (b.frame_at(f, 3).true[0].position, b.frame_at(f, 3).seen[0].position) == (Vec2(50.3, 39.4),) * 2
    late, believed = b.frame_at(f, 13).true[0].position, b.frame_at(f, 13).seen[0].position
    assert late == believed
    assert (late.x, late.y) == pytest.approx((51.3, 37.4)) and foe.position == Vec2(50, 40)
    assert b.opponents(f, 13)["a"][:3] == ("away", pytest.approx(51.3), pytest.approx(37.4))


@pytest.mark.parametrize("gap, touched", [(0.99, True), (1.01, False)])
def test_ballon_a_portee_pendant_le_pas(gap, touched):
    assert b.crossed(Vec2(0, 0), Vec2(2, 0), Vec2(1, gap), 1.0) is touched
    assert b.crossed(Vec2(0, 0), Vec2(2, 0), Vec2(2 + gap, 0), 1.0) is touched and b.crossed(Vec2(0, 0), Vec2(0, 0), Vec2(gap, 0), 1.0) is touched


# --- la sonde dans le match -------------------------------------------------------------------------------------------

class Believed:
    """Mémoire du receveur : il croit chaque adversaire 3 m plus haut."""

    def perceived_opponents(self, me, foes, now_s):
        assert me.name in ("r", "m")
        return [replace(p, position=p.position + Vec2(0.0, 3.0)) for p in foes]


@pytest.fixture
def scene(monkeypatch):
    s = Scene(monkeypatch)
    s.restore()
    monkeypatch.setattr(match, "_execute", lambda ball, *a, **k: vars(ball).update(s.launch))
    s.ball = BallState(position=Vec2(40, 34), velocity=Vec2(0.0, 0.0))
    s.launch = {"position": Vec2(40, 34), "velocity": Vec2(14.0, 0.0), "readers": {"a": Vec2(50, 34)}, "through_pass": False, "misread": None, "z": 0.0, "vz": 0.0}
    s.men = [player("p", x=40, y=34), player("r", x=60, y=34), player("m", x=75, y=60), player("g", x=2, poste="GK"),
             player("a", "away", 66, 40), player("k", "away", 57, 36, poste="GK")]
    s.probe = b.BlankProbe(1)
    s.restore = s.probe.install()
    yield s
    s.restore()


def one_pass(scene, holder="r", steps=12):
    """Une passe de p vers r partie à 1,0 s ; le défenseur monte de 0,2 m par pas ; reçue après `steps` pas."""
    for k in range(10):
        scene.look(0.1 * k)
    act = type("Action", (), {"kind": "pass", "target": scene.who("r"), "lofted": False, "cross": False})
    match._execute(scene.ball, scene.who("p"), act, scene.men, [], None, None, 1.0, False, None, None, False, Believed(), None)
    scene.look(1.0)
    for k in range(1, steps + 1):
        scene.who("a").position += Vec2(0.0, -0.2)
        if k == steps:
            scene.who(holder).position = Vec2(57.5, 34)
        scene.look(1.0 + 0.1 * k, holder if k == steps else None)
    return scene.probe


def test_passe_relevee_puis_rejouee(scene):
    probe = one_pass(scene)
    f = probe.flight
    assert (f.receiver.name, f.start_s, len(f.frames)) == ("r", 1.0, 13) and f.position == Vec2(40, 34) and f.velocity == Vec2(14, 0)
    assert [p.name for p in f.frames[4].true] == ["a", "k"] and f.frames[4].readers == {"a"}
    assert (f.frames[4].true[0].position.y, f.frames[4].seen[0].position.y) == pytest.approx((39.2, 42.2))
    contacts = {n: b.replay(f, b.THREATS.get(n)) for n in b.VARIANTS[1:]}
    (kept,) = zip(*(probe.kept[n] for n in b.VARIANTS))
    for name, line in zip(b.VARIANTS, kept):
        x = Vec2(57.5, 34) if name == "match" else contacts[name].place
        found = dict(zip(sc.COLUMNS, line))
        assert found["vers le passeur"] == pytest.approx(60.0 - x.x, abs=2e-3) and found["durée"] == pytest.approx(1.2 if name == "match" else contacts[name].steps * b.DT)
        if name != "match":
            start, foe0, foe1 = Vec2(60, 34), Vec2(66, 40), Vec2(66, 40 - 0.2 * contacts[name].steps)  # au-delà de 12 pas : arrêté, sans vitesse
            foe1 = Vec2(66, max(foe1.y, 40 - 0.2 * 12))
            total = sum(start.distance_to(foe) - x.distance_to(foe) for foe in (foe0, foe1)) / 2.0
            assert found["rapprochement"] == pytest.approx(total, abs=2e-3)
        # l'adversaire suivi est le défenseur, jamais le gardien, pourtant plus proche
        assert found["adversaire vu"] == 1 and found["rapprochement"] < 1.0
    (note,) = probe.notes
    witness, rule = contacts["témoin"], contacts["règle"]
    defender = {n: b.opponents(f, c.steps)["a"] for n, c in contacts.items()}
    near = [math.hypot(defender[n].x - contacts[n].place.x, defender[n].y - contacts[n].place.y) for n in b.SIDES]
    assert note == pytest.approx([1.0, 0.0, (rule.steps - witness.steps) * b.DT, float(rule.steps > 12), float(witness.cut), float(rule.cut), *near, witness.speed_mps, rule.speed_mps], abs=2e-3)
    assert rule.steps > witness.steps and near[0] != pytest.approx(near[1], abs=0.05)
    assert probe.settings == [[pytest.approx(math.hypot(6, 6), abs=0.01), pytest.approx(b.BlankProbe.ball_after(probe, 0.5).x / 0.5 - 80, abs=0.01), 0.0, pytest.approx(math.nan, nan_ok=True)]]
    assert not any(probe.apart.values())


@pytest.mark.parametrize("steps, late", [(30, 0.0), (6, 1.0)])
def test_adversaires_au_dela_du_releve_notes(scene, steps, late):
    assert one_pass(scene, steps=steps).notes[0][3] == late


def test_vitesse_de_la_passe_sur_un_vol_tres_court(scene):
    probe = one_pass(scene, steps=2)
    assert probe.settings[0][1] == pytest.approx(probe.ball_after(0.2).distance_to(Vec2(40, 34)) / 0.2, abs=0.01)


@pytest.mark.parametrize("launch, holder, reason", [
    ({"through_pass": True}, "r", "en profondeur ou mésentente"), ({"misread": ("r", 9.0)}, "r", "en profondeur ou mésentente"), ({"z": 0.4}, "r", "en l'air"),
    ({"vz": 2.0}, "r", "en l'air"), ({}, "m", "autre joueur"), ({"velocity": Vec2(0.0, 30.0)}, "r", "jamais touchée (témoin)")])
def test_passes_gardees_telles_quelles(scene, launch, holder, reason):
    scene.launch |= launch
    probe = one_pass(scene, holder)
    assert {k: v for k, v in probe.apart.items() if v} == {reason: 1} and probe.notes == [] and len(probe.settings) == 1
    assert all(probe.kept[n] == probe.kept["match"] and len(probe.kept[n]) == 1 for n in b.VARIANTS)


@lru_cache(maxsize=None)
def short_match():
    return b.play(4, duration_minutes=4.0)


def test_la_sonde_ne_change_pas_le_match_et_lit_les_passes_du_l190b():
    real = match._execute
    out, plain = short_match(), sc.play(4, duration_minutes=4.0)
    assert out["empreinte"] == plain["empreinte"] and out["passes"]["match"] == plain["passes"]["base"] and match._execute is real
    n = len(out["passes"]["match"])
    assert n == len(out["passes"]["témoin"]) == len(out["passes"]["règle"]) == len(out["contexte"]) and n > 20
    assert len(out["notes"]) == n - sum(out["à part"].values()) and {len(v) for v in out["notes"]} == {len(b.NOTES) + 3} and {len(v) for v in out["passes"].values()} == {n}


def test_la_regle_rejouee_retrouve_le_match():
    """Depuis l'étape 2, le moteur joue la règle : c'est elle que le rejeu doit retrouver, et non plus le témoin."""
    out = short_match()
    a, w, r = (sc.table(out["passes"][k]) for k in ("match", *b.SIDES))
    assert np.median(np.abs(a - r)[:, [sc.C["rapprochement"], sc.C["durée"]]], axis=0) == pytest.approx((0.0, 0.0), abs=0.05)
    near, far = ((np.abs(a - t)[:, sc.C["rapprochement"]] < 0.3).mean() for t in (r, w))
    assert near > 0.8 and far < 0.4


def test_la_regle_de_la_sonde_est_celle_du_moteur():
    rng, met = np.random.default_rng(190), 0
    for _ in range(150):
        x, y, u, v = rng.uniform((45, 20, -5, -5), (75, 48, 5, 5))
        men = [replace(player(f"a{k}", "away", *rng.uniform((40, 15), (85, 53))), velocity=Vec2(*rng.uniform(-5, 5, 2))) for k in range(4)]
        me, elapsed = replace(player("r", x=x, y=y), velocity=Vec2(u, v)), float(rng.uniform(0, 1))
        ball = BallState(position=Vec2(40, 34), velocity=Vec2(float(rng.uniform(8, 20)), float(rng.uniform(-4, 4))), receiver="r")
        ours = b.staying_point(b.Course(me.position, me.velocity), elapsed, me, ball, men)
        engine = anticipation.staying_point(anticipation.Course("r", me.position, me.velocity), elapsed, me, ball, men)
        assert (ours is None) == (engine is None)
        if ours is not None:
            met += 1
            assert ours == (engine.place, engine.in_s) and b.pace(me, *ours) == anticipation.pace_to_meet(me, engine)
    assert met > 30


# --- suivi réel -------------------------------------------------------------------------------------------------------

def test_match_reel_memes_passes_et_adversaire_au_depart(monkeypatch):
    base = real_scene(monkeypatch)["passes"]["base"]
    out = b.real_match("x")
    assert out["passes"] == {"base": base}
    ((near, ball, angle, _),) = out["contexte"]
    assert (near, angle) == (15.0, 0.0) and math.isnan(ball)  # ballon jamais vu dans cette scène


def test_match_reel_passe_courte_et_adversaire_au_depart(monkeypatch):
    real_scene(monkeypatch)
    frames = list(b.sr.read_skillcorner("x"))
    near = [replace(f, ball=(40 + 1.2 * (f.number - 20) if f.number <= 23 else 90.0, 30),
                    players=tuple(replace(p, x=62.0) if p.id == "8" else p for p in f.players)) for f in frames]
    monkeypatch.setattr(b.sr, "read_skillcorner", lambda mid: iter(near))
    monkeypatch.setattr(se, "possessions", lambda mid: [event(10, 20, 1), event(23, 40, 2, end_type="shot")])
    ((distance, ball, *_),) = b.real_match("x")["contexte"]
    assert distance == 10.0 and ball == pytest.approx(12.0)  # 3 images seulement, et l'adversaire du départ


# --- lecture ----------------------------------------------------------------------------------------------------------

def measured(n, witness, rule, seed=1, passes=60, apart=0, flight_s=1.0, match_=None, held=None):
    rng, out, match_ = random.Random(seed), [], witness if match_ is None else match_
    for i in range(n):
        noise = [rng.gauss(0, 0.5) for _ in range(passes)]
        sides = {"match": (match_, 1.0), "témoin": (witness, 1.0), "règle": (rule, flight_s), "élan des adversaires": (rule if held is None else held, flight_s), "sans menace": (0.1, flight_s)}
        rows = {k: [row(**{"rapprochement": v + e, "vers le passeur": v + e, "élan vers le passeur": 0.5, "durée": d}) for e in noise] for k, (v, d) in sides.items()}
        notes = [[0.0, 0.0, 0.4, 1.0, 0.0, 1.0, 5.0, 2.0, 3.0, 1.0]] * (passes - apart)
        out.append({"passes": rows, "notes": notes, "contexte": [[float(k % 12), 8.0 + k % 9, 10.0, 2.0] for k in range(passes)],
                    "à part": {"autre joueur": apart, "en l'air": 0}, "bornes jamais touchées": {"élan des adversaires": 1, "sans menace": 2}})
    return out


def reality(n=20, value=-0.5):
    return [{"passes": {"base": m["passes"]["match"]}, "contexte": m["contexte"]} for m in measured(n, value, value, seed=2)]


@pytest.mark.parametrize("rule, expected", [(2.0, b.STOP), (1.2, b.STOP), (0.75, b.TIGHT), (0.0, b.GO), (-0.5, b.GO)])
def test_chaque_verdict_est_atteignable(rule, expected):
    text = b.report(measured(20, 2.0, rule), reality())
    assert f"VERDICT : {expected}\n" in text
    share = float(text.split("témoin à la règle : ")[1].split(" ")[0])
    assert share == pytest.approx((2.0 - rule) / 2.5, abs=0.07)


@pytest.mark.parametrize("cut, covered, expected", [
    ((0.4, 0.3, 0.49), 0.9, b.STOP), ((0.4, 0.3, 0.50), 0.9, b.TIGHT), ((0.6, 0.49, 0.7), 0.9, b.TIGHT), ((0.6, 0.50, 0.7), 0.9, b.GO), ((0.6, 0.55, 0.7), 0.80, b.GO), ((0.6, 0.55, 0.7), 0.79, b.UNREAD),
    ((math.nan, 0.0, 1.0), 0.9, b.UNREAD), ((0.4, 0.3, math.inf), 0.9, b.UNREAD)])
def test_seuils_du_verdict(cut, covered, expected):
    assert b.verdict(cut, covered) == expected


@pytest.mark.parametrize("drift, expected", [(0.05, b.GO), (-0.05, b.GO), (0.051, b.UNREAD), (-0.051, b.UNREAD), (math.nan, b.UNREAD)])
def test_temoin_trop_loin_du_match(drift, expected):
    assert b.verdict((0.6, 0.55, 0.7), 0.9, drift) == expected


def test_temoin_compare_au_match_dans_le_rapport():
    assert f"VERDICT : {b.GO}\n" in b.report(measured(20, 2.0, 0.0, match_=2.1), reality())
    text = b.report(measured(20, 2.0, 0.0, match_=2.3), reality())
    assert f"VERDICT : {b.UNREAD}\n" in text and "témoin contre match : -1" in text


@pytest.mark.parametrize("rule, held, words", [(1.2, 0.0, f"{b.STOP} ; non robuste au rejeu\n"), (0.0, 2.0, f"{b.GO} ; non robuste au rejeu\n"), (1.2, 1.4, f"{b.STOP}\n"), (0.0, 0.7, f"{b.GO}\n")])
def test_vote_qui_ne_tient_pas_si_les_adversaires_gardent_leur_elan(rule, held, words):
    text = b.report(measured(20, 2.0, rule, held=held), reality())
    assert f"VERDICT : {words}" in text
    assert float(text.split("vitesse du départ : ")[1].split(" ")[0]) == pytest.approx((2.0 - held) / 2.5, abs=0.07)
    assert float(text.split("plafond de la règle) : ")[1].split(" ")[0]) == pytest.approx(1.9 / 2.5, abs=0.07)
    assert "élan des adversaires 20, sans menace 40" in text


def test_aucun_verdict_ne_se_dit_pas_non_robuste():
    assert b.robust(b.UNREAD, [b.STOP]) == "" and b.robust(b.TIGHT, [b.GO, b.TIGHT]) == "" and b.robust(b.STOP, [b.STOP, b.TIGHT]) != ""


def test_trois_menaces():
    """L'adversaire relevé s'arrête après le départ ; à vitesse tenue, il continue vers la ligne."""
    foe = replace(player("a", "away", 55, 44), velocity=Vec2(0.0, -4.0))
    f = flight(runner(60, 34), [foe])
    f = f._replace(frames=[f.frames[0]] * 41)
    believed = f._replace(frames=[x._replace(true=[]) for x in f.frames])
    assert b.threat_at(believed, 10, "tenue") == b.threat_at(f, 10, "tenue") and b.threat_at(believed, 10, "relevée") == b.threat_at(f, 10, "relevée")
    assert b.threat_at(f, 10, "aucune") == [] and b.threat_at(f, 10, "relevée")[0].position == Vec2(55, 44)
    assert b.threat_at(f, 10, "tenue")[0].position.y == pytest.approx(40.0)
    contacts = {k: b.replay(f, k) for k in b.THREATS.values()}
    assert contacts["tenue"].place.x < contacts["relevée"].place.x <= contacts["aucune"].place.x + 0.3
    assert contacts["aucune"] == b.replay(flight(runner(60, 34)), "relevée")


def test_couverture_insuffisante_pas_de_verdict():
    text = b.report(measured(20, 2.0, 0.0, flight_s=1.4), reality())  # vols de la règle dans une case où le réel est vide
    assert f"VERDICT : {b.UNREAD}\n" in text


def test_le_vote_compare_la_regle_au_temoin_et_prend_la_plus_faible_couverture(monkeypatch):
    ours, real, votes = measured(20, 2.0, 0.0, match_=2.1), reality(), []
    for m in ours:
        for line in m["passes"]["règle"][::2]:
            line[sc.C["durée"]] = 1.4  # hors des cases du réel
    monkeypatch.setattr(b, "verdict", lambda cut, covered, drift: votes.append((cut, covered, drift)) or b.GO)
    b.report(ours, real)
    gap = {n: b.closing_gap(sc.variant(ours, n), sc.variant(real, "base"))[0][0] for n in b.SIDES + ("match",)}
    cut, covered, drift = votes[0]
    assert covered == pytest.approx(0.5) and cut[0] == pytest.approx(1 - gap["règle"] / gap["témoin"]) and drift == pytest.approx(gap["témoin"] / gap["match"] - 1)


def test_passes_rangees_avec_la_duree_du_temoin():
    rule, witness = [sc.table([row(**{"durée": 2.0, "rapprochement": 1.0})])], [sc.table([row(**{"durée": 1.0, "rapprochement": 3.0})])]
    (same,) = b.same_flight(rule, witness)
    assert same[0, sc.C["durée"]] == 1.0 and same[0, sc.C["rapprochement"]] == 1.0 and rule[0][0, sc.C["durée"]] == 2.0


def test_rapport_les_notes_et_les_distances():
    text = b.report(measured(3, 2.0, 0.0, apart=6), reality(3))
    assert "3 matchs du moteur, 3 réels ; 180 et 180 passes, dont 162 rejouées ; gardées telles quelles : autre joueur 18, en l'air 0" in text
    def line(label):
        return next(s for s in text.splitlines() if s.strip().startswith(label))
    assert "+0.40" in line("contact plus tard") and "+1.00" in line("règle : adversaires au-delà")
    assert line("coupée").split("témoin ")[1].startswith("+0.00") and line("coupée").split("règle ")[1].startswith("+1.00")
    assert line("adversaire le plus proche").split("témoin ")[1].startswith("+5.00") and line("adversaire le plus proche").split("règle ")[1].startswith("+2.00")
    assert line("adversaire à 3 m ou moins").split("témoin ")[1].startswith("+0.00") and line("adversaire à 3 m ou moins").split("règle ")[1].startswith("+1.00")
    assert line("vitesse au contact").split("témoin ")[1].startswith("+3.00") and line("vitesse au contact").split("règle ")[1].startswith("+1.00")


def test_correction_vers_le_passeur():
    assert b.correction(sc.table([row(**{"vers le passeur": 3.0, "élan vers le passeur": 0.5})])).tolist() == [2.5]


def test_ballon_du_rejeu_porte_les_joueurs_hors_jeu_de_l_instant():
    f = flight(runner(60, 34), held=STILL | {"control_ban_until_s": {"a": 101.0}})
    ball = b.loose_ball(f, f.position, f.velocity, f.frames[0])
    assert isinstance(ball, BallState) and ball.control_ban_until_s == {"a": 101.0} and ball.receiver == "r" and ball.landed


# --- quand vient-il au ballon ? ---------------------------------------------------------------------------------------

def man(x, y, team="home"):
    return se.Man(team, x, y)


@pytest.mark.parametrize("team, passer, receiver, past, angle, run", [
    ("home", (40, 30), (50, 30), (49.4, 30), 0.0, 2.0), ("away", (40, 30), (50, 30), (49.4, 30), 180.0, -2.0), ("home", (50, 30), (50, 20), (50, 20), 90.0, None),
    ("home", (40, 30), (50, 40), (50, 40.6), 45.0, 0.0), ("away", (60, 30), (50, 30), (50.27, 30), 0.0, None)])
def test_contexte_d_une_passe(team, passer, receiver, past, angle, run):
    near, ball, found, course = b.setting(3.5, (Vec2(40, 30), Vec2(46, 38)), 0.5, man(*passer, team), man(*receiver, team), man(*past, team))
    assert (near, ball, found) == (3.5, 20.0, angle) and (math.isnan(course) if run is None else course == run)


def test_ballon_reel_vu_ou_non(monkeypatch):
    real_scene(monkeypatch)
    frames = list(b.sr.read_skillcorner("x"))
    for hidden, expected in ((None, 12.0), (25, math.nan), (20, math.nan)):
        shown = [replace(f, ball=None if f.number == hidden else (40 + 1.2 * (f.number - 20), 30)) for f in frames]
        monkeypatch.setattr(b.sr, "read_skillcorner", lambda mid, shown=shown: iter(shown))
        assert b.real_match("x")["contexte"][0][1] == pytest.approx(expected, nan_ok=True)


def test_classes_bornes():
    nan = math.nan
    s = np.array([[0.0, 5.0, 0.0, 1.0], [2.0, 10.0, 44.9, 0.0], [3.9, 14.9, 45.0, -1.0], [4.0, 15.0, 135.0, nan], [9.0, nan, 135.1, 2.0]])
    found = b.classes(s, np.array([0, 1, 2, 2, 1]), (10.0, 15.0))
    where = {f"{k}/{g}": np.flatnonzero(p).tolist() for k, v in found.items() for g, p in v.items()}
    assert list(where.values()) == [[0], [1, 2], [3], [], [4], [0], [1, 2], [3], [0, 1], [2, 3], [4], [0, 1, 4], [2], [3], [0], [1, 4], [2, 3],
                                    [0], [1, 2], [], [], [], [3]]
    assert "Adversaire et vitesse/adversaire à moins de 4 m, passe lente" in where


def test_moyenne_a_distance_egale():
    """Deux longueurs, valeurs 1 et 3 : la part de chaque longueur vient des poids, pas de l'échantillon."""
    t = [sc.table([row(**{"écart": 5.0})] * 9 + [row(**{"écart": 12.0})] * 1)] * 4
    v = [np.array([1.0] * 9 + [3.0])] * 4
    everyone = [np.ones(10, bool)] * 4
    assert b.standard(t, v, everyone, np.array([0.5, 0.5, 0, 0, 0])) == pytest.approx((2.0, 2.0, 2.0))
    assert b.standard(t, v, [np.array([True] * 9 + [False])] * 4, np.array([0.5, 0.5, 0, 0, 0]))[0] == 1.0  # longueur absente de la classe


def test_tableau_du_contexte():
    ours, real = measured(3, 2.0, 0.0), reality(3)
    lines = b.context(ours, real)
    def line(label):
        return next(x for x in lines if x.strip().startswith(label))
    assert line("vers l'avant").count("(180)") == 3 and line("de côté").count("trop peu (0)") == 3 and line("2 à 4 m").count("trop peu (30)") == 3
    match_part, rule_part = (line("vers l'avant").split(f"{name} ")[1] for name in ("match", "règle"))
    assert match_part.startswith("+1.") and rule_part.startswith("-0.")  # 2 − 0,5 et 0 − 0,5, au bruit près
    shares = [int(x) for x in match_part.split("], ")[1].split(" %")[0].split(" / ")]
    assert shares[0] > 70 and shares[2] == 0 and abs(sum(shares) - 100) <= 1


def test_parts_a_distance_egale():
    """Passes courtes : personne ne vient ; longues : tous. Le réel a autant des deux, le moteur 9 courtes pour une longue."""
    def side(short, long):
        rows = [row(**{"écart": 5.0})] * short + [row(**{"écart": 12.0, "vers le passeur": 3.0})] * long
        return [{"passes": dict.fromkeys(("base", "match", "règle"), rows), "contexte": [[5.0, 8.0 + k % 9, 10.0, 2.0] for k in range(len(rows))]}] * 2
    text = next(x for x in b.context(side(180, 20), side(100, 100)) if x.strip().startswith("vers l'avant"))
    assert text.count(", 50 / 50 / 0 %") == 3 and text.count("+1.50 [") == 3


def test_vitesse_de_la_passe_du_moteur():
    probe = b.BlankProbe(1)
    probe.flight = flight(runner(60, 34))
    assert probe.ball_after(0.0) == Vec2(40, 34) and 45.5 < probe.ball_after(0.5).x < 47.0
