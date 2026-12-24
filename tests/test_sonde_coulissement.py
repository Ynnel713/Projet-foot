"""Sondes du ticket v2-realisme/L54b2b : coulissement, largeur, demi-tours (instruments de mesure, moteur inchangé)."""

from __future__ import annotations

import math
import random

import numpy as np
import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import rapport_defensif as rd
from scripts import sonde_coulissement as sc
from scripts import sonde_derniere_ligne as dl
from scripts import suivi_lateral as sl
from v2engine import bloc as bloc_module
from v2engine import match

F = {name: i for i, name in enumerate(sl.FIELDS)}


# --- Coulissement -----------------------------------------------------------------------------------------------------


def _slide(ball, men, role="replacement", team="home"):
    """Une fenêtre de 5 s : le ballon et les joueurs glissent régulièrement ; `men` : clé -> (départ, arrivée, place, place)."""
    slides = sl.Slides()
    for i in range(11):
        x = i / 10.0
        go = lambda a, b: None if a is None else a + (b - a) * x  # noqa: E731
        slides.feed(0.5 * i, team, go(*ball), {k: (go(v[0], v[1]), True, go(v[2], v[3]), role) for k, v in men.items()})
    return slides


def test_fenetre_de_cinq_secondes_en_metres():
    slides = _slide((-10.0, 10.0), {"a": (-15.0, -9.0, -14.0, -6.0)})
    (key, cell), = slides.cells.items()
    assert key == "20 m et plus|faible|à sa place|se replace|faible"
    assert cell == pytest.approx([1.0, 20.0, 6.0, 8.0, -2.0, 10.0, 0.3])


@pytest.mark.parametrize("sign", [1.0, -1.0])
def test_glissement_en_miroir(sign):
    """Vers la droite ou vers la gauche, mêmes mètres et même côté."""
    slides = _slide((-6.0 * sign, 6.0 * sign), {"a": (5.0 * sign, 8.0 * sign, 9.0 * sign, 12.0 * sign)})
    (key, cell), = slides.cells.items()
    assert key == "12-20 m|fort|en retard|se replace|fort" and cell[F["joueur"]] == pytest.approx(3.0)


def test_cote_lu_au_depart_et_ancienne_definition():
    """Il part du côté opposé et finit du côté du ballon : faible au départ, fort à l'ancienne définition."""
    (key, _), = _slide((-10.0, 10.0), {"a": (-1.0, 3.0, -1.0, 3.0)}).cells.items()
    assert key.split("|")[1] == "faible" and key.split("|")[4] == "fort"


def test_suivi_egale_place_plus_rattrapage():
    cell = next(iter(_slide((0.0, 10.0), {"a": (1.0, 4.0, 6.0, 7.5)}).cells.values()))
    assert cell[F["joueur"]] == pytest.approx(cell[F["place"]] + cell[F["rattrapage"]])


def test_retard_signe():
    assert [sl.late(x) for x in (-2.1, -2.0, 0.0, 2.0, 2.1)] == ["en avance", "à sa place", "à sa place", "à sa place", "en retard"]


@pytest.mark.parametrize("moved, label", [(8.0, "8-12 m"), (11.9, "8-12 m"), (12.0, "12-20 m"), (20.0, "20 m et plus"), (44.0, "20 m et plus")])
def test_tranches_du_ballon(moved, label):
    assert sl.stratum(moved) == label


def test_pas_de_fenetre_sans_grand_deplacement_ni_apres_un_changement_d_equipe():
    assert not _slide((0.0, 7.9), {"a": (0.0, 1.0, 0.0, 1.0)}).cells
    slides = _slide((0.0, 4.0), {"a": (0.0, 1.0, 0.0, 1.0)})
    slides.feed(5.5, "away", 20.0, {"a": (0.0, True, 0.0, "replacement")})
    assert not slides.cells and len(slides.samples) == 1


def test_joueur_perdu_de_vue_ou_absent_ecarte():
    slides = sl.Slides()
    for i in range(11):
        men = {"vu": (0.0, True, None, None), "caché": (0.0, i != 10, None, None)}
        if i:
            men["entré"] = (0.0, True, None, None)
        slides.feed(0.5 * i, "home", 2.0 * i, men)
    assert sum(c[0] for c in slides.cells.values()) == 1.0


