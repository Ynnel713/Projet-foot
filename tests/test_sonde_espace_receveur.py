"""Sonde de l'espace du receveur, au départ puis à la réception de la passe (ticket v2-realisme/L190a)."""

from __future__ import annotations

import json
import math
import random
from functools import lru_cache
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from tests.scenes import player
from v2engine import match

Man = se.Man


def row(**values):
    base = dict(durée=1.0, longueur=12.0, tiers=1, d0=8.0, d1=6.0, adversaire=1.0, receveur=1.0, coéquipiers=7.0, poche=0, vus=1)
    return [float((base | values)[c]) for c in se.COLUMNS]


# --- une passe --------------------------------------------------------------------------------------------------------

BEFORE = {"p": Man("home", 40, 30), "r": Man("home", 50, 30), "m": Man("home", 60, 40), "g": Man("home", 2, 34, True),
          "a": Man("away", 50, 38), "b": Man("away", 60, 30), "k": Man("away", 51, 30, True)}
AFTER = BEFORE | {"r": Man("home", 53, 30), "b": Man("away", 56, 30), "a": Man("away", 50, 36)}


def test_une_passe_lue_du_depart_a_la_reception():
    f = dict(zip(se.COLUMNS, se.facts("p", "r", BEFORE, AFTER, 1.2)))
    assert (f["durée"], f["longueur"], f["tiers"]) == (1.2, 13.0, 1)
    assert (f["d0"], f["d1"]) == (8.0, 3.0)  # a au départ, b à la réception ; le gardien adverse (1 m) ne compte pas
    assert (f["adversaire"], f["receveur"]) == (4.0, 3.0)  # b, de 10 à 3 m : 4 m de lui, 3 m du receveur
    assert f["coéquipiers"] == pytest.approx((8.0 + 10.0) / 2.0)  # r et m, ni le passeur, ni le gardien
    assert f["poche"] == 0 and f["vus"] == 1


def test_distances_plafonnees_et_adversaire_inconnu_au_depart():
    far = {"p": Man("home", 40, 30), "r": Man("home", 50, 30), "a": Man("away", 90, 30)}
    f = dict(zip(se.COLUMNS, se.facts("p", "r", far, far | {"n": Man("away", 52, 30)}, 1.0)))
    assert (f["d0"], f["d1"], f["coéquipiers"]) == (15.0, 2.0, 15.0) and math.isnan(f["adversaire"]) and math.isnan(f["receveur"])


def test_plafond_a_la_reception_et_zone_lue_a_la_reception():
    f = dict(zip(se.COLUMNS, se.facts("p", "r", BEFORE, BEFORE | {"r": Man("home", 80, 34), "a": Man("away", 40, 34), "b": Man("away", 40, 30)}, 1.0)))
    assert (f["d0"], f["d1"], f["poche"]) == (8.0, 15.0, 1)


@pytest.mark.parametrize("missing", ["passeur", "receveur au départ", "receveur à l'arrivée", "adversaires"])
def test_photo_incomplete_pas_de_ligne(missing):
    before, after = dict(BEFORE), dict(AFTER)
    if missing == "passeur":
        del before["p"]
    elif missing == "receveur au départ":
        del before["r"]
    elif missing == "receveur à l'arrivée":
        del after["r"]
    else:
        before = {n: m for n, m in before.items() if m.team == "home"}
    assert se.facts("p", "r", before, after, 1.0) is None


@pytest.mark.parametrize("which", ["départ", "réception"])
def test_adversaire_le_plus_proche_hors_camera(which):
    before, after = dict(BEFORE), dict(AFTER)
    if which == "départ":
        before["a"] = before["a"]._replace(seen=False)
    else:
        after["b"] = after["b"]._replace(seen=False)
    assert se.facts("p", "r", before, after, 1.0)[se.C["vus"]] == 0
    assert se.facts("p", "r", BEFORE | {"b": BEFORE["b"]._replace(seen=False)}, AFTER, 1.0)[se.C["vus"]] == 1  # pas le plus proche au départ


def test_tiers_et_zone_devant_la_surface_dans_le_sens_de_l_attaque():
    assert [se.third(Man("home", x, 30)) for x in (-1, 10, 50, 90, 105)] == [0, 0, 1, 2, 2]
    assert [se.third(Man("away", x, 30)) for x in (10, 90)] == [2, 0]
    assert se.in_pocket(Man("home", 80, 34)) and se.in_pocket(Man("away", 25, 34))
    assert not any(se.in_pocket(Man("home", x, y)) for x, y in ((25, 34), (90, 34), (70, 34), (80, 20), (80, 48)))


