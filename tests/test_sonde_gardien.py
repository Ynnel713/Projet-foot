"""Sonde de fidélité aux attributs, gardien par rejeu (ticket methode/ATT-02b, DEC-278)."""

from __future__ import annotations

import json
import math
import random
from dataclasses import replace
from functools import lru_cache
from types import SimpleNamespace

import numpy as np
import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import sonde_gardien as sg
from tests.scenes import player
from v2engine import gardien, match, shooting
from v2engine.flux import PASSE
from v2engine.geometry import Vec2

NAMES = ("keeper_profile", "keeper_lean_odds", "keeper_reaction", "keeper_reach_m", "lateral_reach_m", "_keeper_reaches",
         "save_outcome", "pass_launch", "_build_players")


@lru_cache(maxsize=None)
def half(mode="rejeu", high=None, probe=True):
    return sg.play(7, mode, high, duration_minutes=30.0, probe=probe, keep_cases=probe)


# --- notes et neutralité ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("mode, high", [("rejeu", None), ("controle", "away"), ("lancer", "away"), ("lancer", "home"),
                                        (sg.FACE, "home"), (sg.REFLEXES, "away")])
def test_seul_le_gardien_est_regle(monkeypatch, mode, high):
    seen, real = {}, match._build_players

    def build(lineup, team, positions):
        seen[team] = real(lineup, team, positions)
        return seen[team]
    monkeypatch.setattr(match, "_build_players", build)
    forced = {}
    wrap = sg.force_wrap

    def spy(inner, notes):
        built = wrap(inner, notes)

        def record(lineup, team, positions):
            forced[team] = built(lineup, team, positions)
            return forced[team]
        return record
    monkeypatch.setattr(sg, "force_wrap", spy)
    sg.play(3, mode, high, duration_minutes=0.02)
    assert set(forced) == {"home", "away"}
    for team, men in forced.items():
        for before, after in zip(seen[team], men, strict=True):
            if after.poste != "GK":
                assert after == before
                continue
            names = {"rejeu": (), "controle": sg.MEASURES, "lancer": (sg.THROWING,)}.get(mode, (mode,))
            notes = {sg.RUSH: 60} if mode == "rejeu" else dict.fromkeys(names, 85 if team == high else 60)
            assert after.attributes == {**before.attributes, **notes}


def test_le_rejeu_ne_change_pas_le_match():
    assert half()["empreinte"] == half(probe=False)["empreinte"]
    before = [getattr(match, n) for n in NAMES] + [gardien.race]
    sg.play(3, duration_minutes=0.05)
    assert before == [getattr(match, n) for n in NAMES] + [gardien.race]


def test_le_rejeu_a_la_vraie_note_redonne_le_match():
    checks = half()["contrôles"]
    assert checks["ballons libres"] == checks["ballons libres, même issue à 60"] > 0
    shots = checks.get("tirs", 0)
    assert shots == checks.get("tirs, même issue", 0)
    # la graine 11 toujours ; puis, sans aucun tir jusque-là (cela dépend de la machine), la première qui en montre un
    for seed in range(11, 21):
        row = sg.play(seed, duration_minutes=30.0)["contrôles"]
        assert row.get("tirs", 0) == row.get("tirs, même issue", 0)
        shots += row.get("tirs", 0)
        if shots:
            break
    assert shots > 0


def test_tirs_et_arrets_comptes_comme_au_journal(monkeypatch):
    traces, simulate = [], match.simulate_match
    monkeypatch.setattr(match, "simulate_match", lambda *a, **k: traces.append(simulate(*a, **k)) or traces[-1])
    row = sg.play(10, duration_minutes=45.0)  # graine 7 : plus aucun arrêt au L206
    shots = [s for s in traces[0].shots if s.keeper_time_s is not None]
    saves = [s for s in shots if s.outcome in (shooting.HELD, shooting.PARRIED, shooting.TIPPED)]
    played = [row["joué"][t][sg.REFLEXES] for t in ("home", "away")]
    assert len(shots) > 0 and sum(c.get("gestes", 0) for c in played) == row["rejeu"][sg.REFLEXES]["gestes"] == len(shots)
    assert sum(c.get("oui", 0) for c in played) == row["rejeu"][sg.HANDLING]["gestes"] == len(saves)


# --- gestes plantés ---------------------------------------------------------------------------------------------------

