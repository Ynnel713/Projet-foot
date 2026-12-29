"""Sonde des raisons d'un défenseur reculé (ticket v2-realisme/L202) : cas construits, valeurs calculées à la main."""

import itertools
import json
import random

import numpy as np
import pytest

from scripts import sonde_raisons as so
from scripts.rapport_defensif import Man

D, N, W = so.VERSIONS
FAR = (38.0, 30.0)  # ballon loin de tous, plus haut que la ligne


def _line(depth=26.0):
    """Ligne à 30 m, le défenseur « b » à `depth` ; médiane des autres : 30 m."""
    return [Man("a", 30.0, -12.0, True), Man("b", depth, -4.0, True), Man("c", 30.0, 4.0, True), Man("d", 30.0, 12.0, True)]


def _bits(version, men=None, attackers=(), ball=FAR, past=None, since=None, who="b"):
    return so.reasons(men or _line(), list(attackers), ball, past, since, version)[0][who]


def _has(name, bits):
    return bool(bits & so.BIT[name])


@pytest.mark.parametrize("version", [N, W])
def test_personne_autour_aucune_raison(version):
    assert _bits(version) == 0
    assert so.state(0) == 0


@pytest.mark.parametrize("version", [N, W])
def test_ballon_a_hauteur_de_la_ligne(version):
    assert _has(so.BALL, _bits(version, ball=(30.0, 30.0)))
    assert not _has(so.BALL, _bits(version, ball=(30.1, 30.0)))


@pytest.mark.parametrize("metres, narrow, wide", [(3.0, True, True), (3.1, False, True), (5.0, False, True), (5.1, False, False)])
def test_il_tient_le_porteur(metres, narrow, wide):
    ball = (26.0 + metres, -4.0)
    assert _has(so.HOLDER, _bits(N, ball=ball)) is narrow
    assert _has(so.HOLDER, _bits(W, ball=ball)) is wide


@pytest.mark.parametrize("speed, narrow, wide", [(4.2, True, True), (4.1, False, True), (2.0, False, True), (1.9, False, False)])
def test_course_a_suivre_selon_la_vitesse(speed, narrow, wide):
    runner = Man("x", 31.0, -3.0)
    for version, expected in ((N, narrow), (W, wide)):
        bits, running = so.reasons(_line(), [runner], FAR, {"x": 31.0 + speed}, None, version)
        assert _has(so.RUN, bits["b"]) is expected
        assert running == (["x"] if expected else [])


def test_course_qui_n_atteint_pas_la_ligne_en_une_seconde():
    runner = Man("x", 34.75, -3.0)
    assert not _has(so.RUN, _bits(N, attackers=[runner], past={"x": 39.25}))
    assert _has(so.RUN, _bits(N, attackers=[Man("x", 34.5, -3.0)], past={"x": 39.0}))


def test_version_qui_decide_l_etroite_plus_l_attaquant_derriere_la_ligne():
    for x in (Man("x", 29.0, -3.0), Man("x", 29.9, -3.0)):
        assert _has(so.STANDING, _bits(D, attackers=[x], past={"x": x.depth + 3.0}))  # quelle que soit sa vitesse
    assert so.state(_bits(D, attackers=[Man("x", 29.0, -3.0)])) == 1
    assert _bits(D, attackers=[Man("x", 31.0, -3.0)], past={"x": 35.0}) == 0  # à 4 m/s, sous la borne étroite
    for since, ball in ((5.0, FAR), (5.1, FAR), (None, (29.0, -4.0)), (None, (30.1, -4.0))):
        assert _bits(D, since=since, ball=ball) == _bits(N, since=since, ball=ball)


def test_attaquant_arrete_derriere_la_ligne_ne_compte_pas_en_etroite():
    still = Man("x", 29.0, -3.0)
    assert _bits(N, attackers=[still], past={"x": 29.0}) == 0
    assert _has(so.STANDING, _bits(W, attackers=[still], past={"x": 29.0}))
    assert _bits(W, attackers=[Man("x", 30.0, -3.0)], past={"x": 30.0}) == 0


