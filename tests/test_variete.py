"""Mesure de la variété et de l'identité (ticket format-court/1.02) : l'instrument, sans jouer de match."""

from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sys
from types import SimpleNamespace as NS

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
    everyone = {c.name for c in identite.clubs()}
    assert set(identite.ADVERSES) | set(identite.JOUEURS.values()) <= everyone and not set(identite.JOUEURS.values()) & set(identite.ADVERSES) - {"Olympique Lyon"}
    assert len(identite.ADVERSES_L1) == 10 and not nine & set(identite.ADVERSES_L1) and set(identite.ADVERSES_L1) < set(clubs)


def _trace(seconds: float, ball, places, **lists):
    """Trace factice à 0,1 s : `ball(t)` -> (porteur, hauteur), `places(t)` -> {nom: (équipe, poste, x, y)}."""
    ticks = [NS(minute=i / 600, ball=NS(holder=ball(i / 10)[0], z=ball(i / 10)[1], dead=False),
                players=[NS(name=n, team=e, poste=p, position=NS(x=x, y=y)) for n, (e, p, x, y) in places(i / 10).items()])
             for i in range(int(seconds * 10))]
    empty = {k: [] for k in ("decisions", "headers", "receptions", "events", "shots")}
    return NS(tick_seconds=0.1, ticks=ticks, **(empty | lists))


PLACES = {"A": ("home", "MC", 50.0, 34.0), "B": ("home", "MC", 60.0, 34.0), "C": ("away", "DC", 62.0, 34.0), "G": ("home", "GK", 5.0, 34.0)}


def _decision(t, player, target):
    return NS(minute=t / 60, team="home", player=player, target=target, action="pass", one_touch=False)


def _header(t, player, target, gesture="remise", team="home"):
    return NS(minute=t / 60, team=team, player=player, target=target, gesture=gesture, x=60.0, y=34.0)


def test_remise_de_la_tete_comptee_comme_une_passe():
    trace = _trace(12, lambda t: (None, 0.0), lambda t: PLACES, decisions=[_decision(1, "A", "B"), _decision(7, "A", "B")],
                   headers=[_header(4, "B", "A"), _header(9, "B", None, "dégagement")])
    found = V.relever(trace)
    assert sum(found["passes"]["c"].values()) == 3 and found["passes"]["c"]["courte en retrait au sol de première"] == 1
    assert sum(found["enchaînements de passes"]["c"].values()) == 1


def test_hauteur_d_une_passe_arretee_au_toucher_suivant():
    ball = lambda t: ("A" if t < 1 else None, 3.0 if t > 2.5 else 0.0)
    event = NS(minute=2 / 60, kind="dégagement", detail="de première", team="away", player="C", other=None)
    cut, free = (V.relever(_trace(6, ball, lambda t: PLACES, decisions=[_decision(1, "A", "B")], events=e))["passes"]["c"] for e in ([event], []))
    assert cut == {"courte vers l'avant au sol": 1} and free == {"courte vers l'avant en l'air": 1}


@pytest.mark.parametrize(("holder", "count"), [("A", 1), ("G", 0)])
def test_conduite_du_gardien_non_comptee(holder, count):
    def places(t):
        team, poste, x, y = PLACES[holder]
        return PLACES | {holder: (team, poste, x + 2.5 * min(t, 2.0), y)}
    found = V.relever(_trace(6, lambda t: (holder if t < 2.5 else "C", 0.0), places))
    assert sum(found["conduites"]["c"].values()) == count


def _row(k, **more):
    return {"frame_end": str(100 * k), "frame_start": str(100 * k - 20), "team_id": "1", "x_start": "0", "y_start": "0", "x_end": "0", "y_end": "0",
            "player_position": "CM", "end_type": "pass", "pass_outcome": "successful", "period": "1", "game_interruption_before": "", "one_touch": "False",
            "is_header": "False", "player_targeted_x_pass": "10", "player_targeted_y_pass": "0"} | more


def test_lignes_reelles_tete_comptee_coup_d_envoi_ecarte():
    rows = [_row(1), _row(2, is_header="True"), _row(3, game_interruption_before="goal_for"), _row(4, x_start="-5"), _row(5, x_start="-5", player_position="GK"),
            _row(6, period="2"), _row(7, period="2", pass_outcome="unsuccessful")]
    passes, runs, _, lost = V.lignes_reelles(rows, {210: 2.5})
    assert [p["t"] for p in passes] == [20.0, 40.0, 50.0, 70.0]
    assert passes[0]["premiere"] and passes[0]["haute"] and not passes[1]["haute"]
    assert runs == ["3 à 6 m tout droit"] and len(lost) == 1


