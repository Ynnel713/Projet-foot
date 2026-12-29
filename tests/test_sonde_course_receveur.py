"""Sonde de la course du receveur : élan du départ ou correction pendant le vol (ticket v2-realisme/L190b)."""

from __future__ import annotations

import math
import random
import re
from functools import lru_cache

import numpy as np
import pytest

from scripts import sonde_course_receveur as sc
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from tests.scenes import player
from tests.test_sonde_espace_receveur import Scene, event
from v2engine import match
from v2engine.geometry import Vec2

Man = se.Man
BEFORE = {"p": Man("home", 40, 30), "r": Man("home", 50, 30), "m": Man("home", 60, 40), "g": Man("home", 2, 34, True),
          "b": Man("away", 60, 30), "a": Man("away", 50, 38), "k": Man("away", 53, 30, True)}
AFTER = BEFORE | {"r": Man("home", 53, 30), "b": Man("away", 56, 30), "a": Man("away", 50, 36)}


def past(three, five):
    return {3: {"r": Man("home", *three)}, 5: {"r": Man("home", *five)}}


def read(*args):
    return dict(zip(sc.COLUMNS, sc.run(*args)))


# --- une passe --------------------------------------------------------------------------------------------------------

def test_elan_et_correction_d_une_course_vers_l_adversaire():
    """Il court à 1 m/s vers l'adversaire (0,3 s) ; en 1,5 s il avance de 3 m : 1,5 m d'élan, 1,5 m de correction."""
    f = read("p", "r", past((49.7, 30), (49.0, 30)), BEFORE, AFTER, 1.5)
    assert (f["durée"], f["écart"], f["tiers"], f["vu"]) == (1.5, 10.0, 1, 1)  # distance au départ, pas à la réception
    assert (f["rapprochement"], f["élan 3"], f["élan 5"]) == pytest.approx((3.0, 1.5, 3.0)) and f["vitesse"] == pytest.approx(1.0)
    assert (f["vers le passeur"], f["élan vers le passeur"]) == pytest.approx((-3.0, -1.5))
    assert (f["axe 3"], f["axe 5"]) == pytest.approx((1.5, 0.0)) and f["adversaire vu"] == 1  # il va vers lui en suivant la ligne du ballon


def test_correction_dans_l_axe_du_ballon_ou_en_travers():
    """Passe le long de x. Ballon visé à 3 m d'un receveur arrêté, côté adversaire : tout est en travers, rien dans l'axe."""
    before = {"p": Man("home", 40, 30), "r": Man("home", 50, 27), "b": Man("away", 50, 40)}
    aside = read("p", "r", past((50, 27), (50, 27)), before, before | {"r": Man("home", 50, 30)}, 1.0)
    assert (aside["rapprochement"], aside["élan 3"], aside["axe 3"]) == pytest.approx((3.0, 0.0, 0.0), abs=1e-3)
    # il vient dans l'axe, vers un adversaire placé entre le passeur et lui
    before = {"p": Man("home", 40, 30), "r": Man("home", 60, 30), "b": Man("away", 50, 30)}
    coming = read("p", "r", past((60, 30), (59.5, 30)), before, before | {"r": Man("home", 56, 30)}, 1.0)
    assert (coming["rapprochement"], coming["axe 3"], coming["axe 5"]) == pytest.approx((4.0, 4.0, 5.0))
    # les deux : 4 m le long de x, 3 m en travers, adversaire loin devant dans la diagonale (3, 4)
    before = {"p": Man("home", 0, 30), "r": Man("home", 50, 27), "b": Man("away", 50 + 6e4, 27 + 8e4)}
    both = read("p", "r", past((50, 27), (50, 27)), before, before | {"r": Man("home", 54, 30)}, 1.0)
    assert (both["rapprochement"], both["axe 3"]) == pytest.approx((4 * 0.6 + 3 * 0.8, 4 * 0.6), abs=2e-3)
    # la même scène tournée d'un quart de tour : ballon le long de y
    turned = {n: Man(m.team, m.y, m.x) for n, m in before.items()}
    same = read("p", "r", past((27, 50), (27, 50)), turned, turned | {"r": Man("home", 30, 54)}, 1.0)
    assert (same["rapprochement"], same["axe 3"]) == pytest.approx((both["rapprochement"], both["axe 3"]), abs=2e-3)


