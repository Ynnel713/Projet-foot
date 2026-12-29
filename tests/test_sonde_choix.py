"""Sonde de fidélité aux attributs, choix, courses et endurance en match (ticket methode/ATT-02c2, DEC-328)."""

from __future__ import annotations

import json
import math
from dataclasses import replace
from functools import lru_cache
from types import SimpleNamespace

import pytest

from scripts import sonde_choix as sc
from scripts import sonde_fidelite as sf
from scripts.sonde_attaque import NARROW
from tests.scenes import player
from v2engine import decision, duel, match, possession
from v2engine.ball_state import BallState
from v2engine.cerveau import BALLON_LIBRE
from v2engine.geometry import Vec2

NAMES = ("_record_decision", "think", "take_on_succeeds", "hook_succeeds", "pass_launch", "_build_players")


@lru_cache(maxsize=None)
def half(probe=True):
    return sc.play(4, "Pace", "home", duration_minutes=30.0, probe=probe, keep_cases=probe)


# --- match ------------------------------------------------------------------------------------------------------------

def test_la_sonde_ne_change_pas_le_match_et_rend_le_moteur():
    before = [getattr(match, n) for n in NAMES], decision.visible_teammates
    assert half()["empreinte"] == half(False)["empreinte"] and half()["score"] == half(False)["score"]
    assert before == ([getattr(match, n) for n in NAMES], decision.visible_teammates)


def test_les_comptes_se_tiennent():
    cells = half()["équipes"]
    for cell in cells.values():
        assert 0 < cell["choix"] <= cell["décisions"] and 0 < cell["passes perdues"] < cell["passes"] < cell["décisions"]
        assert cell["pressé"] <= cell["décisions"] and 0 < cell["choix sans pression"] < cell["choix"]
        assert 0 < cell["réceptions hautes"] and 0 < cell["en appel"] and cell["joueurs à la fin"] == 10
    for kind in ("longues", "courtes"):  # une course : un gagnant, un perdant
        home, away = (cells[t].get(kind, 0) for t in ("home", "away"))
        assert home == away == sum(cells[t].get(f"{kind} gagnées", 0) for t in ("home", "away")) \
            == sum(cells[t].get(f"{kind} premier", 0) for t in ("home", "away"))
    assert {c[1] for c in half()["cas"]} >= {"passe reçue", "passe perdue", "réception haute"}


def test_toutes_les_mesures_se_lisent():
    named = set(sc.METRICS)
    assert set(sc.MEASURES) == set(sc.laws()) == set(sc.SACRIFICE)
    assert all({key, *(k for k in (direct, counter) if k)} <= named for key, _, direct, counter in sc.MEASURES.values())
    assert all(set(keys) <= named for keys in sc.ASIDE.values())


@pytest.mark.parametrize("attribute", ("Acceleration", "Stamina", "Vision"))
def test_un_seul_attribut_regle_gardiens_exclus(monkeypatch, attribute):
    seen, simulate = {}, match.simulate_match

    def simulated(*args, **kwargs):
        build = match._build_players

        def built(lineup, team, positions):
            seen[team] = build(lineup, team, positions)
            return seen[team]
        match._build_players = built  # `play` remet la vraie ; `monkeypatch` remettrait celle réglée par la sonde
        return simulate(*args, **kwargs)
    monkeypatch.setattr(match, "simulate_match", simulated)
    sc.play(3, None, None, duration_minutes=0.02)
    real = dict(seen)
    sc.play(3, attribute, "away", duration_minutes=0.02)
    for team, note in (("home", 60), ("away", 85)):
        for before, after in zip(real[team], seen[team], strict=True):
            keeper = after.poste == "GK"
            assert after.attributes == {**before.attributes, **({} if keeper else {attribute: note})}
            if attribute != "Vision":
                field = attribute.lower()
                assert getattr(after, field) == (getattr(before, field) if keeper else note)


# --- scènes plantées --------------------------------------------------------------------------------------------------

@pytest.fixture
def probe():
    collector = sc.ChoiceProbe()
    restore = collector.install()
    yield collector
    restore()


