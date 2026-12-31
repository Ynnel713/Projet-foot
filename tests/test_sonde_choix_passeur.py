"""Sonde du choix du passeur (ticket v2-realisme/L190d, étape 1) : gênes calculées à la main, choix retrouvés sur des passes fabriquées, relevé au moteur."""
import math
import random

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se

LAW = (0.2, 0.08)


def man(team, x, y, keeper=False, seen=True):
    return se.Man(team, x, y, keeper, seen)


def scene(**extra):
    return {"P": man("home", 40, 34), "R": man("home", 50, 34), "S": man("home", 40, 54), "G": man("home", 2, 34, True),
            "a": man("away", 50, 40), "k": man("away", 103, 34, True)} | extra


def moved(men, **shifts):
    """La même image, `SPEED_FRAMES` plus tôt : chaque joueur nommé a la vitesse donnée (m/s)."""
    dt = cp.SPEED_FRAMES / se.FRAMES_PER_S
    return {n: m._replace(x=m.x - shifts.get(n, (0, 0))[0] * dt, y=m.y - shifts.get(n, (0, 0))[1] * dt) for n, m in men.items()}


def line(rows, k, name):
    return rows[k][cp.C[name]]


def test_une_ligne_par_coequipier_de_champ_et_un_seul_choisi():
    rows = cp.candidates("P", "R", scene(), scene(), LAW)
    assert [r[0] for r in rows] == [1.0, 0.0]
    assert line(rows, 0, "longueur") == 10 and line(rows, 0, "angle") == 0 and line(rows, 1, "angle") == 90
    assert line(rows, 0, "adversaire") == 6 and line(rows, 0, "actuelle") == 0.0


def test_l_angle_se_lit_dans_le_sens_de_l_attaque():
    men = {n: m._replace(team="away" if m.team == "home" else "home") for n, m in scene().items()}
    assert line(cp.candidates("P", "R", men, men, LAW), 0, "angle") == 180


def test_passe_illisible():
    assert cp.candidates("P", "G", scene(), scene(), LAW) is None
    assert cp.candidates("P", "a", scene(), scene(), LAW) is None
    assert cp.candidates("P", "absent", scene(), scene(), LAW) is None


def test_gene_prolongee_suit_l_adversaire_lance():
    men = scene()
    still = cp.candidates("P", "R", men, men, LAW)
    coming = cp.candidates("P", "R", men, moved(men, a=(0.0, -3.0)), LAW)
    assert line(still, 0, "prolongée") == 0.0
    assert line(coming, 0, "prolongée") == pytest.approx(1 - (6 - 3.0 * 1.0) / 5, abs=1e-3)  # vol : 0,2 + 0,08 x 10 = 1 s
    assert line(coming, 0, "actuelle") == 0.0


def test_temps_libre_compare_l_adversaire_au_ballon():
    from v2engine.geometry import Vec2
    from v2engine.movement import time_to_reach_s
    men = scene()
    rows = cp.candidates("P", "R", men, men, LAW)
    free = time_to_reach_s(cp.runner(50, 40, 0, 0), Vec2(50, 34), 0.3) - 1.0
    assert line(rows, 0, "temps libre") == pytest.approx(1 - free / 1.7, abs=1e-3)
    far = scene(a=man("away", 90, 60))
    assert line(cp.candidates("P", "R", far, far, LAW), 0, "temps libre") == 0.0
    close = scene(a=man("away", 51, 34))
    assert line(cp.candidates("P", "R", close, close, LAW), 0, "temps libre") == 1.0


def test_la_course_du_receveur_deplace_la_rencontre():
    server, mate = man("home", 40, 34), man("home", 50, 34)
    t, x, y = cp.meeting(server, mate, (2.0, 0.0), LAW)
    assert t == pytest.approx(LAW[0] + LAW[1] * (x - 40), abs=0.01) and x == pytest.approx(50 + 2 * t, abs=0.05) and y == 34


def test_adversaire_du_trajet():
    server, mate = man("home", 40, 34), man("home", 60, 34)
    assert cp.off_path(server, mate, [man("away", 50, 35.5), man("away", 45, 40)]) == 1.5
    assert cp.off_path(server, mate, [man("away", 61, 34), man("away", 39, 34)]) == se.CAP_M  # derrière l'un ou l'autre


