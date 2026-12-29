"""Sonde de fidélité aux attributs, attaque et contact par rejeu (ticket methode/ATT-02c1, DEC-328)."""

from __future__ import annotations

import json
import math
import random
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import lru_cache

import pytest

from scripts import sonde_attaque as sa
from scripts import sonde_fidelite as sf
from scripts import sonde_profils as sp
from tests.scenes import player
from v2engine import decision, duel, flux, match, movement, off_ball, portee, possession, shooting, tete
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2

NAMES = ("_execute", "pass_launch", "attempt_control", "orients_control", "header_clearance_launch", "resolve_aerial_duel",
         "resolve_tackle", "resolve_shoulder_duel", "_unsettle", "step", "_build_players")
GOAL = Vec2(105.0, 34.0)


@lru_cache(maxsize=None)
def half(mode="rejeu", high=None, probe=True):
    return sa.play(4, mode, high, duration_minutes=30.0, probe=probe, keep_cases=probe)


# --- la note posée est bien celle que lit le moteur ---------------------------------------------------------------------

def _run(man, minutes=0.0):
    """Deux secondes de course droit devant, départ arrêté : vitesse atteinte, réserve de sprint restante."""
    man = replace(man, condition=replace(man.condition, sprint_energy=0.5)) if minutes else man
    for _ in range(20):
        man = movement.step(man, 0.1, Vec2(100.0, 34.0), minutes)
    return man


READS = {
    "Finishing": lambda p: shooting.shot_error_sigma(replace(p, position=Vec2(95.0, 34.0)), GOAL, []),
    "Long Shots": lambda p: shooting.shot_error_sigma(replace(p, position=Vec2(80.0, 34.0)), GOAL, []),
    "Crossing": lambda p: possession.pass_error_sigmas(p, p, [], cross=True)[0],
    "First Touch": lambda p: possession.oriented_control_probability(p, Vec2(-15.0, 0.0)),
    "Technique": lambda p: possession.oriented_control_probability(p, Vec2(-15.0, 0.0)),
    "Heading": tete.head_speed_mps,
    "Jumping Reach": portee.player_jump_m,
    "Strength": lambda p: duel.tackle_success_probability(player("t", Tackling=65), p),
    "Balance": duel.after_contact_speed_loss,
    "Passing": lambda p: possession.pass_error_sigmas(p, p, [])[0],
    "Dribbling": lambda p: duel.take_on_probability(p, player("d", "away", 51.0, Tackling=65), 1),
    "Flair": decision.backheel_idea_probability,
    "Decisions": lambda p: decision.perception_error(p, 0.0),
    "Vision": lambda p: off_ball.depth_run_probability(player("r"), p),
    "Off the Ball": off_ball.player_call_delay_s,
    "Composure": lambda p: decision.perception_error(p, 1.0),
    "Pace": lambda p: movement.max_speed_mps(p.pace),
    "Acceleration": lambda p: _run(p).velocity.x,
    "Agility": lambda p: movement.decel_max_mps2(p.attributes["Agility"]),
    "Stamina": lambda p: _run(p).condition.energy,
}


@pytest.mark.parametrize("name", READS)
def test_la_note_posee_change_ce_que_lit_le_moteur(name):
    man = player("x", **{n.replace(" ", "_"): 70 for n in READS})
    low, high = (READS[name](sp.with_ratings(man, {name: note})) for note in (60, 85))
    assert low != high
    others = {n: 70 for n in READS if n != name}
    changed = sp.with_ratings(man, {name: 85})
    assert {n: changed.attributes[n] for n in others} == others and man.attributes[name] == 70
    fields = {"Pace": "pace", "Acceleration": "acceleration", "Stamina": "stamina"}  # lus à part par la course
    assert {n: getattr(changed, f) for n, f in fields.items()} == {n: 85 if n == name else 70 for n in fields}


# --- le rejeu ne change pas le match et le redonne à la vraie note ------------------------------------------------------

def test_le_rejeu_ne_change_pas_le_match():
    assert half()["empreinte"] == half(probe=False)["empreinte"]
    before = [getattr(match, n) for n in NAMES]
    sa.play(3, duration_minutes=0.05)
    assert before == [getattr(match, n) for n in NAMES]