def test_roles_de_la_fenetre():
    slides = sl.Slides()
    for i in range(11):
        slides.feed(0.5 * i, "home", 2.0 * i, {"tient": (1.0, True, 1.0, "replacement"), "autre": (1.0, True, 1.0, "marquage"),
                                                "change": (1.0, True, 1.0, "marquage" if i == 5 else "replacement")})
    assert {k.split("|")[3]: v[0] for k, v in slides.cells.items()} == {sl.SAME: 1.0, sl.OTHER: 1.0, sl.CHANGED: 1.0}


def _row(i, cells):
    return {"match": i, "coulissement": cells}


def _cell(ball, man, place=0.0, n=50.0):
    return [n, ball, man, place, man - place, ball / 2.0, n * man / ball]


def test_contre_le_reel_au_poids_du_reel():
    """Même suivi dans chaque case, mais des mélanges différents : aucun écart ne doit rester."""
    engine = [_row(i, {"8-12 m|faible|à sa place|se replace|faible": _cell(900.0, 270.0), "20 m et plus|faible|en retard|rôle changé|fort": _cell(100.0, 10.0)}) for i in range(3)]
    real = [_row(i, {"8-12 m|faible|-|-|faible": _cell(100.0, 30.0), "20 m et plus|faible|-|-|faible": _cell(900.0, 90.0)}) for i in range(3)]
    out = sc.against_real(engine, real, ("faible",))
    assert out["moteur"][0] == pytest.approx(0.12) and out["réel"][0] == pytest.approx(0.12) and out["couverture"] == 1.0


def test_contre_le_reel_sans_couverture():
    engine = [_row(0, {"8-12 m|faible|à sa place|se replace|faible": _cell(900.0, 270.0)})]
    real = [_row(0, {"8-12 m|faible|-|-|faible": _cell(100.0, 30.0, n=40.0), "20 m et plus|faible|-|-|faible": _cell(900.0, 90.0, n=60.0)})]
    assert sc.against_real(engine, real, ("faible",)) is None


def test_entre_moteurs_partage_exact_et_series_appariees():
    before = [_row(i, {"8-12 m|faible|en retard|se replace|faible": _cell(500.0, 200.0, 220.0)}) for i in range(4)]
    after = [_row(i, {"8-12 m|faible|en retard|se replace|faible": _cell(500.0, 150.0, 210.0)}) for i in range(4)]
    out = sc.between(before, after)
    assert out["égal"][0, sc.MAN] == pytest.approx(-0.10)
    assert out["égal"][0, sc.PLACE] == pytest.approx(-0.02) and out["égal"][0, sc.CAUGHT] == pytest.approx(-0.08)
    assert sc.catching(out) == "retard vers la place"
    with pytest.raises(ValueError):
        sc.between(before, after[1:])


@pytest.mark.parametrize("value, spread, raw, expected", [
    (0.001, 0.01, -0.02, "écart de composition"), (-0.015, 0.02, -0.02, "ambigu"),
    (-0.015, 0.001, -0.02, "retard vers la place"), (-0.005, 0.001, -0.02, "ambigu"),
    (0.015, 0.001, -0.02, "ambigu"), (0.015, 0.001, 0.02, "ambigu")])
def test_issues_du_rattrapage(value, spread, raw, expected):
    draws = np.zeros((101, len(sl.FIELDS)))
    draws[1:, sc.CAUGHT] = value + np.linspace(-spread, spread, 100)
    draws[0, sc.CAUGHT] = value
    out = {"égal": draws, "brut": np.full((101, len(sl.FIELDS)), raw), "couverture": 1.0}
    assert sc.catching(out) == expected
    assert sc.catching({**out, "couverture": 0.4}) == rd.NO_READING


@pytest.mark.parametrize("n, read", [(14.0, False), (15.0, True)])
def test_seuil_de_trente_cas(n, read):
    """Deux matchs réels : 28 cas écartés, 30 gardés."""
    engine = [_row(i, {"8-12 m|faible|à sa place|se replace|faible": _cell(900.0, 270.0)}) for i in range(2)]
    real = [_row(i, {"8-12 m|faible|-|-|faible": _cell(100.0, 30.0, n=n)}) for i in range(2)]
    assert (sc.against_real(engine, real, ("faible",)) is not None) == read