def test_sans_historique_la_classe_est_inconnue():
    near = Man("x", 31.0, -3.0)
    for version in (N, W):
        assert so.state(_bits(version, attackers=[near])) == -1
    assert so.state(_bits(W, attackers=[Man("x", 29.0, -3.0)])) == 1
    assert so.state(_bits(N, attackers=[near], ball=(30.0, 30.0))) == 1  # une raison vue l'emporte


def test_couple_reciproque_en_largeur_et_attaquant_vu():
    past = {"x": 40.0, "y": 40.0}
    assert not _has(so.RUN, _bits(N, attackers=[Man("x", 31.0, -9.5)], past=past))  # plus proche de « a »
    assert not _has(so.RUN, _bits(N, attackers=[Man("x", 31.0, -3.0, seen=False)], past=past))
    alone = [Man("a", 30.0, -25.0, True), *_line()[1:]]
    assert _has(so.RUN, _bits(N, men=alone, attackers=[Man("x", 31.0, -9.0)], past=past))
    assert not _has(so.RUN, _bits(N, men=alone, attackers=[Man("x", 31.0, -9.1)], past=past))


def test_le_porteur_n_est_pas_un_attaquant_a_suivre():
    ball_carrier, past = Man("x", 31.0, -3.0), {"x": 40.0, "y": 40.0}
    assert so.reasons(_line(), [ball_carrier], FAR, past, None, N, "x") == ({k: 0 for k in "abcd"}, [])
    bits, running = so.reasons(_line(), [ball_carrier, Man("y", 32.0, -5.0)], FAR, past, None, N, "x")
    assert _has(so.RUN, bits["b"]) and running == ["y"]  # il ne masque pas le vrai couple


def test_couverture_d_un_partenaire_sorti():
    out = [_line()[0], _line()[1], Man("c", 36.0, 4.0, True), _line()[3]]
    assert _has(so.COVERS, _bits(N, men=out, ball=(38.0, 4.0)))
    assert not _has(so.COVERS, _bits(N, men=out, ball=(39.1, 4.0)))
    assert not _has(so.COVERS, _bits(W, men=out, ball=(38.0, 4.0)))  # à 8 m en largeur
    middle = [*_line(), Man("m", 35.0, 1.0)]
    assert _has(so.COVERS, _bits(W, men=middle, ball=(38.0, 1.0)))
    assert not _has(so.COVERS, _bits(N, men=middle, ball=(38.0, 1.0)))  # pas un voisin de la ligne


@pytest.mark.parametrize("since, narrow, wide", [(5.0, True, True), (5.1, False, True), (10.0, False, True), (10.1, False, False), (None, False, False)])
def test_ligne_pas_reformee(since, narrow, wide):
    assert _has(so.UNFORMED, _bits(N, since=since)) is narrow
    assert _has(so.UNFORMED, _bits(W, since=since)) is wide


def test_moins_de_quatre_defenseurs_de_metier():
    assert so.reasons(_line()[:3], [], FAR, None, None, N) == ({}, [])


def _feed(memory, t, attacker, holder="B", ball=FAR):
    memory.feed(t, holder, lambda team: (_line(), [Man("x", attacker, -3.0)], ball, None))


def test_memoire_course_vue_dans_la_seconde_passee_ballon_en_vol():
    memory = so.Memory()
    for i in range(21):  # il court à 5 m/s puis s'arrête à 31 m, ballon en vol (aucun porteur)
        _feed(memory, i / 10.0, max(31.0, 36.0 - i / 2.0), None)
    bits, running = memory.read("A")
    assert _has(so.RUN, bits[N]["b"]) and running[N] == []  # arrêté à l'instant lu
    for i in range(21, 36):
        _feed(memory, i / 10.0, 31.0, None)
    assert not _has(so.RUN, memory.read("A")[0][N]["b"])


