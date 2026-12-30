"""Réception serrée et contrôle un peu long (ticket v2-realisme/L27a, second changement ; suivi « ballon perdu » demandé par D-139)."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_controle_serre as cs
from scripts import sonde_espace_receveur as se
from tests.test_sonde_controle import man
from v2engine import match
from v2engine.geometry import Vec2
from v2engine.match import CONTROL_RADIUS_M, RECEIVER_REACH_M


@pytest.mark.parametrize("p", (0.7, 0.85, 0.97))
def test_l_ecart_garde_la_chance_de_controle(p):
    for u in np.linspace(0.0, 0.999, 200):
        assert (cs.touch_offset(p, u, 1.0).length() < RECEIVER_REACH_M) == (u < p)
    assert cs.spread_m(0.97) == pytest.approx(0.378, abs=0.002) and cs.spread_m(0.85) == pytest.approx(0.513, abs=0.002) and cs.spread_m(1.0) == 0.0


# --- suivi du ballon perdu --------------------------------------------------------------------------------------------------------

def named(name, x, y, team="home", poste="MC"):
    p = man(x, y, team)
    p.name, p.poste = name, poste
    p.attributes = p.attributes | {"First Touch": 65}
    return p


class Scene:
    """Passe au sol de P vers R, puis des pas écrits à la main."""

    def __init__(self, monkeypatch, good=True, foe=(52.0, 34.0)):
        monkeypatch.setattr(match, "attempt_control", lambda *_: good)
        self.players = [named("P", 30, 34), named("R", 50, 34), named("T", 60, 50), named("A", *foe, "away"), named("K", 103, 34, "away", "GK")]
        self.ball = SimpleNamespace(holder=None, restart=None, receiving=False, one_touch=None, position=Vec2(50, 34), control_ban_until_s={}, tackle_ban_until_s={},
                                    unsettled_until_s={}, offside_out_until={})
        self.probe = cs.TightProbe(1)
        self.undo = self.probe.install()
        self.probe.open = ("P", "R", se.photo(self.players), 0.9)
        rivals = [p for p in self.players if p.team == "away"]
        match.attempt_control(self.players[1], Vec2(8.0, 0.0), rivals)
        match.attempt_control(self.players[1], Vec2(8.0, 0.0), rivals)  # second essai : même passe, pas un second cas
        self.step(1.0, "R" if good else None, receiving=good)

    def step(self, now_s, holder, restart=None, **state):
        self.ball.holder, self.ball.restart = holder, restart and SimpleNamespace(team=restart)
        for k, v in state.items():
            setattr(self.ball, k, v)
        self.probe(now_s, self.players, self.ball, None)

    @property
    def case(self):
        (one,) = self.probe.contacts
        return one["perdue"], one["comment"]


@pytest.fixture
def scene(monkeypatch):
    made = []

    def make(**kw):
        made.append(Scene(monkeypatch, **kw))
        return made[-1]
    yield make
    for s in made:
        s.undo()


def test_le_contact_est_releve_une_fois(scene):
    s = scene()
    (one,) = s.probe.contacts
    assert one["réussi"] and one["adversaire"] == 2.0 and one["touche"] == 65 and s.case == (False, None)


@pytest.mark.parametrize("when, lost", [(6.0, True), (6.1, False)])
def test_perte_a_cinq_secondes_pas_au_dela(scene, when, lost):
    s = scene()
    s.step(when, "A")
    assert s.case == ((True, cp.SELF) if lost else (False, None))


def test_controle_rate_repris_par_l_adversaire(scene):
    s = scene(good=False)
    assert not s.probe.contacts[0]["réussi"] and s.case == (False, None)
    s.step(1.4, "A")
    assert s.case == (True, cp.SELF)


def test_controle_rate_repris_par_un_partenaire(scene):
    s = scene(good=False)
    s.step(1.4, "T")
    s.step(3.0, "A")
    assert s.case == (True, cp.LATER)


def test_sortie_pour_l_adversaire_et_faute_obtenue(scene):
    a = scene()
    a.step(2.0, None, restart="away")
    assert a.case == (True, cp.SELF)
    a.undo()
    b = scene()
    b.step(2.0, None, restart="home")
    b.step(3.0, "A")
    assert b.case == (False, None)


@pytest.mark.parametrize("kind, expected", [("shot", (False, None)), ("pass", (True, cp.NEXT))])
def test_tir_puis_passe_suivante(monkeypatch, kind, expected):
    monkeypatch.setattr(match, "_execute", lambda *a, **k: None)
    s = Scene(monkeypatch)
    try:
        action = SimpleNamespace(kind=kind, target=s.players[2], lofted=False, cross=False)
        s.ball.box_restart_taker = None
        match._execute(s.ball, s.players[1], action, s.players, [], None, None, 2.0, False, None, None, False)
        s.step(2.1, None)
        s.step(3.0, "A")
        assert s.case == expected
    finally:
        s.undo()


# --- contrôle un peu long ----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("foe, state, freed", [((50.9, 34.0), {}, True), ((58.0, 34.0), {}, False), ((50.9, 34.0), {"tackle_ban_until_s": {"A": 9.0}}, False)])
def test_un_adversaire_plus_pres_le_rend_libre(monkeypatch, foe, state, freed):
    monkeypatch.setattr(cs, "touch_offset", lambda *_: Vec2(0.4, 0.0))  # ballon à 0,8 m devant lui environ
    monkeypatch.setattr(Scene, "step", (lambda real: lambda self, *a, **k: real(self, *a, **k, **state))(Scene.step))
    s = Scene(monkeypatch, foe=foe)
    try:
        for k in range(10):
            s.step(1.1 + k / 10, "R", receiving=True)
        assert s.probe.contacts[0]["libre"] is freed and s.probe.loose is None
    finally:
        s.undo()


def test_au_pied_rien_ne_se_passe(monkeypatch):
    monkeypatch.setattr(cs, "touch_offset", lambda *_: Vec2(0.0, 0.0))
    s = Scene(monkeypatch, foe=(50.1 + CONTROL_RADIUS_M, 34.0))
    s.undo()
    assert not s.probe.contacts[0]["libre"] and s.probe.loose is None


# --- lecture ------------------------------------------------------------------------------------------------------------------------

def receptions(tight, loose, freed=0.0, n=100):
    """`tight`, `loose` : part perdue par lui-même à 2 m et à 14 m ; `freed` : part rendue libre à 2 m, sur les ballons non perdus."""
    out = []
    for d, share, free in ((2.0, tight, freed), (14.0, loose, 0.0)):
        for k in range(n):
            lost = k < share * n
            out.append({"adversaire": d, "comment": cp.SELF if lost else None, "réussi": True, "libre": not lost and k >= n - free * n, "touche": 65})
    return out


@pytest.mark.parametrize("tight, freed, ok, expected", [(0.02, 0.05, True, cs.GO), (0.02, 0.02, True, cs.TOO_SMALL), (0.10, 0.05, True, cs.NO_PREMISE), (0.02, 0.05, False, cs.UNREADABLE)])
def test_chaque_verdict(monkeypatch, tight, freed, ok, expected):
    monkeypatch.setattr(cp, "DRAWS", 20)
    monkeypatch.setattr(cs, "known", lambda _: [k + (0.0 if ok else 0.01) for k in cs.KNOWN_SELF])
    real = [{"contacts": {n: receptions(0.10, 0.0) for n in cp.VOTING}}] * 4
    text = cs.report([{"contacts": receptions(tight, 0.0, freed)}] * 4, [], real)
    assert text.count("VERDICT") == 1 and f"VERDICT : {expected}" in text and ("Réceptions" in text) is ok


def test_ancienne_definition(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 5)
    old = [{"ancien": [[2.0, cp.SELF], [2.0, None], [4.0, cp.NEXT], [6.0, None], [9.0, None], [13.0, cp.SELF]]}]
    assert cs.known(old) == [0.5, 0.0, 0.0, 0.0, 1.0]


def test_releve_au_moteur_neutre():
    out = cs.play(12100, 8.0)
    assert out["empreinte"] == se.play(12100, 8.0, probe=False)["empreinte"]
    good = [c for c in out["contacts"] if c["réussi"]]
    assert len(good) > 30 and all(0.0 < c["p"] <= 1.0 and math.isfinite(c["adversaire"]) for c in out["contacts"])


def test_rien_a_combler_n_est_pas_un_succes():
    established = [(0.03, 0.01, 0.05)] * 3
    assert cs.verdict(established, 0.0, -0.01) == cs.verdict(established, 0.05, 0.0) == cs.NOTHING


def games(tight, loose, missed=0.0):
    out = []
    for g in range(6):
        ones = receptions(tight, loose)
        for one in ones[:round(missed * len(ones))]:
            one["réussi"] = False
        out.append({"graine": g, "contacts": ones})
    return out


@pytest.mark.parametrize("tight, loose, missed, points", [
    (0.08, 0.0, 0.0, 0), (0.04, 0.0, 0.0, 1), (0.15, 0.0, 0.0, 1), (0.08, 0.05, 0.0, 1), (0.02, 0.0, 0.0, 2), (0.08, 0.0, 0.05, 1)])
def test_jugement_de_la_serie(monkeypatch, tight, loose, missed, points):
    """Avant 2 %, réel 10 % à 0-3 m : il faut 6 % au moins, sans dépasser le réel ni perdre plus au large."""
    monkeypatch.setattr(cp, "DRAWS", 20)
    real = [{"contacts": {"0": receptions(0.10, 0.0)}}] * 4
    text = cs.judge(games(0.02, 0.0), games(tight, loose, missed), real)
    assert text.count("MANQUÉ\n") - text.count("POINT MANQUÉ\n") == points and ("UN POINT MANQUÉ" in text) is (points > 0)


def test_jugement_refuse_des_graines_differentes():
    with pytest.raises(AssertionError):
        cs.judge(games(0.02, 0.0)[:5], games(0.08, 0.0), [])