@pytest.mark.parametrize("when", ["départ", "réception"])
def test_adversaire_hors_camera(when):
    before, after = dict(BEFORE), dict(AFTER)
    group = before if when == "départ" else after
    group["b"] = group["b"]._replace(seen=False)
    f = read("p", "r", past((50, 30), (50, 30)), before, after, 1.0)
    assert (f["vu"], f["adversaire vu"]) == (1, 0)


def test_elan_qui_l_eloignait_et_correction_vers_l_adversaire():
    f = read("p", "r", past((50.6, 30), (51.0, 30)), BEFORE, AFTER, 1.0)
    assert (f["rapprochement"], f["élan 3"], f["élan 5"], f["vitesse"]) == pytest.approx((3.0, -2.0, -2.0, 2.0))


def test_course_de_cote_ne_rapproche_pas_et_receveur_arrete():
    still = AFTER | {"r": BEFORE["r"]}
    side = read("p", "r", past((50, 29.7), (50, 29.5)), BEFORE, still | {"b": Man("away", 55, 30)}, 1.0)
    assert side["élan 3"] == pytest.approx(0.0, abs=1e-6) and side["rapprochement"] == 0.0 and side["vitesse"] == pytest.approx(1.0)


def test_direction_lue_sur_tout_le_trajet_et_tiers_au_depart():
    """Il passe devant l'adversaire : sur le trajet, courir de côté rapproche puis éloigne ; courir vers lui rapproche de asinh(1)."""
    before = {"p": Man("home", 60, 30), "r": Man("home", 68, 30), "b": Man("away", 72, 34)}
    after = before | {"r": Man("home", 68, 38)}
    along, toward = (read("p", "r", past(old, old), before, after, 1.0) for old in ((68, 29.7), (67.7, 30)))
    assert (along["rapprochement"], along["élan 3"]) == pytest.approx((0.0, 0.0), abs=1e-3)
    assert toward["élan 3"] == pytest.approx(math.asinh(1.0), abs=1e-3)
    up = read("p", "r", past((68, 29.7), (68, 29.5)), before | {"b": Man("away", 68, 40)}, after | {"b": Man("away", 68, 42)}, 1.0)
    assert (up["rapprochement"], up["élan 3"]) == pytest.approx((8.0, 1.0))
    assert read("p", "r", past((68, 30), (68, 30)), before, before | {"r": Man("home", 74, 30)}, 1.0)["tiers"] == 1


def test_meme_rapprochement_que_la_sonde_du_l190a():
    rng = random.Random(1)
    for _ in range(200):
        def spot(team, keeper=False):
            return Man(team, rng.uniform(30, 60), rng.uniform(20, 45), keeper)
        before = {"p": spot("home"), "r": spot("home"), "a": spot("away"), "b": spot("away")}
        after = {n: m._replace(x=m.x + rng.uniform(-6, 6), y=m.y + rng.uniform(-6, 6)) for n, m in before.items()}
        f = read("p", "r", past((before["r"].x, before["r"].y), (before["r"].x, before["r"].y)), before, after, 1.0)
        assert f["rapprochement"] == pytest.approx(se.facts("p", "r", before, after, 1.0)[se.C["receveur"]], abs=0.0056)
        a, b = (before, after)
        last = se.nearest(after["r"], {n: after[n] for n in "ab"})
        ux, uy = sc.closing(before["r"], after["r"], a[last], b[last])
        move = after["r"].x - before["r"].x, after["r"].y - before["r"].y
        assert ux * move[0] + uy * move[1] == pytest.approx(f["rapprochement"], abs=0.25) and math.hypot(ux, uy) <= 1.0 + 1e-9


