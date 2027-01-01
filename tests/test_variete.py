"""Mesure de la variété et de l'identité (ticket format-court/1.02) : l'instrument, sans jouer de match."""

from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sys

import pytest

FOLDER = pathlib.Path(__file__).resolve().parents[1] / ".scratch" / "format-court" / "mesures"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"mesure_{name}", FOLDER / f"{name}.py")
    module, path = importlib.util.module_from_spec(spec), list(sys.path)
    spec.loader.exec_module(module)
    sys.path[:] = path
    return module


V = _load("variete")


def _pass(a, b, t=0.0, team="home", high=False, first=False):
    return {"t": t, "equipe": team, "de": a, "vers": b, "haute": high, "premiere": first}


def test_sorte_d_une_passe():
    assert V.sorte_passe(_pass((50, 34), (60, 34))) == "courte vers l'avant au sol"
    assert V.sorte_passe(_pass((50, 34), (50, 54), high=True)) == "moyenne latérale en l'air"
    assert V.sorte_passe(_pass((50, 34), (20, 34), first=True)) == "longue en retrait au sol de première"


def test_sorte_d_un_centre_memes_noms_des_deux_cotes():
    for miroir in (lambda y: y, lambda y: 68 - y):
        assert V.sorte_centre(_pass((101, miroir(5)), (100, miroir(28)), high=True)) == "premier poteau du bout de ligne, en l'air"
        assert V.sorte_centre(_pass((92, miroir(5)), (100, miroir(40)))) == "second poteau à hauteur de la surface, au sol"
        assert V.sorte_centre(_pass((80, miroir(5)), (92, miroir(34)))) == "en retrait de plus loin, au sol"
    assert V.sorte_centre(_pass((101, 30), (100, 34))) is None  # parti de la surface
    assert V.sorte_centre(_pass((101, 5), (80, 34))) is None  # vers un partenaire hors de la surface
    assert V.sorte_centre(_pass((60, 5), (100, 34))) is None  # de trop loin


def test_sorte_d_une_conduite():
    assert V.sorte_conduite((50, 20), (52, 20)) is None
    assert V.sorte_conduite((50, 20), (54, 20)) == "3 à 6 m tout droit"
    assert V.sorte_conduite((50, 20), (56, 26)) == "6 à 12 m en diagonale vers l'axe"
    assert V.sorte_conduite((50, 20), (50, 5)) == "plus de 12 m en travers vers la touche"
    assert V.sorte_conduite((50, 20), (45, 20)) == "3 à 6 m en retrait"


def _frames(speed: float, steps: int, holder=None, owner="home"):
    return [(i * 0.5, owner, holder, {"A": ("home", 50 + speed * 0.5 * i, 34.0)}) for i in range(steps)]


def test_courses_sans_ballon():
    assert V.courses(_frames(7.0, 5)) == ["10 à 20 m tout droit, du axe milieu"]
    assert V.courses(_frames(5.0, 5)) == []  # pas assez vite
    assert V.courses(_frames(7.0, 2)) == []  # 0,5 s seulement
    assert V.courses(_frames(7.0, 5, holder="A")) == []  # avec le ballon
    assert V.courses(_frames(7.0, 5, owner="away")) == []  # l'adversaire a le ballon
    images = _frames(7.0, 8)
    cut = images[:4] + [(t + 30.0, *rest) for t, *rest in images[4:]]  # arrêt de jeu : deux courses
    assert len(V.courses(cut)) == 2


def test_circuits_coupes_par_une_perte_et_limites_a_vingt_secondes():
    passes = [_pass((50, 34), (60, 34), t) for t in (0.0, 5.0, 10.0)]
    suites, before = V.circuits(passes, [(12.0, "home"), (60.0, "home")], [])
    assert suites == ["courte vers l'avant > courte vers l'avant > courte vers l'avant"]
    assert before == ["courte (axe milieu) > courte (axe milieu) > courte (axe milieu)"]  # le second tir n'a aucune passe avant lui
    assert V.circuits(passes, [], [(7.0, "home")])[0] == [] and V.circuits(passes, [], [(7.0, "away")])[0] == suites
    assert V.circuits([_pass((50, 34), (60, 34), t) for t in (0.0, 15.0, 30.0)], [], [])[0] == []


