"""Le passeur après sa passe (ticket v2-realisme/L48a, DEC-351, étape 1) : avance propre, retours, population, verdict."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_passe_et_va as g
from scripts import suivi_reel as sr


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 40)


def shots(run=3.0, block=1.0, team="home", unseen=(), steps=21, receiver=(60.0, 30.0), mates=5):
    """Le passeur « P » avance de `run` m en 2 s, ses coéquipiers de `block` ; un sixième, loin, recule."""
    way, out = 1.0 if team == "home" else -1.0, []

    def put(x, y):
        return (x, y) if team == "home" else (105.0 - x, 68.0 - y)
    for k in range(steps):
        t = k / 20.0
        spots = {"P": (50.0 + run * t, 34.0), "R": receiver, "far": (5.0 - 10.0 * t, 60.0), **{f"m{i}": (45.0 + block * t, 20.0 + 5 * i) for i in range(mates)}}
        men = {n: se.Man(team, *put(*xy), False, n not in unseen) for n, xy in spots.items()}
        out.append(men | {"g": se.Man(team, *put(3.0, 34.0), True, True), "a": se.Man("away" if team == "home" else "home", *put(54.0, 37.0), False, True)})
    assert way
    return out


@pytest.mark.parametrize("team", ("home", "away"))
def test_avance_propre(team):
    row = dict(zip(g.FIELDS, g.reading("P", "R", shots(team=team), 1.0, True)))
    assert row["avance propre"] == pytest.approx(2.0) and row["avance"] == pytest.approx(3.0) and row["distance"] == pytest.approx(3.0) and row["vitesse max"] == pytest.approx(1.5, abs=0.01)
    assert row["retour en 3 s"] == 1.0 and row["avance au retour"] == pytest.approx(1.5) and row["longueur"] == pytest.approx(math.hypot(10, 4), abs=0.01) and row["tiers"] == 1.0
    assert row["adversaire"] == pytest.approx(5.0) and row["vers l'avant"] == 1.0 and row["cinquième"] == pytest.approx(math.hypot(5, 14), abs=0.01)


def test_retours_et_retrait():
    late, never, back = (g.reading("P", "R", shots(receiver=r), t, True) for r, t in (((60.0, 30.0), 4.0), ((60.0, 30.0), None), ((49.0, 30.0), None)))
    assert (late[g.N["retour en 3 s"]], late[g.N["retour en 5 s"]]) == (0, 1) and never[g.N["retour en 5 s"]] == 0 and math.isnan(never[g.N["avance au retour"]])
    assert back[g.N["vers l'avant"]] == 0 and g.reading("P", "R", shots(receiver=(50.0, 30.0)), None, True)[g.N["vers l'avant"]] == 1  # à hauteur


def test_passes_ecartees():
    assert g.reading("P", "R", shots(receiver=(75.1, 34.0)), None, True) is None and g.reading("P", "R", shots(receiver=(74.9, 34.0)), None, True) is not None  # 25 m
    assert g.reading("P", "g", shots(), None, True) is None and g.reading("g", "R", shots(), None, True) is None
    assert g.reading("P", "R", shots(unseen=("P",)), None, True) is None and g.reading("P", "R", shots(unseen=("P",)), None, False) is not None
    assert g.reading("P", "R", shots(unseen=("m0", "far")), None, True) is None  # quatre coéquipiers vus
    kept = g.reading("P", "R", shots(unseen=("m0",)), None, True)  # le sixième, loin, prend la place
    assert kept[g.N["avance propre"]] == pytest.approx(3.0 - (4 * 1.0 - 10.0) / 5.0)


# --- moteur ---------------------------------------------------------------------------------------------------------------------------

class Scene:
    """Passe de P vers R suivie pas à pas."""

    def __init__(self):
        self.probe, self.frames, self.k = g.AfterProbe(1), shots(steps=60), 0
        self.probe.open = ("P", "R", self.frames[0], 10.0)

    def step(self, holder=None, restart=None):
        self.k += 1
        players = [SimpleNamespace(name=n, team=m.team, position=SimpleNamespace(x=m.x, y=m.y), poste="GK" if m.keeper else "MC") for n, m in self.frames[self.k].items()]
        self.probe(round(10.0 + self.k / 10.0, 1), players, SimpleNamespace(holder=holder, restart=restart), None)

    def run(self, plan):
        for k in range(1, 52):
            self.step(*plan(k))
        return self.probe


def test_suivi_d_une_passe_au_moteur():
    probe = Scene().run(lambda k: (None if k < 10 else "R" if k < 25 else "P",))
    (row,) = probe.table
    assert row[g.N["avance propre"]] == pytest.approx(2.0) and row[g.N["retour en 3 s"]] == 1 and not probe.follow


@pytest.mark.parametrize("lost_at, read", [(20, False), (21, True)])
def test_ballon_perdu_avant_deux_secondes(lost_at, read):
    probe = Scene().run(lambda k: ("R" if k < lost_at else "a",))
    assert (len(probe.table), probe.lost["perdue avant 2 s"]) == ((1, 0) if read else (0, 1))


@pytest.mark.parametrize("got_at", (50, 51, 52, 55))
def test_passe_que_personne_ne_controle_avant_cinq_secondes(got_at):
    """Suivie une seule fois, même si la passe reste ouverte ; sans réception dans les 5 s, elle n'est pas lue."""
    scene = Scene()
    for k in range(1, 58):
        scene.step(None if k < got_at else "R")
    assert len(scene.probe.table) == (1 if got_at == 50 else 0) and scene.probe.lost["perdue avant 2 s"] == (0 if got_at == 50 else 1) and not scene.probe.follow