def _keeper(**notes):
    base = {"Reflexes": 70, "One_on_Ones": 70, "Handling": 70, "Kicking": 70, "Throwing": 70, "Eccentricity": 70, "Agility": 65}
    keeper = player("g", "home", 3.0, 34.0, poste="GK", **{**base, **notes})
    keeper.attributes[sg.RUSH] = 60
    return keeper


@pytest.fixture
def probe():
    collector = sg.KeeperProbe()
    restore = collector.install()
    yield collector
    restore()


@pytest.mark.parametrize("gap, elapsed, face, reflexes, duel", [
    (1.00, 0.20, True, (1, 1), (0, 1)),  # figé, portée debout seule : 0,873 m à 60, 1 m par défaut, 1,085 m à 85
    (2.00, 0.50, False, (0, 1), None),  # plongeon : 1,84 m après 0,36 s de réaction, 2,44 m après 0,26 s
    (3.00, 0.50, True, (0, 0), (0, 0))])
def test_un_tir_plante_a_60_et_a_85(probe, gap, elapsed, face, reflexes, duel):
    keeper = _keeper(Reflexes=75, One_on_Ones=75)
    profile = match.keeper_profile(keeper, face)
    match.keeper_reaction(elapsed, gap, profile[0], profile[1], False)
    probe._shot(gap <= match.keeper_reach_m(elapsed, 0.0, *profile), True, None)
    seen = {a: (c["bas"], c["haut"]) for a, c in probe.replay.items()}
    assert seen == {sg.REFLEXES: reflexes, **({sg.FACE: duel} if face else {})}
    assert probe.checks["tirs"] == probe.checks["tirs, même issue"] == 1


@pytest.mark.parametrize("height, ceiling, saved", [(0.5, 2.6, 1), (2.2, 2.6, 0), (0.5, 0.4, 0)])
def test_la_hauteur_du_ballon_reduit_la_portee_rejouee(probe, height, ceiling, saved):
    """D-172 : même écart, un ballon haut (ou au-dessus de ses mains) n'est plus arrêté."""
    profile = match.keeper_profile(_keeper(Reflexes=85), False)
    match.keeper_reaction(0.5, 2.0, profile[0], profile[1], False)
    match.lateral_reach_m(match.keeper_reach_m(0.5, 0.0, *profile), height)
    probe.ceiling = ceiling
    probe._shot(bool(saved), True, None)
    assert probe.replay[sg.REFLEXES]["haut"] == saved and probe.checks["tirs, même issue"] == 1


def test_l_ecran_retarde_les_deux_notes(probe):
    profile = match.keeper_profile(_keeper(Reflexes=75), False)
    match.keeper_reaction(0.5, 2.0, 0.0, 0.0, False)
    probe._shot(2.0 <= match.keeper_reach_m(0.5, 0.0, profile[0] + 0.1, *profile[1:]), True, None)  # vu 0,1 s plus tard
    assert probe.replay[sg.REFLEXES]["haut"] == 0  # 1,84 m : le retard de l'écran s'ajoute à sa réaction


def test_tir_au_dessus_des_mains_jamais_arrete(probe):
    match.keeper_profile(_keeper(), True)
    probe._shot(False, True, None)
    assert probe.replay[sg.REFLEXES] == {"bas": 0, "haut": 0, "gestes": 1, "changés": 0}


def test_arret_capte_dans_sa_surface_seulement(probe):
    match.keeper_profile(_keeper(), False)
    origin, goal = Vec2(16.5, 34.0), Vec2(0.0, 34.0)
    probe.saves = [(0.3, origin, goal, 70.0)]
    probe._shot(True, False, SimpleNamespace(outcome=shooting.PARRIED))
    assert (probe.replay[sg.HANDLING]["bas"], probe.replay[sg.HANDLING]["haut"]) == (0.0, 0.0)
    probe._shot(True, True, SimpleNamespace(outcome=shooting.HELD))
    cell = probe.replay[sg.HANDLING]
    assert (cell["bas"], cell["haut"], cell["gestes"]) == (pytest.approx(0.240, abs=1e-3), pytest.approx(0.367, abs=1e-3), 2)
    assert probe.played[("home", sg.HANDLING)] == {"oui": 1, "gestes": 2} and probe.checks["captés"] == 1


