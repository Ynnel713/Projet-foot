"""Calcul à blanc de la suite imaginée par le passeur (ticket v2-realisme/L190f, DEC-348) : règle à la main, population, verdict, zone saturée."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_offre_choix as oc
from scripts import sonde_passeur_a_blanc as blank
from scripts import sonde_passeur_suite as su
from tests.test_sonde_passeur_a_blanc import man, pass_row
from v2engine import decision as dec
from v2engine import match
from v2engine.danger import danger
from v2engine.geometry import Vec2

HOME = Vec2(1.0, 0.0)


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 40)


def judged(holder, mate, foes, seen=(), share=dec._FOLLOW_UP_SHARE, mode=None, **kw):
    args = (holder, mate, foes, list(seen), holder.team, mode, share, None, 0.3, None, 0.0, 0.0, False)
    out = su.values(*args, **kw)
    assert out[0] == pytest.approx(dec._pass_option(*args, **kw).value, abs=1e-12)
    return out


def reached(monkeypatch, holder, mate, foes, **kw):
    """Valeurs atteintes [moteur, règle], avant la chance de réussite."""
    got = []
    real = dec.option_value
    monkeypatch.setattr(dec, "option_value", lambda h, mode, keep, r, lost: got.append(r) or real(h, mode, keep, r, lost))
    su.values(holder, mate, foes, [], holder.team, None, dec._FOLLOW_UP_SHARE, None, 0.3, None, 0.0, 0.0, False, **kw)
    monkeypatch.setattr(dec, "option_value", real)
    return got[:2]


# --- la règle ---------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("length, more", [(15.0, (0.030, 0.034)), (25.0, (0.0, 0.02))])
def test_ailier_avec_du_champ(monkeypatch, length, more):
    """Cas 1 de Fred : ailier en (65 ; 5), adversaire 15 m devant lui ; passe courte, + 3,2 % ; longue, presque rien.
    (Fred : + 5,5 % pour un vol de 1,46 s, loi des vrais matchs ; le moteur compte 1,80 s pour 15 m.)"""
    holder, mate = man("P", "home", 65.0 - length * 0.6, 5.0 + length * 0.8), man("R", "home", 65, 5)
    now, rule = reached(monkeypatch, holder, mate, [man("a", "away", 80, 5)])
    run = su.best_run(mate, [man("a", "away", 80, 5)], 1.46)
    assert 0.4 * (run[0] - now) / now == pytest.approx(0.055, abs=0.001) and run[1] == 1
    assert now == pytest.approx(danger(mate.position, "home")) and more[0] <= rule / now - 1.0 <= more[1]


def test_lateral_derriere_et_milieu_serre_inchanges(monkeypatch):
    """Cas 2 et 3 : courir jusqu'à la hauteur du ballon ne rapporte rien ; serré, il ne court pas."""
    behind = reached(monkeypatch, man("P", "home", 55, 30), man("R", "home", 45, 6), [man("a", "away", 62, 6)])
    tight = reached(monkeypatch, man("P", "home", 50, 34), man("R", "home", 60, 34), [man("a", "away", 62, 34)])
    assert behind[0] == behind[1] and tight[0] == tight[1]


def test_l_adversaire_monte_en_vitesse():
    """Arrêté à 12 m, il ne ferme plus le premier pas d'un receveur servi en 1,46 s ; à vitesse maximale d'emblée, il le fermait."""
    mate, foe = man("R", "home", 50, 34), man("a", "away", 62, 34)
    assert su.reached_by_run(mate, [foe], HOME, 1.46, racing=False) is None
    assert su.reached_by_run(mate, [foe], HOME, 1.46) == Vec2(52.0, 34.0)
    assert su.reached_by_run(mate, [man("a", "away", 53, 34)], HOME, 1.46) is None


@pytest.mark.parametrize("place, heading, end", [((102, 34), HOME, (104, 34)), ((50, 3), Vec2(0.0, -1.0), (50, 1)), ((50, 65), Vec2(0.0, 1.0), (50, 67)), ((104, 34), HOME, None)])
def test_la_course_s_arrete_au_bord(place, heading, end):
    assert su.reached_by_run(man("R", "home", *place), [], heading, 1.0) == (None if end is None else Vec2(*map(float, end)))