def _tick(probe, now, players, holder=None, chasers=None, running=True, **ball):
    state = BallState(position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0), holder=holder, **ball)
    state.chasers = chasers or {}
    probe.role.update({n: BALLON_LIBRE for n in state.chasers.values()} if running else {})
    probe(now, players, state, None)


def _moving(name, team, x, vx, vy=0.0, y=34.0):
    man = player(name, team, x, y)
    man.velocity = Vec2(vx, vy)
    return man


def test_le_seuil_de_la_passe_longue_est_celui_du_moteur():
    assert sc.KEY_GAIN_M == decision._KEY_PASS_GAIN_M


@pytest.mark.parametrize("starts, end, kind", [
    ((40.0, 61.0), 50.0, "longues"),  # 10 et 11 m
    ((45.0, 55.0), 50.0, "courtes"),
    ((38.0, 60.5), 50.0, "longues"),  # 12 et 10,5 m
    ((38.0, 55.0), 50.0, None),  # 7 m d'écart au départ : pas disputée
    ((48.5, 52.0), 50.0, None)])  # trop courte
def test_la_course_disputee(probe, starts, end, kind):
    first = [player("a", x=starts[0]), player("b", "away", starts[1])]
    _tick(probe, 1.0, first, chasers={"home": "a", "away": "b"})
    _tick(probe, 2.0, [player("a", x=49.0), player("b", "away", 51.0)], chasers={"home": "a", "away": "b"})
    _tick(probe, 3.0, [player("a", x=end), player("b", "away", 51.0)], holder="a")
    for k in ("longues", "courtes"):
        won = 1 if k == kind else 0
        assert [probe.cells[t][k] for t in ("home", "away")] == [won, won]
        assert probe.cells["home"][f"{k} gagnées"] == won and probe.cells["away"][f"{k} gagnées"] == 0


def test_une_course_prise_par_un_autre_ou_coupee_ne_compte_pas(probe):
    men = [player("a", x=40.0), player("b", "away", 60.0), player("c", x=50.0)]
    _tick(probe, 1.0, men, chasers={"home": "a", "away": "b"})
    _tick(probe, 2.0, men, holder="c")  # ni l'un ni l'autre
    _tick(probe, 3.0, men, chasers={"home": "a", "away": "b"})
    _tick(probe, 4.0, men, restart="touche")
    _tick(probe, 5.0, [player("a", x=50.0), men[1]], holder="a")  # après la remise : la course d'avant est oubliée
    assert not probe.cells["home"]["longues"] and not probe.cells["home"]["courtes"]


def test_le_premier_arrive_au_ballon_ne_le_prend_pas_toujours(probe):
    both = {"home": "a", "away": "b"}  # le ballon est à l'origine
    _tick(probe, 1.0, [player("a", x=11.0, y=0.0), player("b", "away", 12.0, 0.0)], chasers=both)
    _tick(probe, 2.0, [player("a", x=1.5, y=0.0), player("b", "away", 0.9, 0.0)], chasers=both)
    _tick(probe, 3.0, [player("a", x=0.2, y=0.0), player("b", "away", 2.0, 0.0)], chasers=both)  # il l'a dépassé : il reste le premier
    _tick(probe, 4.0, [player("a", x=0.0, y=0.0), player("b", "away", 3.0, 0.0)], holder="a")
    assert [(probe.cells[t]["longues gagnées"], probe.cells[t]["longues premier"]) for t in ("home", "away")] == [(1, 0), (0, 1)]
    assert (probe.cells["home"]["longues battu"], probe.cells["away"]["longues battu"]) == (0, 1)
    _tick(probe, 5.0, [player("a", x=5.0, y=0.0), player("b", "away", 5.5, 0.0)], chasers=both)  # la course suivante repart de zéro
    _tick(probe, 6.0, [player("a", x=0.0, y=0.0), player("b", "away", 1.5, 0.0)], holder="a")
    assert (probe.cells["home"]["courtes premier"], probe.cells["away"]["courtes premier"]) == (1, 0)
    assert probe.cells["home"]["courtes battu"] == probe.cells["away"]["courtes battu"] == 0


