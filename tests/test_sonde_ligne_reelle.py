"""Hauteur de la dernière ligne, moteur contre réel (ticket v2-realisme/L196) : instrument seul."""

import random

import numpy as np
import pytest

from scripts import rapport_defensif as rd
from scripts import sonde_ligne_reelle as s


def _defenders(depths, side=0.0, seen=True) -> list[rd.Man]:
    backs = [rd.Man(f"d{i}", d, side + 6.0 * i, back=True, seen=seen) for i, d in enumerate(depths)]
    return [*backs, *(rd.Man(f"m{i}", 45.0, 5.0 * i) for i in range(6))]


def _read(reader: s.LineReader, t: float, gap: float, depths=(20.0, 21.0, 23.0, 26.0), seen=True) -> None:
    carrier = rd.Man("a", 32.0, 0.0)
    presser = rd.Man("p", 32.0 + gap, 0.0)
    reader.step(t, "a", "away", False, (32.0, 0.0), [*_defenders(depths, side=20.0, seen=seen), presser], [carrier], False)


def test_the_pressure_variable_is_the_one_of_the_engine() -> None:
    assert [s.pressure_share(g) for g in (1.0, 3.0, 6.0, 9.0, 15.0)] == [1.0, 1.0, 0.0, -1.0, -1.0]


def test_an_instant_gives_the_two_line_heights_and_the_pressure() -> None:
    reader = s.LineReader()
    _read(reader, 0.0, 6.0)
    cells = reader.result(34.0)["lignes"]
    for name in (s.CRAFT, s.LAST4, s.CRAFT_ALL):
        assert cells[f"{name}|30"][:4] == [1.0, 32.0, 22.0, pytest.approx(0.0)]
    assert f"{s.CRAFT_SETTLED}|30" not in cells


def test_an_estimated_defender_keeps_only_the_estimated_variant() -> None:
    reader = s.LineReader()
    _read(reader, 0.0, 6.0, seen=False)
    assert set(reader.result(34.0)["lignes"]) == {f"{s.CRAFT_ALL}|30"}


def test_a_settled_possession_starts_again_after_a_cut() -> None:
    reader = s.LineReader()
    for t in (0.0, 5.0):
        _read(reader, t, 6.0)
    assert reader.cells[f"{s.CRAFT_SETTLED}|30"][0] == 1
    reader.reset()
    _read(reader, 5.5, 6.0)
    assert reader.cells[f"{s.CRAFT_SETTLED}|30"][0] == 1


def test_a_settled_possession_starts_again_after_a_set_piece() -> None:
    reader = s.LineReader()
    _read(reader, 0.0, 6.0)
    carrier = rd.Man("a", 32.0, 0.0)
    reader.step(3.0, "a", "away", False, (32.0, 0.0), _defenders((20.0, 21.0, 23.0, 26.0)), [carrier], True)
    _read(reader, 6.0, 6.0)
    assert f"{s.CRAFT_SETTLED}|30" not in reader.cells


def _match(rng, height: float, follow: float, push: float, terms: bool, press: float = 0.0) -> dict:
    """Match fabriqué : ligne = height + follow x (ballon - 52,5) + push x pression + bruit."""
    reader = s.LineReader()
    for band in s.BANDS:
        for _ in range(60):
            b, x = band + 5.0 * rng.random(), rng.uniform(-1.0, 1.0)
            b2 = b + 2.0 * x if band <= b + 2.0 * x < band + 5.0 else b  # ballon et pression liés : la pente doit s'en défaire
            y = height + follow * (b2 - 52.5) + push * x + rng.gauss(0.0, 0.5)
            base = height + follow * (b2 - 52.5)
            reader._add(s.CRAFT, band, b2, y, x, (base, push * x, base + push * x - 1.0, base + push * x, y - 0.5) if terms else None)
    return {"lignes": dict(reader.cells)}