def test_ligne_six_au_cote_d_arrivee():
    six = sl.LineSix()
    for i in range(11):
        six.feed(0.5 * i, "home", -10.0 + 2.0 * i, {"a": (-1.0 + 0.4 * i, True, None, None), "b": (-5.0, True, None, None)})
    out = six.result()
    assert out == {"fort": [1.0, 0.2], "faible": [1.0, 0.0]}
    rows = [{"ligne 6": out}, {"ligne 6": {"faible": [2.0, 0.8]}}]
    assert sc.line_six(rows) == pytest.approx(0.25) and sc.line_six(rows, ("faible",)) == pytest.approx(0.8 / 3.0)


def test_mi_temps_interpole_meme_au_pas_d_une_seconde():
    """Relevé toutes les secondes (Metrica) : le ballon à 2,5 s se lit entre 2 et 3 s."""
    slides = sl.Slides()
    for i in range(6):
        slides.feed(float(i), "home", 2.0 * i, {"a": (0.0, True, None, None)})
    assert next(iter(slides.cells.values()))[F["ballon à mi-temps"]] == pytest.approx(5.0)


LESS, MORE, SAME = "ÉCART SIGNALÉ, moins que le réel", "ÉCART SIGNALÉ, plus que le réel", "ordre de grandeur"


@pytest.mark.parametrize("seen, everyone, control, expected", [
    ((LESS, (-0.3,)), (LESS, (-0.25,)), -0.1, LESS), ((LESS, (-0.3,)), (LESS, (-0.25,)), 0.1, sc.SPLIT),
    ((LESS, (-0.3,)), (SAME, (-0.05,)), -0.1, sc.SPLIT), ((SAME, (-0.05,)), (SAME, (0.05,)), 0.4, SAME), ((MORE, (0.3,)), (MORE, (0.3,)), 0.2, MORE)])
def test_lectures_reelles_d_accord(seen, everyone, control, expected):
    assert sc.decided(seen, everyone, control) == expected


@pytest.mark.parametrize("ratio, spread, expected", [
    (1.0, 0.1, "ordre de grandeur"), (0.7, 0.05, "ÉCART SIGNALÉ, moins que le réel"), (1.4, 0.1, "ÉCART SIGNALÉ, plus que le réel"), (1.2, 0.1, "non tranché")])
def test_trois_issues(ratio, spread, expected):
    engine = np.concatenate([[ratio], ratio + np.linspace(-spread, spread, 200)])
    assert sc.verdict(engine, np.ones(201))[0] == expected


# --- Demi-tours -------------------------------------------------------------------------------------------------------


def _walk(points, step=0.1):
    turns, found = sl.Turns(step), []
    for i, p in enumerate(points):
        done = turns.feed(round(i * step, 3), p)
        if done:
            found.append(done)
    last = turns.reset()
    return found + ([last] if last else [])


def _back_and_forth(speed, legs, seconds, step=0.1):
    x, out, way = 0.0, [(0.0, 0.0)], 1.0
    for _ in range(legs):
        for _ in range(round(seconds / step)):
            x += way * speed * step
            out.append((x, 0.0))
        way = -way
    return out


def test_un_demi_tour_un_seul_cas_date_au_retournement():
    (t, angle), = _walk(_back_and_forth(3.0, 2, 3.0))
    assert t == pytest.approx(3.0, abs=0.11) and angle == pytest.approx(180.0)


def test_deux_demi_tours_eloignes_font_deux_cas():
    assert len(_walk(_back_and_forth(3.0, 3, 3.0))) == 2


def test_ligne_droite_virage_doux_et_pas_trop_court():
    assert not _walk([(0.4 * i, 0.0) for i in range(60)])
    assert not _walk([(20.0 * math.cos(i / 50.0), 20.0 * math.sin(i / 50.0)) for i in range(100)])
    assert not _walk(_back_and_forth(0.9, 2, 3.0))  # moins d'un mètre par seconde