def test_passe_manquee_vers_le_receveur_vise():
    assert se.missed("p", "r", BEFORE) == [10.0, 1, 8.0]
    assert se.missed("p", "g", BEFORE) is None and se.missed("p", "x", BEFORE) is None and se.missed("x", "r", BEFORE) is None


# --- sonde du moteur --------------------------------------------------------------------------------------------------

class Scene:
    """Faux moteur : `_execute` note l'appel, la sonde regarde autour."""

    def __init__(self, monkeypatch):
        self.calls = []
        monkeypatch.setattr(match, "_execute", lambda *a, **k: self.calls.append((a, k)) or "rendu")
        monkeypatch.setattr(match, "_play_restart", lambda act: act())
        self.probe = se.PassProbe(1, keep_cases=True)
        self.restore = self.probe.install()
        self.men = [player("p", x=40, y=30), player("r", x=50, y=30), player("m", x=60, y=40), player("g", x=2, poste="GK"),
                    player("a", "away", 50, 38), player("k", "away", 103, poste="GK")]
        self.ball = SimpleNamespace(holder=None, restart=None, box_restart_taker=None)

    def who(self, name):
        return next(p for p in self.men if p.name == name)

    def act(self, holder="p", now=1.0, to="r", kind="pass", lost=False, header=None, set_piece=False, lofted=False, cross=False):
        action = SimpleNamespace(kind=kind, target=self.who(to), lofted=lofted, cross=cross)
        return match._execute(self.ball, self.who(holder), action, self.men, [], None, None, now, set_piece, None, None, lost, None, header)

    def look(self, now, holder=None, restart=None, goal=None):
        self.ball.holder, self.ball.restart = holder, restart
        self.probe(now, self.men, self.ball, goal)


@pytest.fixture
def scene(monkeypatch):
    s = Scene(monkeypatch)
    yield s
    s.restore()


def test_reception_au_premier_pas_ou_un_coequipier_tient_le_ballon(scene):
    assert scene.act(now=1.0) == "rendu" and len(scene.calls) == 1
    scene.look(1.0)
    scene.look(1.5)
    scene.who("a").position = scene.who("r").position + (scene.who("a").position - scene.who("r").position) * 0.5
    scene.look(2.0, "r")
    scene.look(2.1, "m")
    assert [r[:5] for r in scene.probe.rows] == [[1.0, 10.0, 1, 8.0, 4.0]] and len(scene.probe.blurred) == 1
    assert scene.probe.cases[0][:4] == (1.0, 2.0, "p", "r") and not scene.probe.missed


def test_passe_rejouee_dans_le_meme_pas_compte_comme_recue(scene):
    state = random.getstate()
    scene.act(now=1.0)
    scene.act("r", now=1.6, to="m")
    scene.look(2.4, "m")
    assert random.getstate() == state  # le bruit de lecture ne touche pas au hasard du match
    assert [(r[0], r[1]) for r in scene.probe.rows] == [(0.6, 10.0), (0.8, round(math.hypot(10, 10), 2))]


@pytest.mark.parametrize("how", ["adversaire", "arrêt", "but"])
def test_passe_manquee(scene, how):
    scene.act()
    scene.look(1.8, "a" if how == "adversaire" else None, "touche" if how == "arrêt" else None, "home" if how == "but" else None)
    assert scene.probe.missed == [[10.0, 1, 8.0]] and not scene.probe.rows


def test_gardien_receveur_et_passeur_qui_reprend_ne_comptent_pas(scene):
    scene.act()
    scene.look(1.0, "p")  # encore porteur au pas de la passe
    assert scene.probe.open is not None
    scene.look(1.8, "g")
    scene.act(now=3.0)
    scene.look(3.5, "p")
    assert not scene.probe.rows and not scene.probe.missed
    assert scene.probe.counts == {"passes": 2, "reçues par le gardien": 1, "reprises par le passeur": 1}


@pytest.mark.parametrize("other", [dict(lost=True), dict(header=(1.0, 2.0, 3.0)), dict(set_piece=True), dict(lofted=True), dict(cross=True), dict(kind="shot"),
                                   dict(kind="dribble")])
def test_seules_les_passes_au_pied_au_sol_du_jeu(scene, other):
    scene.act(**other)
    scene.look(1.8, "r")
    assert not scene.probe.rows and scene.probe.counts["passes"] == 0