# --- choix retrouvés -----------------------------------------------------------------------------------------------------------

def invented(rule, matches=8, passes=150, seed=3):
    """Des passes au hasard, choisies selon `rule` (utilité de chaque candidat) ; gênes tirées à part."""
    rng = np.random.default_rng(seed)
    rows = []
    for m in range(matches):
        some = []
        for _ in range(passes):
            n = 8
            d = rng.uniform(0.5, 15, n)
            t = np.zeros((n, len(cp.COLUMNS)))
            t[:, cp.C["longueur"]], t[:, cp.C["angle"]], t[:, cp.C["tiers"]] = rng.uniform(3, 35, n), rng.uniform(0, 180, n), rng.integers(0, 3)
            t[:, cp.C["trajet"]], t[:, cp.C["adversaire"]], t[:, cp.C["vu"]] = rng.uniform(0, 8, n), d, 1.0
            t[:, cp.C["actuelle"]] = np.clip(1 - d / 5, 0, 1)
            t[:, cp.C["prolongée"]], t[:, cp.C["temps libre"]] = rng.uniform(0, 1, n), rng.uniform(0, 1, n)
            u = rule(t) - 0.08 * t[:, cp.C["longueur"]]
            p = np.exp(u - u.max())
            t[rng.choice(n, p=p / p.sum()), 0] = 1.0
            some.append({"candidats": t.tolist(), "reçue": True, "perdue": False})
        rows.append({"match": str(m), "passes": {k: some for k in cp.VOTING}})
    return rows


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 60)


def verdicts(rows):
    cases = {"0": cp.read_choice(rows, "0")}
    return cp.v1(cases), cp.kept_form(cases), cases["0"]


def test_passeur_qui_juge_le_temps_libre():
    far, form, c = verdicts(invented(lambda t: -3.0 * t[:, cp.C["temps libre"]]))
    assert form == "temps libre" and not far
    assert c["poids"]["temps libre"] == pytest.approx(-3.0, abs=0.4)


def test_passeur_qui_juge_la_place_prolongee():
    assert verdicts(invented(lambda t: -3.0 * t[:, cp.C["prolongée"]]))[1] == "prolongée"


def test_passeur_aveugle_au_dela_de_5_m():
    _, form, c = verdicts(invented(lambda t: -3.0 * t[:, cp.C["actuelle"]], matches=16))
    assert form is None and abs(c["tranches"][-1][0]) < 0.2  # 5-8 m et 12 m et plus se valent


def test_passeur_qui_aime_les_joueurs_tres_libres():
    far, _, c = verdicts(invented(lambda t: 0.25 * t[:, cp.C["adversaire"]]))
    assert far and c["tranches"][-1][0] == pytest.approx(0.25 * (13.5 - 6.5), abs=0.5)


def case(far=0.5, a=0.1, c=0.1, versus=0.0):
    def around(v):
        return v, v - 0.05, v + 0.05
    return {"tranches": [around(far)], "gains": {("prolongée", "actuelle"): around(a), ("temps libre", "actuelle"): around(c), ("temps libre", "prolongée"): around(versus)}}


@pytest.mark.parametrize("cases, form", [
    ([case(), case()], "temps libre"), ([case(versus=-0.1), case()], "temps libre"), ([case(versus=-0.1), case(versus=-0.1)], "prolongée"),
    ([case(c=0.0), case()], "prolongée"), ([case(a=0.0), case()], "temps libre"), ([case(a=0.0, c=0.1), case(a=0.1, c=0.0)], None)])
def test_forme_retenue(cases, form):
    assert cp.kept_form(dict(enumerate(cases))) == form


def test_v1_exige_les_trois_cas():
    assert cp.v1({0: case(), 1: case(0.06)}) and not cp.v1({0: case(), 1: case(0.04)})