@pytest.mark.parametrize("degrees, found", [(80.0, 0), (100.0, 1)])
def test_seuil_de_quatre_vingt_dix_degres(degrees, found):
    a = math.radians(degrees)
    assert len(_walk([(0.3 * i, 0.0) for i in range(31)] + [(9.0 + 0.3 * i * math.cos(a), 0.3 * i * math.sin(a)) for i in range(1, 31)])) == found


def test_perdu_de_vue_aucun_demi_tour_a_travers_la_coupure():
    tracker = sl.Tracker(0.1)
    points = _back_and_forth(3.0, 2, 3.0)
    for i, p in enumerate(points):
        if i == 31:
            tracker.lose("a")
        tracker.feed(0.1 * i, "a", p, "défend|10-25 m")
    assert not any(k.endswith("demi-tours") for k in tracker.result())


@pytest.mark.parametrize("smooth", [False, True])
def test_etiquette_connue_apres_coup(smooth):
    """La marque arrive une seconde après l'instant qu'elle date : le demi-tour la porte, le temps suivi aussi."""
    tracker = sl.Tracker(0.1, smooth)
    for i, p in enumerate(_back_and_forth(3.0, 2, 4.0)):
        t = 0.1 * i
        if i == 45:
            tracker.mark("a", sl.PLACE, 3.5)
        tracker.feed(t, "a", p, "défend|10-25 m" if t < 6.0 else "attaque|10-25 m")
    out = tracker.result()
    assert {k: v for k, v in out.items() if k.endswith("demi-tours")} == {"défend|10-25 m|rôle tenu|place retournée|demi-tours": 1.0}
    assert out["défend|10-25 m|rôle tenu|place retournée|temps"] == pytest.approx(1.0, abs=0.11)
    total = sum(v for k, v in out.items() if k.endswith("temps"))
    assert total == pytest.approx((81 - 20 - (4 if smooth else 0)) * 0.1, abs=0.01)


def test_marque_d_apres_ou_trop_ancienne_ignoree():
    tracker = sl.Tracker(0.1)
    tracker.sides["a"] = sl.deque([(5.0, "défend|10-25 m")])
    for t, expected in ((3.9, "rôle tenu"), (4.0, "rôle neuf"), (5.0, "rôle neuf"), (5.1, "rôle tenu")):
        tracker.marks = {("a", sl.ROLE): sl.deque([t])}
        assert tracker.label("a", 5.0).split("|")[2] == expected


@pytest.mark.parametrize("step, width", [(0.1, 5), (0.2, 3)])
def test_largeur_du_lissage(step, width):
    assert sl.Tracker(step, True).width == width and sl.Tracker(step).width == 1


def _turns(i, cells):
    return {"match": i, "demi-tours": {sl.RAW: cells, sl.SMOOTH: cells}}


def test_cadence_au_temps_du_reel():
    a, b = "défend|10-25 m|rôle tenu|place régulière", "attaque|plus de 25 m|rôle tenu|place régulière"
    rest = {f"{camp}|{label}|rôle tenu|place régulière|{what}": 1e-9 for camp, label in sc.CLASSES for what in ("temps", "demi-tours")}
    engine = [_turns(i, {**rest, f"{a}|temps": 900.0, f"{a}|demi-tours": 90.0, f"{b}|temps": 100.0, f"{b}|demi-tours": 1.0}) for i in range(3)]
    real = [_turns(i, {**rest, f"{a}|temps": 100.0, f"{a}|demi-tours": 10.0, f"{b}|temps": 900.0, f"{b}|demi-tours": 9.0}) for i in range(3)]
    e, r = sc.turn_rates(engine, real, sl.SMOOTH)
    assert e[0] == pytest.approx(0.1 * 540.0 + 0.9 * 54.0) and r[0] == pytest.approx(e[0])


def _flags(new, back):
    return f"{'rôle neuf' if new else 'rôle tenu'}|{'place retournée' if back else 'place régulière'}"


def _chance_rows(cells):
    """`cells` : (camp|distance, rôle neuf, place retournée) -> (secondes, demi-tours) ; le reste à presque rien."""
    out = {f"{camp}|{label}|{_flags(0, 0)}|temps": 1e-9 for camp, label in sc.CLASSES}
    for (place, new, back), (seconds, turns) in cells.items():
        out |= {f"{place}|{_flags(new, back)}|temps": seconds, f"{place}|{_flags(new, back)}|demi-tours": turns}
    return [_turns(i, out) for i in range(3)]