def test_remise_en_jeu_main_du_gardien_et_coup_franc_dans_la_surface_ecartes(scene):
    match._play_restart(scene.act)
    scene.look(1.5, "r")
    scene.who("p").in_hands = True
    scene.act(now=2.0)
    scene.who("p").in_hands = False
    scene.ball.box_restart_taker = "p"
    scene.act(now=3.0)
    assert scene.probe.counts["passes"] == 0
    scene.ball.box_restart_taker = None
    scene.act(now=4.0)
    assert scene.probe.counts["passes"] == 1


def test_un_tir_du_receveur_ferme_la_passe(scene):
    scene.act(now=1.0)
    scene.act("p", now=1.5, kind="clearance")  # rejouée par le passeur : la première n'a pas de réception
    scene.look(2.0, "r")
    assert not scene.probe.rows


@lru_cache(maxsize=None)
def short_match(probe=True):
    return se.play(4, duration_minutes=4.0, probe=probe, keep_cases=True)


def test_la_sonde_ne_change_pas_le_match_et_rend_le_moteur():
    before = match._execute, match._play_restart
    assert short_match()["empreinte"] == short_match(False)["empreinte"]
    assert before == (match._execute, match._play_restart)


def test_les_comptes_se_tiennent_et_le_bruit_ne_touche_que_les_places():
    out = short_match()
    rows, noisy, counts = out["passes"]["base"], out["passes"]["bruit"], out["comptes"]
    assert len(rows) > 15 and len(rows) == len(noisy) == len(out["cas"])
    assert counts["passes"] - 1 <= len(rows) + len(out["manquées"]) + counts["reçues par le gardien"] + counts["reprises par le passeur"] <= counts["passes"]
    assert [r[0] for r in rows] == [r[0] for r in noisy] and rows != noisy
    assert 0.3 < np.std([a[3] - b[3] for a, b in zip(rows, noisy)]) < 2.0


# --- suivi réel -------------------------------------------------------------------------------------------------------

def event(start, stop, who, **values):
    base = dict(event_type="player_possession", frame_start=start, frame_end=stop, player_id=who, team_id="1", period="1", start_type="pass_reception",
                end_type="pass", is_header="False", hand_pass="False", pass_outcome="successful", player_targeted_id="", game_interruption_before="",
                team_in_possession_phase_type="create")
    return {k: str(v) for k, v in (base | values).items()}


def test_filtres_des_possessions_reelles():
    a = event(0, 10, 1)
    assert se.ordinary_pass(a)
    assert not any(se.ordinary_pass(a | c) for c in ({"end_type": "shot"}, {"start_type": "unknown"}, {"is_header": "True"}, {"hand_pass": "True"}))
    b = event(20, 30, 2)
    assert se.received(a, b)
    assert not any(se.received(a, b | c) for c in ({"period": "2"}, {"team_id": "2"}, {"player_id": "1"}, {"start_type": "throw_in_reception"}))
    assert not se.after_stoppage(a) and se.after_stoppage(a | {"game_interruption_before": "throw_in_for"})
    assert se.after_stoppage(a | {"team_in_possession_phase_type": "set_play"})


def test_ballon_au_sol_pendant_la_premiere_seconde():
    z = {k: 0.2 for k in range(40)}
    assert se.on_ground(z, 10, 30) and se.on_ground(z | {21: 3.0}, 10, 30) and se.on_ground(z | {15: 3.0}, 10, 14)
    assert not se.on_ground(z | {20: 1.0}, 10, 30) and not se.on_ground({}, 10, 30) and se.on_ground(z | {12: None}, 10, 30)


def real_scene(monkeypatch, events, move=None, z=None):
    """Passeur 1, receveur 2, coéquipier 3, gardien 4 ; adversaire 8 qui avance d'un mètre toutes les dix images, gardien adverse 9."""
    def men(k):
        out = {"1": (40, 30), "2": (50, 30), "3": (60, 40), "4": (2, 34), "8": (50, 40 - 0.1 * k), "9": (50, 31)}
        return tuple(sr.Player(i, "home" if i < "8" else "away", *xy, (i, k) not in (move or ()), "GK" if i in "49" else "CM") for i, xy in out.items())
    monkeypatch.setattr(se, "possessions", lambda mid: events)
    monkeypatch.setattr(se, "ball_heights", lambda mid: {k: 0.1 for k in range(80)} | (z or {}))
    monkeypatch.setattr(sr, "read_skillcorner", lambda mid: (sr.Frame("s", mid, 1, k / 10, None, men(k), None, None, None, k) for k in range(80)))
    return se.real_match("x", keep_cases=True)


