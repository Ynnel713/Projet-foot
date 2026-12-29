"""Lecture de la série de l'étape 2 (`.scratch/v2-realisme/mesures/l190c_sonde.py`, ticket v2-realisme/L190c) : critères et relevé."""

import random
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".scratch" / "v2-realisme" / "mesures"))
import l190c_sonde as d  # noqa: E402

from scripts import sonde_course_receveur as sc  # noqa: E402
from scripts import sonde_espace_receveur as se  # noqa: E402
from tests.scenes import player
from v2engine import match  # noqa: E402


def run_line(closing, toward, drift=0.0):
    line = [0.0] * len(sc.COLUMNS)
    for name, value in {"écart": 14.0, "durée": 1.2, "tiers": 1, "rapprochement": closing, "vers le passeur": toward, f"élan {sc.WINDOWS[0]}": drift}.items():
        line[sc.C[name]] = value
    return line


def space_line(d1):
    line = [0.0] * len(se.COLUMNS)
    line[se.C["d0"]], line[se.C["d1"]] = 8.0, d1
    return line


def series(closing, toward, near=0.3, lost=10, failed=4, n=6):
    """Graine -> relevé ; `near` : part des réceptions serrées ; un petit écart d'un match à l'autre."""
    out = {}
    for i in range(n):
        shift = 0.02 * (i % 3 - 1)
        close = round(100 * near) + i % 3
        out[i] = {"passes": {"base": [run_line(closing + shift, toward + shift)] * 40}, "lignes": [space_line(2.0)] * close + [space_line(7.0)] * (100 - close),
                  "comptes": {"passes": 100}, "manquées": lost + i % 2, "contrôles": {"tentés": 90, "ratés": failed + i % 2, "vitesse": 180.0, "pas": 1000, "rendez-vous": 700}}
    return out


def real(closing=-0.7, toward=-0.2):
    return [{"passes": {"base": [run_line(closing + 0.02 * (i % 3 - 1), toward)] * 40}} for i in range(5)]


def lines(before, after, truth=None):
    text = d.report(before, after, truth or real())
    return {k: next(x for x in text.splitlines() if x.startswith(k)) for k in ("C1", "C2", "C3", "C4", "G1", "G2")} | {"tout": text}


def test_tout_tenu_quand_la_regle_corrige():
    got = lines(series(1.8, 3.1), series(-0.6, 1.0, near=0.2))
    assert all(got[k].endswith("TENU") for k in ("C1", "C2", "C3", "C4", "G1", "G2"))
    assert "-2.50" in got["C1"] and "-0.10" in got["C1"] and "+3.10" in got["C2"] and "+1.00" in got["C2"]


@pytest.mark.parametrize("closing, verdict", [(-0.1, "TENU"), (0.05, "MANQUÉ"), (-1.3, "TENU"), (-1.5, "DÉPASSÉ")])
def test_c1_borne_comprise_et_depassement(closing, verdict):
    assert lines(series(1.8, 3.1), series(closing, 1.0))["C1"].endswith(verdict)


@pytest.mark.parametrize("cut, verdict", [((-0.5, -0.66, -0.3), "TENU"), ((-0.5, -0.68, -0.3), "MANQUÉ"), ((0.7, 0.6, 0.8), "TENU"), ((0.8, 0.68, 0.9), "DÉPASSÉ")])
def test_c1_lit_la_borne_la_plus_eloignee(cut, verdict):
    assert d.halved(cut) == verdict


def test_c1_lit_la_correction_et_non_l_elan():
    after = series(1.8, 1.0)
    for m in after.values():
        for line in m["passes"]["base"]:
            line[sc.C[f"élan {sc.WINDOWS[0]}"]] = 2.4  # tout vient de l'élan
    got = lines(series(1.8, 3.1), after)
    assert "-0.10" in got["C1"].split("->")[1] and got["C4"].endswith("MANQUÉ")


@pytest.mark.parametrize("toward, verdict", [(1.44, "MANQUÉ"), (1.40, "TENU")])
def test_c2_lit_la_borne_haute(toward, verdict):
    after = series(-0.6, toward, n=4)
    for i, m in after.items():
        for line in m["passes"]["base"]:
            line[sc.C["vers le passeur"]] = toward + 0.05 * (-1) ** i
    before = {i: m for i, m in series(1.8, 3.1).items() if i < 4}
    assert lines(before, after)["C2"].endswith(verdict)


def test_c2_retire_l_elan():
    after = series(-0.6, 3.0)
    for m in after.values():
        for line in m["passes"]["base"]:
            line[sc.C["élan vers le passeur"]] = 2.0
    assert "+1.00" in lines(series(1.8, 3.1), after)["C2"]


def test_c3_exige_une_baisse_etablie():
    before = series(1.8, 3.1, near=0.3)
    assert lines(before, series(-0.6, 1.0, near=0.3))["C3"].endswith("MANQUÉ") and lines(before, series(-0.6, 1.0, near=0.35))["C3"].endswith("MANQUÉ")