def test_poids_de_la_gene():
    rng = np.random.default_rng(1)
    rows = []
    for m in range(10):
        some = []
        for _ in range(3000):
            g = rng.uniform()
            t = [0.0] * len(cp.COLUMNS)
            t[0], t[cp.C["vu"]], t[cp.C["temps libre"]] = 1.0, 1.0, g
            some.append({"candidats": [t], "reçue": True, "perdue": bool(rng.uniform() > 0.9 * (1 - 0.3 * g))})
        rows.append({"passes": {"0": some}})
    w = cp.weight(rows, "temps libre")
    assert w["p"][0] == pytest.approx(0.3, abs=0.03) and w["k"][0] == pytest.approx(0.9, abs=0.01) and w["p"][1] < 0.3 < w["p"][2]
    assert w["perdu"][0][0] == pytest.approx(1 - 0.9 * (1 - 0.3 * 0.125), abs=0.02)


def test_poids_a_place_egale_ne_prend_pas_la_perte_due_au_terrain():
    """Le ballon se perd plus haut sur le terrain, où les receveurs sont plus serrés ; la gêne n'y est pour rien."""
    rng = np.random.default_rng(2)
    rows = []
    for m in range(10):
        some = []
        for _ in range(3000):
            third = int(rng.integers(0, 3))
            t = [0.0] * len(cp.COLUMNS)
            t[0], t[cp.C["vu"]], t[cp.C["tiers du receveur"]], t[cp.C["temps libre"]] = 1.0, 1.0, third, rng.uniform(0.3 * third, 0.4 + 0.3 * third)
            some.append({"candidats": [t], "reçue": True, "perdue": bool(rng.uniform() < 0.1 + 0.15 * third)})
        rows.append({"passes": {"0": some}})
    w = cp.weight(rows, "temps libre")
    assert w["p"][0] > 0.3 and abs(w["p égal"][0]) < 0.05


@pytest.mark.parametrize("seed", (1, 2, 3))
def test_un_passeur_qui_ne_regarde_que_la_passe_ne_donne_pas_raison_au_temps_libre(seed):
    """Le temps libre contient la durée du ballon : il ne doit pas gagner parce que le passeur aime les passes courtes."""
    def linked(t):  # gêne liée à la longueur, comme sur les vraies photos
        t[:, cp.C["temps libre"]] = np.clip(0.02 * t[:, cp.C["longueur"]] + 0.4 * t[:, cp.C["temps libre"]], 0, 1)
        return -((t[:, cp.C["longueur"]] - 12) / 9) ** 2 / 2 + 0.08 * t[:, cp.C["longueur"]] - 0.8 * np.cos(np.radians(t[:, cp.C["angle"]]))
    c = cp.read_choice(invented(linked, matches=16, seed=seed), "0")
    assert "temps libre" not in cp.better({"0": c})


def test_passes_visees_reçues_et_non_reçues(monkeypatch):
    def a(k, player, end="pass", outcome="successful", start="pass_reception", target="", team="a"):
        return {"end_type": end, "start_type": start, "is_header": "False", "hand_pass": "False", "frame_start": str(k), "frame_end": str(k + 5), "period": "1",
                "team_id": team, "player_id": player, "pass_outcome": outcome, "player_targeted_id": target}
    monkeypatch.setattr(se, "on_ground", lambda *_: True)
    events = [a(0, "1", target="2"), a(20, "2", target="3.0"), a(40, "9", team="b", start="pass_interception", outcome="unsuccessful", target="8"), a(60, "1", "shot")]
    assert cp.aimed_passes(events, {}) == [(5, "1", "2", 1), (25, "2", "3", None), (45, "9", "8", None)]


def test_lecture_des_adversaires_vus_ecarte_les_autres_candidats():
    rows = invented(lambda t: 0 * t[:, 0], matches=1, passes=2)
    for one in rows[0]["passes"]["0"]:
        for r in one["candidats"]:
            r[cp.C["adversaire vu"]] = 1.0
    first, second = (one["candidats"] for one in rows[0]["passes"]["0"])
    next(r for r in first if r[0] == 1.0)[cp.C["adversaire vu"]] = 0.0
    next(r for r in second if r[0] == 0.0)[cp.C["adversaire vu"]] = 0.0
    assert cp.passes_of(rows, "0", foe_seen=True)[1][0].tolist() == [7]