def test_passe_coupee_ou_sortie():
    assert Scene().run(lambda k: ("a",)).table == [] and Scene().run(lambda k: (None, object() if k == 5 else None)).table == []


def test_match_inchange():
    out = g.play(12100, 5.0)
    assert out["empreinte"] == se.play(12100, 5.0, probe=False)["empreinte"] and len(out["lignes"]) > 15 and g.forward(g.table(out)).sum() > 5


# --- suivi réel -------------------------------------------------------------------------------------------------------------------------

def row(start, stop, who, team="1", **more):
    return {"event_type": "player_possession", "frame_start": str(start), "frame_end": str(stop), "player_id": who, "team_id": team, "period": "1", "end_type": "pass", "start_type": "pass_reception",
            "is_header": "False", "hand_pass": "False", "pass_outcome": "successful", "player_targeted_id": "", "game_interruption_before": "", "game_interruption_after": "", "team_in_possession_phase_type": "create"} | more


def test_perte_et_retour_au_reel():
    events = [row(0, 10, "P"), row(20, 25, "R"), row(35, 40, "P"), row(55, 60, "a", "2")]
    assert g.dead_and_back(events, 1, "P", 10) == (55, 35)
    assert g.dead_and_back([*events[:3], row(65, 70, "S")], 1, "P", 10) == (None, 35)
    assert g.dead_and_back([events[0], row(20, 25, "R", game_interruption_after="throw_in_for")], 1, "P", 10) == (25, None)
    assert g.dead_and_back([events[0], events[1], row(35, 40, "P", period="2")], 1, "P", 10) == (35, None)


def test_un_match_reel(monkeypatch):
    frames = shots(steps=40, unseen=("m0",))
    monkeypatch.setattr(se, "possessions", lambda mid: [row(0, 10, "P"), row(20, 60, "R"), row(75, 80, "a", "2")])
    monkeypatch.setattr(se, "ball_heights", lambda mid: {k: 0.1 for k in range(90)})

    def men(k):
        return tuple(sr.Player(n, m.team, m.x, m.y, m.seen, "GK" if m.keeper else "CM") for n, m in frames[max(0, min(39, k - 10))].items())
    monkeypatch.setattr(sr, "read_skillcorner", lambda mid: (sr.Frame("s", mid, 1, k / 10, None, men(k), "home", "create", "P", k) for k in range(60)))
    out = g.real_match("x")
    assert out["lignes"][0][g.N["avance propre"]] == pytest.approx(4.2) and out["larges"][0][g.N["avance propre"]] == pytest.approx(2.0) and out["à part"] == {"perdue avant 2 s": 0, "écartée": 0}


# --- lecture ----------------------------------------------------------------------------------------------------------------------------

def rows(own, n=30, matches=36, first=12800):
    out = []
    for m in range(matches):
        lines = [[own + 0.1 * ((k + m) % 5) - 0.2, 2.0, 2.0, 3.0, 0, 0, math.nan, 12.0, 1, 5.0, 1.0, 12.0] for k in range(n)] + [[9.0, 2.0, 2.0, 3.0, 0, 0, math.nan, 12.0, 1, 5.0, 0.0, 30.0]] * 5
        out.append({"graine": first + m, "lignes": lines, "larges": lines, "à part": {"perdue avant 2 s": 1, "écartée": 2}})
    return out


@pytest.mark.parametrize("ours, real, said", [(1.0, 1.6, g.MISSING), (1.0, 1.45, g.NO_GAP), (1.0, 0.0, g.NO_GAP)])
def test_verdict(ours, real, said):
    text = g.report(rows(ours), rows(real, matches=20))
    assert text.count("VERDICT") == 1 and f"VERDICT A1 : {said}" in text
    assert g.verdict((0.6, -0.1, 1.3)) == g.verdict((0.49, 0.3, 0.7)) == g.verdict((math.nan,) * 3) == g.NO_GAP and g.verdict((0.5, 0.01, 1.0)) == g.MISSING


def test_avance_des_partenaires():
    line = g.reading("P", "R", shots(), None, True)
    assert g.partners(np.array([line]))[0] == pytest.approx(1.0)
    text = g.report(rows(1.0), rows(1.6, matches=20))
    assert "avance des cinq partenaires, réel − moteur : -0.6" in text and "à 3 à 8 m (ajouté après lecture) : +0.000" in text


def test_les_graines_du_contrat():
    assert g.WRONG in g.report(rows(1.0)[:35], rows(1.6, matches=20)) and g.WRONG in g.report(rows(1.0), rows(1.6, matches=19)) and np.isfinite(g.mean(rows(1.0), g.column("avance propre"))).all()


def test_la_puissance_ne_montre_aucun_ecart():
    text = g.power(rows(1.0), rows(1.6, matches=20))
    assert "demi-intervalle" in text and text.endswith(": lire") and "moteur" not in text and "0.6" not in text
