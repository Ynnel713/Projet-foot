"""Sonde de la cible du marqueur (ticket v2-realisme/L198) : cas construits, valeurs calculées à la main."""

import json
import random

import numpy as np
import pytest

from scripts import sonde_derniere_ligne as dl
from scripts import sonde_marqueur as sm


def _man(i, depth, side, label="se replacer", mate=-1, role=0.0, back=1, seen=1):
    return [i, depth, side, back, seen, label, mate, role]


def _frame(men, attackers, t=0.0, sequence=0, ball=(35.0, 0.0)):
    return [t, sequence, 99, ball[0], ball[1], men, attackers]


LINE = [_man(1, 30.0, -12.0), _man(2, 26.0, -4.0, sm.MARK, 11, -5.0), _man(3, 30.0, 4.0), _man(4, 30.0, 12.0)]


def test_couple_en_largeur_et_ligne_sans_le_marqueur():
    (pair,) = sm.frame_pairs(_frame(LINE, [[11, 27.0, -3.0, 1]]), None)
    assert (pair[sm.ATT], pair[sm.LINE], pair[sm.DEF], pair[sm.SIDE]) == (27.0, 30.0, 26.0, 1.0)
    assert (pair[sm.MARKS], pair[sm.HOLDS]) == (1.0, 0.0)


def test_couple_choisi_en_largeur_et_non_par_la_distance():
    men = [_man(1, 30.0, -12.0), _man(2, 22.0, -3.0), _man(3, 30.0, 1.0), _man(4, 30.0, 12.0)]
    (pair,) = sm.frame_pairs(_frame(men, [[11, 30.0, -2.0, 1]]), None)
    assert pair[sm.DEF] == 22.0  # le plus proche en distance est à 3 m, à la profondeur 30


@pytest.mark.parametrize("side, width, found", [(8.4, 5.0, 1), (17.5, 5.0, 0), (17.5, 7.0, 1), (15.5, 3.0, 0)])
def test_largeur_du_couple(side, width, found):
    assert len(sm.frame_pairs(_frame(LINE, [[11, 28.0, side, 1]]), None, width)) == found


def test_couple_reciproque_attaquant_vu_et_proche_de_la_ligne():
    two = [[11, 27.0, -3.0, 1], [12, 27.0, -5.5, 1]]
    assert [p[sm.SIDE] for p in sm.frame_pairs(_frame(LINE, two), None)] == [1.0]
    assert sm.frame_pairs(_frame(LINE, [[11, 27.0, -3.0, 0]]), None) == []
    assert sm.frame_pairs(_frame(LINE, [[11, 19.9, -3.0, 1]]), None) == []


def test_quatre_defenseurs_de_metier_tous_vus():
    attackers = [[11, 27.0, -3.0, 1]]
    assert sm.frame_pairs(_frame(LINE[:3], attackers), None) == []
    assert sm.frame_pairs(_frame([*LINE[:3], _man(4, 30.0, 12.0, seen=0)], attackers), None) == []
    assert sm.frame_pairs(_frame([*LINE[:3], _man(4, 30.0, 12.0, back=0)], attackers), None) == []


def test_role_de_place_et_marqueur_d_un_autre():
    held = [_man(1, 30.0, -12.0), _man(2, 26.0, -4.0, sm.HOLD[0]), _man(3, 30.0, 4.0), _man(4, 30.0, 12.0)]
    other = [_man(1, 30.0, -12.0), _man(2, 26.0, -4.0, sm.MARK, 12), _man(3, 30.0, 4.0), _man(4, 30.0, 12.0)]
    a = [[11, 27.0, -3.0, 1]]
    assert [(p[sm.MARKS], p[sm.HOLDS]) for p in sm.frame_pairs(_frame(held, a), None)] == [(0.0, 1.0)]
    assert [(p[sm.MARKS], p[sm.HOLDS]) for p in sm.frame_pairs(_frame(other, a), None)] == [(0.0, 0.0)]


def test_ballon_gene_a_trois_metres():
    a = [[11, 27.0, -3.0, 1]]
    assert sm.frame_pairs(_frame(LINE, a, ball=(33.0, 4.0)), None)[0][sm.PRESSED] == 1.0
    assert sm.frame_pairs(_frame(LINE, a, ball=(33.1, 4.0)), None)[0][sm.PRESSED] == 0.0