def test_match_reel_une_passe_et_ses_decalages(monkeypatch):
    out = real_scene(monkeypatch, [event(10, 20, 1), event(32, 40, 2, end_type="shot")])
    base = dict(zip(se.COLUMNS, out["passes"]["base"][0]))
    assert (base["durée"], base["longueur"], base["d0"], base["d1"]) == (1.2, 10.0, 8.0, 6.8)
    assert {n: (r[0][0], r[0][3], r[0][4]) for n, r in out["passes"].items()} == {
        "base": (1.2, 8.0, 6.8), "sans arrêt": (1.2, 8.0, 6.8), "départ -5": (1.7, 8.5, 6.8), "départ -2": (1.4, 8.2, 6.8), "départ +2": (1.0, 7.8, 6.8),
        "départ +5": (0.7, 7.5, 6.8), "réception -5": (0.7, 8.0, 7.3), "réception -2": (1.0, 8.0, 7.0), "réception +2": (1.4, 8.0, 6.6),
        "réception +5": (1.7, 8.0, 6.3)}
    assert out["cas"][0][:4] == (20, 32, "1", "2")


@pytest.mark.parametrize("change", ["receveur non vu au départ", "receveur non vu à la réception", "ballon en l'air", "gardien receveur", "tête"])
def test_match_reel_passes_ecartees(monkeypatch, change):
    a, b, kw = event(10, 20, 1), event(32, 40, 2), {}
    if change.startswith("receveur"):
        kw["move"] = {("2", 20 if "départ" in change else 32)}
    elif change == "ballon en l'air":
        kw["z"] = {25: 2.0}
    elif change == "gardien receveur":
        b = event(32, 40, 4)
    else:
        a["is_header"] = "True"
    out = real_scene(monkeypatch, [a, b], **kw)
    assert out["passes"] == {} and out["manquées"] == []


def test_match_reel_suite_d_arret_et_passe_manquee(monkeypatch):
    a, b = event(10, 20, 1, game_interruption_before="throw_in_for"), event(32, 40, 2, pass_outcome="unsuccessful", player_targeted_id="3.0")
    out = real_scene(monkeypatch, [a, b, event(50, 60, 8, team_id="2", start_type="pass_interception")])
    assert len(out["passes"]["base"]) == 1 and "sans arrêt" not in out["passes"]
    assert out["manquées"] == [[round(math.hypot(10, 10), 2), 1, round(math.hypot(10, 4), 2)]]


# --- lecture ----------------------------------------------------------------------------------------------------------

def matches(n, d0, d1, passes=120, seed=1, spread=0.5, **values):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        shift = rng.gauss(0, 0.1)
        rows = [row(d0=d0 + shift + rng.gauss(0, spread), d1=d1 + shift + rng.gauss(0, spread), **values) for _ in range(passes)]
        out.append({"match": i, "passes": {"base": rows, "bruit": rows, "sans arrêt": rows, **{f"{w} {s:+d}": rows for w in ("départ", "réception") for s in se.SHIFTS}},
                    "manquées": [[12.0, 1, 5.0]]})
    return out


@pytest.mark.parametrize("ours, real, expected", [((8, 4), (8, 7), se.DURING), ((5, 4), (8, 7), se.BEFORE), ((8, 6.5), (8, 7), se.FLAWLESS), ((6.8, 4), (8, 7), se.DURING),
                                                  ((6.2, 4), (8, 7), se.UNCLEAR), ((8, 6), (8, 7), se.UNCLEAR)])
def test_chaque_verdict_est_atteignable(ours, real, expected):
    cases = se.voting(matches(36, *ours), matches(20, *real, seed=2))
    assert len(cases) == 11 and se.verdict(cases) == expected
    assert cases["base"]["E"][0] == pytest.approx(real[1] - ours[1], abs=0.15) and cases["base"]["E0"][0] == pytest.approx(real[0] - ours[0], abs=0.15)


def case(e=(3.0, 2.8, 3.2), v=(0.6, 0.5, 0.7), covered=0.95):
    return {"E0": (1.0, 0.9, 1.1), "E": e, "V": v, "couverture": covered}