@pytest.mark.parametrize("gap", (6.0, 12.0, 20.0, 30.0))
@pytest.mark.parametrize("speed", (0.0, 5.0, -5.0, 12.0))
def test_course_comme_le_moteur_et_raccourci_exact(gap, speed):
    mate, foe = man("R", "home", 50, 34), man("a", "away", 50 + gap, 30)
    foe.velocity = Vec2(-speed, 0.0)
    for heading in (HOME, Vec2(0.0, 1.0)):
        assert su.reached_by_run(mate, [foe], heading, 0.8, racing=False) == dec.free_point(mate, [foe], heading, 1.0, delay_s=0.8)
        for k in range(1, 6):
            point, late = mate.position + heading * (2.0 * k), dec.race_arrival_s(foe, mate.position + heading * (2.0 * k))
            assert su.arrives_before(foe, point, late + 1e-6) and not su.arrives_before(foe, point, late)


def test_passer_ou_courir_jamais_les_deux():
    holder, mate, foes = man("P", "home", 56, 17), man("R", "home", 65, 5), [man("a", "away", 80, 5)]
    alone, good = judged(holder, mate, foes), judged(holder, mate, foes, [man("N", "home", 80, 20)])
    assert alone[3] >= 2 and alone[1] > alone[0] and good[3] == 1
    case, best = danger(mate.position, "home"), dec.pass_success_probability(mate, man("N", "home", 80, 20), foes) * danger(Vec2(80, 20), "home")
    keep = dec.pass_success_probability(holder, mate, foes)
    assert good[1] == pytest.approx(dec.option_value(holder, None, keep, case + 0.4 * (best - case), Vec2(60.5, 11.0)))


def test_symetrie_gauche_droite_et_domicile_exterieur():
    one = judged(man("P", "home", 56, 17), man("R", "home", 65, 5), [man("a", "away", 80, 5)])
    left = judged(man("P", "home", 56, 51), man("R", "home", 65, 63), [man("a", "away", 80, 63)])
    away = judged(man("P", "away", 49, 51), man("R", "away", 40, 63), [man("a", "home", 25, 63)])
    assert left[:3] == pytest.approx(one[:3]) and away[:3] == pytest.approx(one[:3])


def test_contre_attaque_la_course_compte_sans_passe_suivante():
    args = man("P", "home", 56, 17), man("R", "home", 65, 5), [man("a", "away", 80, 5)], [man("N", "home", 80, 20)]
    out = judged(*args, share=0.0, mode=dec.CONTRE_ATTAQUE)
    assert out[3] >= 2 and out[1] > out[0]


@pytest.mark.parametrize("extra", ({"lofted": True}, {"lofted": True, "cross": True}, {"through": True}))
def test_les_autres_passes_ne_changent_pas(extra):
    out = judged(man("P", "home", 56, 17), man("R", "home", 65, 5), [man("a", "away", 80, 5)], [man("N", "home", 80, 20)], **extra)
    assert out[0] == out[1] == out[2] and out[3] == 0


def test_le_centre_imagine_est_a_part():
    holder, mate, near = man("P", "home", 82, 18), man("R", "home", 90, 8), [man("S", "home", 97, 34), man("G", "home", 98, 34, "GK")]
    foes = [man("a", "away", 91, 11), man("b", "away", 97, 24), man("c", "away", 97, 28)]  # la passe au sol est coupée, pas le centre
    out = judged(holder, mate, foes, near)
    assert out[2] > out[1]
    assert su.best_cross(mate, foes, near, 0.3, None) == pytest.approx(dec.pass_success_probability(mate, near[0], foes, lofted=True, cross=True) * dec.LONG_BALL_WON * danger(Vec2(97, 34), "home"))
    assert su.best_cross(man("R", "home", 50, 8), foes, near, 0.3, None) == 0.0 and su.best_cross(mate, foes, near[1:], 0.3, None) == 0.0


# --- population et comptes ----------------------------------------------------------------------------------------------------------