def test_le_poids_ecarte_les_receveurs_non_vus():
    def one(seen, lost):
        t = [0.0] * len(cp.COLUMNS)
        t[0], t[cp.C["vu"]], t[cp.C["temps libre"]] = 1.0, seen, 0.5
        return {"candidats": [t], "reçue": True, "perdue": lost}
    w = cp.weight([{"passes": {"0": [one(1.0, False), one(0.0, True), one(1.0, False)]}}] * 2, "temps libre")
    assert w["passes"] == [0, 0, 4, 0] and w["perdu"][2][0] == 0.0


def test_un_choisi_non_vu_sort_de_la_lecture_des_joueurs_vus():
    rows = invented(lambda t: 0 * t[:, 0], matches=1, passes=2)
    t = rows[0]["passes"]["0"][0]["candidats"]
    next(r for r in t if r[0] == 1.0)[cp.C["vu"]] = 0.0
    assert len(cp.passes_of(rows, "0")[1][0]) == 1 and len(cp.passes_of(rows, "0", seen_only=False)[1][0]) == 2


def test_seuls_les_joueurs_vus_sont_candidats():
    rows = invented(lambda t: 0 * t[:, 0], matches=1, passes=1)
    t = rows[0]["passes"]["0"][0]["candidats"]
    hidden = next(k for k, r in enumerate(t) if r[0] == 0.0)
    t[hidden][cp.C["vu"]] = 0.0
    assert cp.passes_of(rows, "0")[1][0].tolist() == [7] and cp.passes_of(rows, "0", seen_only=False)[1][0].tolist() == [8]


# --- ballon perdu, au réel ------------------------------------------------------------------------------------------------------

def event(team, start, stop, end="pass", after="", period="1"):
    return {"team_id": team, "frame_start": str(start), "frame_end": str(stop), "end_type": end, "game_interruption_after": after, "period": period}


@pytest.mark.parametrize("events, lost", [
    ([event("a", 0, 10), event("b", 50, 60)], True), ([event("a", 0, 10), event("b", 51, 60)], False),
    ([event("a", 0, 10, "shot"), event("b", 20, 30)], False), ([event("a", 0, 10, "foul_suffered"), event("b", 20, 30)], False),
    ([event("a", 0, 10), event("a", 20, 30, after="throw_in_against")], True), ([event("a", 0, 10), event("a", 20, 30, after="throw_in_for"), event("b", 40, 41)], False),
    ([event("a", 0, 60, after="throw_in_against")], False), ([event("a", 0, 10), event("b", 20, 30, period="2")], False)])
def test_ballon_perdu_dans_les_cinq_secondes(events, lost):
    assert cp.lost_soon(events, 0) is lost


# --- au moteur ------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("events, way", [
    ([event("a", 0, 10, "possession_loss"), event("b", 12, 20)], cp.SELF),
    ([event("a", 0, 10), event("b", 12, 20)], cp.NEXT),
    ([event("a", 0, 10), event("a", 15, 20), event("b", 22, 30)], cp.LATER),
    ([event("a", 0, 10), event("a", 15, 20)], None)])
def test_comment_le_ballon_est_perdu(events, way):
    assert cp.how_lost(events, 0) == way


# --- dernier essai : la place au départ -----------------------------------------------------------------------------------------

def received(rule, matches=12, passes=1500, seed=5):
    """Passes reçues fabriquées ; `rule(adversaire, tiers)` : chance de garder le ballon. Plus haut sur le terrain, les receveurs sont plus serrés."""
    rng, rows = np.random.default_rng(seed), []
    for _ in range(matches):
        some = []
        for _ in range(passes):
            third, t = int(rng.integers(0, 3)), [0.0] * len(cp.COLUMNS)
            near = rng.uniform(0.5, 20 - 5 * third)
            t[0], t[cp.C["vu"]], t[cp.C["tiers du receveur"]], t[cp.C["adversaire"]], t[cp.C["longueur"]] = 1.0, 1.0, third, near, rng.uniform(3, 35)
            some.append({"candidats": [t], "reçue": True, "perdue": bool(rng.uniform() > rule(near, third)), "comment": None})
        rows.append({"passes": {"0": some}})
    return rows


