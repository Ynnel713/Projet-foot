"""Sonde d'origine des face-à-face (ticket v2-realisme/L207)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from tests.scenes import player
from v2engine import shooting
from v2engine.gardien import face_to_face, own_goal

PATH = Path(__file__).resolve().parent.parent / ".scratch" / "v2-realisme" / "mesures" / "l207_origine.py"
spec = importlib.util.spec_from_file_location("l207_origine", PATH)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
GOAL = own_goal("away")
HOLDER = player("P", x=GOAL.x - 15.0, y=34.0)


def _defender(dx: float, dy: float):
    return player("D", team="away", x=HOLDER.position.x + dx, y=34.0 + dy)


def test_un_defenseur_devant_est_dans_le_couloir():
    ahead, corridor, near, side, gap = probe.situation(HOLDER, [_defender(3.0, 3.0)], GOAL)
    assert (ahead, corridor) == (1, 1) and near == pytest.approx(18 ** 0.5) == gap and side == pytest.approx(3.0)


def test_derriere_ou_loin_sur_le_cote_il_ne_couvre_pas():
    assert probe.situation(HOLDER, [_defender(-3.0, 0.0)], GOAL)[:2] == (0, 0)
    assert probe.situation(HOLDER, [_defender(3.0, 9.0)], GOAL)[:2] == (1, 0)


def test_le_moteur_dit_seul_un_porteur_qui_a_un_defenseur_devant_lui():
    """Fait à mesurer par la sonde : à 15 m du but, un défenseur à 3,6 m devant, 3 m à côté de la ligne de tir, ne compte pas."""
    keeper, near = player("G", team="away", x=GOAL.x - 2.0, y=34.0, poste="GK"), _defender(2.0, 3.0)
    assert shooting.block_probability(HOLDER, GOAL, [near]) == 0.0
    assert face_to_face(keeper, HOLDER, [HOLDER, keeper, near])
    assert probe.situation(HOLDER, [near], GOAL)[1] == 1


def _play(details: list[str]):
    """Le porteur est pressé, joue `details` contre le défenseur, puis se retrouve seul."""
    from types import SimpleNamespace

    from v2engine.trace import CROCHET, EventLog
    one, log = probe.Origine(), EventLog([])
    keeper = player("G", team="away", x=GOAL.x - 2.0, y=34.0, poste="GK")
    ball = SimpleNamespace(log=log, restart=None, holder="P", receiving=False)
    one(10.0, [HOLDER, keeper, _defender(1.0, 0.0)], ball, None)
    for detail in details:
        log.add(10.1 / 60.0, CROCHET, "home", "P", detail, "D")
    alone = [HOLDER, keeper, _defender(-6.0, 0.0)]
    one(10.5, alone, ball, None)
    one(10.6, [HOLDER, keeper, _defender(1.0, 0.0)], ball, None)
    one(10.7, alone, ball, None)
    one.close(log.events, 11.0)
    return one


@pytest.mark.parametrize("details, seen", ((["réussi"], True), (["raté"], False), ([], False)))
def test_un_crochet_reussi_puis_une_ouverture(details, seen):
    one = _play(details)
    assert len(one.rows) == 1 and one.entries == 2  # un épisode par possession, deux entrées dans la définition
    row = dict(zip(probe.COLONNES, one.rows[0]))
    assert row["dribble"] is seen and row["avant"] == "ligne de tir" and row["couloir"] == 0


def _files(tmp_path, side: str, games: list[list], passes: float, mark: str = "e") -> list[str]:
    seeds = list(range(len(games)))
    docs = {"serie": {"matchs": [{"graine": g, "empreinte": f"e{g}", "entrées": len(r), "episodes": r} for g, r in zip(seeds, games)]},
            "banc": {"matchs": seeds, "par match": {"passes par match": [passes] * len(seeds), "gardien : face-à-face par match": [1.0] * len(seeds)}},
            "empreintes": {"empreintes": {str(g): f"{mark}{g}" for g in seeds}}}
    for name, doc in docs.items():
        (tmp_path / f"{side}-{name}").write_text(json.dumps(doc), encoding="utf-8")
    return [str(tmp_path / f"{side}-{name}") for name in docs]


def _read(tmp_path, base, more, n=4, mark="e"):
    a, b = _files(tmp_path, "a", base, 1000.0, mark), _files(tmp_path, "b", more, 2000.0)
    probe.lire(a[0], b[0], a[1], b[1], a[2], b[2], n, tirages=200)


ROW = [1.0, 15.0, 9.0, 0.0, "passe", True, False, "prise de balle", 0, 0, None, None, 6.0, 1.0, 12.0, True, 4.0, 20.0]
COVERED = [*ROW[:8], 1, 1, 3.6, 3.0, 3.6, 1.0, 12.0, False, 4.0, 20.0]


def test_lecture_part_de_la_hausse_et_par_passe(tmp_path, capsys):
    """Deux fois plus de passes ; un épisode « seul » de plus et trois « défenseur devant » de plus par match."""
    assert len(ROW) == len(probe.COLONNES)
    _read(tmp_path, [[ROW]] * 4, [[ROW] * 2 + [COVERED] * 3] * 4)
    lines = {l[:48].strip(): l[48:].split() for l in capsys.readouterr().out.splitlines() if "%" in l and "->" in l}
    assert lines["tous"][:4] == ["1.00", "->", "5.00", "+4.00"]
    assert lines["H1. défenseur devant (couloir de 5 m)"][7:9] == ["75", "%"]
    assert lines["H2. vraiment seul"][7:9] == ["25", "%"]
    assert lines["H2. vraiment seul"][12] == "+0.00"  # rapporté aux passes, il n'est pas plus fréquent


def test_lecture_refuse_une_serie_incomplete_ou_un_autre_match(tmp_path):
    with pytest.raises(AssertionError, match="incomplète"):
        _read(tmp_path, [[ROW]] * 4, [[ROW, ROW]] * 4, n=5)
    with pytest.raises(AssertionError, match="différent"):
        _read(tmp_path, [[ROW]] * 4, [[ROW, ROW]] * 4, mark="autre")