def test_celui_qui_avait_le_ballon_au_pied_n_arrive_pas_le_premier(probe):
    both = {"home": "a", "away": "b"}  # b vient de rater son contrôle, à 0,6 m du ballon
    _tick(probe, 1.0, [player("a", x=5.0, y=0.0), player("b", "away", 0.6, 0.0)], chasers=both)
    _tick(probe, 2.0, [player("a", x=0.9, y=0.0), player("b", "away", 0.7, 0.0)], chasers=both)
    _tick(probe, 3.0, [player("a", x=0.0, y=0.0), player("b", "away", 2.0, 0.0)], chasers=both)
    probe.race = {t: (n, Vec2(x, 0.0)) for t, n, x in (("home", "a", 5.0), ("away", "b", 5.5))}  # départs à moins de 2 m d'écart
    _tick(probe, 4.0, [player("a", x=0.0, y=0.0), player("b", "away", 2.0, 0.0)], holder="a")
    assert (probe.cells["home"]["courtes premier"], probe.cells["away"]["courtes battu"]) == (1, 0)
    _tick(probe, 5.0, [player("a", x=5.0, y=0.0), player("b", "away", 0.6, 0.0)], chasers=both)
    _tick(probe, 6.0, [player("a", x=4.0, y=0.0), player("b", "away", 1.4, 0.0)], chasers=both)
    _tick(probe, 7.0, [player("a", x=3.0, y=0.0), player("b", "away", 0.8, 0.0)], chasers=both)  # parti, puis revenu : arrivé
    assert probe.first == "away"


def test_la_course_part_quand_plus_personne_n_attend_le_ballon(probe):
    both = {"home": "a", "away": "b"}
    far, near = [player("a", x=35.0), player("b", "away", 65.0)], [player("a", x=45.0), player("b", "away", 55.0)]
    _tick(probe, 1.0, far, chasers=both, running=False)  # personne n'y court encore
    _tick(probe, 2.0, far, chasers=both, receiver="m")  # passe en vol
    _tick(probe, 3.0, near, chasers=both)
    _tick(probe, 4.0, [player("a", x=50.0), near[1]], holder="a")
    assert (probe.cells["home"]["courtes"], probe.cells["home"]["longues"]) == (1, 0)
    _tick(probe, 5.0, near, chasers=both)
    _tick(probe, 6.0, near, chasers=both, receiver="m")  # redevenue une passe : oubliée
    _tick(probe, 7.0, [player("a", x=50.0), near[1]], holder="a")
    assert probe.cells["home"]["courtes"] == 1


def _turn(probe, after, rival_x=52.0, holder_later="p", ticks=11):
    """Le porteur court vers + x une demi-seconde, tourne, puis on attend la seconde de lecture."""
    rival = player("d", "away", rival_x)
    for k in range(6):
        _tick(probe, k / 10, [_moving("p", "home", 50.0, 5.0), rival], holder="p")
    _tick(probe, 0.6, [_moving("p", "home", 50.0, *after), rival], holder="p")
    for k in range(1, ticks):
        _tick(probe, 0.6 + k / 10, [_moving("p", "home", 50.0, *after), player("d", "away", 54.0), player("q", x=20.0)], holder=holder_later)
    return probe.cells["away"]["changements"], probe.cells["away"]["écart au porteur"]


@pytest.mark.parametrize("after, rival_x, count", [
    ((0.0, 5.0), 52.0, 1), ((4.0, 3.0), 52.0, 0), ((0.0, 1.5), 52.0, 0), ((0.0, 5.0), 54.0, 0)])  # 90° ; 37° ; trop lent ; trop loin
def test_le_changement_de_direction(probe, after, rival_x, count):
    assert _turn(probe, after, rival_x) == (count, pytest.approx(4.0 * count))


def test_le_changement_de_direction_exige_qu_il_garde_le_ballon(probe):
    assert _turn(probe, (0.0, 5.0), holder_later="q") == (0, 0)


@pytest.mark.parametrize("taker, team, taken", [("d", "away", 1), ("q", "home", 0)])
def test_un_virage_ou_la_defense_prend_le_ballon_est_compte_a_part(probe, taker, team, taken):
    _turn(probe, (0.0, 5.0), holder_later=taker)
    cell = probe.cells["away"]
    assert (cell["virages"], cell["virages pris"], cell["changements"]) == (1, taken, 0)