def test_vitesse_vers_le_but_dans_la_meme_sequence():
    first, second = _frame(LINE, [[11, 29.0, -3.0, 1]]), _frame(LINE, [[11, 27.0, -3.0, 1]], t=0.5)
    pairs = sm.pairs_of({"images": [first, second]}, dl.MAIN)
    assert np.isnan(pairs[0, sm.SPEED]) and pairs[1, sm.SPEED] == pytest.approx(4.0)
    cut = _frame(LINE, [[11, 27.0, -3.0, 1]], t=0.5, sequence=1)
    assert np.isnan(sm.pairs_of({"images": [first, cut]}, dl.MAIN)[1, sm.SPEED])
    late = _frame(LINE, [[11, 27.0, -3.0, 1]], t=1.0)
    assert np.isnan(sm.pairs_of({"images": [first, late]}, dl.MAIN)[1, sm.SPEED])


def test_zone_du_ballon():
    far = _frame(LINE, [[11, 27.0, -3.0, 1]], ball=(45.0, 0.0))
    assert len(sm.pairs_of({"images": [far]}, dl.MAIN)) == 0 and len(sm.pairs_of({"images": [far]}, "40-70 m")) == 1


def _pairs(att, line, depth, pressed=0.0, marks=1.0):
    t = np.zeros((len(att), 10))
    t[:, sm.ATT], t[:, sm.LINE], t[:, sm.DEF], t[:, sm.PRESSED], t[:, sm.MARKS] = att, line, depth, pressed, marks
    t[:, sm.GOAL] = att
    return t


def test_cases():
    t = _pairs(np.array([22.0, 21.99, 30.0, 16.5, 16.6, 25.1]), np.array([30.0, 30.0, 30.0, 17.0, 17.0, 26.0]), 0.0)
    assert sm.cell_of(t).tolist() == [2, -1, -1, 18, 20, 22]
    t[0, sm.PRESSED] = 1.0
    assert sm.cell_of(t)[0] == 3


def test_profondeur_moyenne_a_cases_egales():
    """Deux cases de moyennes -1 et -5 m, poids 1 et 3 : -4 m, quel que soit le nombre de couples."""
    a, b = _pairs(np.full(20, 27.5), 28.0, 27.0), _pairs(np.full(40, 21.0), 28.0, 23.0)
    tables = [np.concatenate([a, b])] * 5
    target = np.zeros(sm.N_CELLS)
    target[sm.cell_of(a)[0]], target[sm.cell_of(b)[0]] = 1.0, 3.0
    weights = sm.cell_weights(tables, target)
    assert sm.mean_height(tables, weights, np.ones((1, 5)))[0] == pytest.approx(-4.0)


def test_poids_des_cases():
    many = _pairs(np.full(10, 28.5), np.full(10, 30.0), 28.0)
    n = sm.counts([many])[0]
    cell = int(np.argmax(n))
    target = np.zeros(sm.N_CELLS)
    target[cell] = 100.0
    assert sm.cell_weights([many] * 5, target)[cell] == pytest.approx(2.0)
    assert sm.cell_weights([many] * 4, target)[cell] == 0.0  # moins de cinq matchs
    assert sm.cell_weights([many[:5]] * 5, target)[cell] == 0.0  # moins de trente couples


def test_plafond_calcule_a_la_main():
    """Retard 30 - 26 = 4 ; marqueur aligné sur la médiane des autres (30) : 0 ; à sa place (31) : médiane 30, plus reculé 30."""
    now, gains, out, last = sm.ceiling([{"images": [_frame(LINE, [[11, 27.0, -3.0, 1]])]}], dl.MAIN, np.ones((1, 1)))
    assert now[0] == pytest.approx(4.0) and [g[0] for g in gains] == pytest.approx([4.0, 4.0, 4.0, 4.0, 4.0])
    assert [o[0] for o in out] == [1.0] * 5  # l'attaquant à 27 m, en jeu grâce au marqueur à 26 m, passerait hors-jeu
    assert last == {sm.MARK: 1.0}


def test_plafond_attaquant_devant_la_ligne():
    """La situation que la loi change est l'attaquant derrière la ligne : sinon, le marqueur n'est pas déplacé."""
    _, gains, _, _ = sm.ceiling([{"images": [_frame(LINE, [[11, 30.5, -3.0, 1]])]}], dl.MAIN, np.ones((1, 1)))
    assert [g[0] for g in gains] == pytest.approx([0.0, 4.0, 4.0, 4.0, 4.0])