def test_le_rejeu_a_la_vraie_note_redonne_le_match():
    checks = sa.checked([half()])
    for what in ("tirs", "contrôles", "orientations", "tacles", "contacts perdus"):
        assert checks[what] > 0, what
    row = half()
    assert row["rejeu"][sa.TOUCH]["gestes"] == checks["contrôles"]
    assert row["rejeu"][sa.STRENGTH]["gestes"] == checks["tacles"] == sum(row["joué"][t][sa.STRENGTH].get("gestes", 0) for t in ("home", "away"))
    shots = sum(row["rejeu"].get(a, {}).get("gestes", 0) for a in (sa.FINISHING, sa.LONG))
    assert checks["tirs"] <= shots <= checks["tirs"] + 1  # le dernier peut être encore en vol à la fin


def test_un_rejeu_qui_ne_redonne_pas_le_match_arrete_tout():
    row = {"contrôles": {"tacles": 3, "tacles, identiques": 2}}
    with pytest.raises(AssertionError, match="tacles"):
        sa.checked([row])


def test_la_pause_coupe_le_tir_et_la_course_suivis(probe):
    """Ballon neuf, joueurs replacés : ni un écart avec le match, ni une course de dizaines de mètres."""
    first, second = (BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0)) for _ in range(2))
    man = replace(player("c", x=40.0, Balance=70), velocity=Vec2(6.0, 0.0))
    probe(10.0, [man], first, None)
    match._unsettle(man, first, 10.0)
    match.step(man, 0.1, Vec2(90.0, 34.0), 0.0, 1.0)
    probe.shot = {"but": True, "cadré": True, "cadré joué": True, "équipe": "home", "vol": object(), "rang": 0}
    probe(11.5, [replace(man, position=Vec2(20.0, 10.0))], second, None)
    assert probe.checks["tirs coupés par la pause"] == 1 and "tirs" not in probe.checks and not probe.played and not probe.runs


def test_un_ecart_est_ecrit_avant_d_arreter(monkeypatch, tmp_path, capsys):
    row = {**_row(1, {}), "écarts": [(12.0, "tirs")]}
    row["contrôles"]["tirs, identiques"] = 4
    monkeypatch.setattr(sa, "ProcessPoolExecutor", ThreadPoolExecutor)
    monkeypatch.setattr(sa, "_play", lambda job, minutes: row)
    sa._run([(1, "rejeu", None)], 1, str(tmp_path / "r.json"), 90.0)
    assert "ARRÊT" in capsys.readouterr().out
    with pytest.raises(AssertionError, match="tirs"):
        sa.main(["plan", str(tmp_path / "r.json"), "--json", str(tmp_path / "p.json")])


def test_tous_les_tirages_reviennent():
    before = [rng.getstate() for rng in flux.STREAMS.values()], random.getstate()
    with sa.kept_draws() as draws:
        first = [rng.random() for rng in flux.STREAMS.values()] + [random.random()]
        draws.rewind()
        assert first == [rng.random() for rng in flux.STREAMS.values()] + [random.random()]
    assert before == ([rng.getstate() for rng in flux.STREAMS.values()], random.getstate())


@pytest.mark.parametrize("attribute", sa.CONTROLS)
def test_le_controle_ne_regle_qu_un_attribut(monkeypatch, attribute):
    seen, simulate = {}, match.simulate_match

    def simulated(*args, **kwargs):
        build = match._build_players

        def built(lineup, team, positions):
            seen[team] = build(lineup, team, positions)
            return seen[team]
        match._build_players = built  # `play` remet la vraie ; `monkeypatch` remettrait celle réglée par la sonde
        return simulate(*args, **kwargs)
    monkeypatch.setattr(match, "simulate_match", simulated)
    sa.play(3, "rejeu", None, duration_minutes=0.02)
    real = dict(seen)
    sa.play(3, attribute, "away", duration_minutes=0.02)
    for team, note in (("home", 60), ("away", 85)):
        for before, after in zip(real[team], seen[team], strict=True):
            wanted = {} if after.poste == "GK" else {attribute: note}
            assert after.attributes == {**before.attributes, **wanted}


# --- gestes plantés ---------------------------------------------------------------------------------------------------

@pytest.fixture
def probe():
    collector = sa.AttackProbe()
    restore = collector.install()
    yield collector
    restore()


def _counts(probe, name):
    cell = probe.replay[name]
    return cell["bas"], cell["haut"], cell["gestes"]