def test_c4_l_ecart_entier_doit_se_rapprocher():
    assert lines(series(1.8, 3.1), series(1.8, 1.0))["C4"].endswith("MANQUÉ") and lines(series(1.8, 3.1), series(2.2, 1.0))["C4"].endswith("MANQUÉ")


def test_c3_et_c4_un_ecart_favorable_mais_non_etabli_manque():
    before, after = series(1.8, 3.1, near=0.30), series(1.8, 1.0, near=0.30)
    for i, m in after.items():
        close, shift = 30 + (6, -9, 4, -8, 5, -7)[i], (-0.6, 0.5, -0.7, 0.6, -0.5, 0.4)[i]
        m["lignes"] = [space_line(2.0)] * close + [space_line(7.0)] * (100 - close)
        for line in m["passes"]["base"]:
            line[sc.C["rapprochement"]] = 1.8 + shift
    got = lines(before, after)
    assert "-" in got["C3"].split("->")[1] and got["C3"].endswith("MANQUÉ") and got["C4"].endswith("MANQUÉ")


def test_seuls_les_controles_du_receveur_vise_comptent():
    probe = d.ReceiverProbe(0)
    outcome = iter((True, False, False, False))
    control = probe.control(lambda player: next(outcome))
    me, mate = player("R"), player("M")
    control(me)  # aucune passe en cours
    probe.open = ("P", "R", {}, 0.0)
    assert [control(me), control(mate), control(me)] == [False, False, False]
    assert probe.controls["tentés"] == 2 and probe.controls["ratés"] == 2


@pytest.mark.parametrize("key, name", [("G1", "lost"), ("G2", "failed")])
def test_gardes_seule_une_hausse_hors_bande_manque(key, name):
    before = series(1.8, 3.1, lost=40, failed=40)
    kept = {"lost": 40, "failed": 40}
    for value, verdict in ((41, "TENU"), (46, "MANQUÉ"), (30, "TENU")):
        assert lines(before, series(-0.6, 1.0, **(kept | {name: value})))[key].endswith(verdict)


def test_c4_ne_prend_pas_un_depassement_pour_un_progres():
    """Écart entier − 2,5 avant, + 3 après : il a bougé dans le bon sens et s'est éloigné de 0."""
    assert lines(series(1.8, 3.1), series(-3.7, 1.0))["C4"].endswith("MANQUÉ")
    assert lines(series(1.8, 3.1), series(-1.7, 1.0))["C4"].endswith("TENU")  # + 1 après : plus près


@pytest.mark.parametrize("alone, verdict", [(8, "TENU"), (12, "ILLISIBLE")])
def test_c1_et_c4_illisibles_sous_80_pour_cent_de_couverture(alone, verdict):
    """`alone` passes sur 48 ou 52 sans pareille au réel (17 puis 23 %) ; C2, qui ne compare pas au réel, se lit toujours."""
    after = series(-0.6, 1.0)
    for m in after.values():
        far = run_line(-0.6, 1.0)
        far[sc.C["durée"]] = 0.1
        m["passes"]["base"] = m["passes"]["base"] + [far] * alone
    got = lines(series(1.8, 3.1), after)
    assert got["C1"].endswith(verdict) and got["C4"].endswith(verdict) and got["C2"].endswith("TENU")


def test_receptions_par_passe_tentee():
    """Passes serrées perdues : la part des réceptions serrées baisse, celle des libres par passe tentée ne bouge pas."""
    m = {"lignes": [space_line(2.0)] * 20 + [space_line(3.0)] * 10 + [space_line(3.01)] * 50, "comptes": {"passes": 100}}
    cut = {**m, "lignes": m["lignes"][20:]}
    assert (d.received(m, True), d.received(m, False)) == (0.3, 0.5) and d.received(cut, False) == 0.5 and d.close(cut) < d.close(m)
    assert "réceptions libres (plus de 3 m) par passe tentée 0.6900 -> 0.7900" in lines(series(1.8, 3.1), series(-0.6, 1.0, near=0.2))["tout"]


def test_graines_differentes_refusees():
    with pytest.raises(AssertionError, match="graines"):
        d.report(series(1.8, 3.1), series(1.8, 3.1, n=5), real())


def test_le_releve_ne_change_pas_le_match():
    kept = match.attempt_control, match._execute, match.pass_launch
    out = d.play(11, 3.0)
    assert (match.attempt_control, match._execute, match.pass_launch) == kept
    clubs = d.load_clubs(d.CLUBS_PATH, "Ligue 1")  # même graine, mêmes équipes, sans sonde
    random.seed(d.AUDIT_SEED + 11)
    bare = match.simulate_match(clubs[22 % len(clubs)], clubs[23 % len(clubs)], duration_minutes=3.0)
    assert out["empreinte"] == d.fingerprint(bare)
    c, passes = out["contrôles"], out["comptes"]["passes"]
    assert passes > 15 and 0 < c["ratés"] + 1 <= c["tentés"] <= 2 * passes and c["pas"] > c["rendez-vous"] == 0  # règle retirée du moteur
    assert 0.0 < c["vitesse"] / c["tentés"] < 6.0 and np.isfinite(d.close(out))