def test_plafond_marqueur_devant_la_ligne():
    men = [_man(1, 28.0, -12.0), _man(2, 34.0, -4.0, sm.MARK, 11, 5.0), _man(3, 30.0, 4.0), _man(4, 32.0, 12.0)]
    now, gains, _, _ = sm.ceiling([{"images": [_frame(men, [[11, 35.0, -3.0, 1]])]}], dl.MAIN, np.ones((1, 1)))
    # tel quel : 31 - 28 ; aligné à 30 : 30 - 28 ; à sa place, 29 : 29,5 - 28
    assert now[0] == pytest.approx(3.0) and [g[0] for g in gains] == pytest.approx([0.0, 0.0, 0.0, 1.0, 1.5])


def test_reculer_un_marqueur_devant_la_ligne_ne_change_pas_le_plus_recule():
    """Le retard baisse par la médiane seule : l'attaquant à 29 m reste gardé en jeu par le défenseur à 28 m."""
    men = [_man(1, 28.0, -12.0), _man(2, 34.0, -4.0, sm.MARK, 11, 3.5), _man(3, 30.0, 4.0), _man(4, 32.0, 12.0)]
    _, gains, out, _ = sm.ceiling([{"images": [_frame(men, [[11, 35.0, -3.0, 1], [12, 29.0, 3.0, 1]])]}], dl.MAIN, np.ones((1, 1)))
    assert gains[3][0] > 0.0 and gains[4][0] > 0.0 and [o[0] for o in out] == [0.0] * 5


def test_attaquant_mis_hors_jeu():
    men = [[1, 20.0], [2, 25.0], [3, 26.0]]
    assert sm.put_offside(men, {1: 25.0}, [[11, 22.0]], 35.0)
    assert not sm.put_offside(men, {1: 25.0}, [[11, 19.0], [12, 25.0]], 35.0)  # déjà hors-jeu ; encore en jeu
    assert not sm.put_offside(men, {1: 25.0}, [[11, 22.0]], 21.0)  # derrière le ballon : en jeu de toute façon
    assert not sm.put_offside(men, {3: 20.0}, [[11, 22.0]], 35.0)


def test_suiveur_du_pressing_compte_a_part():
    """Attaquant à 27 m du but : le rôle vient du pressing, le marqueur n'est pas déplacé parmi les marqueurs côté but."""
    rows = [{"images": [_frame(LINE, [[11, 27.0, -3.0, 1]])]}]
    assert [g[0] for g in sm.ceiling(rows, dl.MAIN, np.ones((1, 1)), True)[1]] == [0.0] * 5
    near = [[m[0], m[1] - 3.0, *m[2:]] for m in LINE]
    rows = [{"images": [_frame(near, [[11, 24.0, -3.0, 1]])]}]
    assert [g[0] for g in sm.ceiling(rows, dl.MAIN, np.ones((1, 1)), True)[1]] == pytest.approx([4.0] * 5)


def _gain(mean, high):
    return np.array([mean, *np.linspace(2 * mean - high, high, 1001)])


@pytest.mark.parametrize("everyone, goal_side, rule", [
    ((0.9, 1.0), (0.85, 0.95), sm.OPEN), ((0.5, 0.6), (0.4, 0.5), sm.CLOSED), ((0.7, 0.9), (0.4, 0.5), sm.OWNER),
    ((0.9, 1.0), (0.5, 0.6), sm.OWNER)])
def test_regle_du_plafond(everyone, goal_side, rule):
    """Trois premiers cas seulement ; un seul suffit, y compris par sa borne haute."""
    low, other = _gain(0.1, 0.2), _gain(2.0, 2.1)
    assert sm.verdict([low, _gain(*everyone), low, other, other], [low, low, _gain(*goal_side), other, other]) == rule


@pytest.mark.parametrize("p, rule", [([0.9, 0.75, 1.0], "suit aussi"), ([0.3, 0.1, 0.5], "tient davantage"),
                                     ([0.7, 0.55, 0.85], "indécis"), ([0.2, -0.2, 0.6], "imprécis")])
def test_porteur(p, rule):
    values = np.array([p[0], *np.linspace(p[1], p[2], 1001)])
    assert rule in sm.bearer(values, values)


def test_ecart_lu_meme_sans_joueur_a_sa_place():
    """Sans repère « il tient », p n'est pas lu, mais l'écart réel - moteur l'est."""
    engine, there = ([{"images": _match(f, k + i, label, 11)} for i in range(6)] for f, k, label in ((1.0, 0, sm.MARK), (0.0, 50, "")))
    r = sm.followed(engine, there)
    assert r.covered == 0.0 and r.gap_covered > 0.9 and r.gap[0] == pytest.approx(4.0, abs=0.2)
    assert sm.UNDECIDED in sm.rule(r)