def _shoot(probe, x, seed, keeper_y=34.0, **notes):
    shooter = player("s", x=x, poste="BU", **{"Finishing": 70, "Long_Shots": 70, "Composure": 70, **notes})
    keeper = player("g", "away", 104.0, keeper_y, poste="GK", Reflexes=70, One_on_Ones=70, Agility=65)
    wall = player("d", "away", 100.0, 10.0, poste="DC")
    ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="s")
    flux.seed_streams(seed)
    match._execute(ball, shooter, decision.Action("shot", 0.0), [shooter, keeper, wall], [keeper, wall], GOAL, keeper, 10.0, False, None, [], False)
    return ball


def test_un_tir_dans_la_surface_lit_finishing_et_dehors_long_shots(probe):
    for seed in range(60):
        _shoot(probe, 95.0, seed)
    low, high, shots = _counts(probe, sa.FINISHING)
    assert shots == 60 and 0 < low < high < 60 and sa.LONG not in probe.replay
    assert _counts(probe, "cadrés, dans la surface")[1] >= high  # un but est cadré
    for seed in range(60):
        _shoot(probe, 82.0, seed)
    low, high, shots = _counts(probe, sa.LONG)
    assert shots == 60 and 0 < low < high < 60 and probe.replay[sa.FINISHING]["gestes"] == 60


def test_les_tirs_rejoues_ne_voient_pas_le_contre(probe):
    """Un mur entre lui et le but : le match contre, le rejeu juge le tir seul."""
    shooter = player("s", x=94.0, poste="BU", Finishing=90, Composure=90)
    keeper = player("g", "away", 104.5, 60.0, poste="GK", Reflexes=10)  # loin du but : tout tir cadré entre
    wall = [player(f"d{i}", "away", 95.5, 32.0 + i, poste="DC") for i in range(5)]
    for seed in range(20):
        flux.seed_streams(seed)
        ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="s")
        match._execute(ball, shooter, decision.Action("shot", 0.0), [shooter, keeper, *wall], [keeper, *wall], GOAL, keeper, 10.0, False, None, [], False)
    assert _counts(probe, sa.FINISHING)[1] == _counts(probe, "cadrés, dans la surface")[1] > 0


def test_une_tete_et_un_ballon_perdu_ne_sont_pas_des_tirs_du_pied(probe):
    shooter = replace(player("s", x=95.0, poste="BU", Finishing=70), with_head=True)
    keeper = player("g", "away", 104.0, poste="GK", Reflexes=70)
    for man, lost in ((shooter, False), (replace(shooter, with_head=False), True)):
        ball = BallState(position=man.position, velocity=Vec2(0.0, 0.0), holder="s")
        match._execute(ball, man, decision.Action("shot", 0.0), [man, keeper], [keeper], GOAL, keeper, 10.0, False, None, [], lost)
    assert not probe.replay


def test_le_controle_change_selon_la_note_et_le_ballon_dur(probe):
    man, presser = player("r", First_Touch=70, Technique=70), player("p", "away", 50.5)
    for seed in range(300):
        flux.seed_streams(seed)
        match.attempt_control(man, Vec2(-20.0, 0.0), [presser])
        match.orients_control(man, Vec2(-11.9, 0.0))
    low, high, controls = _counts(probe, sa.TOUCH)
    assert controls == 300 and low > high  # raté : moins souvent à 85
    assert sa.TECHNIQUE not in probe.replay  # sous 12 m/s, le ballon n'est pas dur
    match.orients_control(man, Vec2(-12.0, 0.0))
    assert _counts(probe, sa.TECHNIQUE)[2] == 1 and _counts(probe, "contrôles orientés")[2] == 301


def test_le_tacle_subi_lit_strength_du_porteur(probe):
    holder, tackler = player("h", Strength=70), player("t", "away", 50.8, Tackling=65, Strength=5, Aggression=50)
    for seed in range(200):
        flux.seed_streams(seed)
        match.resolve_tackle(tackler, holder)
    low, high, tackles = _counts(probe, sa.STRENGTH)
    assert tackles == 200 and low > high > 0
    assert probe.played[("home", sa.STRENGTH)]["gestes"] == 200 and ("away", sa.STRENGTH) not in probe.played