@pytest.mark.parametrize("c, expected", [
    (case(), se.DURING), (case(v=(0.5, 0.31, 0.7)), se.DURING), (case(v=(0.49, 0.4, 0.58)), se.UNCLEAR), (case(v=(0.6, 0.30, 0.9)), se.UNCLEAR),
    (case(v=(0.2, 0.1, 0.29)), se.BEFORE), (case(v=(0.2, 0.1, 0.30)), se.UNCLEAR), (case(e=(0.8, 0.6, 0.99)), se.FLAWLESS), (case(e=(0.8, 0.6, 1.0)), se.UNCLEAR), (case(e=(0.8, 0.6, 1.2)), se.UNCLEAR), (case(e=(1.2, 1.0, 1.4)), se.UNCLEAR),
    (case(covered=0.79), se.UNREAD), (case(covered=0.80), se.DURING)])
def test_seuils_de_la_regle(c, expected):
    assert se.moment(c) == expected


def test_un_seul_cas_en_desaccord_rend_la_lecture_ambigue_et_l_extension_ne_sert_qu_au_manque_de_matchs():
    other = case(v=(0.2, 0.1, 0.25))
    assert se.verdict({"base": case(), "b": other}) == se.UNCLEAR and not se.extend({"base": case(), "b": other})
    assert se.verdict({"base": case(e=(0.8, 0.6, 0.9)), "b": other}) == se.FLAWLESS
    assert se.verdict({"base": case(covered=0.5), "b": case()}) == se.UNREAD
    assert se.extend({"base": case(v=(0.4, 0.29, 0.51))}) and not se.extend({"base": case(v=(0.4, 0.31, 0.49))})
    assert se.extend({"base": case(e=(1.2, 0.9, 1.5))}) and not se.extend({"base": case()})


def test_chaque_cas_qui_vote_lit_ses_propres_lignes():
    """Une valeur différente par relevé : un cas branché sur les lignes d'un autre se voit."""
    def lines(short, long, n_short=90, n_long=30, **values):
        return [row(longueur=8.0, d1=short, **values)] * n_short + [row(longueur=25.0, d1=long, **values)] * n_long
    ours = [{"passes": {"base": lines(4.0, 3.0), "bruit": lines(2.0, 2.0)}}] * 3
    alone = {"sans arrêt": 9.0, "départ -2": 10.0, "réception -2": 11.0, "départ +2": 12.0, "réception +2": 13.0}
    real = [{"passes": {"base": lines(5.0, 8.0, 30, 60, vus=1) + lines(6.0, 8.0, 30, 0, vus=0), **{k: lines(v, v) for k, v in alone.items()}}}] * 3
    cases = {n: c["E"][0] for n, c in se.voting(ours, real).items()}
    assert cases == pytest.approx({
        "base": 0.75 * 1.5 + 0.25 * 5.0, "réel, adversaire le plus proche vu par la caméra": 0.75 * 1.0 + 0.25 * 5.0,
        "réel, sans les suites d'arrêt": 9.0 - 3.75, "réel décalé de -2 images, départ": 10.0 - 3.75, "réel décalé de -2 images, réception": 11.0 - 3.75,
        "réel décalé de +2 images, départ": 12.0 - 3.75, "réel décalé de +2 images, réception": 13.0 - 3.75, "bruit de 1 m sur le moteur": 0.75 * 3.5 + 0.25 * 6.0,
        "pondéré par les passes réelles": 0.5 * 1.5 + 0.5 * 5.0, "longueur et tiers égaux, sans la durée": 0.75 * 1.5 + 0.25 * 5.0,
        "toutes passes confondues": 6.75 - 3.75})


@pytest.mark.parametrize("ours, real, covered", [(20, 20, 1.0), (19, 20, 0.0), (20, 19, 0.0)])
def test_une_case_compte_a_partir_de_vingt_passes_de_chaque_cote(ours, real, covered):
    e, r = (se.variant([{"passes": {"base": [row()] * n}}], "base") for n in (ours, real))
    assert se.split(e, r)["couverture"] == covered


def test_un_autre_cas_trop_peu_couvert_rend_la_lecture_ambigue():
    assert se.verdict({"base": case(), "b": case(covered=0.79)}) == se.UNCLEAR