def test_memoire_coupee_inconnu_et_perte_du_ballon():
    memory = so.Memory()
    _feed(memory, 0.0, 31.0, "A")
    for i in range(1, 31):
        _feed(memory, i / 10.0, 31.0)
    assert _has(so.UNFORMED, memory.read("A")[0][N]["b"])
    memory.feed(10.0, "B", lambda team: (_line(), [], FAR, None))  # trou de 7 s : historique perdu
    assert len(memory.frames) == 1
    assert so.state(memory.read("A")[0][N]["b"]) == -1
    memory.reset()
    assert not memory.held


def _row(match, frames, passes=()):
    return {"match": match, "instants": frames, "passes": list(passes)}


def _frame(depths, bits, t=0.0, sequence=0, ball=35.0, side=0.0, roles=None, attackers=(29.0,)):
    roles = roles or ["se replacer"] * len(depths)
    return [t, sequence, ball, side, [[i, d, 10.0 * i, r, b, b, b] for i, (d, r, b) in enumerate(zip(depths, roles, bits))],
            [45.0] * 6, list(attackers), [], []]


ONE = np.ones((1, 1))


def test_retard_et_majorant():
    t = so.Table([_row(0, [_frame([26.0, 30.0, 30.0, 31.0], [0, 0, 0, 0])])], "instants", N)
    assert t.lag(t.depth)[0] == 4.0
    assert so.highest_gain(t)[0] == 4.0
    held = so.Table([_row(0, [_frame([26.0, 28.0, 30.0, 31.0], [1, 0, 0, 0])])], "instants", N)
    assert so.highest_gain(held)[0] == 0.0  # le dernier homme a une raison : rien à gagner, jamais négatif


@pytest.mark.parametrize("bits", [1, so.UNKNOWN])
def test_personne_n_est_deplace_avec_une_raison_ou_inconnu(bits):
    rows = [_row(i, [_frame([26.0, 30.0, 30.0, 31.0], [bits] * 4, t=j / 2.0) for j in range(10)]) for i in range(6)]
    t = so.Table(rows, "instants", N)
    assert (t.cell == -1).all()
    w = np.ones((2, 6))
    assert so.gains(t, t, t, w, w, 0, with_passes=False)[0].tolist() == [0.0, 0.0]


def _group(depth, n=6):
    return [_row(i, [_frame([depth, 30.0, 30.0, 30.0], [0] * 4, t=j / 2.0) for j in range(10)],
                 [_frame([depth, 30.0, 30.0, 30.0], [0] * 4)]) for i in range(n)]


def test_gain_jusqu_au_retard_reel_et_passes():
    e, p, r = (so.Table(rows, field, W) for rows, field in ((_group(26.0), "instants"), (_group(26.0), "passes"), (_group(28.5), "instants")))
    w = np.ones((2, 6))
    g2, g3 = so.gains(e, p, r, w, w, 0)
    assert g2.tolist() == [2.5, 2.5]
    assert g3.tolist() == [0.0, 0.0]  # l'attaquant à 29 m reste gardé en jeu par un défenseur à 28,5 m
    p2 = so.Table([{**r_, "passes": [_frame([26.0, 30.0, 30.0, 30.0], [0] * 4, attackers=(27.0,))]} for r_ in _group(26.0)], "passes", W)
    assert so.gains(e, p2, r, w, w, 0)[1].tolist() == [1.0, 1.0]
    assert so.gains(e, p, e, w, w, 0)[0].tolist() == [0.0, 0.0]
    assert so.gains(e, p, r, w, w, 0, (1, 2, 3, 4), False)[0].tolist() == [0.0, 0.0]


def test_case_trop_peu_remplie_personne_n_est_deplace():
    e, r = so.Table(_group(26.0), "instants", W), so.Table(_group(28.5, 4), "instants", W)
    assert so.gains(e, e, r, np.ones((1, 6)), np.ones((1, 4)), 0, with_passes=False)[0].tolist() == [0.0]