def test_un_duel_aerien_juge_les_deux_hommes_pas_le_gardien(probe):
    a, b = player("a", Jumping_Reach=70, Strength=70), player("b", "away", 50.5, Jumping_Reach=70, Strength=70)
    for seed in range(200):
        flux.seed_streams(seed)
        match.resolve_aerial_duel(a, b, 0.0, 0.0)
    low, high, seen = _counts(probe, sa.JUMP)
    assert seen == 400 and low < high
    assert _counts(probe, sa.SIZE)[0] < _counts(probe, sa.SIZE)[1]
    match.resolve_aerial_duel(a, replace(b, poste="GK"), 0.0, 0.0)
    assert _counts(probe, sa.JUMP)[2] == 401


def test_le_contact_perdu_se_mesure_sur_sa_course(probe):
    ball = BallState(position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0))
    man = replace(player("c", x=40.0, Balance=70), velocity=Vec2(6.0, 0.0), facing=Vec2(1.0, 0.0))
    probe(10.0, [man], ball, None)
    match._unsettle(man, ball, 10.0)
    match._unsettle(man, ball, 10.0)  # deux chocs du même pas : un seul contact, sa vitesse deux fois réduite
    moved = match.step(man, 0.1, Vec2(90.0, 34.0), 0.0, 1.0)
    low, high, seen = _counts(probe, "perte moyenne")
    assert seen == 1 and low > high > 0.0
    assert _counts(probe, sa.BALANCE) == (low >= 0.6, high >= 0.6, 1)
    once = [duel.after_contact_speed_loss(player("c", Balance=n)) for n in (60, 85)]
    assert low < 6.0 * (1.0 - (1.0 - once[0]) ** 2) and high < 6.0 * (1.0 - (1.0 - once[1]) ** 2)  # il réaccélère
    match._unsettle(moved, ball, 10.5)  # le même accrochage continue
    match.step(moved, 0.1, Vec2(90.0, 34.0), 0.0, 1.0)
    assert probe.replay[sa.BALANCE]["gestes"] == 1
    free = probe.runs[0]["libre"]
    probe(10.9, [replace(man, position=Vec2(90.0 - free - 0.7, 34.0))], ball, None)
    assert ("home", sa.BALANCE) not in probe.played  # la seconde n'est pas finie
    probe(11.0, [replace(man, position=Vec2(90.0 - free - 0.7, 34.0))], ball, None)  # un corps derrière sa course libre
    assert probe.played[("home", sa.BALANCE)] == {"oui": 1, "gestes": 1}


def test_deux_chocs_coutent_plus_qu_un(probe):
    man = replace(player("c", x=40.0, Balance=70), velocity=Vec2(6.0, 0.0), facing=Vec2(1.0, 0.0))
    losses = []
    for now, shocks in ((10.0, 1), (20.0, 2)):  # deux contacts éloignés, le second fait de deux chocs
        ball = BallState(position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0))
        probe(now, [man], ball, None)
        for _ in range(shocks):
            match._unsettle(man, ball, now)
        match.step(replace(man, velocity=probe.lost["c"]["après"]), 0.1, Vec2(90.0, 34.0), 0.0, 1.0)
        losses.append(_counts(probe, "perte moyenne")[:2])
    assert losses[1][0] - losses[0][0] > 1.2 * losses[0][0] and losses[1][1] - losses[0][1] > 1.2 * losses[0][1]


def test_un_contact_sans_un_corps_de_retard_ne_compte_pas(probe):
    ball = BallState(position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0))
    man = replace(player("c", x=40.0, Balance=70), velocity=Vec2(6.0, 0.0), facing=Vec2(1.0, 0.0))
    probe(10.0, [man], ball, None)
    match._unsettle(man, ball, 10.0)
    match.step(man, 0.1, Vec2(90.0, 34.0), 0.0, 1.0)
    probe(11.0, [replace(man, position=Vec2(90.0 - probe.runs[0]["libre"] - 0.5, 34.0))], ball, None)
    assert probe.played[("home", sa.BALANCE)] == {"oui": 0, "gestes": 1}