def test_la_reception_seul_en_camp_adverse(probe):
    for now, (x, rival) in enumerate(((60.0, 63.5), (60.0, 62.0), (40.0, 60.0))):  # seul ; serré ; son propre camp
        men = [player("p", x=30.0), player("r", x=x), player("d", "away", rival)]
        _tick(probe, 3.0 * now, men, holder="p")
        _tick(probe, 3.0 * now + 1, men)
        _tick(probe, 3.0 * now + 2, men, holder="r")
        _tick(probe, 3.0 * now + 2.5, men, restart="touche")
    assert (probe.cells["home"]["réceptions hautes"], probe.cells["home"]["reçoit seul"]) == (2, 1)


def test_une_recuperation_n_est_pas_une_reception(probe):
    men = [player("p", "away", x=60.0), player("r", x=60.0)]
    _tick(probe, 0.0, men, holder="p")
    _tick(probe, 1.0, men, holder="r")
    assert not probe.cells["home"]["réceptions hautes"]


def test_les_metres_de_sprint_des_deux_quarts_d_heure(probe):
    probe.trace = SimpleNamespace(events=[], fouls=[], positions=[])
    runner, keeper = _moving("p", "home", 50.0, 8.0), _moving("g", "home", 5.0, 8.0)
    keeper.poste = "GK"
    for now in (899.0, 900.0, 901.0, 4900.0, 5001.0, 5900.0):  # fin du match : 5 900 s, dernier quart d'heure dès 5 000 s
        probe.now_s = now - 1.0
        _tick(probe, now, [runner, keeper])
    probe.sprints.append((5900.0, "home", 0.0))
    for name in ("outcomes",):
        original = getattr(sc, name)
        setattr(sc, name, lambda *a: None)
        try:
            probe.finish()
        finally:
            setattr(sc, name, original)
    assert probe.cells["home"]["sprint début"] == pytest.approx(16.0) and probe.cells["home"]["sprint fin"] == pytest.approx(16.0)


def test_le_geste_face_au_gardien_ne_compte_pas(probe):
    holder = player("p", Dribbling=85)
    for rival in (player("d", "away", 51.0, Tackling=60), player("g", "away", 51.0, poste="GK", Tackling=60)):
        match.take_on_succeeds(holder, rival, 1)
        match.hook_succeeds(holder, rival, 1)
    cell = probe.cells["home"]
    assert cell["gestes"] == 2
    d = player("d", "away", 51.0, Tackling=60)
    assert cell["chance du geste"] == pytest.approx(duel.take_on_probability(holder, d, 1) + duel.hook_probability(holder, d, 1))


def test_la_passe_lancee_lit_l_ecart_type_du_moteur(probe):
    passer, mate = player("p", Passing=85, Composure=60), player("m", x=65.0)
    near = player("d", "away", 51.0)
    match.pass_launch(passer, mate, [])
    match.pass_launch(passer, mate, [near])
    match.pass_launch(passer, mate, [], cross=True)  # le centre lit Crossing : hors compte
    free, close = (math.degrees(possession.pass_error_sigmas(passer, mate, o)[0]) for o in ([], [near]))
    cell = probe.cells["home"]
    assert (cell["passes lancées"], cell["passes pressées"]) == (2, 1) and free < close
    assert cell["erreur de direction"] == pytest.approx(free + close) and cell["erreur pressée"] == pytest.approx(close)


def _decide(probe, rival_x, now=1.0, kind="dribble", gap=0.4, **kwargs):
    action = decision.Action(kind, 0.1, considered=3, gap=gap, **kwargs)
    match._record_decision([], None, player("p"), [player("d", "away", rival_x)], action, now, False)
    return probe.funnel.records[-1]


@pytest.mark.parametrize("rival_x, pressed, free", [(52.0, True, False), (54.0, False, False), (56.0, False, True)])
def test_sans_pression_veut_dire_personne_a_5_m(probe, rival_x, pressed, free):
    rec = _decide(probe, rival_x)
    assert (rec["pressé"], rec["sans gêne"], rec["écart"]) == (pressed, free, 0.4)