def side(foe=9.1, poste="AD", y=5.0, x=65.0, holder=(55.0, 20.0), back=0.0):
    me, mate = man("P", "home", *holder), man("R", "home", x, y, poste)
    foes = [man("a", "away", x - back, y + foe), man("z", "away", 100, 34), man("k", "away", 104, 34, "GK")]
    return su.side_options(me, [me, mate, *foes], foes)


def test_population_p(monkeypatch):
    assert side() == {"R"} and side(8.9) == set() and side(poste="CM") == set() and side(y=20.0) == set()
    assert side(9.0) == {"R"}
    keeper = man("P", "home", 55, 20, "GK")
    assert su.side_options(keeper, [keeper, man("R", "home", 65, 5, "AD")], []) == set()
    assert side(holder=(55.0, 5.0)) == set() and side(holder=(30.0, 20.0), x=40.0) == set()  # porteur sur l'aile ; dans son tiers
    assert side(x=103.0, holder=(80.0, 20.0), back=5.0) == set() and side(x=99.0, holder=(80.0, 20.0), back=5.0) == {"R"}  # hors-jeu, puis en jeu
    for chance, there in ((0.69, set()), (0.71, {"R"})):
        monkeypatch.setattr(su, "pass_success_probability", lambda *a, **k: chance)
        assert side() == there


def counted(kind, target=None, one_touch=False, mode=None, holder=(60.0, 20.0), **more):
    probe = su.SuiteProbe(1)
    probe.mode = mode
    me = man("P", "home", *holder)
    players = [me, man("R", "home", 65, 5, "AD"), man("B", "home", 48, 34), man("C", "home", 82, 34), man("G", "home", 5, 34, "GK"), man("a", "away", 82, 40), man("k", "away", 104, 34, "GK")]
    men = se.photo(players)
    chosen = SimpleNamespace(**{"kind": kind, "target": next((p for p in players if p.name == target), None), "one_touch": False, "through": False, "lofted": False, "cross": False} | more)
    probe.count(probe.table[0], probe.tranches[0], chosen, me, {"R"}, men, blank.mates_of("P", men), 5.0, one_touch)
    return {n: probe.table[0][k] for n, k in su.F.items() if probe.table[0][k]}, probe.tranches[0]


def test_comptes_d_une_decision():
    got, cells = counted("pass", "R")
    assert got == {"décisions": 1, "passes": 1, "P": 1, "P servie": 1, "au sol": 1, "au sol vers une aile": 1, "avance de liberté": 10.0}
    assert cells.sum() == 1 and cells[:, oc.WIDE, 2].sum() == 1
    back, _ = counted("pass", "B")
    assert back["au sol, retrait de 10 m ou plus"] == 1 and "P servie" not in back and "au sol vers une aile" not in back
    assert "au sol, retrait de 10 m ou plus" not in counted("pass", "B", holder=(57.0, 20.0))[0]
    front, _ = counted("pass", "C")  # 32° de l'axe ; « R » est à 72°
    assert front["poche, libre"] == 1 and front["vers l'avant"] == 1 and "vers l'avant" not in back
    assert "au sol" not in counted("pass", "G")[0]  # au gardien
    air = counted("pass", "R", lofted=True)[0]
    assert air["P servie"] == 1 and "au sol" not in air
    assert counted("dribble")[0] == {"décisions": 1, "conduites": 1, "P": 1}
    assert counted("pass", "R", one_touch=True, mode=dec.CONTRE_ATTAQUE)[0] == {"décisions": 1}  # il contrôle d'abord : pas une décision jouée
    assert counted("pass", "R", mode=dec.CONTRE_ATTAQUE)[0]["contre-attaque, P servie"] == 1


@pytest.fixture(scope="module")
def played():
    probe = su.SuiteProbe(41)
    return probe, se.play(41, 6.0, collector=probe)


def test_match_inchange_temoin_et_copie(played):
    probe, out = played
    assert out["empreinte"] == se.play(41, 6.0, probe=False)["empreinte"]
    assert probe.checked["témoin identique"] == probe.checked["décisions"] == probe.table[0][0] > 100
    assert probe.copied["copie identique"] == probe.copied["options"] > 1000 and probe.whys[2:].sum() > 0