def test_relances_rejouees_avec_les_memes_tirages(probe):
    keeper, near, far = _keeper(), player("m", "home", 23.0, 34.0), player("l", "home", 60.0, 34.0)
    launch = match.pass_launch
    random.seed(1)
    PASSE.seed(5)
    kicked = launch(keeper, far, lofted=True)
    state = PASSE.getstate()
    PASSE.seed(5)
    assert kicked == sg.possession.pass_launch(keeper, far, lofted=True) and PASSE.getstate() == state
    PASSE.seed(5)
    ends = {}
    for note in (60, 85):
        PASSE.seed(5)
        ends[note] = sg.possession.pass_launch(sg.with_note(keeper, "Kicking", note), far, lofted=True)[1].distance_to(far.position)
    cell = probe.replay[sg.KICKING]
    assert (cell["bas"], cell["haut"], cell["gestes"]) == (pytest.approx(ends[60]), pytest.approx(ends[85]), 1) and ends[85] < ends[60]
    launch(keeper, near)  # au pied : ni Kicking ni Throwing
    assert sg.THROWING not in probe.replay
    keeper.in_hands = True
    launch(keeper, near)
    launch(keeper, far)  # hors de portée de son bras aux deux notes
    assert probe.replay[sg.THROWING]["gestes"] == 1 and probe.replay[sg.THROWING]["haut"] < probe.replay[sg.THROWING]["bas"]
    launch(player("x", "home", 5.0, 34.0), far, lofted=True)
    assert probe.replay[sg.KICKING]["gestes"] == 1  # un joueur de champ n'est pas suivi


def test_receveur_en_course_attendu_au_temps_de_vol_du_ballon(monkeypatch, probe):
    """Le moteur fait voler le long ballon sans roulement : il arrive plus tôt qu'une passe au sol de même distance."""
    keeper, runner = _keeper(), replace(player("l", "home", 50.0, 34.0), velocity=Vec2(5.0, 0.0))
    monkeypatch.setattr(PASSE, "gauss", lambda mu, sigma: mu)
    velocity, aim = match.pass_launch(keeper, runner, lofted=True)
    ball = SimpleNamespace(velocity=velocity, mode=None, z=0.0, vz=0.0, landed=False)
    match._launch_aerial(ball, keeper.position.distance_to(aim))
    flight, z, vz, bounces = 0.0, 0.0, ball.vz, 0
    while not bounces:  # vol joué pas à pas, sans la formule de la sonde
        step = match.hauteur.step_height(z, vz, 0.01)
        z, vz, bounces, flight = step.z, step.vz, step.bounces, flight + 0.01
    there = runner.position + runner.velocity * flight
    cell, strike, run = (probe.replay[name[sg.KICKING]] for name in ({sg.KICKING: sg.KICKING}, sg.STRIKE, sg.RUN))
    assert cell["bas"] == pytest.approx(aim.distance_to(there), abs=0.1) == pytest.approx(run["bas"], abs=0.1)
    slow = sg.possession.pass_travel_s(47.0)
    assert slow - flight > 0.3  # la loi au sol attendait le receveur trop loin
    assert strike["bas"] == pytest.approx(0.0, abs=1e-9) == strike["haut"]  # sans erreur d'exécution


def test_arrivee_du_ballon():
    start, far = Vec2(5.0, 34.0), Vec2(75.0, 34.0)
    speed = sg.possession.kick_speed_cap_mps(85)
    end, travel = sg.arrives(start, far, Vec2(speed, 0.0), True)  # 70 m : frappe bornée, il retombe avant
    assert 60.0 < end.x < 74.0 and end.y == 34.0
    place, velocity, dt = start, Vec2(speed, 0.0), match.TICK_SECONDS
    for _ in range(round(travel / dt)):  # vol au pas du moteur, freiné par l'air seul
        place, velocity = place + velocity * dt, sg.freinage.step_velocity(velocity, dt, True)  # il avance, puis il freine
    assert end.x == pytest.approx(place.x, abs=speed * dt)
    near = Vec2(52.0, 34.0)
    velocity = Vec2(sg.freinage.launch_speed(47.0, 6.0), 0.0)
    assert sg.arrives(start, near, velocity, True) == (near, pytest.approx(3.03, abs=0.01))
    rolled = sg.arrives(start, near, velocity, False)
    place, steps = start, 0
    while place.x < near.x:  # au sol, freiné par la pelouse, au pas du moteur
        place, velocity, steps = place + velocity * dt, sg.freinage.step_velocity(velocity, dt), steps + 1
    assert rolled[0] == near and (steps - 1) * dt - 1e-9 <= rolled[1] <= steps * dt + 1e-9