def test_une_option_seule_n_est_pas_un_choix_et_la_remise_ne_compte_pas(probe):
    action = decision.Action("dribble", 0.1, considered=1)
    match._record_decision([], None, player("p"), [player("d", "away", 60.0)], action, 1.0, False)
    assert probe.funnel.records[-1]["écart"] is None
    match._record_decision([], None, player("p"), [player("d", "away", 60.0)], action, 2.0, True)
    assert len(probe.funnel.records) == 1


def test_le_terrain_gagne_se_lit_vers_le_but_adverse(probe):
    assert _decide(probe, 60.0, kind="pass", target=player("m", x=70.0))["gain"] == pytest.approx(20.0)


# --- comptes finaux : ce que `finish` donne aux mesures qui votent -----------------------------------------------------

def _finish(probe, monkeypatch, results=()):
    """`finish`, la suite de chaque décision étant écrite ici : (passe reçue, ballon perdu dans les 5 s)."""
    def outcomes(_, records):
        for rec, (received, lost) in zip(records, results, strict=True):
            rec["reçue"], rec["perdue 5 s"] = received, lost
    monkeypatch.setattr(sc, "outcomes", outcomes)
    probe.finish()
    return probe.cells["home"]


def test_les_passes_perdues_et_les_passes_qui_avancent(probe, monkeypatch):
    for now, (x, spot) in enumerate(((70.0, None), (70.0, None), (65.0, None), (64.9, None), (30.0, None),
                                     (60.0, Vec2(68.0, 34.0)), (70.0, Vec2(60.0, 34.0)))):  # le point visé l'emporte sur la place du receveur
        _decide(probe, 80.0, float(now), "pass", target=player("m", x=x), spot=spot)
    _decide(probe, 80.0, 9.0, "pass", target=player("m", x=70.0), cross=True)  # un centre n'est pas compté
    _decide(probe, 80.0, 10.0)
    cell = _finish(probe, monkeypatch, [(True, False), (False, True), (True, False), (True, False), (True, False), (True, False), (True, False),
                                        (False, False), (False, False)])
    assert (cell["passes"], cell["passes perdues"], cell["passes qui avancent"]) == (7, 1, 3)  # reçues, gain de 20, 15 et 18 m
    assert probe.funnel.records[5]["gain"] == pytest.approx(18.0) and probe.funnel.records[6]["gain"] == pytest.approx(10.0)


def test_les_decisions_leur_ecart_leur_risque_et_leur_perte(probe, monkeypatch):
    _decide(probe, 52.0, 1.0, gap=0.1)
    _decide(probe, 60.0, 2.0, gap=0.25)
    _decide(probe, 60.0, 3.0, "pass", gap=0.4, target=player("m", x=70.0))  # 20 m vers le but : risquée
    action = decision.Action("dribble", 0.1, considered=1, gap=0.9)  # une option seule : pas un choix, mais une décision
    match._record_decision([], None, player("p"), [player("d", "away", 60.0)], action, 4.0, False)
    cell = _finish(probe, monkeypatch, [(False, True), (False, False), (True, True), (False, True)])
    assert (cell["décisions"], cell["décisions risquées"], cell["perdues 5 s"]) == (4, 1, 3)
    assert cell["choix"] == 3 and cell["écart"] == pytest.approx(0.75)
    assert cell["choix sans pression"] == 2 and cell["écart sans pression"] == pytest.approx(0.65)
    assert not probe.cells["away"]["décisions"]


def test_seule_la_premiere_decision_pressee_d_une_conduite_compte(probe, monkeypatch):
    rivals = (60.0, 52.0, 52.0, 52.0)  # libre, puis pressé trois fois dans la même conduite
    for k, x in enumerate(rivals):
        _decide(probe, x, 1.0 + 0.5 * k)
    _decide(probe, 52.0, 60.0)  # deux autres conduites, bien plus tard, sans perte
    _decide(probe, 52.0, 120.0)
    cell = _finish(probe, monkeypatch, [(False, False), (False, True), (False, True), (False, True), (False, False), (False, False)])
    assert (cell["pressé"], cell["pressé perdu"]) == (3, 1)