def test_lecture_du_reel_refusee_avant_le_point_1_bis(tmp_path):
    path = tmp_path / "m.json"
    path.write_text(json.dumps({"matchs": [{"match": i, "images": [*_match(1.0, i, sm.MARK, 11), _frame(LINE, [], ball=(50.0, 0.0))]}
                                           for i in range(6)]}), encoding="utf-8")
    with pytest.raises(SystemExit, match="refusée"):
        sm.main(["lire", str(path), "absent.json"])


def test_porteur_les_deux_lectures_doivent_s_accorder():
    follows, holds = np.linspace(0.8, 0.9, 1001), np.linspace(0.5, 0.6, 1001)
    assert "ne concluent pas pareil" in sm.bearer(follows, holds)


def test_distance_au_but_a_vol_d_oiseau():
    """Attaquant à 20 m de profondeur et 20 m de l'axe : 28 m du but, donc suiveur du pressing, comme dans `v2engine.defense`."""
    men = [_man(1, 23.0, -5.0), _man(2, 19.0, 19.0, sm.MARK, 11, -5.0), _man(3, 23.0, 5.0), _man(4, 23.0, 10.0)]
    frame = _frame(men, [[11, 20.0, 20.0, 1]])
    (pair,) = sm.frame_pairs(frame, None)
    assert pair[sm.GOAL] == pytest.approx(28.28, abs=0.01) and not sm.dangerous(np.array([pair]))[0]
    assert [g[0] for g in sm.ceiling([{"images": [frame]}], dl.MAIN, np.ones((1, 1)), True)[1]] == [0.0] * 5
    frame[6][0][2] = 14.9
    assert sm.dangerous(np.array(sm.frame_pairs(frame, None)))[0]


def test_part_des_couples_derriere_la_ligne():
    rows = [{"images": [_frame(LINE, [[11, 27.0, -3.0, 1]]), _frame(LINE, [[11, 30.5, -3.0, 1]], t=0.5)]}]
    assert sm.share_behind(rows, np.ones((1, 1)))[0] == pytest.approx(0.5)


def _match(follow, seed, label, mate):
    """Un défenseur sur deux couples ; profondeur = part de suivi x attaquant + le reste x ligne."""
    rng, frames = np.random.default_rng(seed), []
    for k in range(300):
        line, x = float(rng.uniform(20.0, 25.0)), float(rng.uniform(-8.0, 0.0))
        men = [_man(1, line, -12.0), _man(2, line + follow * x, -4.0, label, mate), _man(3, line, 4.0), _man(4, line, 12.0)]
        frames.append(_frame(men, [[11, line + x, -4.0, 1]], t=0.5 * k))
    return frames


@pytest.mark.parametrize("real, expected", [(0.0, 0.0), (0.5, 0.5), (1.0, 1.0)])
def test_part_reelle_etalonnee_sur_nos_deux_groupes(real, expected):
    engine = [{"match": i, "images": _match(1.0, i, sm.MARK, 11) + _match(0.0, 50 + i, sm.HOLD[0], -1)} for i in range(6)]
    there = [{"images": _match(real, 100 + i, "", -1)} for i in range(6)]
    r = sm.followed(engine, there)
    assert r.p[0] == pytest.approx(expected, abs=0.05) and np.sign(round(r.gap[0], 1)) == np.sign(0.5 - real)
    assert r.aligned_p[0] == pytest.approx(expected, abs=0.05)  # ici, « il tient » vaut bien 0 m
    assert r.height[0] == pytest.approx(-4.0 * real, abs=0.3)
    assert r.n > 1000 and r.covered > 0.9 and r.gap_covered > 0.9 and "imprécis" not in sm.rule(r)


def test_sonde_neutre_et_deterministe(tmp_path):
    """Même match qu'avec la sonde du `L54b2a`, deux exécutions égales, moteur remis en état."""
    kept = dl.LineProbe
    random.seed(1)
    first, second, plain = sm.play(3, 4.0), sm.play(3, 4.0), dl.play(3, 4.0)
    assert dl.LineProbe is kept
    assert first["empreinte"] == second["empreinte"] == plain["empreinte"]
    assert first["images"] == second["images"] and len(first["images"]) > 50
    assert first["partage"] == plain["partage"]
    json.dumps(first)
    marking = [m for f in first["images"] for m in f[5] if m[5] == sm.MARK]
    assert all(m[6] >= 0 for m in marking)