A, B = "défend|10-25 m", "attaque|plus de 25 m"


def test_en_plus_du_hasard():
    """0,1 par seconde sans événement, 0,3 après : 20 demi-tours de trop en 100 s sur 1 000."""
    rows = _chance_rows({(A, 0, 0): (900.0, 90.0), (A, 1, 0): (100.0, 30.0)})
    turns, share = sc.chance(rows, sl.RAW)["rôle changé"]
    assert (turns[0], share[0]) == pytest.approx((0.25, 0.1))
    for equal in (True, False):
        extra = sc.beyond_chance(rows, rows, sl.RAW, equal)
        assert extra["rôle changé"][0] == pytest.approx(108.0) and extra["place retournée"][0] == 0.0


def test_en_plus_du_hasard_au_temps_du_reel():
    """L'événement ne compte que dans une case ; le réel y passe 10 % du temps, le moteur 50 %."""
    engine = _chance_rows({(A, 0, 0): (400.0, 40.0), (A, 1, 0): (100.0, 30.0), (B, 0, 0): (400.0, 40.0), (B, 1, 0): (100.0, 10.0)})
    real = _chance_rows({(A, 0, 0): (100.0, 1.0), (B, 0, 0): (900.0, 9.0)})
    assert sc.beyond_chance(engine, real, sl.RAW)["rôle changé"][0] == pytest.approx(0.1 * 20.0 / 500.0 * 5400.0)


def test_autre_evenement_tenu_egal():
    """La place retournée ne fait que coïncider avec le rôle changé : son effet propre est nul."""
    rows = _chance_rows({(A, 0, 0): (800.0, 80.0), (A, 0, 1): (50.0, 5.0), (A, 1, 0): (20.0, 6.0), (A, 1, 1): (130.0, 39.0)})
    assert sc.beyond_chance(rows, rows, sl.RAW, False)["place retournée"][0] > 50.0
    own = sc.beyond_chance(rows, rows, sl.RAW, True)
    assert own["place retournée"][0] == pytest.approx(0.0, abs=1e-6) and own["rôle changé"][0] == pytest.approx(30.0 * 5.4)


@pytest.mark.parametrize("first, second, spread, expected", [
    (0.5, 0.3, 0.05, "CAUSE NOMMÉE : a"), (0.5, 0.49, 0.05, "AUCUNE CAUSE NOMMÉE : a"), (0.35, 0.1, 0.05, "AUCUNE CAUSE NOMMÉE : a")])
def test_regle_de_la_cause_des_demi_tours(first, second, spread, expected):
    noise = np.concatenate([[0.0], np.linspace(-spread, spread, 200)])
    assert sc.turning_cause(np.ones(201), {"b": second - noise, "a": first + noise})[0] == expected


# --- Largeur ----------------------------------------------------------------------------------------------------------


def _men(sides, back=True, seen=True):
    return [rd.Man(f"d{i}", 30.0, s, back, seen) for i, s in enumerate(sides)]


def _split(shape, way):
    """Termes en largeur : place `shape * position`, le reste « en route » pour un joueur qui se replace."""
    def split(team, names):
        zeros = [0.0] * (len(dl.TERMS) - 2)
        return {n: ([0.0] * len(dl.TERMS), [shape[n], *zeros, way[n]], "se replacer", "stable") for n in names}
    return split


def test_largeurs_par_place_du_ballon_et_situation():
    reader = sc.WidthReader()
    men = _men([-12.0, -4.0, 5.0, 13.0]) + [rd.Man(f"m{i}", 45.0, s) for i, s in enumerate((-20.0, -10.0, 0.0, 10.0, 18.0, 2.0))]
    reader._instant((30.0, 4.0), men, [])
    reader.settled = True
    reader._instant((30.0, -25.0), men, [])
    assert reader.cells["largeur des défenseurs|25-40 m, axe, toutes situations|quatre|total"] == 25.0
    assert reader.cells["largeur de l'équipe|25-40 m, couloir, défense placée|toutes|total"] == 38.0
    assert "largeur de l'équipe|25-40 m, axe, défense placée|toutes|n" not in reader.cells
    assert reader.cells["largeur de l'équipe|25-40 m, couloir, toutes situations|détectés|n"] == 1.0