def test_les_gestes_reussis_et_rates(probe):
    holder, rival = player("p", Dribbling=85), player("d", "away", 51.0, Tackling=60)
    counted = []
    for i in range(60):
        counted.append(match.take_on_succeeds(holder, rival, 1)[0])
        counted.append(match.hook_succeeds(holder, rival, 1)[0])
    cell = probe.cells["home"]
    assert cell["gestes"] == 120 and cell["gestes réussis"] == sum(counted) and 0 < sum(counted) < 120 and sum(counted) != 60


def test_seule_la_course_au_dessus_de_25_km_h_est_un_sprint(probe, monkeypatch):
    fast, slow = _moving("p", "home", 50.0, 7.0), _moving("q", "home", 40.0, 6.9)  # 25,2 et 24,8 km/h
    _tick(probe, 1.0, [fast, slow])
    probe.now_s = 5999.0
    _tick(probe, 6000.0, [fast, slow])
    cell = _finish(probe, monkeypatch)
    assert cell["sprint début"] == pytest.approx(7.0) and cell["sprint fin"] == pytest.approx(7.0)
    fast.condition, slow.condition = replace(fast.condition, energy=0.5), replace(slow.condition, energy=0.7)
    probe.cells["home"].clear()
    cell = _finish(probe, monkeypatch)
    assert cell["joueurs à la fin"] == 2 and cell["réserve"] == pytest.approx(1.2)


def test_un_virage_au_plus_par_seconde(probe):
    rival, velocities = player("d", "away", 52.0), [(5.0, 0.0)] * 6 + [(0.0, 5.0)] * 5 + [(-5.0, 0.0)] * 5  # 90° à 0,6 s, encore 90° à 1,1 s
    for k, v in enumerate(velocities):
        _tick(probe, k / 10, [_moving("p", "home", 50.0, *v), rival], holder="p")
    assert probe.cells["away"]["virages"] == 1
    for k, v in enumerate([(0.0, -5.0)] * 6, start=len(velocities)):  # à 1,6 s : la seconde est passée
        _tick(probe, k / 10, [_moving("p", "home", 50.0, *v), rival], holder="p")
    assert probe.cells["away"]["virages"] == 2


@pytest.mark.parametrize("starts, kind", [
    ((40.0, 58.0), "courtes"), ((40.0, 60.0), "longues"),  # 9 m ; 10 m tout juste ; écarts de 2 et 0 m
    ((39.0, 58.9), None), ((47.0, 53.0), "courtes"), ((47.1, 53.0), None)])  # 2,1 m d'écart ; 3 m tout juste ; 2,95 m
def test_les_bornes_de_la_course_disputee(probe, starts, kind):
    men = [player("a", x=starts[0]), player("b", "away", starts[1])]
    _tick(probe, 1.0, men, chasers={"home": "a", "away": "b"})
    _tick(probe, 2.0, [player("a", x=50.0), men[1]], holder="a")
    assert {k: probe.cells["home"][k] for k in ("courtes", "longues") if probe.cells["home"][k]} == ({kind: 1} if kind else {})


# --- lecture ----------------------------------------------------------------------------------------------------------

CHOSEN = {a: {"graines": 36, "absence": True, "détectable": 0.1, "absence directe": True, "détectable direct": 0.1} for a in sc.MEASURES}
GOOD = {a: 1.4 if sense >= 0 else 0.6 for a, (_, sense, _, _) in sc.MEASURES.items()}


def _cell(factors=None, seed=0):
    """Une équipe : 100 au dénominateur, 30 au numérateur, à la graine près ; `factors` : mesure -> multiplicateur."""
    cell = {}
    for k, (num, den, _, _) in sc.METRICS.items():
        cell[den] = 100.0
        cell.setdefault(num, 30.0 + seed % 3)
    for k, f in (factors or {}).items():
        cell[sc.METRICS[k][0]] = (30.0 + seed % 3) * f
    return cell


def _series(start, effects=GOOD, more=None, n=36):
    rows = []
    for a, (key, _, direct, counter) in sc.MEASURES.items():
        factors = {k: effects.get(a, 1.0) for k in (key, direct, counter) if k and k != "gestes"} | {key: effects.get(a, 1.0)} | (more or {}).get(a, {})
        for i in range(start, start + n):
            for high in ("home", "away"):
                low = "away" if high == "home" else "home"
                rows.append({"graine": i, "attribut": a, "haute": high, "score": [1, 1], "équipes": {high: _cell(factors, i), low: _cell(None, i)}})
    return rows


