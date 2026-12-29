"""Largeur en possession, base et essai à blanc (ticket v2-realisme/L190e, étape 2)."""
from dataclasses import replace

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_largeur_possession as lp
from scripts.sonde_controle import state
from v2engine import bloc as bloc_module
from v2engine.cerveau import APPEL, GARDE, REPLACEMENT, TENIR
from v2engine.geometry import Vec2
from v2engine.situation import POSSESSION_INSTALLEE


@pytest.mark.parametrize("progress, building, expected", [(50.0, 0.0, 52.0), (70.0, 0.0, 52.0), (75.0, 0.0, 49.0), (80.0, 0.0, 46.0), (95.0, 0.0, 46.0), (20.0, 1.0, 46.0), (20.0, 0.5, 49.0)])
def test_largeur_candidate(progress, building, expected):
    assert lp.wanted_width(progress, building) == pytest.approx(expected)


def test_la_largeur_du_moteur_est_rendue_meme_apres_une_erreur():
    kept = bloc_module.SHAPE_WITH_BALL
    with pytest.raises(ValueError), lp.width(52.0):
        assert bloc_module.SHAPE_WITH_BALL == (kept[0], 52.0)
        raise ValueError
    assert bloc_module.SHAPE_WITH_BALL == kept


def team(xs=50.0, wide=(4.0, 64.0), n=10):
    ys = [*wide, *np.linspace(20, 48, n - 2)]
    return {str(k): se.Man("home", xs, float(y)) for k, y in enumerate(ys)} | {"g": se.Man("home", 3, 34, True), "a": se.Man("away", 50, 1)}


def test_largeur_des_dix_joueurs_de_champ():
    assert lp.spread_of(team(), "5") == [1.0, 60.0, 2.0]
    assert lp.spread_of(team(), "0") == [1.0, 60.0, 1.0]  # le porteur compte dans la largeur, pas parmi les coéquipiers
    assert lp.spread_of(team(xs=30.0), "5") is None and lp.spread_of(team(xs=75.0), "5") is None and lp.spread_of(team(n=9), "5") is None


@pytest.mark.parametrize("gap, gain, expected", [((6, 5, 7), 0.3, lp.GO), ((6, 5, 7), 0.2, lp.TOO_SMALL), ((1, -0.1, 2), 0.3, lp.NO_PREMISE)])
def test_verdict(gap, gain, expected):
    assert lp.verdict(gap, gain, 0.54) == expected


def test_le_parcours_compte_les_seuls_joueurs_servis_sur_l_aile(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 10)
    def one(a, b, c, d, how):
        return {"départ": a, "réception": b, "contrôle fini": c, "fin": d, "comment": how}
    rows = [{"fil": [one(25, 24, 21, 15, "pass"), one(-25, -19, -18, -17, "perdu"), one(10, 25, 25, 25, "pass")]}] * 2
    got = {k: v[0] for k, v in lp.path(rows, 1).items()}
    assert got["encore sur l'aile à la réception"] == got["encore sur l'aile contrôle fini"] == 0.5 and got["encore sur l'aile quand il rend le ballon"] == 0.0
    assert got["il finit par : pass"] == got["il finit par : perdu"] == 0.5
    rows[0]["fil"][0]["contrôle fini"] = None  # inconnu au réel : non lu
    assert "encore sur l'aile contrôle fini" not in lp.path(rows, 1)


def test_releve_au_moteur_neutre():
    out = lp.play(12100, 12.0)
    assert out["empreinte"] == se.play(12100, 12.0, probe=False)["empreinte"]
    b = out["blanc"]
    assert b["images"] == out["présence"][0] and b["joueurs"] == out["présence"][3]
    assert b["places à blanc"] > b["places"] and out["largeur"][0] > 0 and 30 < out["largeur"][1] / out["largeur"][0] < 68
    assert sum(b.get(g, 0) for g in lp.GROUPS) == 9 * b["images"] and b["à leur place"] > b["en appel"] > 0  # deux ou trois appels au plus (`cerveau`)
    assert out["fil"] and all(s["contrôle fini"] is not None for s in out["fil"]) and {s["comment"] for s in out["fil"]} <= {"pass", "centre", "shot", "clearance", "perdu"}


@pytest.mark.parametrize("there, readable", [(1.922, True), (1.93, False)])
def test_un_chiffre_connu_manque_arrete_la_lecture(monkeypatch, there, readable):
    monkeypatch.setattr(cp, "DRAWS", 10)
    def row(p, w):
        return {"présence": [1000, 0, 0, 1000 * p], "largeur": [10, 10 * w, 20], "fil": [{"départ": 25, "réception": 25, "contrôle fini": 25, "fin": 25, "comment": "pass"}],
                "blanc": {"images": 1000, "places": 2000, "places à blanc": 2400}}
    text = lp.report([row(there, 46.0)] * 3, [row(2.459, 52.0)] * 3)
    assert (lp.GO in text) is readable and (lp.UNREADABLE in text) is not readable and ("largeur" in text) is readable


class FakeBloc:
    """Places fixes : l'extrême suit la largeur visée, l'autre reste dans l'axe."""
    build_up_share: dict = {}

    def reference(self, p, ball, situation, now_s):
        return Vec2(50.0, 34.0 + (bloc_module.SHAPE_WITH_BALL[1] / 2.0 - 4.0 if p.name == "large" else 0.0))


@pytest.mark.parametrize("role, group, moved", [(TENIR, "à leur place", 1), (GARDE, "à leur place", 1), (REPLACEMENT, "à leur place", 1), (APPEL, "en appel", 0)])
def test_places_et_joueurs_recalcules(role, group, moved):
    def player(name, y, team="home"):
        here = se.Man(team, 50.0, y)
        return replace(state(name, {name: here}, {}), poste="MC")
    probe = lp.WidthProbe(1)
    probe.bloc = FakeBloc()
    probe.intent = {n: (role, POSSESSION_INSTALLEE) for n in ("large", "axe")}
    ball = type("Ball", (), {"position": Vec2(50.0, 34.0), "holder": "porteur"})
    probe._blank(0.0, [player("large", 53.0), player("axe", 34.0), player("porteur", 34.0), player("x", 60.0, "away")], ball, "home")
    b = probe.blank  # place à 19 m de l'axe, 22 m à blanc ; il est à 19 m
    assert (b["images"], b["places"], b["places à blanc"], b["joueurs"], b["joueurs à blanc"], b[group]) == (1, 0, 1, 0, moved, 2)