def test_direction_a_la_place_exacte_de_l_adversaire():
    assert sc.closing(Man("home", 0, 0), Man("home", 0, 0), Man("away", 0, 0), Man("away", 3, 0)) == pytest.approx((0.5, 0.0))


@pytest.mark.parametrize("missing", ["passeur", "receveur au départ", "receveur à l'arrivée", "0,3 s avant", "0,5 s avant", "adversaire au départ", "adversaires"])
def test_photo_incomplete_pas_de_ligne(missing):
    before, after, old = dict(BEFORE), dict(AFTER), past((50, 30), (50, 30))
    if missing == "passeur":
        del before["p"]
    elif missing == "receveur au départ":
        del before["r"]
    elif missing == "receveur à l'arrivée":
        del after["r"]
    elif missing == "0,3 s avant":
        old[3] = {}
    elif missing == "0,5 s avant":
        del old[5]
    elif missing == "adversaire au départ":
        del before["b"]
    else:
        after = {n: m for n, m in after.items() if m.team == "home"}
    assert sc.run("p", "r", old, before, after, 1.0) is None


@pytest.mark.parametrize("where", ["départ", "réception", 3, 5])
def test_receveur_hors_camera(where):
    before, after, old = dict(BEFORE), dict(AFTER), past((50, 30), (50, 30))
    group = before if where == "départ" else after if where == "réception" else old[where]
    group["r"] = group["r"]._replace(seen=False)
    assert read("p", "r", old, before, after, 1.0)["vu"] == 0


# --- sonde du moteur --------------------------------------------------------------------------------------------------

@pytest.fixture
def scene(monkeypatch):
    s = Scene(monkeypatch)
    s.restore()
    s.probe = sc.RunProbe(1, keep_cases=True)
    s.restore = s.probe.install()
    yield s
    s.restore()


def test_vitesse_lue_juste_avant_la_passe_et_non_a_la_reception(scene):
    """Le receveur avance de 0,1 m par pas jusqu'à la passe, puis de 0,3 m : seule sa course d'avant fait l'élan."""
    r = scene.who("r")
    for k in range(10):
        r.position = Vec2(49.0 + 0.1 * (k + 1), 30.0)
        scene.look(0.1 * k)
    r.position = Vec2(50.1, 30.0)
    scene.act(now=1.0)
    scene.look(1.0)
    for k in range(1, 11):
        r.position = Vec2(50.1 + 0.3 * k, 30.0)
        scene.look(1.0 + 0.1 * k, "r" if k == 10 else None)
    (f,) = (dict(zip(sc.COLUMNS, v)) for v in scene.probe.runs)
    assert (f["durée"], f["vitesse"], f["vers le passeur"], f["élan vers le passeur"]) == pytest.approx((1.0, 1.0, -3.0, -1.0))
    assert len(scene.probe.rows) == 1 and scene.probe.unread == 0


def test_passe_sans_passe_connu_comptee_a_part(scene):
    scene.act(now=1.0)
    scene.look(1.0)
    scene.look(1.8, "r")
    assert scene.probe.runs == [] and scene.probe.unread == 1 and len(scene.probe.rows) == 1


@lru_cache(maxsize=None)
def short_match():
    return sc.play(4, duration_minutes=4.0, keep_cases=True)


def test_la_sonde_ne_change_pas_le_match_et_garde_les_passes_du_l190a():
    launch = match.pass_launch
    out, plain = short_match(), se.play(4, duration_minutes=4.0, keep_cases=True)
    assert out["empreinte"] == plain["empreinte"] == se.play(4, duration_minutes=4.0, probe=False)["empreinte"]
    assert out["reçues"] == len(plain["passes"]["base"]) == len(out["cas"]) and out["cas"] == plain["cas"] and out["comptes"] == plain["comptes"]
    assert len(out["passes"]["base"]) + out["sans course"] == out["reçues"] and out["sans course"] <= 1
    known = [r[se.C["receveur"]] for r in plain["passes"]["base"] if not math.isnan(r[se.C["receveur"]])]
    assert [r[sc.C["rapprochement"]] for r in out["passes"]["base"]] == pytest.approx(known, abs=0.0056)
    assert max(r[sc.C["vitesse"]] for r in out["passes"]["base"]) < 10.0
    assert match.pass_launch is launch and 10 < len(out["visées"]) <= len(out["passes"]["base"])