def test_positions_estimees_hors_de_la_lecture_detectes():
    reader = sc.WidthReader()
    reader._instant((30.0, 0.0), _men([-12.0, -4.0, 5.0, 13.0], seen=False) + [rd.Man(f"m{i}", 45.0, 0.0) for i in range(6)], [])
    assert not any("détectés" in k or k.startswith(sc.BACK) for k in reader.cells)
    assert reader.cells["largeur de l'équipe|25-40 m, axe, toutes situations|toutes|n"] == 1.0


@pytest.mark.parametrize("side, label", [(10.0, sc.AXIS), (-10.1, sc.HALF), (20.16, sc.HALF), (-20.2, sc.WIDE)])
def test_place_du_ballon(side, label):
    assert sc.lane(side) == label


def _width_row(axis, wide, shape=None):
    cells = {}
    for name, value, place in ((sc.AXIS, axis, shape and shape[0]), (sc.WIDE, wide, shape and shape[1])):
        base = f"{sc.TEAM}|{sc.where('25-40 m', name, sc.PLACED)}|toutes|"
        cells |= {f"{base}n": 100.0, f"{base}total": 100.0 * value}
        if shape:
            cells |= {f"{base}{dl.SHAPE}": 100.0 * place, f"{base}{dl.WAY} : se replacer": 100.0 * (value - place)}
    return {"partage": cells}


ARGS = (sc.TEAM, "25-40 m", sc.PLACED, ("toutes",))


@pytest.mark.parametrize("ours, actual, expected", [
    ((34.0, 32.0), (32.0, 36.0), "DÉFAUT RETENU"), ((34.0, 37.0), (32.0, 36.0), "close : elle s'étire aussi"),
    ((34.0, 35.0), (32.0, 36.0), "ni défaut ni clôture : propriétaire"), ((38.0, 37.0), (32.0, 36.0), "ni défaut ni clôture : propriétaire"),
    ((34.0, 32.0), (36.0, 35.0), "ni défaut ni clôture : propriétaire"),
    ((34.0, 37.0), (36.0, 35.0), "ni défaut ni clôture : propriétaire")])
def test_regle_du_sens_de_la_largeur(ours, actual, expected):
    engine, real = ([_width_row(*w)] * 3 for w in (ours, actual))
    assert sc.stretching(sc.stretch(engine, *ARGS, 1), sc.stretch(real, *ARGS, 2)) == expected


def test_largeur_sans_assez_d_instants():
    assert sc.stretching(None, None) == rd.NO_READING


def test_partage_de_la_variation_exact():
    """Nous : 34 -> 32 (place 38 -> 31) ; réel : 32 -> 36. Tassement en trop 6 m = place 11 - rattrapage 5."""
    excess, names, parts = sc.stretch_parts([_width_row(34.0, 32.0, (38.0, 31.0))] * 3, [_width_row(32.0, 36.0)] * 3, *ARGS)
    assert excess[0] == pytest.approx(6.0) and parts.sum(axis=1) == pytest.approx(excess)
    assert dict(zip(names, parts[0])) == pytest.approx({f"{dl.SHAPE}, moins le réel": 11.0, f"{dl.WAY} : se replacer": -5.0})
    assert "CAUSE NOMMÉE : place dans la forme" in dl.named(excess, names, parts)


def test_largeur_somme_exacte_des_termes():
    sides = {"d0": -12.0, "d1": -4.0, "d2": 5.0, "d3": 13.0}
    shape = {k: 1.2 * v for k, v in sides.items()}
    reader = sc.WidthReader(_split(shape, {k: sides[k] - shape[k] for k in sides}))
    reader.team = "home"
    reader._instant((30.0, 0.0), _men(sides.values()), [])
    base = "largeur des défenseurs|25-40 m, axe, toutes situations|quatre|"
    assert reader.cells[f"{base}{dl.SHAPE}"] == pytest.approx(30.0) and reader.cells[f"{base}{dl.WAY} : se replacer"] == pytest.approx(-5.0)