def test_receveur_arrete_le_detour_est_l_erreur_de_frappe(probe):
    PASSE.seed(8)
    keeper = _keeper()
    for x in (30.0, 45.0, 60.0):
        match.pass_launch(keeper, player("l", "home", x, 30.0), lofted=True)
    keeper.in_hands = True
    match.pass_launch(keeper, player("m", "home", 25.0, 30.0))
    match.pass_launch(keeper, player("m", "home", 39.0, 34.0))  # 36 m : à portée à 85, pas à 60
    for kind in sg.STRIKE:
        for side in ("bas", "haut"):
            assert probe.replay[kind][side] == pytest.approx(probe.replay[sg.STRIKE[kind]][side], abs=0.01)
            assert probe.replay[sg.RUN[kind]][side] == pytest.approx(0.0, abs=1e-9)
    assert probe.checks["relances du match"] == probe.checks["relances du match, même ballon"] == probe.checks["relances"] == 5
    assert probe.checks["lancers hors de portée à 60"] == 1


def test_un_ballon_libre_ne_compte_qu_une_fois(monkeypatch):
    answers = {60: [False, False, False, False], 85: [False, True, False, False]}
    calls = {60: 0, 85: 0}

    def race(keeper, ball, players, engaged=False):
        note = keeper.attributes[sg.RUSH]
        if engaged == "réel":
            return SimpleNamespace(rush=False)
        calls[note] += 1
        return SimpleNamespace(rush=answers[note][calls[note] - 1])
    monkeypatch.setattr(gardien, "race", race)
    probe = sg.KeeperProbe()
    restore = probe.install()
    ball = SimpleNamespace(holder=None, restart=None)
    for now in (0.0, 0.1, 0.2, 0.6):  # 0,4 s sans course : un autre ballon
        probe(now, [], ball, None)
        gardien.race(_keeper(), ball, [], "réel")
    probe.finish()
    restore()
    assert probe.replay[sg.RUSH] == {"bas": 0, "haut": 1, "gestes": 2, "changés": 1}
    assert calls == {60: 4, 85: 3}  # course gagnée à 85 : la suite de ce ballon n'est plus rejouée
    assert probe.checks["ballons libres"] == probe.checks["ballons libres, même issue à 60"] == 2


def test_depart_avant_le_ballon_meme_tirage(probe):
    keeper, origin = _keeper(Eccentricity=60), Vec2(14.0, 34.0)
    sg.LECTURE.seed(3)
    draws = [sg.LECTURE.random() for _ in range(300)]
    sg.LECTURE.seed(3)
    for draw in draws:
        go, _ = match.keeper_lean_odds(keeper, origin, ())
        assert sg.LECTURE.random() == draw and go == pytest.approx(0.18)
    cell = probe.replay[sg.ECC]
    assert (cell["bas"], cell["haut"], cell["gestes"]) == (sum(d < 0.18 for d in draws), sum(d < 0.28 for d in draws), 300)
    assert probe.played[("home", sg.ECC)]["oui"] == cell["bas"]
    match.keeper_lean_odds(keeper, origin, (Vec2(8.0, 34.0),))  # masqué : hors du compte
    assert cell["gestes"] == 300


def test_suite_des_relances():
    men = [player("g", "home", 5.0, 34.0, poste="GK"), player("m", "home", 30.0, 34.0), player("a", "away", 30.0, 30.0)]

    def follow(kind, *steps):
        probe = sg.KeeperProbe()
        probe.balls = [{"genre": kind, "équipe": "home", "gardien": "g", "à": 0.0}]
        for now, holder, restart in steps:
            probe(now, men, SimpleNamespace(holder=holder, restart=restart and SimpleNamespace(team=restart)), None)
        return dict(probe.played[("home", kind)]), len(probe.balls)
    assert follow(sg.KICKING, (0.0, "g", None), (1.0, None, None), (2.0, "m", None)) == ({"oui": 1, "gestes": 1}, 0)
    assert follow(sg.KICKING, (1.0, None, None), (2.0, "a", None)) == ({"oui": 0, "gestes": 1}, 0)
    assert follow(sg.KICKING, (1.0, None, "away")) == ({"oui": 0, "gestes": 1}, 0)
    assert follow(sg.THROWING, (1.0, "m", None), (4.0, "a", None)) == ({"oui": 0, "gestes": 1}, 0)
    assert follow(sg.THROWING, (1.0, "m", None), (5.0, "m", None)) == ({"oui": 1, "gestes": 1}, 0)
    assert follow(sg.THROWING, (1.0, "m", None), (4.9, "m", None)) == ({}, 1)
    assert follow(sg.THROWING, (1.0, "m", None), (5.0, None, None)) == ({"oui": 1, "gestes": 1}, 0)  # libre à 5 s : jamais perdu
    # rendu au gardien : jugé à 5 s, pas quand il le perd plus tard ; tant qu'il ne l'a pas lâché, rien ne court
    assert follow(sg.THROWING, (1.0, "m", None), (4.5, "g", None), (5.0, "g", None), (14.0, "a", None)) == ({"oui": 1, "gestes": 1}, 0)
    assert follow(sg.THROWING, (0.1, "g", None), (0.2, "g", None)) == ({}, 1)
    assert follow(sg.KICKING, (1.0, None, None), (2.0, "g", None)) == ({"oui": 1, "gestes": 1}, 0)