def test_point_vise_le_long_de_la_ligne_et_en_travers():
    """Ligne le long de x. Son élan le menait en (52, 28) ; visé en (55, 31), il prend le ballon en (53, 30)."""
    p, start, end = Man("home", 40, 30), Man("home", 50, 28), Man("home", 53, 30)
    assert sc.against_aim(start, p, end, (1.0, 0.0), 2.0, (55.0, 31.0)) == pytest.approx([3.0, 3.0, 2.0])
    assert sc.against_aim(start, p, end, (1.0, 0.0), 2.0, (51.0, 27.0)) == pytest.approx([-1.0, 1.0, -2.0])


def test_point_vise_lu_dans_le_match_pour_le_seul_joueur_vise(scene, monkeypatch):
    scene.restore()
    calls = []
    monkeypatch.setattr(match, "pass_launch", lambda *a, **k: calls.append((a, k)) or (Vec2(9.0, 0.0), Vec2(53.0, 30.0)))
    fake = match.pass_launch
    scene.restore = scene.probe.install()
    assert match.pass_launch(1, cross=True) == (Vec2(9.0, 0.0), Vec2(53.0, 30.0)) and calls == [((1,), {"cross": True})]
    receiver = scene.who("r")
    for k in range(10):  # il avance de 1 m/s jusqu'à (50, 30) : son élan le menait en (51, 30)
        receiver.position = Vec2(49.0 + 0.1 * k, 30.0)
        scene.look(0.1 * k)
    receiver.position = Vec2(50.0, 30.0)
    scene.act(now=1.0)
    scene.look(1.0)
    scene.look(2.0, "r")
    assert scene.probe.aims == [pytest.approx([2.0, 0.0, 3.0])]
    for k in range(21, 30):
        scene.look(0.1 * k, "r")
    scene.act("r", now=3.0, to="p")
    scene.look(3.0)
    scene.look(4.0, "m")  # reçue par un autre que le joueur visé
    assert len(scene.probe.runs) == 2 and len(scene.probe.aims) == 1
    scene.restore()
    scene.restore = lambda: None
    assert match.pass_launch is fake


def test_passes_recues_et_passes_sans_course_comptees_separement(monkeypatch):
    def fake(i, minutes, keep_cases, watch, collector):
        collector.rows += [[0.0]] * 3
        collector.runs, collector.unread, collector.aims = [row()], 2, [[1.0, 2.0, 3.0]]
        return {"graine": i, "passes": {}, "manquées": []}
    monkeypatch.setattr(se, "play", fake)
    assert sc.play(9, 1.0) == {"graine": 9, "passes": {"base": [row()]}, "visées": [[1.0, 2.0, 3.0]], "reçues": 3, "sans course": 2}


# --- suivi réel -------------------------------------------------------------------------------------------------------

def real_scene(monkeypatch, unseen=()):
    """Receveur 2 : 0,1 m par image vers l'adversaire jusqu'à l'image 20, 0,2 m ensuite ; adversaire 8 immobile."""
    def men(k):
        out = {"1": (40, 30), "2": (50 + 0.1 * min(k, 20) + 0.2 * max(0, k - 20), 30), "4": (2, 34), "8": (70, 30), "9": (60, 30)}
        return tuple(sr.Player(i, "home" if i < "8" else "away", *xy, (i, k) not in unseen, "GK" if i in "49" else "CM") for i, xy in out.items())
    monkeypatch.setattr(se, "possessions", lambda mid: [event(10, 20, 1), event(30, 40, 2, end_type="shot")])
    monkeypatch.setattr(se, "ball_heights", lambda mid: {k: 0.1 for k in range(80)})
    monkeypatch.setattr(sr, "read_skillcorner", lambda mid: (sr.Frame("s", mid, 1, k / 10, None, men(k), None, None, None, k) for k in range(80)))
    return sc.real_match("x")


