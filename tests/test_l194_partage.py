"""L194 : instruments du diagnostic de l'adversaire au contact du passeur (partage exact, fusion, déplacements)."""
import importlib.util
import random
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

M = Path(__file__).resolve().parents[1] / ".scratch" / "v2-realisme" / "mesures"


def _load(name):
    sys.path.insert(0, str(M))
    try:
        spec = importlib.util.spec_from_file_location(name, M / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(M))
    return mod


P = _load("l194_partage")


def _cote(d0, durees, vitesse, n=4000, matchs=10, seed=1):
    """Possessions fabriquées : D0 tirée dans `d0`, durée dans `durees`, adversaire qui se rapproche à `vitesse` m/s."""
    rng = random.Random(seed)
    passes, cours = [[] for _ in range(matchs)], [[] for _ in range(matchs)]
    for i in range(n):
        d, t = rng.choice(d0), rng.choice(durees)
        tr = [max(0.5, d - vitesse * k / 10) for k in range(int(round(t * 10)) + 1)]
        passes[i % matchs].append((d, t, tr[-1]))
        cours[i % matchs].append((d, tr))
    return P.tables(passes, cours)


# mêmes situations possibles des deux côtés, fréquences différentes
LOIN, PRES = (2.5, 3.5, 5.0, 7.0, 8.0, 8.0, 8.0), (2.5, 2.5, 2.5, 3.5, 3.5, 5.0, 7.0, 8.0)
COURT, LONG = (0.3, 0.3, 0.3, 0.8, 0.8, 1.2, 2.0, 3.2), (0.3, 0.8, 1.2, 2.0, 3.2, 3.2, 3.2)


@pytest.mark.parametrize("moteur, cause", [
    ((PRES, COURT, 1.5), 0), ((LOIN, LONG, 1.5), 1), ((LOIN, COURT, 5.5), 2)])
def test_partage_retrouve_la_cause_seule(moteur, cause):
    r = P.etude(_cote(*moteur), _cote(LOIN, COURT, 1.5, seed=2), boot=50)
    assert r["écart"] > 0.05
    assert r["parts"][cause] > 0.9 and abs(np.delete(r["parts"], cause)).max() < 0.1
    assert abs(r["reste"]) < 0.01


def test_somme_exacte_avec_le_reste():
    r = P.etude(_cote(PRES, LONG, 3.0), _cote(LOIN, COURT, 1.0, seed=3), boot=5)
    assert r["effets"].sum() + r["reste"] == pytest.approx(r["écart"], abs=1e-12)


def test_classe_vide_remplie_par_les_possessions_en_cours():
    """Moteur sans garde courte : le taux de la ligne donnerait à A ce qui revient à la garde."""
    r = P.etude(_cote((5.0,), (3.0, 3.5), 1.0), _cote((5.0,), (0.3, 3.0), 1.0, seed=4), boot=5)
    assert r["remplacées"] > 0.4
    assert r["parts"][1] > 0.95 and abs(r["parts"][2]) < 0.05
    assert r["ligne"][1] < 0.6


def test_moins_de_vingt_en_cours_prend_le_taux_de_la_ligne():
    s = np.zeros((6, 7, 4))
    s[0, 2], s[0, 0] = (100, 40, 0, 0), (0, 0, 19, 19)
    assert P.facteurs(s, s[..., 0] < 20)[2][0, 0] == pytest.approx(0.4)
    s[0, 0, 2:] = 20, 20
    assert P.facteurs(s, s[..., 0] < 20)[2][0, 0] == pytest.approx(1.0)


def _cas(parts, lo, reste=0.0):
    return {"parts": np.array(parts), "lo": np.array(lo), "reste": reste}


@pytest.mark.parametrize("cas, attendu", [
    ([_cas((.6, .2, .2), (.5, .1, .1))] * 2, "R réception"),
    ([_cas((.6, .2, .2), (.5, .1, .1)), _cas((.4, .4, .2), (.3, .3, .1))], "ambigu"),
    ([_cas((.6, .6, -.2), (.5, .5, -.3))], "ambigu"),
    ([_cas((.6, .2, .2), (.25, .1, .1))], "ambigu"),
    ([_cas((.2, .2, .2), (.1, .1, .1))], "aucune cause à 30 %"),
    ([_cas((.6, .2, .2), (.5, .1, .1), .011)], "aucun verdict (reste au-dessus de 1 point)")])
def test_regle_de_lecture(cas, attendu):
    assert P.verdict(cas) == attendu


def test_deplacements_somme_au_rapprochement():
    rng = random.Random(5)
    for _ in range(50):
        h0, o0, h1, o1 = ([rng.uniform(0, 20), rng.uniform(0, 20)] for _ in range(4))
        d, p = P.deplacements(h0, o0, h1, o1)
        assert d + p == pytest.approx(np.hypot(*np.subtract(h0, o0)) - np.hypot(*np.subtract(h1, o1)))
    assert P.deplacements([0, 0], [5, 0], [0, 0], [2, 0]) == pytest.approx((3.0, 0.0))
    assert P.deplacements([0, 0], [5, 0], [3, 0], [5, 0]) == pytest.approx((0.0, 3.0))


@pytest.mark.parametrize("fin, arret, joueur, n", [
    ("possession_loss", "", "7", 1), ("pass", "", "7", 2), ("possession_loss", "throw_in_for", "7", 2),
    ("possession_loss", "", "8", 2)])
def test_fusion_reelle(fin, arret, joueur, n):
    a = {"player_id": "7", "period": "1", "end_type": fin, "game_interruption_before": "", "game_interruption_after": arret}
    b = {**a, "player_id": joueur, "end_type": "pass", "game_interruption_before": arret, "game_interruption_after": ""}
    out = _load("l194_reel").fusionne([a, b])
    assert len(out) == n and (n == 2 or out[0] == (a, b))


@pytest.mark.parametrize("touche, restart, n", [("A", None, 1), ("B", None, 2), ("A", "touche", 2)])
def test_fusion_moteur(touche, restart, n):
    """Porteur qui perd sa touche puis la rejoint : une possession, sauf contact d'un autre ou arrêt."""
    from v2engine.geometry import Vec2
    pr = _load("l194_sonde").Probe()
    a = SimpleNamespace(name="A", team="home", poste="MC", position=Vec2(50, 30), in_hands=False)
    b = SimpleNamespace(name="B", team="away", poste="MC", position=Vec2(54, 30), in_hands=False)
    ball = SimpleNamespace(holder="A", receiver=None, restart=None, last_toucher="A", came_from=None, receiving=True,
                           box_restart_taker=None)
    pr.observe(0.0, [a, b], ball, None)
    ball.holder, ball.last_toucher, ball.restart = None, touche, restart
    pr.observe(0.1, [a, b], ball, None)
    ball.holder, ball.last_toucher, ball.restart, b.position = "A", "A", None, Vec2(52, 30)
    pr.observe(0.2, [a, b], ball, None)
    pr.end("fin", 0.3)
    assert len(pr.eps) == n
    if n == 1:
        assert pr.eps[0]["trace"] == [4.0, 4.0, 2.0] and pr.eps[0]["T"] == 0.2 and pr.eps[0]["fusion"]