# --- lecture ------------------------------------------------------------------------------------------------------------

def _replays(effects, matches=108, start=0, gestures=40, checks=None):
    rng, rows = random.Random(start + 3), []
    for i in range(start, start + matches):
        cells = {}
        for a in sg.MEASURES:
            level, effect = 0.5 * gestures * rng.gauss(1.0, 0.1), effects.get(a, 0.0)
            shift = level * effect * (rng.gauss(1.0, 0.2) if effect else 0.0)
            if a in sg.STRIKE:
                cells[sg.STRIKE[a]] = cells[sg.RUN[a]] = {"bas": 1.0, "haut": 1.0, "gestes": gestures}
            cells[a] = {"bas": level - shift / 2.0, "haut": level + shift / 2.0, "gestes": gestures, "changés": 5 if effect else 0}
        rows.append({"graine": i, "mode": "rejeu", "rejeu": cells, "score": [1, 1],
                     "contrôles": checks or {"tirs": 3, "tirs, même issue": 3, "ballons libres": 4, "ballons libres, même issue à 60": 4,
                                             "relances du match": 6, "relances du match, même ballon": 6}})
    return rows


def _controls(effects, seeds=54, start=5000):
    rng, rows = random.Random(9), []
    for i in range(start, start + seeds):
        for high in ("home", "away"):
            played = {t: {a: {"gestes": 100, "oui": 50.0 * (1.0 + (effects.get(a, 0.0) * (0.5 if t == high else -0.5)))
                              * (rng.gauss(1.0, 0.05) if effects.get(a) else 1.0)} for a in sg.MEASURES} for t in ("home", "away")}
            rows.append({"graine": i, "mode": "controle", "haute": high, "joué": played, "score": [2, 1] if high == "home" else [1, 2]})
    return rows


EFFECTS = {sg.REFLEXES: 0.3, sg.FACE: 0.05, sg.KICKING: -0.3, sg.THROWING: -0.3, sg.RUSH: -0.3, sg.ECC: 0.3}
CHOSEN = {a: {"absence": True} for a in sg.MEASURES}


def _section(text, name):
    return text.split(name.upper() + " (abs")[1].split("\n\n")[0]


def test_rapport_complet():
    rows, control = _replays(EFFECTS), _controls({sg.REFLEXES: 0.2, sg.KICKING: 0.2, sg.ECC: 0.2, sg.RUSH: 0.2})
    text = sg.report(rows, control, CHOSEN)
    assert "=> visible ; cause : —" in _section(text, sg.REFLEXES) and "=> visible" in _section(text, sg.KICKING)
    assert "=> établi, peu visible ; cause : effet dilué" in _section(text, sg.FACE)
    assert "=> établi, indicateur direct non tranché ; cause : trop peu de gestes" in _section(text, sg.THROWING)
    assert "extension à jouer" in _section(text, sg.HANDLING) and "EXTENSION DEMANDÉE : 108" in text
    assert "SUSPENDU" in _section(text, sg.RUSH) and "=> visible" in _section(text, sg.ECC)  # tendance : même côté que le rejeu
    assert "SUSPENDU" in _section(sg.report(rows, _controls({sg.REFLEXES: -0.2}), CHOSEN), sg.REFLEXES)
    assert "gardien à 85, 2.00 ; du gardien à 60, 1.00" in text
    again = sg.report(rows, control, CHOSEN, _replays(EFFECTS, start=2000))
    assert "=> absence démontrée ; cause : mauvais branchement" in _section(again, sg.HANDLING)
    closed = {**CHOSEN, sg.HANDLING: {"absence": False}}
    assert "=> non tranché ; cause : trop peu de gestes" in _section(sg.report(rows, control, closed, _replays(EFFECTS, start=2000)), sg.HANDLING)