def test_les_quatre_nombres():
    row = V.compter({"f": ["a", "a", "b", "b"]})["f"]
    even, top, same, follow = V.mesurer([row])
    assert math.isclose(even, 2.0) and top == 0.5 and math.isclose(same, 4 / 12) and math.isclose(follow, 2 / 3)
    assert math.isclose(V.mesurer([V.compter({"f": ["a"] * 9})["f"]])[0], 1.0)
    assert V.mesurer([V.compter({"f": ["a"]})["f"]]) is None


def test_la_chance_d_etre_pareilles_ne_depend_pas_de_l_effectif():
    import random
    rng = random.Random(1)
    means = [sum(V.mesurer([V.compter({"f": rng.choices("abcde", k=n)})["f"]])[2] for _ in range(4000)) / 4000 for n in (6, 60)]
    assert all(abs(m - 0.2) < 0.01 for m in means)


def test_intervalle_du_jackknife_proche_de_la_theorie():
    import random
    rng = random.Random(2)
    rows = {k: V.compter({"f": rng.choices("ab", weights=(3, 7), k=50)})["f"] for k in range(200)}
    value, half = V.jackknife(sorted(rows), lambda ks: V.mesurer([rows[k] for k in ks]))
    assert abs(value[1] - 0.7) < 0.02 and 0.5 < half[1] / (1.96 * math.sqrt(0.21 / 10000)) < 1.6


def _relevé(k, actions):
    return {"k": k, "familles": V.compter({"passes": actions})}


def test_reference_reunie_relue_a_l_identique_et_comparee(tmp_path, capsys):
    for name, actions in (("avant", "aabb"), ("apres", "aaaa")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "variete-0.json").write_text(json.dumps([_relevé(k, list(actions)) for k in range(6)]), encoding="utf-8")
    V.reunir(str(tmp_path / "REF.json"), str(tmp_path / "avant"))
    assert V.charger(str(tmp_path / "REF.json")) == V.charger(str(tmp_path / "avant"))
    V.comparer(str(tmp_path / "REF.json"), str(tmp_path / "apres"))
    out = capsys.readouterr().out
    assert "6 matchs communs" in out and "2.0 -> 1.0 ; écart -1.0 ± 0.0 *" in out


def test_un_match_releve_deux_fois_differemment_est_refuse(tmp_path):
    for i, actions in enumerate(("ab", "aa")):
        (tmp_path / f"variete-{i}.json").write_text(json.dumps([_relevé(0, list(actions))]), encoding="utf-8")
    with pytest.raises(AssertionError, match="deux relevés différents"):
        V.charger(str(tmp_path))


def test_trios_ordinaires_meme_poste_meme_niveau_styles_differents():
    from ligue1sim.clubs import load_clubs
    from ligue1sim.lineup import pick_best_formation
    from ligue1sim.season import CLUBS_PATH
    from v2engine.style_joueur import player_style
    identite = _load("identite")
    clubs = {c.name: c for c in load_clubs(CLUBS_PATH, "Ligue 1")}
    nine = set()
    for place, host in identite.ORDINAIRES.items():
        poste = identite.PLACES[place][1]
        ranked = sorted((abs(p.note - 74), p.name, player_style(p, poste).style) for c in clubs.values()
                        for p in pick_best_formation(c).players if p.poste == poste and 73 <= p.note <= 75)
        kept = {}
        for _, name, style in ranked:
            kept.setdefault(style, name)
        trio = list(kept.values())[:3]
        assert len(trio) == 3 and all(name in identite.JOUEURS for name in trio), (place, trio)
        nine |= {identite.JOUEURS[name] for name in trio}
        assert any(p.name == host and p.poste == poste for p in pick_best_formation(clubs["FC Toulouse"]).players)
    assert len(identite.ADVERSES_L1) == 10 and not nine & set(identite.ADVERSES_L1) and set(identite.ADVERSES_L1) < set(clubs)