def test_the_slope_the_real_rule_and_the_parts_are_found_back() -> None:
    rng = random.Random(1)
    real = s.resample(s.table([_match(rng, 33.0, 0.6, 2.0, False) for _ in range(6)], s.CRAFT), 1, 50)
    engine = s.resample(s.table([_match(rng, 35.0, 0.5, 5.0, True) for _ in range(6)], s.CRAFT), 2, 50)
    slopes = s.pressure_slope(real, s.NEAR)
    assert slopes[0] == pytest.approx(2.0, abs=0.1)
    height, follow, worst = s.fit_line(real, s.slopes(real))
    assert (height[0], follow[0]) == (pytest.approx(33.0, abs=0.1), pytest.approx(0.6, abs=0.01)) and worst[0] < 0.3
    excess, parts = s.decompose(engine, real)
    assert np.allclose(parts.sum(axis=1), excess)
    # à 32,5 m du but : 35 - 0,5 x 20 = 25 contre 33 - 0,6 x 20 = 21 ; puis plafond - 1, place + 1, situation, joueurs + 0,5
    # pression tirée au même hasard des deux côtés : la part des situations est nulle
    assert parts[0][0] == pytest.approx(4.0, abs=0.2) and parts[0][2:] == pytest.approx([-1.0, 0.0, 1.0, -0.5, 0.5], abs=0.1)


def test_the_engine_against_itself_has_no_gap_and_no_situation_part() -> None:
    rng = random.Random(2)
    engine = s.resample(s.table([_match(rng, 35.0, 0.5, 5.0, True) for _ in range(4)], s.CRAFT), 1, 20)
    excess, parts = s.decompose(engine, engine)
    assert np.allclose(excess, 0.0) and np.allclose(parts[:, s.SITUATIONS], 0.0)
    assert np.allclose(parts[:, s.RULE].sum(axis=1), -parts[:, 4:].sum(axis=1))  # ses joueurs hors de leur place, rien d'autre


def test_a_carrier_pressed_more_often_is_a_situation_and_not_the_rule() -> None:
    def line(share: float) -> dict:
        reader = s.LineReader()
        for band in s.BANDS:
            for k in range(40):
                b, x = band + (k % 20) / 4.0, 1.0 if k < 40 * share else -1.0
                base = 35.0 + 0.5 * (b - 52.5)
                reader._add(s.CRAFT, band, b, base + 3.0 * x, x, (base, 3.0 * x, *(base + 3.0 * x,) * 3))
        return {"lignes": dict(reader.cells)}
    excess, parts = s.decompose(s.table([line(0.9)], s.CRAFT), s.table([line(0.5)], s.CRAFT))
    assert excess[0] == pytest.approx(2.4) and parts[0] == pytest.approx([0.0, 0.0, 0.0, 2.4, 0.0, 0.0, 0.0], abs=1e-6)


def test_the_blank_trial_lowers_the_line_near_goal_and_gives_the_engine_back() -> None:
    # Graine 2 depuis le format-court/01 (règle tenue loin du centre pour 6 graines sur 8, écart 0,26 à 0,38 m ; les graines 3 et
    # 5 ont une case à 0,84 et 0,68 m pour 0,6 admis) : la 2 a le plus de cases jamais plafonnées (4)
    before = s.bloc_module.BLOCK_SHIFT
    trial = s.play(2, 3.0, follow=0.7)
    assert s.bloc_module.BLOCK_SHIFT == before and trial["empreinte"] != s.play(2, 3.0)["empreinte"]
    cells = [{f: c[i] / c[0] for f, i in s.F.items()} for k, c in trial["lignes"].items() if k.startswith(f"{s.CRAFT_ALL}|") and c[0]]
    far = [c for c in cells if abs(c["b"] - 52.5) > 15.0]  # loin du centre, 0,63 et 0,7 diffèrent d'au moins 1 m
    # hauteur au centre, plus de 0 à 3,2 m selon la largeur du ballon, moyenne de la case (`format-court/1.13`)
    wide = [c["base"] - (s.bloc_module.LINE_HEIGHT_M + 0.7 * (c["b"] - 52.5)) for c in far]
    assert far and all(-0.6 <= w <= s.bloc_module.LINE_TOUCHLINE_M + 0.6 for w in wide)
    free = [c for c in cells if c["capped"] == 0.0]  # jamais plafonnée : la ligne du moteur est la règle essayée
    assert free and all(c["line"] == pytest.approx(c["base"] + c["press"], abs=1e-3) for c in free)
    assert all(c["line"] <= c["base"] + c["press"] + 1e-3 for c in cells)