def test_partage_exact_de_l_exces():
    back = so.BIT[so.STANDING]

    def rows(kinds):  # (retard, raisons, nombre d'instants)
        return [_row(i, [_frame([30.0 - late, 30.0, 30.0, 30.0], [bits, 0, 0, 0]) for late, bits, n in kinds for _ in range(n)]) for i in range(2)]
    e, r = so.Table(rows([(5.0, back, 4), (4.0, 1, 2), (3.0, 0, 4)]), "instants", D), so.Table(rows([(4.0, back, 2), (2.0, 1, 2), (1.0, 0, 6)]), "instants", D)
    w = np.ones((1, 2))
    out = so.split_excess(e, r, 0, w, w)
    parts = [out[k][0] for k in out if k.startswith("excès")]
    assert parts == pytest.approx([0.6, 0.4, 0.4, 0.8])
    assert sum(parts) == pytest.approx(4.0 - 1.8)


def test_duree_des_episodes():
    late, held = [26.0, 30.0, 30.0, 30.0], [28.0, 30.0, 30.0, 30.0]
    frames = [_frame(late, [0] * 4, t=0.0), _frame(late, [0] * 4, t=0.5), _frame(held, [0] * 4, t=1.0), _frame(late, [0] * 4, t=1.5),
              _frame(late, [0] * 4, t=9.0, sequence=1)]
    count, median, mean = so.episodes(so.Table([_row(0, frames)], "instants", N), 0, 1)
    assert (count, median, mean) == (3.0, 0.5, pytest.approx(2.0 / 3.0))
    frames[1] = _frame(late, [1] * 4, t=0.5)  # une raison apparaît : l'épisode sans raison s'arrête, le retard non
    t = so.Table([_row(0, frames)], "instants", N)
    assert so.episodes(t, 0, 1)[2] == 0.5 and so.episodes(t, 0, 1, True)[2] == pytest.approx(2.0 / 3.0)
    assert so.episodes(so.Table([_row(0, [_frame(held, [0] * 4)])], "instants", N), 0, 1) == (0.0, 0.0, 0.0)


def test_courses_annotees_retrouvees_par_periode():
    first, second = _frame([30.0] * 4, [0] * 4, t=10.0), _frame([30.0] * 4, [0] * 4, t=10.0)
    first[7], second[8] = [7], [7]
    second[7] = [9]
    row = {**_row(0, [first, second]), "périodes": [(1, 0), (2, 1)],
           "courses": [[7, 1, 9.0, 11.0, "running"], [9, 2, 9.0, 11.0, "running"], [7, 2, 20.0, 21.0, "running"]]}
    assert so.recall([row], N) == (2, 2)  # chacune dans sa colonne : joueur 7 en période 1, joueur 9 en période 2
    assert so.recall([row], W) == (0, 2)  # colonne large : le joueur 7 en période 2 seulement, où sa course n'est pas lue
    wide = {**row, "courses": [[7, 2, 9.0, 11.0, "running"]]}
    assert so.recall([wide], N) == (0, 1) and so.recall([wide], W) == (1, 1)


def _draws(value, low=None):
    return np.array([value, *[value if low is None else low] * 40])


def test_regle_de_decision():
    ok, small, fewer = np.array([0.8, *np.linspace(0.64, 1.0, 40)]), _draws(0.4), np.array([0.031, *np.linspace(0.01, 0.07, 40)])
    assert so.verdict(ok, fewer, ok, fewer) == "POSITIF"
    for others in ((small, fewer), (ok, _draws(0.02))):
        assert "marqueurs côté but" in so.verdict(ok, fewer, *others)
    assert so.verdict(_draws(0.79), fewer, small, fewer) == "NÉGATIF"
    assert so.verdict(ok, _draws(0.03), ok, fewer) == "NÉGATIF"  # un des deux suffit à fermer
    wide = np.array([0.9, *np.linspace(0.5, 1.3, 40)])
    assert so.verdict(wide, fewer, ok, fewer) == "AMBIGU"
    assert so.verdict(ok, np.array([0.04, *np.linspace(-0.01, 0.09, 40)]), ok, fewer) == "AMBIGU"