def test_match_reel_une_passe_et_ses_decalages(monkeypatch):
    out = real_scene(monkeypatch)
    rows = {n: dict(zip(sc.COLUMNS, r[0])) for n, r in out["passes"].items()}
    assert out["reçues"] == 1 and out["sans course"] == 0 and len(rows) == 9
    assert {n: (f["durée"], round(f["rapprochement"], 2), round(f["élan 3"], 2)) for n, f in rows.items()} == {
        "base": (1.0, 2.0, 1.0), "départ -5": (1.5, 2.5, 1.5), "départ -2": (1.2, 2.2, 1.2), "départ +2": (0.8, 1.6, 1.33), "départ +5": (0.5, 1.0, 1.0),
        "réception -5": (0.5, 1.0, 0.5), "réception -2": (0.8, 1.6, 0.8), "réception +2": (1.2, 2.4, 1.2), "réception +5": (1.5, 3.0, 1.5)}
    assert rows["départ +2"]["élan 5"] == pytest.approx(0.8 * (0.1 * 3 + 0.2 * 2) / 0.5) and rows["base"]["vu"] == 1


def test_match_reel_receveur_devine_avant_le_depart(monkeypatch):
    out = real_scene(monkeypatch, unseen={("2", 17)})
    assert out["passes"]["base"][0][sc.C["vu"]] == 0 and out["passes"]["départ +5"][0][sc.C["vu"]] == 1


# --- lecture ----------------------------------------------------------------------------------------------------------

def row(**values):
    base = {"durée": 1.0, "écart": 12.0, "tiers": 1, "rapprochement": 0.0, "élan 3": 0.0, "élan 5": 0.0, "axe 3": 0.0, "axe 5": 0.0, "vers le passeur": 0.0,
            "élan vers le passeur": 0.0, "vitesse": 2.0, "vu": 1, "adversaire vu": 1}
    return [float((base | values)[c]) for c in sc.COLUMNS]


NAMES = ("base", *(f"{w} {s:+d}" for w in ("départ", "réception") for s in se.SHIFTS))


def matches(n, total, drift, seed=1, passes=60, axis=0.0):
    rng, out = random.Random(seed), []
    for i in range(n):
        rows = [row(**{"rapprochement": total + rng.gauss(0, 0.5), "élan 3": drift + rng.gauss(0, 0.5), "élan 5": drift + rng.gauss(0, 0.5), "axe 3": axis, "axe 5": axis}) for _ in range(passes)]
        out.append({"passes": {k: rows for k in NAMES}, "sans course": 0, "reçues": passes, "visées": [[1.0, 2.0, 0.5]] * 3})
    return out


@pytest.mark.parametrize("ours, expected", [((2.0, 0.0), sc.CORRECTION), ((2.0, 2.4), sc.MOMENTUM), ((2.0, 1.5), sc.UNCLEAR), ((0.3, 0.0), sc.UNREAD), ((2.0, -1.0), sc.CORRECTION)])
def test_chaque_verdict_est_atteignable(ours, expected):
    cases = sc.voting(matches(20, *ours), matches(20, -0.5, 0.0, seed=2))
    assert len(cases) == 6 and sc.verdict(cases) == expected
    c = cases["base"]
    assert c["R"][0] == pytest.approx(-0.5 - ours[0], abs=0.1) and c["élan"][0] == pytest.approx(-ours[1], abs=0.1)
    assert c["élan"][0] + c["correction"][0] == pytest.approx(c["R"][0]) and c["S"][0] == pytest.approx(c["correction"][0] / c["R"][0])