def _shot(t, outcome, x, y, z=None, team="home", reaction=None, origin="dribble"):
    return NS(minute=t / 60, team=team, player="A", x=x, y=y, outcome=outcome, origin=origin, keeper_reaction=reaction, keeper_z_m=z)


def _rich(mirror: bool):
    """Une même action jouée par l'équipe à domicile, ou par l'équipe à l'extérieur sur le terrain retourné."""
    side = (lambda team: {"home": "away", "away": "home"}[team]) if mirror else (lambda team: team)
    flip = (lambda x, y: (105 - x, 68 - y)) if mirror else (lambda x, y: (x, y))

    def places(t):
        men = {"A": ("home", "MC", 50.0 + 2.0 * min(t, 2.0), 20.0), "B": ("home", "AD", 80.0, 5.0), "R": ("home", "BU", 60.0 + 7.0 * min(t, 3.0), 30.0),
               "C": ("away", "DC", 90.0, 30.0), "G": ("away", "GK", 104.0, 34.0)}
        return {n: (side(e), p, *flip(x, y)) for n, (e, p, x, y) in men.items()}

    def event(t, kind, team, player, detail=None, other=None):
        return NS(minute=t / 60, kind=kind, team=side(team), player=player, detail=detail, other=other)
    header = _header(6, "B", "R", team=side("home"))
    header.x, header.y = flip(80.0, 5.0)
    shots = [_shot(8, "capté", *flip(92.0, 20.0), z=1.0, team=side("home"), reaction="plongeon"), _shot(9, "but", *flip(80.0, 34.0), team=side("home")),
             _shot(9.5, "claqué", *flip(100.0, 34.0), team=side("home"))]
    decisions = [NS(minute=4 / 60, team=side("home"), player="A", target="B", action="pass", one_touch=False)]
    reception = NS(minute=5 / 60, player="B", kind="de face", band="pied", first_time=False, oriented=True)
    return V.relever(_trace(12, lambda t: ("A" if t < 3 else None, 0.0), places, decisions=decisions, headers=[header], shots=shots, receptions=[reception],
                            events=[event(7, "perte", "home", "A", "passe interceptée", "C"), event(7.5, "crochet", "home", "B", "réussi, dans sa surface", "C"),
                                    event(7.8, "faute", "away", "C", "coup franc", "A")]))


def test_toutes_les_familles_lues_dans_le_sens_de_l_attaque():
    found = {family: sorted(row["c"]) for family, row in _rich(False).items()}
    assert found == {
        "passes": sorted(["longue vers l'avant au sol", "longue latérale au sol de première"]), "centres": [], "conduites": ["3 à 6 m tout droit"],
        "courses sans ballon": ["plus de 20 m tout droit, du axe milieu"], "enchaînements de passes": [],
        "circuits avant un tir": ["longue (axe milieu) > longue (côté haut)"], "contrôles": ["de face, pied, orienté"],
        "dribbles": ["crochet réussi, couloir haut"], "gestes défensifs": ["faute, bas", "interception, bas"], "têtes": ["remise, haut"],
        "tirs": sorted(["dribble / loin / axe", "dribble / près / axe", "dribble / loin / droite"]), "buts": ["dribble / loin / axe"],
        "arrêts": ["capté, plongeon, ballon à mi-hauteur", "claqué, sans plongeon, ballon de hauteur inconnue"]}


def test_l_equipe_a_l_exterieur_donne_les_memes_sortes():
    assert _rich(True) == _rich(False)


def test_lecture_affichee_face_au_reel(tmp_path, capsys):
    for name, actions in (("moteur", "aab"), ("reel", "abbb")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "variete-0.json").write_text(json.dumps([_relevé(k, list(actions) * 20) for k in range(4)]), encoding="utf-8")
    V.lire(str(tmp_path / "moteur"), str(tmp_path / "reel"))
    out = capsys.readouterr().out
    assert "passes : 60.0 par match, 240 relevés, 2 sortes ; réel 80 par match" in out
    assert "a 67% (réel 25%)" in out and "trop rares : b 33.3% (réel 75.0%)" in out
