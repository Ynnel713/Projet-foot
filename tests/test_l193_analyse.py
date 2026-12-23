"""L193 : instruments du diagnostic des passes touchées par l'adversaire (rangement, partage exact, sonde neutre)."""
import importlib.util
import random
import sys
from pathlib import Path

import pytest

M = Path(__file__).resolve().parents[1] / ".scratch" / "v2-realisme" / "mesures"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, M / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A = _load("l193_analyse")


@pytest.mark.parametrize("opp, attendu", [
    ([(2.0, 1.0)], 0), ([(2.0, 1.8)], 2), ([(8.0, -0.5)], 1), ([(8.0, 3.0)], 3), ([(16.0, 1.0)], 4),
    ([(8.0, 6.0)], 5), ([(8.0, 9.0)], 6), ([(-1.0, 0.2)], 6), ([(8.0, 0.5), (1.0, -1.2)], 0), ([], 6)])
def test_classe_exclusive_par_priorite(opp, attendu):
    assert A.classe(15.0, opp) == attendu


def test_partage_somme_exactement_a_l_ecart():
    rng = random.Random(1)
    e = [[rng.randint(1, 90), 0] for _ in range(6)]
    r = [[rng.randint(1, 90), 0] for _ in range(6)]
    for t in (*e, *r):
        t[1] = rng.randint(0, t[0])
    c = A.causes(e, r)
    assert sum(v for k, v in c.items() if k != "écart") == pytest.approx(c["écart"], abs=1e-12)


def test_partage_retrouve_une_cause_seule():
    r = [[100, 50], [100, 20], [100, 10], [100, 5], [100, 5], [500, 5]]
    plus_de_contres = [[100, 80], *r[1:]]
    c = A.causes(plus_de_contres, r)
    assert c["C3 adversaire devant le passeur"] == pytest.approx(c["écart"]) and c["C2 choix de passe"] == pytest.approx(0.0)


def test_bruit_nul_ne_change_rien():
    d, opp = A.bruite(12.0, [(3.0, 1.0), (14.0, -2.0)], 0.0, random.Random(0))
    assert d == pytest.approx(12.0) and [tuple(map(pytest.approx, p)) for p in opp] == [(3.0, 1.0), (14.0, -2.0)]


def test_repere_de_la_passe():
    d, to = _load("l193_sonde").frame(10.0, 10.0, 10.0, 30.0)
    assert d == 20.0 and to(11.0, 15.0) == pytest.approx((5.0, 1.0))


@pytest.mark.parametrize("resultat, suite, arret, z, attendu", [
    ("unsuccessful", ["adverse", "pass_interception", False, 2.0, False], "", 0.2, (True, True, True, True)),
    ("unsuccessful", ["adverse", "pass_interception", True, 2.0, False], "", 0.2, (True, False, True, False)),
    ("unsuccessful", ["même", "keep_possession", False, 2.0, False], "", 0.2, (True, False, True, True)),
    ("unsuccessful", ["adverse", "recovery", False, 0.5, False], "", 1.8, (False, True, True, True)),
    ("unsuccessful", ["adverse", "recovery", False, 2.5, False], "", 1.8, (False, True, False, True)),
    ("unsuccessful", ["même", "throw_in_reception", False, 9.0, False], "throw_in_for", 0.2, (True, False, True, True)),
    ("successful", ["même", "pass_reception", False, 1.0, False], "", 0.2, (True, False, True, False))])
def test_definitions_stricte_et_large(resultat, suite, arret, z, attendu):
    assert A.touche_reelle({"résultat": resultat, "suite": suite, "arrêt": arret, "zmax": z}, 1.0) == attendu


def test_fusion_des_classes_trop_rares():
    n = [30, 5, 40, 40, 40, 3, 2]
    groups = A.fusion([[[100, t] for t in n]])
    assert [c for g in groups for c in g] == list(range(7)) and all(sum(n[c] for c in g) >= 20 for g in groups)