# --- Observateur du moteur ---


class _Bloc:
    def reference(self, p, ball, situation, now_s):
        return p.position


def _observe(phases, bloc=None):
    """`phases` : (secondes, porteur, arrêt). « a » (domicile) et « b » (extérieur) font un aller-retour de 1 s sur 1 s, à 3 m/s."""
    from types import SimpleNamespace as NS
    probe, t = sl.Observer(0.1), 0.0
    probe.bloc = bloc
    for seconds, holder, stop in phases:
        for _ in range(round(seconds * 10)):
            x = 3.0 * abs(t % 4.0 - 2.0)
            men = [NS(name=n, team=team, poste="MC", position=NS(x=20.0 + x, y=y)) for n, team, y in (("a", "home", 30.0), ("b", "away", 40.0))]
            men.append(NS(name="g", team="home", poste="GK", position=NS(x=2.0 + x, y=34.0)))
            ball = NS(holder=holder, restart="touche" if stop else None, set_piece=None, position=NS(x=50.0, y=10.0 + 2.0 * t))
            probe(round(t, 1), men, ball, None)
            t = round(t + 0.1, 1)
    return probe


def _seconds(probe, camp):
    return sum(v for k, v in probe.turns()[sl.RAW].items() if k.startswith(camp) and k.endswith("temps"))


def _count(probe, camp):
    return sum(v for k, v in probe.turns()[sl.RAW].items() if k.startswith(camp) and k.endswith("demi-tours"))


def test_camp_lu_sur_l_equipe_au_ballon():
    """Dix secondes, deux joueurs de champ (gardien exclu) : autant de temps et de demi-tours dans chaque camp."""
    probe = _observe([(10.0, "a", False)])
    assert _seconds(probe, "attaque") == _seconds(probe, "défend") == pytest.approx(8.0, abs=0.11)
    assert _count(probe, "attaque") == _count(probe, "défend") == 4.0


def test_rien_n_est_releve_pendant_un_arret():
    """Un arrêt de 10 s ne compte ni temps ni demi-tour, et coupe la seconde avant et la seconde après."""
    probe = _observe([(3.0, "a", False), (10.0, "a", True), (3.0, "a", False)])
    assert _seconds(probe, "attaque") == pytest.approx(2.0, abs=0.21)


def test_rien_n_est_releve_sans_equipe_au_ballon():
    """Ballon remis en jeu sans porteur : aucun camp, donc rien, au lieu de vingt joueurs « en attaque »."""
    probe = _observe([(3.0, "a", True), (10.0, None, False)])
    assert not probe.turns()[sl.RAW]
    probe = _observe([(3.0, "a", True), (4.0, None, False), (5.0, "b", False)])
    assert _seconds(probe, "attaque") == _seconds(probe, "défend") == pytest.approx(3.0, abs=0.11)


def test_ballon_libre_garde_la_derniere_equipe():
    probe = _observe([(3.0, "b", False), (7.0, None, False)])
    assert _seconds(probe, "attaque") == _seconds(probe, "défend") == pytest.approx(8.0, abs=0.11)


def test_coulissement_coupe_par_un_arret():
    """Fenêtres de 5 s : dix secondes d'un trait en donnent, deux fois quatre secondes séparées par un arrêt n'en donnent pas ;
    la ligne 6 de la porte, elle, traverse l'arrêt."""
    assert _observe([(10.0, "a", False)], _Bloc()).slides.cells
    cut = _observe([(4.0, "a", False), (2.0, None, True), (4.0, "a", False)], _Bloc())
    assert not cut.slides.cells and cut.six.cells


# --- Suivi réel et moteur ---------------------------------------------------------------------------------------------


def _player(key, team, x, y, detected=True):
    return sc.sr.Player(key, team, x, y, detected)


def test_reel_repere_fixe_quand_le_ballon_change_d_equipe():
    """Un joueur qui court droit ne fait aucun demi-tour quand son équipe perd le ballon."""
    lateral = sc.RealLateral(0.1)
    for i in range(60):
        lateral.feed(0.1 * i, "home" if i < 30 else "away", (50.0, 34.0), [_player("a", "home", 20.0 + 0.5 * i, 30.0)], 34.0)
    out = lateral.result()["demi-tours"][sl.RAW]
    assert not any(k.endswith("demi-tours") for k in out) and {k.split("|")[0] for k in out} == {"attaque", "défend"}