def test_la_regle_passe_jusqu_au_choix(monkeypatch):
    """Une course comptée dix fois trop change des choix : le branchement est vivant."""
    monkeypatch.setattr(su, "best_run", (lambda real: lambda *a: None if real(*a) is None else (10.0 * real(*a)[0], 0))(su.best_run))
    probe = su.SuiteProbe(41)
    se.play(41, 3.0, collector=probe)
    assert any(d[0] != d[1] or d[2] != d[3] for d in probe.decisions) and (probe.table[0] != probe.table[1]).any()
    assert probe.checked["témoin identique"] == probe.checked["décisions"]


def test_le_centre_a_sa_colonne(monkeypatch):
    """Un centre énorme ne change que la troisième colonne."""
    monkeypatch.setattr(su, "best_run", lambda *a: None)
    monkeypatch.setattr(su, "best_cross", lambda *a: 10.0)
    probe = su.SuiteProbe(41)
    se.play(41, 3.0, collector=probe)
    assert (probe.table[2] != probe.table[1]).any() and probe.table[2][su.F["passes"]] > probe.table[1][su.F["passes"]]


def test_le_mode_du_match_est_releve(monkeypatch):
    seen, real = [], match.choose_action
    monkeypatch.setattr(match, "choose_action", lambda *a, **k: "choix")
    monkeypatch.setattr(su.blank.BlankProbe, "install", lambda self: lambda: None)
    probe = su.SuiteProbe(1)
    undo = probe.install()
    for mode in (dec.CONTRE_ATTAQUE, None):
        assert match.choose_action("P", [], None, None, mode) == "choix"
        seen.append(probe.mode)
    undo()
    assert seen == [dec.CONTRE_ATTAQUE, None] and match.choose_action is not real


# --- D-140 -------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("when, team, shot", [(4.9, "home", True), (5.0, "home", True), (5.1, "home", False), (4.9, "away", False)])
def test_passe_suivie_d_un_tir(monkeypatch, when, team, shot):
    monkeypatch.setattr(match, "_execute", lambda *a, **k: None)
    probe = su.SuiteProbe(1)
    undo = probe.install()
    try:
        one = {"candidats": [[1.0] + [6.0] * 12], "reçue": True, "perdue": False, "comment": None, "zone": True}
        probe.follow.append([one, "home", 10.0, "R", cp.SELF])
        match._execute(SimpleNamespace(box_restart_taker=None), man("X", team, 80, 34), SimpleNamespace(kind="shot", target=None), [], [], None, None, 10.0 + when, False, None, None, False)
        assert one.get("tir", False) is shot
    finally:
        undo()


def test_lignes_de_la_zone():
    def one(near, **more):
        row = [0.0] * len(cp.COLUMNS)
        row[0], row[cp.C["adversaire"]] = 1.0, near
        return {"candidats": [row], "reçue": True, "perdue": False, "zone": False} | more
    assert su.zone_rows([one(6.0, zone=True, perdue=True), one(4.9), one(6.0, **{"reçue": False}), one(5.0, tir=True)]) == [[1, 1, 0], [0, 0, 1]]


def test_surcroit_sans_les_tirs():
    rows = [{"zone": [[1, 1, 0]] * 2 + [[1, 0, 0]] * 8 + [[1, 0, 1]] * 30 + [[0, 1, 0]] + [[0, 0, 0]] * 9}] * 3
    assert su.zone_extra(rows)[0] == pytest.approx(0.1)


@pytest.mark.parametrize("v, said", [((0.0, -0.02, 0.029), "non appuyée"), ((0.03, 0.01, 0.05), "constante appuyée"), ((0.02, -0.01, 0.05), "non tranchée"), ((0.05, 0.04, 0.06), "non tranchée")])
def test_verdict_de_la_zone(v, said):
    assert said in su.zone_verdict(v)


# --- verdict ------------------------------------------------------------------------------------------------------------------------

def figures(**gaps):
    base = {"B1": (0.02, 0.015, 0.025), "B2": (0.02, 0.015, 0.025), "B3": (0.0, -0.01, 0.01), "B4": (0.0, -0.01, 0.01), "passes": (0.0, 0.0, 0.0), "conduites": (0.0, 0.0, 0.0)} | gaps
    return {n: {"moteur": 0.2, "règle": 0.2, "écart": base[k], "bande": 0.02} for n, k in zip(su.VOTING, base)}


