"""Sonde du ticket v2-realisme/L197 : courbe de largeur, paires de voisins, essais à blanc (instrument, moteur inchangé)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from scripts import rapport_defensif as rd
from scripts import sonde_coulissement as sc
from scripts import sonde_derniere_ligne as dl
from scripts import sonde_largeur as sl
from v2engine import bloc as bloc_module
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.situation import DEFENSE_PLACEE

ZONE = dl.ZONES[0]


@pytest.mark.parametrize("ball", [12.0, -12.0])
def test_cotes_en_miroir(ball):
    sign = math.copysign(1.0, ball)
    assert sl.reach([-9.0 * sign, 0.0, 21.0 * sign], ball) == (21.0, 9.0)


def test_personne_du_cote_oppose():
    assert sl.reach([2.0, 15.0], 20.0) == (15.0, -2.0)


def _reader(ball_side: float, sides: list[float], centrals=("1", "2"), settled=True, seen=True, depth=30.0) -> sl.CurveReader:
    """Un instant : dix joueurs de champ, les quatre premiers sont les défenseurs de métier."""
    reader = sl.CurveReader()
    reader.team, reader.settled, reader.centrals = "away", settled, set(centrals)
    reader._instant((depth, ball_side), [rd.Man(str(i), 20.0, s, i < 4, seen) for i, s in enumerate(sides)], [])
    return reader


SIDES = [-16.0, -6.0, 6.0, 14.0, -20.0, 24.0, 0.0, 1.0, 2.0, 3.0]


def test_courbe_et_paires():
    cells = _reader(22.0, SIDES).cells
    base = f"courbe|{sl.MEN}|{ZONE}|{sc.PLACED}|toutes|4"
    assert cells[f"{base}|n"] == 1.0 and cells[f"{base}|{sl.STRONG}"] == 24.0 and cells[f"{base}|{sl.WEAK}"] == 20.0
    pair = f"paire|{ZONE}|hors de l'axe"
    assert (cells[f"{pair}|{sl.CENTRAL}|n"], cells[f"{pair}|{sl.CENTRAL}|m"]) == (1.0, 12.0)
    assert (cells[f"{pair}|{sl.OUTER}|n"], cells[f"{pair}|{sl.OUTER}|m"]) == (2.0, 18.0)


def test_axe_a_dix_metres_compris():
    assert f"paire|{ZONE}|axe|{sl.CENTRAL}|n" in _reader(-10.0, SIDES).cells
    assert f"paire|{ZONE}|axe|{sl.CENTRAL}|n" not in _reader(-10.1, SIDES).cells


def test_hors_defense_placee_seulement_toutes_situations():
    cells = _reader(22.0, SIDES, settled=False).cells
    assert not any(sc.PLACED in k for k in cells if k.startswith("courbe"))
    assert any(sc.ALL in k for k in cells if k.startswith("courbe"))


def test_pas_de_paire_a_trois_centraux_ni_hors_de_l_image_ni_loin():
    assert not any(k.startswith("paire") for k in _reader(0.0, SIDES, centrals=("0", "1", "2")).cells)
    assert not any(k.startswith("paire") for k in _reader(0.0, SIDES, seen=False).cells)
    assert not any("détectés" in k for k in _reader(0.0, SIDES, seen=False).cells if k.startswith("courbe"))
    assert not any(k.startswith(("paire", "courbe")) for k in _reader(0.0, SIDES, depth=80.0).cells)


def test_pente_retrouvee():
    """Le côté opposé rentre de 0,25 m par mètre : la droite le rend, quel que soit le pas."""
    rows = []
    for shift in (0.0, 1.0):
        reader = sl.CurveReader()
        reader.team, reader.settled = "away", True
        for b in (1.0, 7.0, 14.0, 23.0, 31.0):
            men = [rd.Man(str(i), 20.0, s) for i, s in enumerate([15.0 + 0.4 * b, -(18.0 + shift - 0.25 * b), *[0.0] * 8])]
            reader._instant((30.0, b), men, [])
        rows.append({"partage": dict(reader.cells)})
    cells, w = sl.curve(rows, sl.MEN, ZONE, sc.PLACED), np.ones((1, 2))
    assert sl.slope(cells, w, sl.WEAK)[0] == pytest.approx(-0.25) and sl.slope(cells, w, sl.STRONG)[0] == pytest.approx(0.4)


def test_essai_rendu_apres_le_match():
    table, tuck = dict(bloc_module.ROLE_PLACE_WITHOUT_BALL), bloc_module.SLIDE_FAR_TUCK
    with pytest.raises(RuntimeError):
        with sl.tried(3.0, 0.0):
            assert bloc_module.ROLE_PLACE_WITHOUT_BALL["défenseur central"] == (0.0, -3.0) and bloc_module.SLIDE_FAR_TUCK == 0.0
            raise RuntimeError
    assert bloc_module.ROLE_PLACE_WITHOUT_BALL == table and bloc_module.SLIDE_FAR_TUCK == tuck
    with sl.tried():
        assert bloc_module.ROLE_PLACE_WITHOUT_BALL == table and bloc_module.SLIDE_FAR_TUCK == tuck


def test_essai_rapproche_les_centraux_et_retient_le_cote_oppose():
    """La place de la formation : deux centraux plus proches, latéraux inchangés ; ballon en couloir, le côté opposé rentre moins."""
    line = {"LB": (18.0, 12.0), "DC1": (18.0, 26.0), "DC2": (18.0, 42.0), "RB": (18.0, 56.0)}
    others = {f"M{i}": (32.0, y) for i, y in enumerate((14.0, 26.0, 42.0, 54.0))} | {"A0": (45.0, 27.0), "A1": (45.0, 41.0)}
    players = [PlayerState(name=n, team="home", poste="DC" if n.startswith("DC") else n if n in line else "MC", position=Vec2(*xy),
                           velocity=Vec2(0.0, 0.0), pace=60, acceleration=60, stamina=60, home_target=Vec2(*xy), attributes=None,
                           role="défenseur central" if n.startswith("DC") else "") for n, xy in (line | others).items()]

    def places(ball_y, **kw):
        with sl.tried(**kw):
            bloc = bloc_module.Bloc.from_players(players)
            return {p.name: bloc.reference(p, Vec2(40.0, ball_y), DEFENSE_PLACEE).y - 34.0 for p in players}
    base, tight = places(34.0), places(34.0, centrals_m=3.0)
    scale = bloc_module.SHAPE_WITHOUT_BALL[1] / 44.0
    assert (base["DC2"] - base["DC1"], tight["DC2"] - tight["DC1"]) == pytest.approx((16.0 * scale, 10.0 * scale))
    assert all(tight[n] == pytest.approx(base[n]) for n in base if not n.startswith("DC"))
    far, held = places(62.0), places(62.0, tuck=0.0)
    assert held["LB"] == pytest.approx(-20.0 + 0.3 * 28.0) and held["LB"] < far["LB"] and held["RB"] == pytest.approx(far["RB"])


@pytest.mark.parametrize("sides, centrals, moved, expected", [
    ([-16.0, -8.0, 8.0, 16.0], ("1", "2"), 1.5, 13.0),  # le trou est au milieu : il baisse du double
    ([-16.0, -4.0, 4.0, 16.0], ("1", "2"), 1.5, 13.5),  # il est sur les côtés : il grandit
    ([-20.0, -14.0, 0.0, 14.0, 20.0], ("1", "2", "3"), 1.5, 12.5),  # à trois, le central du milieu ne bouge pas
    ([-16.0, -8.0, 8.0, 16.0], ("1",), 1.5, 16.0),
    ([8.0, 16.0, -16.0, -8.0], ("3", "0"), 1.5, 13.0)])  # défenseurs reçus dans le désordre
def test_plafond_a_positions_inchangees(sides, centrals, moved, expected):
    backs = [rd.Man(str(i), 20.0, s, True) for i, s in enumerate(sides)]
    assert sl.widest_if_closer(backs, set(centrals), moved) == expected


def _lines(*instants) -> dict:
    """Un match : chaque instant est (profondeur du ballon, écart du ballon à l'axe, côtés des défenseurs, centraux)."""
    reader = sl.CurveReader()
    reader.team = "away"
    for depth, ball_side, sides, centrals in instants:
        reader.centrals = set(centrals)
        reader._instant((depth, ball_side), [rd.Man(str(i), 20.0, s, True) for i, s in enumerate(sides)], [])
    return {"partage": dict(reader.cells)}


MIDDLE, OUTSIDE = [-16.0, -8.0, 8.0, 16.0], [-16.0, -4.0, 4.0, 16.0]  # à 1,5 m par central : 16 -> 13 m ; 12 -> 13,5 m
FIVE = [-20.0, -14.0, 0.0, 14.0, 20.0]  # à trois centraux : 14 -> 12,5 m


def test_gain_qui_decide_de_l_instant_a_la_lecture():
    """De l'écriture des cases jusqu'à la baisse lue : bonne zone, bonne place du ballon, bonne classe, moyenne par instant."""
    rows = [_lines((30.0, 5.0, MIDDLE, "12"), (30.0, 20.0, FIVE, "123"), (50.0, 5.0, OUTSIDE, "12"), (50.0, 20.0, OUTSIDE, "12")),
            _lines((30.0, -5.0, OUTSIDE, "12"), (30.0, -20.0, MIDDLE, "12"), (50.0, -5.0, OUTSIDE, "12"), (50.0, -20.0, OUTSIDE, "12"))]
    w, moved = np.ones((1, 2)), "m, centraux rapprochés de 1.5"

    def gain(where, kinds=(0, 1, 2, 3)):
        return (sl.split_gap(rows, ZONE, where, w, kinds=kinds) - sl.split_gap(rows, ZONE, where, w, moved, kinds))[0]
    assert gain("axe") == pytest.approx(0.75) and gain("axe", (2,)) == pytest.approx(0.75)  # (3 - 1,5) / 2
    assert gain("hors de l'axe") == pytest.approx(2.25)  # (1,5 + 3) / 2
    assert gain("hors de l'axe", (3,)) == pytest.approx(1.5) and gain("hors de l'axe", (2,)) == pytest.approx(3.0)
    axis, off, whole, *far = sl.ceiling_lines(rows)
    assert f"ballon à {ZONE}, axe : 14.00 m" in axis and "1.5 m par central 0.75 m" in axis
    assert f"ballon à {ZONE}, hors de l'axe : 15.00 m" in off and "1.5 m par central 2.25 m" in off
    assert f"ballon à {ZONE}, tout" in whole and "1.5 m par central, baisse à positions inchangées 1.50 m" in whole  # 6 m sur 4 instants
    assert "-1.50 m" in far[2]


def test_variation_par_cote_reel_moins_moteur():
    def match(*curves):
        reader = sl.CurveReader()
        reader.settled = True
        for who, ball_side, strong, weak in curves:
            reader._curve(who, ZONE, ball_side, [strong, -weak], True)
            reader._curve(who, dl.ZONES[1], ball_side, [strong, -weak], True)
        return {"partage": dict(reader.cells)}
    real = [match((sl.MEN, 5.0, 15.0, 14.0), (sl.MEN, 15.0, 99.0, 99.0), (sl.MEN, 25.0, 25.0, 9.0))] * 2  # 10 à 20 m : hors lecture
    engine = [match((sl.MEN, 5.0, 18.0, 16.0), (sl.MEN, 25.0, 24.0, 7.0), (sl.PLACES, 5.0, 21.0, 17.0), (sl.PLACES, 25.0, 27.0, 5.0))] * 2
    _, strong, strong_gap, weak, weak_gap, *_ = sl.side_lines(engine, real)
    assert "réel 15.0 -> 25.0, 10.00 m" in strong and "joueurs 18.0 -> 24.0, 6.00 m" in strong and "places 21.0 -> 27.0, 6.00 m" in strong
    assert "joueurs -1.00 m" in strong_gap and "places 2.00 m" in strong_gap and "variation manquante : joueurs 4.00 m" in strong_gap
    assert "réel 14.0 -> 9.0, -5.00 m" in weak and "variation manquante : joueurs 4.00 m" in weak_gap and "places 7.00 m" in weak_gap


def test_comparaison_refuse_des_matchs_differents():
    with pytest.raises(ValueError):
        sl.compare([{"match": 0}], [{"match": 1}], {"skillcorner": []})


def test_match_joue_avec_la_sonde_et_l_essai_demandes(monkeypatch):
    """`play` installe la sonde et les valeurs de l'essai pendant le match, puis rend tout, même si le match échoue."""
    original, seen = sc.SlideProbe, []

    def fake(i, minutes):
        seen.append((i, minutes, sc.SlideProbe, bloc_module.ROLE_PLACE_WITHOUT_BALL["défenseur central"], bloc_module.SLIDE_FAR_TUCK))
        raise RuntimeError
    monkeypatch.setattr(sc, "play", fake)
    before = bloc_module.ROLE_PLACE_WITHOUT_BALL["défenseur central"], bloc_module.SLIDE_FAR_TUCK
    with pytest.raises(RuntimeError):
        sl.play(7, 3.0, centrals_m=1.5, tuck=0.25)
    assert seen == [(7, 3.0, sl.CurveProbe, (0.0, -1.5), 0.25)]
    assert sc.SlideProbe is original
    assert (bloc_module.ROLE_PLACE_WITHOUT_BALL["défenseur central"], bloc_module.SLIDE_FAR_TUCK) == before


@pytest.mark.parametrize("minutes", [2.0])
def test_moteur_inchange_par_la_sonde(minutes):
    """Même match que la sonde du `L54b2b` : empreinte, sommes et relevés communs égaux ; les relevés propres sont bien là."""
    original = sc.SlideProbe
    ours = sl.play(1, minutes)  # graine 1 : des lignes à deux centraux dès les deux premières minutes
    assert sc.SlideProbe is original
    theirs = sc.play(1, minutes)
    assert ours["empreinte"] == theirs["empreinte"] and ours["sommes"] == theirs["sommes"]
    assert {k: ours["partage"][k] for k in theirs["partage"]} == theirs["partage"]
    added = {k: v for k, v in ours["partage"].items() if k not in theirs["partage"]}
    assert {k.split("|")[0] for k in added} == {"courbe", "écart", "paire", "garde de l'axe", "tirs"}
    assert any(k.startswith(f"courbe|{sl.PLACES}|") for k in added) and any(k.startswith("paire") and k.endswith("|places") for k in added)
    lines = {k: v for k, v in added.items() if k.startswith("écart|")}  # les centraux sont reconnus : jamais une ligne sans aucun
    assert {k.split("|")[3] for k in lines} <= {"2 centraux", "3 centraux"}
    assert any(abs(v - lines[f"{k.rsplit('|', 1)[0]}|m"]) > 1e-6 for k, v in lines.items() if k.endswith("rapprochés de 1.5"))