@pytest.mark.parametrize("axis, expected", [(2.5, sc.RUNNING), (1.4, sc.RUNNING), (1.0, sc.AIMING), (0.0, sc.AIMING)])
def test_ce_qui_porte_l_ecart(axis, expected):
    ours, real = matches(20, 2.0, 0.0, axis=axis), matches(20, -0.5, 0.0, seed=2)
    cases = sc.voting(ours, real)
    assert sc.carrier(cases) == expected and f"VERDICT : {sc.CORRECTION}, {expected}\n" in sc.report(ours, real)
    c = cases["base"]
    assert c["axe"][0] == pytest.approx(-axis) and c["A"][0] == pytest.approx(axis / 2.5, abs=0.05) and c["A"][0] + c["T"][0] == pytest.approx(c["S"][0])


def case(s=(0.7, 0.6, 0.8), r=(-2.5, -2.6, -2.4), covered=0.95, a=(0.7, 0.6, 0.8), t=(0.0, -0.1, 0.1)):
    return {"S": s, "R": r, "couverture": covered, "A": a, "T": t}


HIGH, NONE = (0.5, 0.31, 0.7), (0.1, 0.0, 0.2)


@pytest.mark.parametrize("a, t, expected", [
    (HIGH, NONE, sc.RUNNING), (NONE, HIGH, sc.AIMING), (NONE, NONE, sc.SHARED), (HIGH, HIGH, sc.SHARED), ((0.49, 0.4, 0.6), NONE, sc.SHARED), ((0.6, 0.30, 0.9), NONE, sc.SHARED),
    (NONE, (0.49, 0.4, 0.6), sc.SHARED), (NONE, (0.6, 0.30, 0.9), sc.SHARED)])
def test_seuils_de_l_axe_et_du_travers(a, t, expected):
    assert sc.carrier({"base": case(a=a, t=t)}) == expected
    assert sc.carrier({"base": case(a=a, t=t), "b": case(a=NONE, t=NONE)}) == sc.SHARED


def test_elan_dit_s_il_tient_quand_la_vitesse_s_eteint():
    """Vols de 1 s : l'élan éteint en garde 63 %. Tout en élan : S éteint 0,37 ; 80 % en élan : 0,49 ; un peu moins : au-dessus de la moitié."""
    for drift, word in ((2.4, "robuste"), (1.9, "non robuste")):
        text = sc.report(matches(20, 2.0, drift), matches(20, -0.5, 0.0, seed=2))
        assert f"VERDICT : {sc.MOMENTUM} (vitesse tenue ; {word} si l'élan s'éteint)" in text


@pytest.mark.parametrize("c, expected", [
    (case(), sc.CORRECTION), (case(s=(0.5, 0.31, 0.7)), sc.CORRECTION), (case(s=(0.49, 0.4, 0.58)), sc.UNCLEAR), (case(s=(0.6, 0.30, 0.9)), sc.UNCLEAR),
    (case(s=(0.2, 0.1, 0.29)), sc.MOMENTUM), (case(s=(0.2, 0.1, 0.30)), sc.UNCLEAR), (case(s=(-0.4, -0.6, -0.2)), sc.MOMENTUM), (case(covered=0.79), sc.UNREAD),
    (case(covered=0.80), sc.CORRECTION), (case(r=(-1.2, -1.4, -1.0)), sc.UNREAD), (case(r=(-1.2, -1.4, -1.01)), sc.CORRECTION), (case(r=(2.5, 2.4, 2.6)), sc.UNREAD)])
def test_seuils_de_la_regle(c, expected):
    assert sc.cause(c) == expected


def test_un_cas_en_desaccord_ou_illisible_rend_la_lecture_ambigue():
    low = case(s=(0.2, 0.1, 0.25))
    assert sc.verdict({"base": case(), "b": low}) == sc.UNCLEAR == sc.verdict({"base": case(), "b": case(covered=0.5)})
    assert sc.verdict({"base": case(covered=0.5), "b": case()}) == sc.UNREAD and sc.verdict({"base": case(), "b": case()}) == sc.CORRECTION