def test_the_axis_is_reread_with_the_real_heights_of_the_line() -> None:
    engine = [{"axe": {k: v for b in s.NEAR for k, v in ((f"{b}|30", [80, 40]), (f"{b}|20", [20, 1]))}}]
    real = [{"axe": {k: v for b in s.NEAR for k, v in ((f"{b}|20", [50, 2]), (f"{b}|10", [50, 0]))}}]
    now, then, cover = s.axis_if_line_were_real(s.axis_table(engine), s.axis_table(real))
    assert (now[0], then[0], cover[0]) == (pytest.approx(0.41), pytest.approx(0.05), pytest.approx(0.5))


def test_the_wider_reading_changes_neither_the_match_nor_the_defensive_report() -> None:
    plain, wide = rd.play(0, 4.0), s.play(0, 4.0)
    assert plain["empreinte"] == wide["empreinte"] and plain["sommes"].items() <= wide["sommes"].items()
    assert any(key.startswith(s.CRAFT) for key in wide["lignes"])


def test_two_engines_are_compared_match_by_match() -> None:
    def rows(height: float) -> list[dict]:
        out = []
        for i in range(4):
            cells = _match(random.Random(i), height, 0.5, 2.0, True)["lignes"]  # même hasard : écart exact
            axis = {f"{b}|20": [10, 8 if height > 33 else 4] for b in s.NEAR}
            out.append({"match": i, "lignes": cells, "axe": axis, "sommes": {k: [height, 1] for k in s.COMPARED}})
        return out
    text = s.compare(rows(35.0), rows(32.0), {"skillcorner": rows(32.0)})
    assert "DESCENTE des défenseurs, ballon à 25-40 m : 3.00 m [3.00 ; 3.00]" in text
    assert "après / avant 0.50 [0.50 ; 0.50]" in text
    for label in ("moteur moins réel, 25-40 m", f"  {s.TERMS[0]}"):  # la pente du réel s'estime à quelques centimètres
        line = next(x for x in text.splitlines() if x.startswith(label))
        assert float(line.split(" : ")[1].split(" m")[0]) == pytest.approx(3.0, abs=0.05) and line.endswith("différence -3.00 m [-3.00 ; -3.00]"), line
    with pytest.raises(ValueError):
        s.compare(rows(35.0), rows(32.0)[1:], {"skillcorner": rows(32.0)})


def test_the_report_gives_the_excess_its_parts_and_the_capped_share() -> None:
    def rows(height: float) -> list[dict]:
        out = []
        for i in range(4):
            cells = _match(random.Random(i), height, 0.5, 2.0, True)["lignes"]
            for band in s.BANDS:
                for name in (s.LAST4, s.CRAFT_ALL, s.CRAFT_SETTLED):
                    cells[f"{name}|{band}"] = cells[f"{s.CRAFT}|{band}"]
                cell = cells[f"{s.CRAFT}|{band}"]
                cell[s.F["capped"]], cell[s.F["at_ball"]] = 0.6 * cell[0], 0.1 * cell[0]
                cell[s.F["still"]] = cell[s.F["line"]] - 1.5 * cell[0]
            out.append({"match": i, "lignes": cells, "axe": {f"{b}|20": [10, 8 if height > 33 else 4] for b in s.NEAR}})
        return out
    text = s.report(rows(36.0), {"skillcorner": rows(32.0), "metrica": rows(33.0)})
    for name in (s.CRAFT, s.LAST4, s.CRAFT_ALL, s.CRAFT_SETTLED):
        assert f"  {name} : 4.00 m [" in text
    assert "contre Metrica : 3.00 m" in text
    assert float(text.split(f"  {s.TERMS[0]} : ")[1].split(" m")[0]) == pytest.approx(4.0, abs=0.1)
    assert "ligne plafonnée, ballon à 25-40 m : 60% des instants, dont par le ballon 10%" in text and "1.50 m plus bas" in text
    assert "moteur 80.0% [80.0% ; 80.0%]" in text and "réel 40.0% [40.0% ; 40.0%]" in text