@pytest.mark.parametrize("name", [sg.REFLEXES, sg.FACE, sg.HANDLING, sg.KICKING, sg.THROWING])
def test_controle_au_sens_inverse_suspend(name):
    """Au contrôle, plus haut est mieux pour les cinq attributs à bon sens : arrêtés, captés, ballons gardés."""
    rows = _replays(EFFECTS)
    assert "SUSPENDU" in _section(sg.report(rows, _controls({name: -0.2}), CHOSEN), name)
    assert "SUSPENDU" not in _section(sg.report(rows, _controls({name: 0.2}), CHOSEN), name)


def test_resultat_fragile_part_a_l_extension(monkeypatch):
    monkeypatch.setattr(sg.sp, "holm", lambda values: [False] * len(values))  # rien ne résiste à la correction
    rows, control = _replays(EFFECTS), _controls({})
    text = sg.report(rows, control, CHOSEN)
    assert "-> visible (fragile)" in _section(text, sg.REFLEXES) and "à lire après extension" in _section(text, sg.REFLEXES)
    assert "EXTENSION DEMANDÉE" in text
    assert "=> visible ; cause : —" in _section(sg.report(rows, control, CHOSEN, _replays(EFFECTS, start=2000)), sg.REFLEXES)


def test_rejeu_infidele_ou_graines_communes_arretent_la_lecture():
    rows, control = _replays(EFFECTS), _controls({})
    wrong = {"tirs": 3, "tirs, même issue": 3, "ballons libres": 4, "ballons libres, même issue à 60": 4,
             "relances du match": 6, "relances du match, même ballon": 6}
    for key in ("tirs, même issue", "ballons libres, même issue à 60", "relances du match, même ballon"):
        with pytest.raises(AssertionError, match="ne redonne pas"):
            sg.report(_replays(EFFECTS, checks={**wrong, key: 2}), control, CHOSEN)
    with pytest.raises(AssertionError, match="graines communes"):
        sg.report(rows, _controls({}, start=100), CHOSEN)
    with pytest.raises(AssertionError, match="graines communes"):
        sg.report(rows, control, CHOSEN, _replays(EFFECTS, start=107))
    with pytest.raises(AssertionError, match="incomplète"):
        sg.report(rows[1:], control, CHOSEN)
    with pytest.raises(AssertionError, match="incomplète"):
        sg.report(rows, control, CHOSEN, _replays(EFFECTS, start=2000)[1:])
    with pytest.raises(AssertionError, match="deux fois"):
        sg.replay_table(rows + rows[:1], sg.REFLEXES)
    with pytest.raises(AssertionError, match="deux sens"):
        sg.control_table(control[:-1], sg.REFLEXES)
    with pytest.raises(AssertionError, match="pas un rejeu"):
        sg.replay_table(control, sg.REFLEXES)


# --- Throwing seul (ATT-02e, DEC-279) -----------------------------------------------------------------------------------

def test_regle_de_throwing_seul():
    assert sg.throw_verdict(-0.08, -0.001) == sg.THROW_INVERSE == sg.throw_verdict(-0.03, -0.001)  # sous 0 d'abord
    assert sg.throw_verdict(-0.043, 0.0) == sg.THROW_LIFTED == sg.throw_verdict(0.01, 0.05)
    assert sg.throw_verdict(-0.044, 0.01) == sg.THROW_OPEN == sg.throw_verdict(-0.09, 0.02) == sg.throw_verdict(math.nan, math.nan)


def _throws(lost_high, lost_low, seeds=108, start=3220, **checks):
    """Deux relances par gardien et par match ; `lost_*` : numéros des matchs où l'une des deux est perdue."""
    rows = []
    for i in range(start, start + seeds):
        for high in ("home", "away"):
            throws, played = [], {}
            for t in ("home", "away"):
                lost = i - start in (lost_high if t == high else lost_low)
                played[t] = {sg.THROWING: {"oui": 2 - lost, "gestes": 2}}
                throws += [{"équipe": t, "à": 1.0, "distance": 20.0 if t == high else 10.0, "main": True, "adversaire": 5.0, "gardé": k or not lost}
                           for k in (False, True)]
                throws.append({**throws[-1], "main": t == high, "gardé": None})  # fin du match avant 5 s : ni gardée, ni perdue
            rows.append({"graine": i, "mode": "lancer", "haute": high, "joué": played, "score": [2, 1] if high == "home" else [1, 2],
                         "lancers": throws, "contrôles": {"relances du match": 5, "relances du match, même ballon": 5, **checks}})
    return rows