def test_reel_coupure_du_suivi():
    lateral = sc.RealLateral(0.1)
    for i, p in enumerate(_back_and_forth(3.0, 2, 3.0)):
        lateral.feed(0.1 * i + (5.0 if i > 30 else 0.0), "home", (50.0, 34.0), [_player("a", "home", 20.0 + p[0], 30.0)], 34.0)
    assert not any(k.endswith("demi-tours") for k in lateral.result()["demi-tours"][sl.RAW])


def test_reel_coulissement_avec_et_sans_positions_estimees():
    lateral = sc.RealLateral(0.5)
    for i in range(11):
        lateral.feed(0.5 * i, "home", (50.0, 24.0 + 2.0 * i), [_player("vu", "away", 20.0, 30.0 + 0.5 * i), _player("estimé", "away", 20.0, 40.0, False)], 34.0)
    out = lateral.result()
    assert sum(c[0] for c in out["coulissement"].values()) == 1.0 and sum(c[0] for c in out["coulissement, tous"].values()) == 2.0


def test_reel_joueur_hors_image_perdu_de_vue():
    lateral = sc.RealLateral(0.1)
    for i, p in enumerate(_back_and_forth(3.0, 2, 3.0)):
        lateral.feed(0.1 * i, "home", (50.0, 34.0), [_player("a", "away", 20.0 + p[0], 30.0, i != 30)], 34.0)
    assert not any(k.endswith("demi-tours") for k in lateral.result()["demi-tours"][sl.RAW])


@pytest.fixture(scope="module")
def played():
    return sc.play(3, 8.0)


def test_sonde_sans_effet_sur_le_match(played):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(sl.AUDIT_SEED + 3)
    trace = match.simulate_match(clubs[6 % len(clubs)], clubs[7 % len(clubs)], duration_minutes=8.0)
    assert played["empreinte"] == sl.fingerprint(trace) and played["contrôle"][0] > 0 and played["contrôle"][1] <= 1e-6


def test_la_sonde_autonome_lit_la_meme_chose(played):
    alone = sl.play(3, 8.0)
    assert alone["empreinte"] == played["empreinte"]
    assert alone["coulissement"] == played["coulissement"] and alone["ligne 6"] == played["ligne 6"] and alone["demi-tours"] == played["demi-tours"]


def test_partage_de_la_largeur_exact_au_moteur(played):
    cells = played["partage"]
    bases = {k.rsplit("|", 1)[0] for k in cells if k.startswith("largeur")}
    assert bases
    for base in bases:
        parts = sum(v for k, v in cells.items() if k.startswith(f"{base}|") and k.rsplit("|", 1)[1] not in ("n", "total"))
        assert parts == pytest.approx(cells[f"{base}|total"], abs=0.02)


def test_moteur_remis_en_place(played):
    assert match.think.__module__ == "v2engine.cerveau" and match.avoid_teammates.__name__ == "avoid_teammates"
    assert bloc_module.Bloc.update.__qualname__ == "Bloc.update"


@pytest.mark.parametrize("seed, minutes", [(3, 8.0), (4, 15.0)])
def test_ligne_six_identique_a_la_sonde_de_la_porte(seed, minutes):
    """Mêmes fenêtres que `scripts.sonde_suivi_place`, arrêts de jeu compris ; deux buts à la graine 4."""
    from scripts import sonde_suivi_place
    rows = sonde_suivi_place.play(seed, minutes)["coulissement"]["5"]
    six = sl.play(seed, minutes)["ligne 6"]
    assert sum(c[0] for c in six.values()) == len(rows) and six["faible"][0] == sum(r[4] for r in rows)
    assert six["faible"][1] == pytest.approx(sum(r[1] for r in rows if r[4]), abs=0.6) and sc.line_six([{"ligne 6": six}]) == pytest.approx(
        sum(r[1] for r in rows) / len(rows), abs=6e-4)