def test_plafond_des_passes():
    rows = [_row(0, [], [_frame([26.0, 30.0, 30.0, 30.0], [bits] * 4, attackers=(x,)) for bits, x in ((0, 27.0), (0, 31.0), (1, 27.0), (0, 40.0))])]
    assert so.passes_ceiling(so.Table(rows, "passes", D), ONE)[0] == 0.25


def _passes_ceiling(depths, bits, attacker, others=(45.0,) * 6):
    frame = _frame(depths, bits, attackers=(attacker,))
    frame[5] = list(others)
    return so.passes_ceiling(so.Table([_row(0, [], [frame])], "passes", D), ONE)[0]


def test_plafond_des_passes_sans_saut_par_dessus_un_voisin():
    assert _passes_ceiling([26.0, 28.0, 30.0, 31.0], [0, 1, 0, 0], 29.0) == 0.0  # déjà gardé en jeu par personne seul : rien à perdre
    assert _passes_ceiling([26.0, 28.0, 30.0, 31.0], [0, 1, 0, 0], 27.0) == 1.0  # aligné sur le voisin qui a une raison
    assert _passes_ceiling([26.0, 28.0, 30.0, 31.0], [1, 0, 0, 0], 27.0) == 0.0  # le dernier a une raison
    assert _passes_ceiling([26.0, 26.5, 30.0, 31.0], [0, 0, 0, 0], 26.1) == 1.0
    assert _passes_ceiling([26.0, 30.0, 30.0, 31.0], [0, 0, 0, 0], 24.5, (24.0, *(45.0,) * 5)) == 0.0  # le dernier n'est pas de métier


def _best(depths, free, down=False):
    """Force brute exacte : chaque homme libre essaie tous les points de rupture entre sa place et la médiane des autres."""
    lines = [float(np.median([d for j, d in enumerate(depths) if j != i])) for i in range(len(depths))]
    points = {*depths, *lines}
    choices = [[x for x in points if min(d, line) <= x <= max(d, line)] if ok and (down or line > d) else [d] for d, line, ok in zip(depths, lines, free)]
    lag = [float(np.median(c) - min(c)) for c in itertools.product(*choices)]
    return float(np.median(depths) - min(depths)) - min(lag)


def test_plafond_du_retard_contre_la_force_brute():
    draw = random.Random(7)
    for _ in range(60):
        depths = sorted(draw.uniform(20.0, 36.0) for _ in range(draw.choice((4, 5))))
        bits = [draw.choice((0, 0, 1)) for _ in depths]
        t = so.Table([_row(0, [_frame(depths, bits)])], "instants", D)
        rise, both = so.lag_ceiling(t)[0], so.lag_ceiling(t, True)[0]
        assert rise == pytest.approx(_best(depths, [b == 0 for b in bits]), abs=0.02), (depths, bits)  # profondeurs au centimètre
        assert both == pytest.approx(_best(depths, [b == 0 for b in bits], True), abs=0.02), (depths, bits)
        assert -1e-9 <= rise <= both + 1e-9 and both <= t.lag(t.depth)[0] + 1e-9
    held = so.Table([_row(0, [_frame([26.0, 28.0, 30.0, 31.0], [1, 0, 0, 0])])], "instants", D)
    assert so.lag_ceiling(held)[0] == 0.0 and so.lag_ceiling(held, True)[0] == pytest.approx(1.0)  # 26 28 28 28 : médiane 28 au lieu de 29