def _pilot(n=36):
    return [{"graine": i, "attribut": None, "haute": None, "score": [1, 1],
             "équipes": {"home": _cell(None, i), "away": _cell(None, i + 1)}} for i in range(n)]


def test_tout_visible():
    text = sc.report(_series(0), CHOSEN)
    assert text.count("=> visible ; cause : —") == len(sc.MEASURES) and "ARRÊT" not in text and "EXTENSION" not in text


def test_le_temoin_non_visible_arrete():
    text = sc.report(_series(0, {**GOOD, "Decisions": 0.95}), CHOSEN)
    assert "TÉMOIN NON VISIBLE" in text and text.count("arrêt, aucun verdict") == 1
    flat = sc.report(_series(0, more={"Decisions": {"perdu": 1.0}}), CHOSEN)  # indicateur direct plat : pas un défaut de forçage
    assert "TÉMOIN" not in flat.split("TÉMOINS")[0] and "Decisions" in flat.split("EXTENSION DEMANDÉE")[1]


def test_l_indicateur_direct_retient_decisions():
    assert "indicateur direct sans effet" in sc.report(_series(0, more={"Decisions": {"perdu": 1.0}}), CHOSEN)
    text = sc.report(_series(0, more={"Decisions": {"perdu": 1.5}}), CHOSEN)
    assert "cause : inconnue : propriétaire" in text


def test_composure_sans_pression_s_arrete_apres_deux_series():
    acting = {"Composure": {"sans pression": 0.6}}
    rows, quiet = _series(0, more=acting), [r for r in _series(100) if r["attribut"] == "Composure"]
    first = sc.report(rows, CHOSEN)
    assert "ALERTE : Composure" in first and "EXTENSION DEMANDÉE (Composure) : 72 matchs" in first and "ARRÊT" not in first
    assert "alerte sans pression, non confirmée" in sc.report(rows, CHOSEN, quiet)
    for factor, stop in ((0.6, True), (1.6, False)):  # le même sens deux fois
        again = [r for r in _series(100, more={"Composure": {"sans pression": factor}}) if r["attribut"] == "Composure"]
        assert ("ARRÊT : Composure" in sc.report(rows, CHOSEN, again)) == stop


def test_un_compteur_en_sens_inverse_va_au_proprietaire():
    text = sc.report(_series(0, {**GOOD, "Dribbling": 1.1}, more={"Dribbling": {"chance du geste": 0.5}}), CHOSEN)
    assert "=> établi, peu visible ; cause : inconnue : propriétaire" in text.split("DRIBBLING")[1].split("FLAIR")[0]
    assert set(sc.COUNTER_SENSE) == {c for *_, c in sc.MEASURES.values() if c}


def test_l_ordre_de_l_extension():
    asked = [(4, 72, "a"), (2, 216, "b"), (0, 216, "c"), (2, 108, "d"), (4, 216, "e")]
    assert sc.extension(asked) == (["c", "d", "b"], ["a", "e"])
    assert sc.extension(asked[:1]) == (["a"], [])


def test_le_temoin_passe_en_tete_de_l_extension():
    big = {a: {**c, "graines": 108} for a, c in CHOSEN.items()}
    flat = {**GOOD, "Pace": 1.0, "Agility": 1.0, "Vision": 1.0}
    text = sc.report(_series(0, flat, more={"Decisions": {"perdu": 1.0}}, n=108), big)
    asked = text.split("EXTENSION DEMANDÉE")[1]
    assert "Decisions" in asked.split(")")[0] and "432 matchs" in asked and "faute de place, non tranchés" in asked


def test_un_attribut_laisse_hors_de_l_extension_est_non_tranche():
    rows = _series(0, {**GOOD, "Pace": 1.0, "Agility": 1.0})
    text = sc.report(rows, CHOSEN, [r for r in _series(100) if r["attribut"] == "Pace"])
    assert "=> non tranché ; cause : trop peu de matchs" in text.split("AGILITY")[1].split("STAMINA")[0]
    assert "EXTENSION DEMANDÉE" not in text and "à lire après extension" not in text