def test_chaque_cas_qui_vote_lit_ses_propres_lignes():
    ours = [{"passes": {"base": [row(rapprochement=5.0, **{"élan 3": 1.0, "élan 5": 2.0, "axe 3": 0.5, "axe 5": 1.5})] * 30}}] * 3
    totals = {"base": 0.0, "départ -2": 1.0, "départ +2": 2.0, "réception -2": 3.0, "réception +2": 4.0}
    real = [{"passes": {k: [row(rapprochement=v)] * 30 for k, v in totals.items()}}] * 3
    cases = sc.voting(ours, real)
    assert {n: c["R"][0] for n, c in cases.items()} == pytest.approx({
        "base": -5.0, "vitesse lue sur 0,5 s": -5.0, "réel décalé de -2 images, départ": -4.0, "réel décalé de +2 images, départ": -3.0,
        "réel décalé de -2 images, réception": -2.0, "réel décalé de +2 images, réception": -1.0})
    assert cases["base"]["élan"][0] == pytest.approx(-1.0) and cases["vitesse lue sur 0,5 s"]["élan"][0] == pytest.approx(-2.0)
    assert cases["base"]["axe"][0] == pytest.approx(-0.5) and cases["vitesse lue sur 0,5 s"]["axe"][0] == pytest.approx(-1.5)


def test_a_passe_egale_distance_duree_et_tiers():
    t = sc.table([row(écart=v, durée=d, tiers=k) for v, d, k in ((9.99, 1.0, 1), (10.0, 1.0, 1), (10.0, 1.1, 1), (10.0, 1.09, 1), (10.0, 1.0, 2))])
    a = sc.by_pass(t)
    assert a[1] == a[3] and len(set(a)) == 4

    def side(far):
        return [{"passes": {"base": [row(écart=25.0, rapprochement=4.0)] * far + [row(écart=8.0, rapprochement=1.0)] * (60 - far)}}] * 4
    e, r = sc.variant(side(20), "base"), sc.variant(side(40), "base")
    assert sc.split(e, r)["R"][0] == pytest.approx(0.0) and sc.split(e, r, cells=se.together)["R"][0] == pytest.approx(1.0)


def test_elan_qui_s_eteint():
    t = sc.table([row(durée=2.0, **{"élan 3": 4.0}), row(durée=0.0, **{"élan 3": 0.0}), row(durée=0.01, **{"élan 3": 1.0})])
    assert sc.faded(t) == pytest.approx([2.0 * (1.0 - math.exp(-2.0)), 0.0, 1.0], abs=0.01)


def test_chaque_valeur_affichee_sous_son_nom():
    """Valeurs toutes différentes, constantes par camp : chaque ligne montre la sienne, au moteur et au réel."""
    def side(rows, aims):
        return [{"passes": {k: rows * 30 for k in NAMES}, "sans course": n, "visées": aims} for n in (1, 2)]
    ours = side([row(**{"durée": 1.25, "écart": 13.0, "rapprochement": 9.0, "élan 3": 2.0, "élan 5": 3.0, "axe 3": 4.0, "axe 5": 5.0,
                        "vers le passeur": 6.5, "élan vers le passeur": 0.75, "vitesse": 7.0})], [[0.1, 0.2, 0.3], [0.3, 0.4, 0.5]])
    real = side([row(**{"durée": 1.5, "écart": 14.0, "rapprochement": 1.0, "élan 3": 0.6, "élan 5": 0.5, "axe 3": 0.25, "axe 5": 0.2,
                        "vers le passeur": -1.0, "élan vers le passeur": 0.5, "vitesse": 8.0})], [])
    lines = [" ".join(re.sub(r" \[[^]]*\]", "", l).split()) for l in sc.report(ours, real).splitlines()]
    assert lines[0] == "2 matchs du moteur, 2 réels ; 60 et 60 passes lues, 3 et 3 sans course ou sans adversaire suivi"
    start = lines.index("rapprochement (m) moteur +9.00 ; réel +1.00")
    assert lines[start:] == [
        "rapprochement (m) moteur +9.00 ; réel +1.00", "dont élan moteur +2.00 ; réel +0.60", "dont correction moteur +7.00 ; réel +0.40",
        "dont correction dans l'axe du ballon moteur +4.00 ; réel +0.25", "vitesse au départ (m/s) moteur +7.00 ; réel +8.00",
        "dont vers l'adversaire (m/s) moteur +1.60 ; réel +0.40", "déplacement vers le passeur (m) moteur +6.50 ; réel -1.00",
        "dont élan, vers le passeur moteur +0.75 ; réel +0.50", "dont correction, vers le passeur moteur +5.75 ; réel -1.50",
        "distance passeur-receveur au départ (m) moteur +13.00 ; réel +14.00", "durée du vol (s) moteur +1.25 ; réel +1.50",
        "à passe égale, vers le passeur, réel − moteur : élan -0.25 ; correction -7.25",
        "moteur, 4 passes : point visé, au-delà de sa place prévue par l'élan, dans l'axe (m) +0.20",
        "moteur, 4 passes : point visé, à côté de cette place, en travers (m) +0.30", "moteur, 4 passes : ballon pris avant le point visé (m) +0.40"]
    base = next(l for l in lines if l.startswith("base "))
    assert base.startswith("base rapprochement -8.00 ; élan -1.40 ; correction -6.60 ; dont axe du ballon -3.75 ; S 0.82 ; A 0.47 ; T 0.36 ; couverture 1.00")