@pytest.mark.parametrize("mean, low, high, said", [
    (0.9, 0.64, 1.2, "piste renforcée"), (0.5, 0.3, 0.63, "piste écartée"), (0.7, 0.5, 0.9, "aucune cause nommée"),
    (0.5, 0.3, 0.64, "aucune cause nommée"), (np.nan, np.nan, np.nan, "aucune cause nommée")])
def test_lecture_unique_du_reel(mean, low, high, said):
    assert so.back_reading(np.array([mean, *[low] * 20, *[high] * 20])) == said


def test_gain_realiste_sous_les_plafonds():
    e, p, r = (so.Table(rows, field, D) for rows, field in ((_group(26.0), "instants"), (_group(26.0), "passes"), (_group(29.9), "instants")))
    w = np.ones((1, 6))
    g2, g3 = so.gains(e, p, r, w, w, 0)
    assert g2[0] <= so.mean_of(e, so.lag_ceiling(e), e.zone == 0, w)[0] == 4.0
    assert g3[0] <= so.passes_ceiling(p, w)[0]


def test_faux_reels_la_regle_peut_ouvrir_et_fermer():
    rows = [_row(i, [_frame([26.0, 30.0, 30.0, 30.0], [so.BIT[so.STANDING] * (j % 4 == 0)] + [0] * 3, t=j / 2.0) for j in range(40)],
                 [_frame([26.0, 30.0, 30.0, 30.0], [0] * 4, attackers=(27.0,))]) for i in range(6)]
    rows = [{**r, "instants": [*r["instants"], _frame([42.0, 50.0, 50.0, 50.0], [0] * 4, t=30.0, ball=60.0)]} for r in rows]
    out = so.reachable(rows, 20)
    assert "ballon à 40-70 m : 8.00 m [8.00 ; 8.00]" in out
    assert "ne ferme pas" in out and "NON TENUE" in out and "× 0,3 : POSITIF (attendu)" in out and "moins souvent : NÉGATIF (attendu)" in out
    none = [{**r, "instants": [_frame([26.0, 30.0, 30.0, 30.0], [1] * 4)] * 5} for r in rows]
    assert ": ferme" in so.reachable(none, 20) and ": tenue" in so.reachable(none, 20)


@pytest.fixture(scope="module")
def played():
    before = random.getstate()
    try:
        return so.play(3, 6.0), so.play(3, 6.0), so.sm.play(3, 6.0)
    finally:
        random.setstate(before)


def test_match_deterministe_moteur_inchange_et_retard_retrouve(played):
    one, two, marker = played
    assert json.dumps(one, sort_keys=True) == json.dumps(two, sort_keys=True)
    assert one["empreinte"] == marker["empreinte"]
    ours = so.Table([one], "instants", N)
    for zone, name in enumerate(so.dl.ZONES):
        theirs = [so.sm.lag([m[1] for m in b]) for f in marker["images"] if so.rd.band(f[3]) == name and (b := so.sm.back_men(f[5]))]
        kept = ours.zone == zone
        assert len(theirs) > 20
        assert ours.lag(ours.depth)[kept] == pytest.approx(theirs)


def test_lecture_a_blanc_et_arguments(played, tmp_path, capsys):
    path = tmp_path / "m.json"
    path.write_text(json.dumps({"matchs": [{**played[0], "match": i} for i in range(4)]}), encoding="utf-8")
    so.main(["lire", str(path), "--a-blanc", "--tirages", "5"])
    out = capsys.readouterr().out
    assert "À BLANC : G2 contient 0" in out and "LECTURE UNIQUE" not in out
    assert out.count("RÈGLE") == 1
    so.main(["atteindre", str(path), "--tirages", "5"])
    assert capsys.readouterr().out.count("M2 : ") == 2
    real = {**played[0], "courses": [[0, 1, 0.0, 60.0, "running"]], "périodes": [[1, 0]]}
    (tmp_path / "r.json").write_text(json.dumps({"skillcorner": [real, real]}), encoding="utf-8")
    so.main(["valider", str(tmp_path / "r.json"), "--tirages", "5"])
    out = capsys.readouterr().out
    assert "déjà connu : 1.67 m" in out and "retrouvées en version large" in out
    so.main(["lire", str(path), "--reel", str(tmp_path / "r.json"), "--tirages", "5"])
    out = capsys.readouterr().out
    assert "RÈGLE" not in out and "G2" not in out and out.count("LECTURE UNIQUE") == 1  # le réel explique, il ne décide pas
    for wrong in (["lire", str(path)], ["lire", str(path), "--a-blanc", "--reel", "x"], ["lire", str(path), str(path), "--a-blanc"]):
        with pytest.raises(SystemExit):
            so.main(wrong)