@pytest.mark.parametrize("gaps, missing", [
    ({}, []), ({"B1": (0.01, -0.001, 0.02)}, ["B1"]), ({"B1": (0.005, 0.002, 0.009)}, ["B1"]), ({"B1": (0.0, -0.002, 0.002)}, ["B1", "B1"]), ({"B2": (0.0, -0.01, 0.0109)}, ["B2"]),
    ({"B2": (0.0, -0.01, 0.0111)}, []), ({"B3": (0.01, 0.001, 0.02)}, ["B3"]), ({"B4": (-0.02, -0.03, -0.01)}, ["B4"]), ({"passes": (0.03, 0.0, 0.0)}, ["B5"]), ({"conduites": (-0.03, 0.0, 0.0)}, ["B5"]),
    ({"B1": (math.nan,) * 3}, ["B1", "B1"])])
def test_refus(gaps, missing):
    assert [m[:2] for m in su.refusals(figures(**gaps))] == missing


def series(p_served=0.0, **broken):
    """Trente-six matchs fabriqués : la règle ajoute `p_served` à la part servie et à la part vers les ailes."""
    rows = []
    for g in range(36):
        base = [2000, 1000, 600, 2000, 340 + g % 6, 900, 210 + g % 6, 210, 400.0, 300, 100, 10, 50, 20]
        rule = list(base)
        rule[su.F["P servie"]] += 2000 * p_served
        rule[su.F["au sol vers une aile"]] += 900 * p_served
        mates = [[12.0, 90.0, 1, 10.0, 6.0], [12.0, 90.0, 1, 10.0, 14.0]] * 2
        done = [pass_row(adversaire=7.8, **{"arrivée": 2.0 if k < 3 else 6.0}) for k in range(10)]
        rows.append({"graine": su.SEEDS[g], "contrôle": {"décisions": 2000, "témoin identique": 2000, "coup franc": 0}, "copie": {"options": 9, "copie identique": 9}, "table": [base, rule, rule],
                     "tranches": np.zeros((3, 3, 3, 3), int).tolist(), "suites": [5, 3, 1, 0, 0, 0, 0], "secondes": [1.0, 2.0], "jouées": done,
                     "décisions": [[0, 3, 0, None, mates, 0], [0, 0, 1, 0, mates, 0], [0, 0, 0, 1, mates, 0]] * 5, "zone": [[1, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 0]]} | broken)
    return rows


@pytest.mark.parametrize("extra, broken, said", [
    (0.03, {}, "calcul à blanc tenu"), (0.0, {}, "PAS DE CODE"), (0.03, {"copie": {"options": 9, "copie identique": 8}}, "AUCUNE CONCLUSION"),
    (0.03, {"contrôle": {"décisions": 2000, "témoin identique": 1900, "coup franc": 0}}, "AUCUNE CONCLUSION")])
def test_chaque_verdict(extra, broken, said):
    text = su.report(series(extra, **broken))
    assert text.count("VERDICT") == 1 and f"VERDICT : {said}" in text and "D-140" in text and "passe au sol -> conduite" in text


def test_illisible():
    good = series(0.03)
    assert su.invalid(good) == [] and any("population P" in w for w in su.invalid(good[:4])) and "graines attendues" in su.report(good[:30])
    for name, k, value in (("avance de liberté", "avance", 0.60), ("adversaire au départ", "adversaire", 8.7), ("réceptions", "arrivée", 6.0)):
        rows = series(0.03)
        for one in (one for r in rows for one in r["jouées"]):
            one[blank.P[k]] = value
        assert [w[:14] for w in su.invalid(rows)] == ["chiffres connu"] and "AUCUNE CONCLUSION" in su.report(rows), name
    for name, column in (("B1", "P servie"), ("B2", "au sol vers une aile")):
        rows = series(0.03)
        for r in rows:
            r["table"][0][su.F[column]] *= 1.2
        assert [w for w in su.invalid(rows) if f"base non retrouvée, {name}" in w]