def test_chaque_lecture_sans_vote_lit_ses_propres_passes():
    """Une valeur par décalage, par camp de caméra et par tiers : aucune ligne ne prend la place d'une autre."""
    ours = [{"passes": {"base": [row(tiers=k, rapprochement=0.0) for k in range(3)] * 30}, "sans course": 0, "visées": []}] * 2
    shifts = {name: [row(tiers=k, rapprochement=-10.0 - n) for k in range(3)] * 30 for n, name in enumerate(NAMES)}
    shifts["base"] = [row(tiers=k, rapprochement=-20.0 - k - 30.0 * (v == 0) - 60.0 * (o == 0), vu=v, **{"adversaire vu": o})
                      for k in range(3) for v, o in ((1, 1), (0, 1), (1, 0))] * 30  # hors caméra : bien plus loin
    text = sc.report(ours, [{"passes": shifts, "sans course": 0, "visées": []}] * 2)

    def shown(start):
        return float(next(l for l in text.splitlines() if l.strip().startswith(start)).split("rapprochement ")[1].split(" ")[0])
    for n, name in enumerate(NAMES):
        if name != "base":
            when, s = name.split()
            assert shown(f"réel décalé de {s} images, {when}") == -10.0 - n
    assert (shown("tiers 1"), shown("tiers 2"), shown("tiers 3")) == (-50.0, -51.0, -52.0)
    assert shown("receveur vu sur") == -51.0 and shown("adversaire vu au") == -36.0


def test_rapport_complet_et_commandes(tmp_path, monkeypatch, capsys):
    e, r = matches(4, 2.0, 0.0, axis=2.0), matches(4, -0.5, 0.0, seed=2)
    text = sc.report(e, r)
    assert f"VERDICT : {sc.CORRECTION}" in text and text.count("couverture") == 6 + 4 + 4 + 3 and "nan" not in text.split("tiers 1")[0]
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    se.write([m | {"graine": 2 + i} for i, m in reversed(list(enumerate(e)))], str(a))
    sc.main(["reunir", str(a), "--json", str(b)])
    assert [m["graine"] for m in se.load([str(b)])] == [2, 3, 4, 5]
    se.write([m | {"match": str(i)} for i, m in enumerate(r)], str(a))
    sc.main(["lire", "--moteur", str(b), "--reel", str(a)])
    assert text in capsys.readouterr().out
    monkeypatch.setattr(sc, "check_series", lambda start, n: (_ for _ in ()).throw(ValueError(f"{start} {n}")))
    with pytest.raises(ValueError, match="7 2"):
        sc.main(["jouer", "2", "--debut", "7", "--json", "x"])