def test_un_attaquant_ne_compte_que_pour_son_defenseur_le_plus_proche_en_largeur():
    men = [Man("a", 26.0, 0.0, True), Man("b", 30.0, 3.0, True), Man("c", 30.0, 15.0, True), Man("d", 30.0, -15.0, True)]
    found, _ = so.reasons(men, [Man("x", 24.0, 2.5)], (40.0, 25.0), {"x": 24.0}, None, D)
    assert _has(so.STANDING, found["b"]) and not _has(so.STANDING, found["a"])


def test_lecture_unique_et_controle_du_reel_sur_des_valeurs_connues():
    back = so.BIT[so.STANDING]

    def rows(low, far):  # à 25-40 m : quatre instants attaquant dans le dos, un sans raison ; à 40-70 m : un autre retard
        frames = [_frame([30.0 - low, 30.0, 30.0, 30.0], [back, 0, 0, 0])] * 4 + [_frame([29.0, 30.0, 30.0, 30.0], [0] * 4)]
        return [{**_row(i, [*frames, _frame([40.0 - far, 40.0, 40.0, 40.0], [0] * 4, ball=55.0)], [frames[0]]), "courses": [], "périodes": [(1, 0)]} for i in range(3)]
    out = so.report(rows(5.0, 8.0), rows(2.0, 9.0), draws=5)
    assert "plus bas avec un attaquant dans le dos : 2.40 m [2.40 ; 2.40], repère 0.64 m : piste renforcée" in out  # 4 / 5 × (5 - 2)
    assert "retard du plus reculé, ballon à 25-40 m : 1.80 m" in so.validity(rows(2.0, 9.0), 5)  # (4 × 2 + 1) / 5


def test_chaque_version_lit_sa_colonne():
    frame = _frame([26.0, 30.0, 30.0, 30.0], [0] * 4)
    frame[4] = [[i, m[1], m[2], m[3], 1, 0, so.UNKNOWN] for i, m in enumerate(frame[4])]
    states = {v: so.Table([_row(0, [frame])], "instants", v).state[0, 0] for v in so.VERSIONS}
    assert states == {D: 1, N: 0, W: -1}


def test_releve_raisons_et_courses_dans_l_ordre_des_versions():
    reader = so.ReasonReader()
    reader.team = "home"
    men, runner = _line(), Man("x", 28.0, -3.0)  # derrière la ligne, à 3 m/s : une course en version large seulement
    for t, depth in ((0.0, 31.0), (0.5, 29.5), (1.0, 28.0)):
        reader.memory.feed(t, None, lambda team, d=depth: (men, [Man("x", d, -3.0)], FAR, None))
    row = reader._record("away", FAR, men, [runner], {})
    b = next(m for m in row[4] if m[1] == 26.0)
    assert [_has(so.STANDING, x) for x in b[4:7]] == [True, False, True]
    assert [_has(so.RUN, x) for x in b[4:7]] == [False, False, True]
    assert row[7] == [] and row[8] == [reader._id("x")] and row[6] == [28.0]