def test_courbe_de_garde_retrouvee_a_place_egale():
    real = (0.70, 0.75, 0.80, 0.85, 0.90)
    c = cp.kept_by_space(received(lambda d, third: real[int(np.searchsorted(cp.FREE_M, d, side="right"))] + 0.08 * (1 - third)))
    level = [v[0] - c["gardé"][-1][0] for v in c["gardé"]]
    assert level == pytest.approx([r - 0.90 for r in real], abs=0.03)
    assert cp.p1({"0": c}) and c["rapport"][-1][0] == 1.0 and sum(c["passes"]) == 18000


def test_pas_de_courbe_quand_seul_le_terrain_compte():
    c = cp.kept_by_space(received(lambda d, third: 0.95 - 0.1 * third))
    assert abs(c["écart"][0]) < 0.03


def test_pas_de_courbe_quand_seul_le_sens_de_la_passe_compte():
    """Un receveur très libre reçoit peu de passes vers l'avant : les pertes de ces passes ne sont pas celles de la place."""
    rng, rows = np.random.default_rng(6), received(lambda d, third: 1.0)
    for one in (p for r in rows for p in r["passes"]["0"]):
        t = one["candidats"][0]
        ahead = rng.uniform() < (0.15 if t[cp.C["adversaire"]] >= 12 else 0.45)
        t[cp.C["angle"]], one["perdue"] = 30.0 if ahead else 90.0, bool(rng.uniform() < (0.4 if ahead else 0.1))
    assert abs(cp.kept_by_space(rows)["écart"][0]) < 0.03


def test_chiffres_connus():
    rows = [{"passes": {"0": [{"candidats": [[1.0 if k == 0 else 0.0] + [0.0] * 4 + [d] + [0.0] * (len(cp.COLUMNS) - 6) for k, d in enumerate(near)], "reçue": got}
                              for near, got in (((9.0, 6.0), True), ((1.0, 30.0), False))]}}]
    assert cp.known_figures(rows) == {"avance de liberté": 1.5, "adversaire au départ": 9.0}


def test_p1_exige_les_trois_cas():
    good, bad = {"écart": (0.05, 0.01, 0.09)}, {"écart": (0.05, -0.01, 0.09)}
    assert cp.p1({"0": good, "-2": good}) and not cp.p1({"0": good, "-2": bad})


def test_p2_mesure_l_ecart_de_preference():
    def liking(k):
        return lambda t: k * (t[:, cp.C["adversaire"]] >= 12.0)
    fond, blind = (cp.preference(invented(liking(k), matches=10, seed=seed), "0", draws) for k, seed, draws in ((2.0, 3, 190), (0.0, 4, 191)))
    gap = cp.p2({"0": fond}, blind)["0"]
    assert gap[1] > 0.5 and gap[0] == pytest.approx(2.0, abs=0.6)
    assert cp.p2({"0": blind}, fond)["0"][2] < 0.0


@pytest.fixture(scope="module")
def played():
    return cp.play(12100, 12.0, keep_cases=True)


def test_le_releve_ne_change_pas_le_match(played):
    from v2engine import match
    before = match._execute
    assert se.play(12100, 12.0, probe=False)["empreinte"] == played["empreinte"]
    assert match._execute is before


def test_les_passes_du_moteur_sont_celles_du_l190a(played):
    ours = [one for one in played["passes"]["0"] if one["reçue"]]
    assert len(ours) == len(played["cas"]) > 20
    for one, (_, _, _, _, row) in zip(ours, played["cas"]):
        chosen = [r for r in one["candidats"] if r[0] == 1.0]
        assert len(chosen) == 1 and len(one["candidats"]) <= 10  # 9, ou 10 si le gardien passe
        assert chosen[0][cp.C["adversaire"]] == pytest.approx(row[se.C["d0"]], abs=0.011)
        everyone = np.mean([r[cp.C["adversaire"]] for r in one["candidats"]])
        assert everyone == pytest.approx(row[se.C["coéquipiers"]], abs=0.02)
    assert any(one["perdue"] for one in ours) and not all(one["perdue"] for one in ours)
    assert all(one["perdue"] is None for one in played["passes"]["0"] if not one["reçue"])
    assert all((one["comment"] in cp.WAYS) is bool(one["perdue"]) for one in played["passes"]["0"])
    assert {one["comment"] for one in ours} > {cp.NEXT, None}