def test_lecture_de_throwing_seul():
    worse, same, better = (sg.throw_report(_throws(*k)) for k in ((range(30), ()), (range(5), range(5, 10)), ((), range(30))))
    assert sg.THROW_INVERSE in worse and sg.THROW_LIFTED in same and sg.THROW_LIFTED in better
    assert "à 85 : 648 relances, 432 jugées, 60 perdues, 0 jouées au pied ; partenaire à 20.0 m" in worse and "(3220 à 3327)" in worse
    assert "à 60 : 648 relances, 432 jugées, 0 perdues, 216 jouées au pied ; partenaire à 10.0 m" in worse
    first, second = worse.splitlines()[-2:]
    assert first.startswith("  à 85") and first.endswith("buts de l'équipe 2.00")
    assert second.startswith("  à 60") and second.endswith("buts de l'équipe 1.00")
    with pytest.raises(AssertionError, match="incomplète"):
        sg.throw_report(_throws((), (), seeds=107))
    with pytest.raises(AssertionError, match="deux sens"):
        sg.throw_report(_throws((), ())[:-1])
    with pytest.raises(AssertionError, match="ne redonne pas"):
        sg.throw_report(_throws((), (), **{"relances du match, même ballon": 4}))
    with pytest.raises(AssertionError, match="pas un contrôle"):
        sg.throw_report([{**r, "mode": "controle"} for r in _throws((), ())])


def test_throwing_seul_ne_change_pas_le_match_et_compte_chaque_lancer():
    for seed in range(7, 20):  # la première graine où un gardien lance (elle dépend du moteur et de la machine)
        row = sg.play(seed, "lancer", "home", duration_minutes=30.0)
        if any(f["gardé"] is not None for f in row["lancers"]):
            break
    assert row["empreinte"] == sg.play(seed, "lancer", "home", duration_minutes=30.0, probe=False)["empreinte"]
    assert any(f["gardé"] is not None for f in row["lancers"])
    for team in ("home", "away"):
        judged = [f["gardé"] for f in row["lancers"] if f["équipe"] == team and f["gardé"] is not None]
        cell = row["joué"][team][sg.THROWING]
        assert (sum(judged), len(judged)) == (cell.get("oui", 0), cell.get("gestes", 0))


def test_ecart_et_intervalle():
    table = np.array([[6.0, 10.0, 4.0, 10.0]] * 20)
    got = sg.gap(table)
    assert (got["haut"], got["bas"], got["écart"]) == pytest.approx((0.6, 0.4, 0.4)) and got["ic"] == pytest.approx((0.4, 0.4))
    assert got["gestes"] == 200 and got["p"] < 0.01
    assert math.isnan(sg.gap(np.zeros((5, 4)))["écart"])


def test_ecart_detectable_ne_depend_que_de_la_dispersion():
    def rows(shift, spread):
        joué = {t: {a: {"oui": 5 + k, "gestes": 10} for a in sg.MEASURES} for t, k in (("home", 1), ("away", -1))}
        return [{"graine": i, "mode": "rejeu", "joué": joué, "rejeu": {sg.REFLEXES: {"bas": 50.0 - shift - s, "haut": 50.0 + shift + s, "gestes": 100}}}
                for i, s in enumerate((spread, -spread) * 18)]
    # différence appariée +/- 2 x 5, écart-type 10 x racine(36/35), niveau 50 par match
    expected = 2.8 * 10.0 * math.sqrt(36 / 35) / math.sqrt(108) / 50.0
    assert sg.detectable(rows(0.0, 5.0), sg.REFLEXES) == pytest.approx(expected) == pytest.approx(sg.detectable(rows(20.0, 5.0), sg.REFLEXES))
    chosen = sg.plan(rows(0.0, 5.0))
    # contrôle : 5 sur 10 par gardien, écart-type racine(72/71) ; deux gardiens différents, 108 matchs
    assert chosen[sg.REFLEXES]["détectable au contrôle"] == pytest.approx(2.8 * math.sqrt(2) * math.sqrt(72 / 71) / math.sqrt(108) / 5.0)
    assert chosen[sg.REFLEXES]["absence"] and chosen[sg.REFLEXES]["gestes"] == 100
    assert not sg.plan(rows(0.0, 20.0))[sg.REFLEXES]["absence"] and not chosen[sg.HANDLING]["absence"]  # jamais atteint : pas d'absence