def test_situation_absente_du_reel_ne_vaut_pas_zero_metre():
    back, w = so.BIT[so.STANDING], np.ones((1, 1))
    e = so.Table([_row(0, [_frame([26.0, 30.0, 30.0, 30.0], [back, 0, 0, 0]), _frame([28.0, 30.0, 30.0, 30.0], [0] * 4)])], "instants", D)
    r = so.Table([_row(0, [_frame([29.0, 30.0, 30.0, 30.0], [0] * 4)])], "instants", D)
    out = so.split_excess(e, r, 0, w, w)
    assert np.isnan(out[f"excès : plus bas, {so.BACK}"][0]) and np.isnan(out["excès : situations plus fréquentes"][0])
    assert out[f"excès : plus bas, {so.NONE}"][0] == pytest.approx(0.5) and out[f"excès : plus bas, {so.OTHER}"][0] == 0.0


def test_meme_scene_vue_des_deux_buts_au_moteur_et_au_reel():
    """Un défenseur à 20 m de son but, 4 m à droite de l'axe, et le ballon à 30 m : mêmes profondeurs pour les deux équipes."""
    from scripts import suivi_reel as sr
    for team, x, ball in (("home", 20.0, 30.0), ("away", 85.0, 75.0)):
        other = "away" if team == "home" else "home"
        placed = [("d", team, x, 38.0, True), ("a", other, x + 1.0, 30.0, False)]
        men, attackers, spot, holder = so._engine_view(placed, (ball, 44.0), "a", team)
        assert [(m.key, m.depth, m.side, m.back) for m in men] == [("d", 20.0, 4.0, True)]
        assert [m.key for m in attackers] == ["a"] and spot == (30.0, 10.0) and holder == "a"
        side = sr.HOME if team == "home" else sr.AWAY
        far = sr.AWAY if side == sr.HOME else sr.HOME
        players = (sr.Player("d", side, x, 38.0, True, "CB"), sr.Player("a", far, x + 1.0, 30.0, False, "ST"), sr.Player("g", side, x, 34.0, True, "GK"))
        frame = sr.Frame("s", "1", 1, 0.0, (ball, 44.0), players, None, None, "a")
        men, attackers, spot, holder = so._real_view(frame, 105.0, 68.0, side)
        assert [(m.key, m.depth, m.side, m.back) for m in men] == [("d", 20.0, 4.0, True)]  # gardien écarté
        assert [(m.key, m.seen) for m in attackers] == [("a", False)] and spot == (30.0, 10.0) and holder == "a"


def test_courses_annotees_lues_dans_le_fichier(tmp_path, monkeypatch):
    folder = tmp_path / "skillcorner" / "9"
    folder.mkdir(parents=True)
    lines = ["event_type,event_subtype,player_id,period,frame_start,frame_end,speed_avg_band",
             "off_ball_run,behind,x,2,10,20,sprinting", "off_ball_run,support,y,2,10,20,running", "off_ball_run,behind,z,2,10,99,running"]
    (folder / "9_dynamic_events.csv").write_text("\n".join(lines), encoding="utf-8")
    monkeypatch.setattr(so.sr, "DATA_DIR", tmp_path)
    assert so._behind_runs("9", [], {10: 1.0, 20: 2.0}) == [["x", 2, 1.0, 2.0, "sprinting"]]  # autre course, image absente : écartées


def test_controle_du_reel_courses_et_raison_inconnue():
    known, unknown = _frame([26.0, 30.0, 30.0, 30.0], [0] * 4, t=1.0), _frame([26.0, 30.0, 30.0, 30.0], [so.UNKNOWN] * 4, t=2.0)
    known[7], known[8] = [], [7]
    rows = [{**_row(i, [known, unknown, unknown]), "courses": [[7, 1, 0.5, 1.5, "running"]], "périodes": [(1, 0)]} for i in range(3)]
    out = so.validity(rows, 5)
    assert "version étroite : 0 sur 3" in out and "version large : 3 sur 3" in out and "faute d'historique : 66.7%" in out
