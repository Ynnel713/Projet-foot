"""Mesure du ballon disputé (ticket format-court/1.03) : l'instrument, sans jouer de match."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
from types import SimpleNamespace as NS

import pytest

FILE = pathlib.Path(__file__).resolve().parents[1] / ".scratch" / "format-court" / "mesures" / "serre.py"


def _load():
    spec = importlib.util.spec_from_file_location("mesure_serre", FILE)
    module, path = importlib.util.module_from_spec(spec), list(sys.path)
    spec.loader.exec_module(module)
    sys.path[:] = path
    return module


S = _load()


def _images(*parts):
    """(nombre d'images, équipe, porteur, distance du plus proche, arrêt, équipe qui reprend) bout à bout, à 5 images par seconde."""
    out = []
    for n, team, holder, near, dead, restart in parts:
        out += [(0.0, team, holder, (50.0, 34.0), [near] if near is not None else [], dead, restart)] * n
    return [(i * S.PAS_S, *rest) for i, (_, *rest) in enumerate(out)]


TIGHT = (5, "home", "A", 1.5, False, None)


@pytest.mark.parametrize(("after", "shots", "issue"), [
    ((30, "home", "B", 9.0, False, None), (), "gardé"),
    ((30, "away", "Z", 9.0, False, None), (), "perdu"),
    ((30, None, None, None, True, "away"), (), "perdu"),  # sorti, remise à l'adversaire
    ((30, None, None, None, True, "home"), (), "gardé"),  # faute subie
    ((30, "away", "Z", 9.0, False, None), ((0.6, "home"),), "tir"),  # le tir vient d'abord
    ((30, "away", "Z", 9.0, False, None), ((0.6, "away"),), "perdu"),  # tir de l'autre équipe : sans effet
])
def test_issue_d_un_duel(after, shots, issue):
    found = S.lire_images(_images(TIGHT, after), shots)
    assert found["axe du milieu | épisodes"] == 1 and found[f"axe du milieu | {issue}"] == 1


def test_perte_apres_cinq_secondes_non_comptee():
    found = S.lire_images(_images(TIGHT, (21, None, None, None, False, None), (5, "away", "Z", 9.0, False, None)))
    assert found["axe du milieu | gardé"] == 1


def test_un_seul_episode_par_prise_de_balle():
    found = S.lire_images(_images(TIGHT, (5, "home", "A", 6.0, False, None), TIGHT, (5, "home", "B", 1.0, False, None)))
    assert found["axe du milieu | épisodes"] == 2 and found["axe du milieu | prises"] == 2
    assert S.lire_images(_images((5, "home", "A", 2.1, False, None))).get("axe du milieu | épisodes", 0) == 0


def test_zones():
    assert [S.zone(*p) for p in ((20, 34), (50, 34), (50, 5), (90, 34), (90, 60))] == ["chez soi", "axe du milieu", "côtés", "devant le but", "côtés"]


def _trace(mirror: bool):
    side = (lambda e: {"home": "away", "away": "home"}[e]) if mirror else (lambda e: e)
    at = (lambda x, y: NS(x=105 - x, y=68 - y)) if mirror else (lambda x, y: NS(x=x, y=y))
    players = [NS(name="A", team=side("home"), poste="BU", position=at(90.0, 30.0)), NS(name="Z", team=side("away"), poste="DC", position=at(91.0, 30.0)),
               NS(name="G", team=side("away"), poste="GK", position=at(90.5, 30.0))]
    ticks = [NS(minute=i / 600, players=players, ball=NS(holder="A" if i < 20 else "Z", dead=False)) for i in range(60)]
    return NS(tick_seconds=0.1, ticks=ticks, restarts=[], events=[], shots=[], fouls=[], home_goals=0, away_goals=0)


def test_moteur_lu_dans_le_sens_de_l_attaque():
    here, there = (S.relever(0, _trace(m))["serre"] for m in (False, True))
    assert here == there and here["devant le but | perdu"] == 1
    assert here["devant le but | temps à 1,5 m"] == here["devant le but | temps porteur"]  # le gardien, à 0,5 m, ne compte pas


def _ticks(*parts):
    """(nombre d'images de 0,1 s, porteur, arrêt) bout à bout, mêmes places que `_trace`."""
    trace = _trace(False)
    plan = [(h, dead) for n, h, dead in parts for _ in range(n)]
    trace.ticks = [NS(minute=i / 600, players=trace.ticks[0].players, ball=NS(holder=h, dead=dead)) for i, (h, dead) in enumerate(plan)]
    return trace


def test_ballon_du_gardien_ni_prise_ni_temps_de_porteur_mais_perte_pour_l_attaque():
    found = S.relever(0, _ticks((40, "G", False)))["serre"]
    assert not [k for k in found if k != "jeu effectif (s)"] and found["jeu effectif (s)"] == pytest.approx(4.0)
    found = S.relever(0, _ticks((10, "A", False), (20, "G", False), (10, "A", False)))["serre"]
    assert found["devant le but | prises"] == 2 and found["devant le but | perdu"] == 1  # capté ; puis une nouvelle prise


@pytest.mark.parametrize(("team", "issue"), [("home", "gardé"), ("away", "perdu")])
def test_remise_en_jeu_lue_dans_la_trace(team, issue):
    trace = _ticks((10, "A", False), (20, None, True), (10, "A", False))
    trace.restarts = [NS(minute=0.0, team="home" if team == "away" else "away"), NS(minute=10 / 600, team=team)]
    found = S.relever(0, trace)["serre"]
    assert found[f"devant le but | {issue}"] == (2 if team == "home" else 1) and found["devant le but | épisodes"] == 2


def test_tir_lu_dans_la_trace():
    trace = _ticks((10, "A", False), (30, "Z", False))
    trace.shots = [NS(minute=9 / 600, team="home")]
    assert S.relever(0, trace)["serre"]["devant le but | tir"] == 1
    trace.shots = [NS(minute=25 / 600, team="home")]  # après la perte : sans effet
    assert S.relever(0, trace)["serre"]["devant le but | perdu"] == 1


def test_ecarts_apparies(tmp_path, capsys, monkeypatch):
    spec = importlib.util.spec_from_file_location("serre_ecarts", FILE.with_name("serre_ecarts.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    events = {"perte tacle": 1, "tacle contré debout": 2, "tacle contré glissé": 4, "tacle contré crochet": 50, "perte passe interceptée": 50}
    assert module.pris({"evenements": events}) == 7
    row = S.relever(0, _trace(False))
    for name, won in (("avant", 1), ("apres", 3)):
        (tmp_path / name).mkdir()
        rows = [row | {"k": k, "evenements": {"perte tacle": won + (k == 9) * 100}} for k in range(4 if name == "avant" else 10)]
        (tmp_path / name / "serre-0.json").write_text(json.dumps(rows), encoding="utf-8")
    out = module.comparer(str(tmp_path / "avant"), str(tmp_path / "apres")) or capsys.readouterr().out
    assert "4 matchs communs" in out and "ballons pris ou contrés au tacle : 1.00 -> 3.00 ; +2.00 ± 0.00 *" in out


def test_lecture_affichee(tmp_path, capsys):
    row = S.relever(0, _trace(False)) | {"tacles": {"tentés": 2, "gagnés": 1, "fautes": 1, "facteur de faute": 3.0, "base de faute": 0.8, "faute brute": 1.0, "réussite pondérée": 0.4}}
    (tmp_path / "serre-0.json").write_text(json.dumps([row, row]), encoding="utf-8")
    S.lire([str(tmp_path)])
    out = capsys.readouterr().out
    assert "en faute 50%" in out and "(Aggression) 0.400" in out and "facteur de faute moyen 1.500" in out and "devant le but  perdu en 5 s 100.0%" in out


def test_le_porteur_reel_vient_des_possessions_du_fournisseur():
    """`format-court/1.04` : le suivi tait souvent le nom du porteur ; ses prises serrées étaient perdues."""
    def image(i, a=50.0, jeu=True):
        return (i * 0.2, 2 * i, {"A": ("home", a, 34.0, False), "Z": ("away", 51.0, 34.0, False), "G": ("away", 50.5, 34.0, True)}, jeu)
    found, shots = S.lignes_reelles([image(0), image(1), image(2), image(3, jeu=False), image(4)], [(1, 3, "A"), (8, 9, "Z")], [(3, "home")])
    assert [r[2] for r in found] == ["A", "A", None, None, "Z"]  # possession commencée entre deux images : lue dès la première
    assert found[0][1] == "home" and found[0][4] == [1.0]  # le gardien adverse, à 0,5 m, ne compte pas
    assert found[3][5] is True and found[3][6] == "away"  # arrêt : l'équipe du premier porteur qui suit
    assert found[4][3] == (105 - 51.0, 68 - 34.0)  # toujours dans le sens de l'attaque
    assert shots == [(pytest.approx(0.2 - S.PAS_S), "home")]


def test_le_ballon_du_gardien_reel_n_est_pas_une_prise():
    image = (0.0, 0, {"G": ("home", 5.0, 34.0, True), "Z": ("away", 6.0, 34.0, False)}, True)
    assert S.lignes_reelles([image], [(0, 1, "G")], [])[0][0][4] is None