def test_cause():
    assert sg.cause(sf.VISIBLE_, 0.3, 5) == "—" and sg.cause(sf.OPEN, 0.3, 5) == sg.cause(sf.DIRECT_OPEN, 0.3, 5) == "trop peu de gestes"
    assert sg.cause(sf.INVERSE, 0.3, 5) == "inconnue : propriétaire" and sg.cause(sf.PROVEN, 0.1, 5) == "saturation"
    assert sg.cause(sf.PROVEN, 0.3, 0) == "mauvais branchement" and sg.cause(sf.SMALL, -0.3, 1) == "effet dilué"


def test_formules_du_contrat():
    expected = {sg.REFLEXES: (0.360, 0.260), sg.FACE: (0.8725, 1.085), sg.HANDLING: (0.240, 0.367), sg.KICKING: (2.830, 1.977),
                sg.THROWING: (2.830, 1.977), sg.RUSH: (0.450, 0.200), sg.ECC: (0.180, 0.280)}
    curves = sg.laws()
    assert set(curves) == set(sg.MEASURES) == set(sg.CONTROLS)
    for name, values in expected.items():
        assert (curves[name][1](60), curves[name][1](85)) == pytest.approx(values, abs=6e-4)


def test_commandes(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(sg, "MATCHES", 2)
    monkeypatch.setattr(sg, "CONTROL_SEEDS", 1)
    paths = {n: str(tmp_path / f"{n}.json") for n in ("p", "plan", "r", "c")}
    sg.main(["loi"])
    sg.main(["rejeu", "2", "--debut", "3070", "--processus", "2", "--minutes", "12", "--json", paths["p"]])
    sg.main(["plan", paths["p"], "--json", paths["plan"]])
    with open(paths["plan"], encoding="utf-8") as f:
        assert set(json.load(f)) == set(sg.MEASURES)
    sg.main(["rejeu", "2", "--debut", "2900", "--processus", "2", "--minutes", "12", "--json", paths["r"]])
    sg.main(["controle", "1", "--debut", "3010", "--processus", "2", "--minutes", "12", "--json", paths["c"]])
    capsys.readouterr()
    sg.main(["lire", "--plan", paths["plan"], "--rejeu", paths["r"], "--controle", paths["c"]])
    assert "même issue que le match partout" in capsys.readouterr().out
    monkeypatch.setattr(sg, "THROW_SEEDS", 1)
    sg.main(["lancer", "1", "--debut", "3400", "--processus", "2", "--minutes", "30", "--json", paths["c"]])
    sg.main(["lire-lancer", paths["c"]])
    assert "seul Throwing change" in capsys.readouterr().out


# --- porte 3 (`L106`) ---------------------------------------------------------------------------------------------------

def _alone(name, effect, start=7000):
    rows = _controls({name: effect}, start=start)
    for r in rows:
        r["mode"] = name
    return rows


def test_lecture_de_la_porte():
    rows = _replays({**EFFECTS, sg.HANDLING: 0.1}, matches=216)
    alone = _alone(sg.REFLEXES, 0.2) + _alone(sg.FACE, 0.0, start=8000)
    text = sg.gate_report(rows, alone, CHOSEN)
    parts = {a: text.split(a.upper() + "\n")[1].split("\n\n")[0] for a in sg.MEASURES}
    assert sf.HELD in parts[sg.REFLEXES] and "seul en match, sans verdict" in parts[sg.REFLEXES] and "tirs cadrés subis" in parts[sg.FACE]
    assert "seul en match" not in parts[sg.HANDLING] and sf.EXTEND in parts[sg.HANDLING]  # visible avant, 10 % maintenant
    assert sf.HELD in parts[sg.RUSH] and sf.HELD in parts[sg.KICKING]
    again = sg.gate_report(rows, alone, CHOSEN, _replays({**EFFECTS, sg.HANDLING: 0.1}, matches=216, start=2000))
    assert sf.RED_LOST in again.split(sg.HANDLING.upper() + "\n")[1].split("\n\n")[0]
    assert again.count("deux séries réunies") == 2  # Handling et One on Ones ; les cinq autres, tranchés à la première série, ne sont pas rejugés
    with pytest.raises(AssertionError, match="série incomplète"):
        sg.gate_report(rows[:-1], alone, CHOSEN)
    with pytest.raises(AssertionError, match="contrôle incomplet"):
        sg.gate_report(rows, alone[1:], CHOSEN)
    with pytest.raises(AssertionError, match="graines communes"):
        sg.gate_report(rows, _alone(sg.REFLEXES, 0.2, start=100) + _alone(sg.FACE, 0.0, start=8000), CHOSEN)