@pytest.mark.parametrize("speed, x, late", [(2.7, 90.0, 0), (2.9, 90.0, 1), (6.0, 0.0, 0)])
def test_un_corps_derriere_au_plus_juste(probe, monkeypatch, speed, x, late):
    """Course sans reprise de vitesse : à 60, il perd 21,6 % de sa vitesse en une seconde, 0,58 m puis 0,63 m ; loin de sa
    cible, le contact l'aide : perte négative, comptée 0, et son propre compteur à 1."""
    monkeypatch.setitem(probe.real, "step", lambda man, dt, *a, **k: replace(man, position=man.position + man.velocity * dt))
    ball = BallState(position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0))
    man = replace(player("c", x=40.0, Balance=70), velocity=Vec2(speed, 0.0))
    match._unsettle(man, ball, 10.0)
    match.step(man, 0.1, Vec2(x, 34.0), 0.0, 1.0)
    assert duel.after_contact_speed_loss(player("c", Balance=60)) == pytest.approx(0.216, abs=0.001)
    assert _counts(probe, sa.BALANCE) == (late, 0, 1)
    assert _counts(probe, "contacts qui l'avancent") == (x == 0.0, 0, 1)
    assert (_counts(probe, "perte moyenne")[0] < 0.0) == (x == 0.0)


def test_la_touche_lachee_du_porteur(probe):
    man = replace(player("c", Balance=70, Dribbling=70), velocity=Vec2(4.0, 0.0))
    for seed in range(400):
        flux.seed_streams(seed)
        ball = BallState(position=man.position, velocity=Vec2(0.0, 0.0), holder="c")
        match._unsettle(replace(man), ball, 10.0 + 5 * seed)
    low, high, seen = _counts(probe, "touches lâchées")
    assert seen == 400 and low > high and probe.checks["touches lâchées, identiques"] == 400
    match._unsettle(replace(man), BallState(position=man.position, velocity=Vec2(0.0, 0.0), holder="x"), 9000.0)
    assert _counts(probe, "touches lâchées")[2] == 400


def test_deux_chocs_du_meme_pas_sur_la_meme_touche(probe):
    """Graine 10 023, 2 081,5 s : lâchée au premier choc, elle le reste au second, que le tirage du second le dise ou non."""
    man, after_loose = player("c", Balance=70, Dribbling=70), 0
    for seed in range(300):
        flux.seed_streams(seed)
        ball = BallState(position=man.position, velocity=Vec2(0.0, 0.0), holder="c")
        match._unsettle(man, ball, 10.0)
        first = "c" in ball.loose_touch
        match._unsettle(man, ball, 10.0)
        after_loose += first
    assert after_loose > 0 and probe.checks["touches lâchées"] == probe.checks["touches lâchées, identiques"] == 600


def test_un_contact_suivi_d_un_autre_ordre_n_est_pas_rejoue(probe):
    ball = BallState(position=Vec2(0.0, 0.0), velocity=Vec2(0.0, 0.0))
    man = replace(player("c", Balance=70), velocity=Vec2(6.0, 0.0))
    match._unsettle(man, ball, 10.0)
    match.step(replace(man, velocity=Vec2(0.0, 0.0)), 0.1, Vec2(90.0, 34.0), 0.0, 1.0)
    assert probe.checks["contacts perdus sans suite"] == 1 and sa.BALANCE not in probe.replay


def test_le_centre_et_le_degagement_de_la_tete(probe):
    passer = player("c", x=90.0, y=8.0, poste="RB", Crossing=70)
    mate = player("m", x=96.0, y=34.0, poste="BU")
    man = player("t", "away", 10.0, 34.0, poste="DC", Heading=70)
    for seed in range(150):
        flux.seed_streams(seed)
        match.pass_launch(passer, mate, [], cross=True, lofted=True)
        match.pass_launch(passer, mate, [])  # une passe n'est pas un centre
        match.header_clearance_launch(man, Vec2(-1.0, 0.0), Vec2(15.0, 0.0), 1.9, [])
    low, high, crosses = _counts(probe, sa.CROSSING)
    assert crosses == 150 and low > high
    assert _counts(probe, "centres à portée")[0] < _counts(probe, "centres à portée")[1]
    low, high, clearances = _counts(probe, sa.HEADING)
    assert clearances == 150 and low < high


# --- plan, causes, lecture --------------------------------------------------------------------------------------------