def test_a_passe_egale_la_repartition_ne_compte_plus():
    """Même espace dans chaque case ; le réel joue plus de passes longues, plus libres."""
    def side(n, long, seed):
        return [{"passes": {"base": [row(longueur=25.0, d0=10.0, d1=9.0)] * long + [row(longueur=8.0, d0=5.0, d1=4.0)] * (60 - long)}} for _ in range(n)]
    e, r = se.variant(side(4, 20, 1), "base"), se.variant(side(4, 40, 2), "base")
    assert se.split(e, r)["E"][0] == pytest.approx(0.0) and se.split(e, r, cells=se.together)["E"][0] == pytest.approx(5.0 * 20 / 60)


def test_ponderation_par_nos_passes_ou_par_les_vraies_et_cases_trop_petites():
    ours = [{"passes": {"base": [row(longueur=8.0, d1=4.0)] * 90 + [row(longueur=25.0, d1=4.0)] * 30 + [row(longueur=40.0)] * 5}}] * 3
    real = [{"passes": {"base": [row(longueur=8.0, d1=5.0)] * 30 + [row(longueur=25.0, d1=8.0)] * 90 + [row(longueur=40.0)]}}] * 3
    e, r = se.variant(ours, "base"), se.variant(real, "base")
    assert se.split(e, r)["E"][0] == pytest.approx(0.75 * 1.0 + 0.25 * 4.0) and se.split(e, r, real_weights=True)["E"][0] == pytest.approx(0.25 + 3.0)
    assert se.split(e, r)["couverture"] == pytest.approx(120 / 125)
    assert se.split(e, se.variant([{"passes": {"base": [row(longueur=33.0)]}}], "base"))["couverture"] == 0.0


def test_cases_de_longueur_de_duree_et_de_tiers():
    t = se.table([row(longueur=v, durée=d, tiers=k) for v, d, k in ((9.99, 1.0, 1), (10.0, 1.0, 1), (10.0, 1.1, 1), (10.0, 1.09, 1), (10.0, 1.0, 2))])
    a = se.by_pass(t)
    assert a[1] == a[3] and len(set(a)) == 4
    assert len(set(se.by_start(se.table([row(d0=1.9), row(d0=2.0), row(d0=3.9), row(d0=9.0), row(d0=14.0)])))) == 3


def test_ballon_plus_lent_vu_par_le_cas_sans_la_duree():
    """À durée égale, même perte des deux côtés ; notre ballon met plus longtemps : la perte en plus ne se voit que sans la durée."""
    slow, fast = [row(durée=1.8, d0=9.0, d1=5.0)], [row(durée=0.9, d0=9.0, d1=7.0)]
    e = se.variant([{"passes": {"base": slow * 90 + fast * 30}}] * 4, "base")
    r = se.variant([{"passes": {"base": slow * 30 + fast * 90}}] * 4, "base")
    assert se.split(e, r)["E"][0] == pytest.approx(0.0) and se.split(e, r, cells=se.by_length)["E"][0] == pytest.approx(1.0)
    assert len(set(se.by_length(se.table([row(longueur=9.0), row(longueur=11.0), row(longueur=9.0, tiers=2), row(longueur=9.0, durée=3.0)])))) == 3
    cases = se.voting(*[[{"passes": {n: rows for n in ("base", "bruit", "sans arrêt", *(f"{w} {s:+d}" for w in ("départ", "réception") for s in (-2, 2)))}}] * 4
                        for rows in (slow * 90 + fast * 30, slow * 30 + fast * 90)])
    assert cases["longueur et tiers égaux, sans la durée"]["E"][0] == pytest.approx(1.0) and cases["base"]["E"][0] == pytest.approx(0.0)


def test_rapport_complet():
    text = se.report(matches(6, 8, 4), matches(5, 8, 7, seed=2, poche=1))
    assert f"VERDICT : {se.DURING}" in text and text.count("couverture") >= 11 and "devant la surface" in text


def test_fichiers_lus_une_seule_fois_et_graines_reservees(tmp_path, monkeypatch):
    path = tmp_path / "a.json"
    path.write_text(json.dumps({"matchs": [{"graine": 5, "passes": {}}, {"graine": 3, "passes": {}}]}), encoding="utf-8")
    with pytest.raises(AssertionError):
        se.load([str(path), str(path)])
    se.main(["reunir", str(path), "--json", str(tmp_path / "b.json")])
    assert [r["graine"] for r in se.load([str(tmp_path / "b.json")])] == [3, 5]
    monkeypatch.setattr(se, "check_series", lambda start, n: (_ for _ in ()).throw(ValueError(f"{start} {n}")))
    with pytest.raises(ValueError, match="7 2"):
        se.main(["jouer", "2", "--debut", "7", "--json", "x"])