def test_l_ecart_des_courses_est_donne_en_courses_par_match():
    assert "course gagnée de plus" in sc.report(_series(0), CHOSEN).split("PACE")[1].split("ACCELERATION")[0]


def test_le_sens_inverse_va_au_proprietaire_et_flair_n_a_pas_de_sens():
    text = sc.report(_series(0, {**GOOD, "Pace": 0.6, "Flair": 0.6}), CHOSEN)
    assert text.count("=> inverse ; cause : inconnue : propriétaire") == 1
    assert "=> visible" in text.split("FLAIR")[1].split("DECISIONS")[0]


def test_series_melangees_ou_incompletes_refusees():
    rows = _series(0)
    for bad in ((rows[:-1], CHOSEN), (rows + rows[:2], CHOSEN), (rows, CHOSEN, _series(0)), (rows, CHOSEN, _series(100)[:10])):
        with pytest.raises(AssertionError):
            sc.report(*bad)


@pytest.mark.parametrize("result, law, counter, direct, expected", [
    (sf.VISIBLE_, lambda n: n, None, None, "—"), (sf.OPEN, lambda n: n, None, None, "trop peu de matchs"),
    (sf.VISIBLE_, lambda n: n, None, sf.INVERSE, "inconnue : propriétaire"),
    (sf.SMALL, lambda n: min(n, 85) + 1000.0, None, None, "saturation"), (sf.SMALL, lambda n: n + 100.0, None, None, NARROW),
    (sf.SMALL, lambda n: n, None, None, "effet dilué"), (sf.PROVEN, lambda n: n, None, None, "mauvais branchement"),
    (sf.SMALL, lambda n: n, sf.TO_CONFIRM, None, "effet dilué"), (sf.SMALL, lambda n: n, sf.INVERSE, None, "inconnue : propriétaire"),
    (sf.PROVEN, lambda n: n, sf.VISIBLE_, None, "effet dilué"), (sf.PROVEN, lambda n: n, sf.TO_CONFIRM, None, "mauvais branchement")])
def test_la_cause(result, law, counter, direct, expected):
    assert sc.cause(result, law, counter, direct) == expected


def test_le_plan_tient_le_plafond_et_ne_montre_aucun_effet(tmp_path, capsys):
    pilot, out = tmp_path / "p.json", tmp_path / "plan.json"
    pilot.write_text(json.dumps({"matchs": _pilot()}), encoding="utf-8")
    sc.main(["plan", str(pilot), "--json", str(out)])
    chosen = json.loads(out.read_text(encoding="utf-8"))
    assert set(chosen) == set(sc.MEASURES) and 2 * sum(c["graines"] for c in chosen.values()) <= sc.SERIES_MAX
    assert chosen["Decisions"]["détectable direct"] is not None and chosen["Pace"]["détectable direct"] is None
    assert "écart détectable" in capsys.readouterr().out and "haut" not in out.read_text(encoding="utf-8")
    with pytest.raises(AssertionError):
        sc.plan(_series(0))


def test_au_plafond_l_ordre_de_sacrifice(monkeypatch):
    monkeypatch.setattr(sc, "detectable", lambda rows, key, n: 0.5)  # personne n'atteint 13 %
    chosen = sc.plan(_pilot())
    small = [a for a in sc.SACRIFICE if chosen[a]["graines"] == 36]
    assert small == list(sc.SACRIFICE[:len(small)]) and 0 < len(small) < len(sc.MEASURES)
    assert not any(c["absence"] for c in chosen.values()) and 2 * sum(c["graines"] for c in chosen.values()) <= sc.SERIES_MAX


def test_la_loi_bouge_pour_les_onze_attributs():
    for a, (_, law) in sc.laws().items():
        assert law(60) != law(85), a


def test_reunir_garde_tous_les_matchs(tmp_path):
    for k in range(2):
        (tmp_path / f"{k}.json").write_text(json.dumps({"matchs": _pilot(3 * (k + 1))}), encoding="utf-8")
    sc.main(["reunir", str(tmp_path / "0.json"), str(tmp_path / "1.json"), "--json", str(tmp_path / "t.json")])
    assert len(json.loads((tmp_path / "t.json").read_text(encoding="utf-8"))["matchs"]) == 9