def _row(seed, cells, mode="rejeu", high=None, played=None):
    checks = {k: v for what, _ in sa.SAME for k, v in ((what, 5), (what + ", identiques", 5))}
    return {"graine": seed, "mode": mode, "haute": high, "score": [2, 1], "contrôles": checks, "écarts": [], "joué": played or {},
            "rejeu": {k: {"bas": lo, "haut": hi, "gestes": 100, "changés": abs(hi - lo)} for k, (lo, hi) in cells.items()}}


def _series(start, n, **over):
    base = {a: (50 - 10 * sense, 50 + 10 * sense) for a, (sense, _, _) in sa.MEASURES.items()}
    base |= {k: (40, 60) for k in sa.ASIDE} | over
    return [_row(start + i, {k: (lo + i % 2, hi + i // 2 % 2) for k, (lo, hi) in base.items()}) for i in range(n)]


def _controls(flip=()):
    rows = []
    for k, (a, (sense, _)) in enumerate(sa.CONTROLS.items()):
        for i in range(sa.CONTROL_SEEDS):
            for high in ("home", "away"):
                up = -sense if a in flip else sense
                played = {t: {b: {"oui": 50 + (10 * up if t == high else -10 * up) + i % 3, "gestes": 100} for b in sa.CONTROLS} for t in ("home", "away")}
                rows.append(_row(5000 + 100 * k + i, {}, a, high, played))
    return rows


CHOSEN = {a: {"absence": True, "absence directe": True} for a in sa.MEASURES}


def test_tout_visible():
    text = sa.report(_series(0, sa.MATCHES), _controls(), CHOSEN)
    assert text.count(f"=> {sf.VISIBLE_} ; cause : —") == len(sa.MEASURES)
    assert "EXTENSION DEMANDÉE" not in text and "SUSPENDU" not in text and "TÉMOIN NON VISIBLE" not in text


def test_le_plancher_de_balance():
    for high, expected in ((40, sf.VISIBLE_), (41, sf.SMALL)):  # 20 puis 19 cas de moins par match, 40 % dans les deux cas
        text = sa.report(_series(0, sa.MATCHES, **{sa.BALANCE: (60, high)}), _controls(), CHOSEN)
        block = text[text.index("BALANCE"):text.index("SANS VOTE")]
        assert f"-> {expected}\n" in block and "ARRÊT" not in block
    assert "cause : effet dilué" in block and "EXTENSION DEMANDÉE" not in text
    text = sa.report(_series(0, sa.MATCHES, **{"contacts qui l'avancent": (60, 40)}), _controls(), CHOSEN)
    assert "ARRÊT : à 60, le contact l'avance" in text


def test_l_intervalle_du_plancher_de_balance():
    rows = [_row(i, {sa.BALANCE: (60, 60 - d)}) for i, d in enumerate((20, 24) * 50)]
    assert sa.fewer_line(rows) == "22.0 [21.6 ; 22.4]"


def test_l_extension_est_jugee_seule():
    first, more = _series(0, sa.MATCHES, **{sa.FINISHING: (50, 50), "centres à portée": (50, 50)}), _series(1000, sa.EXTENSION)
    text = sa.report(first, _controls(), CHOSEN, more)
    block = text[text.index("FINISHING"):text.index("LONG SHOTS")]
    assert f"extension {sa.EXTENSION}" in text and "EXTENSION DEMANDÉE" not in text
    assert "extension, seule" in block and f"-> {sf.VISIBLE_}" in block  # l'extension seule est visible, la série non : `final` tranche
    assert f"=> {sf.final(sf.TO_CONFIRM, False, sf.VISIBLE_)}" in block
    crossing = text[text.index("CROSSING"):text.index("FIRST TOUCH")]
    lines = [line for line in crossing.split("\n") if line.startswith("  indicateur direct")]
    assert [line.startswith("  indicateur direct, extension") for line in lines] == [False, True]
    assert lines[1].endswith(f"-> {sf.VISIBLE_}") and not lines[0].endswith(f"-> {sf.VISIBLE_}")
    low = sa.report(first, _controls(), CHOSEN, _series(1000, sa.EXTENSION, **{sa.BALANCE: (60, 41)}))
    assert ", extension 19." in low


def test_un_controle_en_sens_inverse_suspend_et_le_temoin_arrete():
    text = sa.report(_series(0, sa.MATCHES, **{sa.STRENGTH: (50, 50)}), _controls(flip=(sa.FINISHING,)), CHOSEN)
    assert text.count("SUSPENDU") == 1 and text.index("FINISHING") < text.index("SUSPENDU") < text.index("LONG SHOTS")
    assert "TÉMOIN NON VISIBLE" in text and "EXTENSION DEMANDÉE (Strength)" in text


def test_un_indicateur_direct_sans_effet_retient_le_verdict():
    text = sa.report(_series(0, sa.MATCHES, **{"centres à portée": (50, 50)}), _controls(), CHOSEN)
    block = text[text.index("CROSSING"):text.index("FIRST TOUCH")]
    assert f"-> {sf.DIRECT_NULL}" in block and "EXTENSION DEMANDÉE (Crossing)" in text


def test_un_indicateur_direct_en_sens_inverse_va_au_proprietaire():
    text = sa.report(_series(0, sa.MATCHES, **{"centres à portée": (60, 40)}), _controls(), CHOSEN)
    block = text[text.index("CROSSING"):text.index("FIRST TOUCH")]
    assert f"-> {sf.INVERSE}" in block and "cause : inconnue : propriétaire" in block


def test_series_melangees_ou_incompletes_refusees():
    rows, controls = _series(0, sa.MATCHES), _controls()
    for bad in ((rows[:-1], controls, CHOSEN), (rows, controls[:-1], CHOSEN), (rows, controls, CHOSEN, _series(50, sa.EXTENSION))):
        with pytest.raises(AssertionError):
            sa.report(*bad)


@pytest.mark.parametrize("result, law, changed, expected", [
    (sf.VISIBLE_, lambda n: n, 5, "—"), (sf.OPEN, lambda n: n, 5, "trop peu de gestes"), (sf.INVERSE, lambda n: n, 5, "inconnue : propriétaire"),
    (sf.SMALL, lambda n: min(n, 85) + 1000.0, 5, "saturation"), (sf.SMALL, lambda n: n + 100.0, 5, sa.NARROW),
    (sf.SMALL, lambda n: n, 5, "effet dilué"), (sf.PROVEN, lambda n: n, 0, "mauvais branchement")])
def test_la_cause(result, law, changed, expected):
    assert sa.cause(result, law, changed) == expected


def test_le_plan_ne_montre_aucun_effet(tmp_path, capsys):
    pilot, out = tmp_path / "p.json", tmp_path / "plan.json"
    pilot.write_text(json.dumps({"matchs": _series(0, 36)}), encoding="utf-8")
    sa.main(["plan", str(pilot), "--json", str(out)])
    chosen = json.loads(out.read_text(encoding="utf-8"))
    assert set(chosen) == set(sa.MEASURES) and all(math.isfinite(c["détectable"]) for c in chosen.values())
    assert chosen[sa.CROSSING]["détectable direct"] is not None and chosen[sa.LONG]["détectable direct"] is None
    assert "haut" not in out.read_text(encoding="utf-8")
    shown = capsys.readouterr().out.strip().split("\n")
    assert len(shown) == len(sa.MEASURES) and all("écart détectable" in line for line in shown)
    assert not any(word in line for line in shown for word in ("85", " à 60", "->", "visible", "établi", "["))


def test_la_loi_couvre_les_neuf_attributs_et_va_dans_le_bon_sens():
    laws = sa.laws()
    assert set(laws) == set(sa.MEASURES)
    flat = {a for a, (_, law) in laws.items() if law(60) == law(85)}
    assert flat == {sa.TOUCH}  # contrôle réussi au plafond dès 59 sans pression
    rising = {a for a, (_, law) in laws.items() if law(85) > law(60)}
    assert rising == {sa.TECHNIQUE, sa.HEADING, sa.JUMP}  # les autres sont des erreurs ou des pertes


def test_reunir_garde_tous_les_matchs(tmp_path):
    for k in range(2):
        (tmp_path / f"{k}.json").write_text(json.dumps({"matchs": _series(10 * k, 3)}), encoding="utf-8")
    out = tmp_path / "tout"
    out.mkdir()
    for files in ([str(tmp_path / "1.json"), str(tmp_path / "0.json")], [str(tmp_path)]):
        sa.main(["reunir", *files, "--json", str(out / "t.json")])
        assert [r["graine"] for r in json.loads((out / "t.json").read_text(encoding="utf-8"))["matchs"]] == [0, 1, 2, 10, 11, 12]
