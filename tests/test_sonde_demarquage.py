"""Sonde du démarquage et des solutions courtes (ticket v2-realisme/L45a)."""

from __future__ import annotations

import json
import math
import random
from collections import Counter
from functools import lru_cache

import pytest

from scripts import sonde_demarquage as sd
from tests.scenes import player
from v2engine import cerveau, match, off_ball
from v2engine.ball_state import BallState
from v2engine.flux import seed_streams
from v2engine.geometry import PITCH_LENGTH_M, Vec2


@lru_cache(maxsize=None)
def short_match(probe=True):
    return sd.play(4, "home" if probe is None else None, duration_minutes=8.0, probe=probe is not False, keep_cases=True)


def men(*places, team="home"):
    return [sd.neutral(f"{team}{k}", team, x, y) for k, (x, y) in enumerate(places)]


# --- match ------------------------------------------------------------------------------------------------------------

def test_la_sonde_ne_change_pas_le_match_et_rend_le_moteur():
    before = cerveau.choose_space, cerveau.depth_run, match.think, match._build_players
    assert short_match()["empreinte"] == short_match(False)["empreinte"] and short_match()["score"] == short_match(False)["score"]
    assert before == (cerveau.choose_space, cerveau.depth_run, match.think, match._build_players)


def test_les_comptes_se_tiennent():
    row = short_match()
    for cell in row["équipes"].values():
        assert cell["courses"] == cell.get("courses espace", 0) + cell.get("courses dos", 0) <= cell["choix"]
        assert cell["courses espace"] == sum(cell.get(f"{end} espace", 0) for end in ("atteinte", "relancée", "interrompue", "servie", "quittée"))
        assert cell["courses espace terme"] == cell.get("atteinte espace", 0) + cell.get("relancée espace", 0) and cell["atteinte espace"] == cell["atteintes espace"]
        assert cell["gain"] == pytest.approx(cell["fin"] - cell["départ"])
        assert cell["réceptions"] == cell.get("réceptions appelant", 0) + cell.get("réceptions autre", 0)
        assert cell["seul"] <= cell["réceptions"] and cell["atteintes"] <= cell["courses"]
    spaces = row["espaces"]
    assert spaces["recherches"] > 50 and spaces["hors grille"] == 0  # la grille recalculée est celle du moteur
    assert 0.4 < spaces["meilleur joué"] / spaces["recherches"] < 0.95  # Off the Ball : 45 à 95 %
    read = row["lecture"]
    assert read["épisodes"] == sum(read.get(f"épisodes tiers {k}", 0) for k in range(3)) == sum(read.get(f"suivis {n}", 0) for n in ("sans", "une", "deux"))
    assert read["épisodes"] <= read["instants"] <= read["images"]
    assert {c[1] for c in row["cas"]} >= {"course", "espace", "réception", "pressé"}


def test_match_regle_une_equipe_a_85_l_autre_a_60_sans_comparer_les_espaces(monkeypatch):
    built = {}

    def stop(home, away, **kwargs):
        built.update({t: match._build_players(None, t, None) for t in ("home", "away")})
        raise RuntimeError
    monkeypatch.setattr(match, "_build_players", lambda lineup, team, positions: [player("a", team, Off_the_Ball=71), player("g", team, poste="GK", Off_the_Ball=33)])
    monkeypatch.setattr(match, "simulate_match", stop)
    for high, notes in (("away", (60, 85)), ("home", (85, 60)), (None, (71, 71))):
        with pytest.raises(RuntimeError):
            sd.play(4, high)
        assert tuple(built[t][0].attributes[sd.ATTRIBUTE] for t in ("home", "away")) == notes
        assert {built[t][1].attributes[sd.ATTRIBUTE] for t in built} == {33}  # jamais le gardien
    assert not sd.RunProbe(spaces=False).compare_spaces


# --- espaces candidats --------------------------------------------------------------------------------------------------

def test_la_grille_est_celle_du_moteur():
    runner, holder = player("r", x=60, y=30, Off_the_Ball=70), player("h", x=45, y=34, Passing=70, Technique=70, Composure=70)
    rivals = [player("d", "away", x=66, y=33), player("e", "away", x=58, y=22)]
    radius = off_ball.search_radius_m(70)
    points = sd.grid(runner, 1.0, runner.home_target, radius)
    for seed in range(12):
        seed_streams(seed)
        chosen = off_ball.choose_space(runner, rivals, 1.0, None, holder, ())
        assert min(chosen.distance_to(p) for p in points) < 1e-9


def test_le_meilleur_point_est_celui_que_le_moteur_classe_premier(monkeypatch):
    runner, holder = player("r", x=60, y=30, Off_the_Ball=70), player("h", x=45, y=34, Passing=70, Technique=70, Composure=70)
    monkeypatch.setattr(off_ball, "best_space_probability", lambda note: 2.0)
    rng = random.Random(3)
    for _ in range(25):
        rivals = [player(f"d{k}", "away", x=rng.uniform(50, 75), y=rng.uniform(15, 50)) for k in range(5)]
        mates = [Vec2(rng.uniform(50, 70), rng.uniform(20, 45)) for _ in range(3)]
        hold, crowded = rng.choice([None, 1, 2]), rng.choice([frozenset(), frozenset({2}), frozenset({1, 3})])
        chosen = off_ball.choose_space(runner, rivals, 1.0, None, holder, mates, hold, crowded)
        points = sd.grid(runner, 1.0, runner.home_target, off_ball.search_radius_m(70))
        assert sd.best(runner, points, rivals, 1.0, holder, mates, hold, crowded)[2].distance_to(chosen) < 1e-9


def test_points_lus_dans_le_jeu_et_plafond_dans_le_rayon_et_sur_le_terrain():
    runner, holder = player("r", x=100, y=5), player("h", x=85, y=20)
    rivals = [player(f"d{k}", "away", x=x, y=y) for k, (x, y) in enumerate(((99, 8), (98, 30), (88, 10), (87, 35), (60, 30), (55, 20)))]
    for points in (sd.read_points(runner, rivals, 1.0, runner.position, 12.0, holder), sd.lattice(runner.position, 12.0)):
        assert points and all(p.distance_to(runner.position) <= 12.0 and 0 <= p.x <= 105 and 0 <= p.y <= 68 for p in points)
    behind = rivals[0].position + (rivals[0].position - holder.position).normalized() * 3.0
    assert any(p.distance_to(behind) < 1e-9 for p in sd.read_points(runner, rivals, 1.0, runner.position, 12.0, holder))
    assert any(abs(p.x - 93.0) < 1e-9 for p in sd.read_points(runner, rivals, 1.0, runner.position, 12.0, holder))  # entre 98 et 88


def test_entre_les_lignes_est_symetrique():
    rows = ((99, 8), (98, 30), (88, 10), (87, 35), (60, 30), (55, 20))
    a = sd.read_points(player("r", x=95, y=20), [player(f"d{k}", "away", x=x, y=y) for k, (x, y) in enumerate(rows)], 1.0, Vec2(95, 20), 9.0, player("h", x=80, y=20))
    b = sd.read_points(player("r", "away", x=10, y=20), [player(f"d{k}", x=105 - x, y=y) for k, (x, y) in enumerate(rows)], -1.0, Vec2(10, 20), 9.0,
                       player("h", "away", x=25, y=20))
    assert sorted((round(PITCH_LENGTH_M - p.x, 6), round(p.y, 6)) for p in a) == sorted((round(p.x, 6), round(p.y, 6)) for p in b)


# --- courses ------------------------------------------------------------------------------------------------------------

def ball_with(holder="h", receiver=None, last_team=None):
    ball = BallState(position=Vec2(45, 34), velocity=Vec2(0, 0), holder=holder)
    ball.receiver, ball.last_pass_team = receiver, last_team
    return ball


def course(end_holder="h", receiver=None, last_team=None, end_role=cerveau.TENIR, end_kind=None, x=63, probe=None, end_s=12.0):
    probe = probe or sd.RunProbe()
    team = [player("r", x=60, y=30), player("h", x=45, y=34), player("d", "away", x=70, y=30), player("g", "away", x=61, y=30, poste="GK")]
    runs = {"r": (Vec2(64, 30), 13.0)}
    probe._run(team[0], ball_with(), team, 10.0, cerveau.APPEL, sd.SPACE, runs)
    probe._run(team[0], ball_with(), team, 10.5, cerveau.APPEL, None, runs)  # il court toujours
    later = [player("r", x=x, y=30), player("h", x=45, y=34), player("d", "away", x=66, y=30), player("g", "away", x=61, y=30, poste="GK")]
    probe._run(later[0], ball_with(end_holder, receiver, last_team), later, end_s, end_role, end_kind, {"r": (Vec2(80, 30), 15.0)} if end_kind else {})
    return probe.cells["home"]


def test_une_course_du_choix_a_la_fin():
    cell = course()
    assert {k: cell[k] for k in ("choix", "espace choisi", "courses", "départ", "promis", "cible fin", "fin", "gain", "figée", "atteintes", "durée", "atteinte espace")} == {
        "choix": 1, "espace choisi": 6.0, "courses": 1, "départ": 10.0, "promis": 6.0, "cible fin": 2.0, "fin": 3.0, "gain": -7.0, "figée": 7.0,
        "atteintes": 1, "durée": 2.0, "atteinte espace": 1}


@pytest.mark.parametrize("kwargs, end, complete", [
    ({}, "atteinte", 1), ({"x": 61}, "quittée", 0), ({"x": 61, "end_role": cerveau.RECEVEUR}, "servie", 0),
    ({"x": 61, "end_role": cerveau.APPEL, "end_kind": sd.SPACE, "end_s": 13.0}, "relancée", 1),  # au bout des 3 s
    ({"x": 61, "end_role": cerveau.APPEL, "end_kind": sd.SPACE, "end_s": 12.9}, "interrompue", 0),  # contre-attaque ou plan de passe : à part
    ({"end_role": cerveau.APPEL, "end_kind": sd.DEEP}, "atteinte", 1)])
def test_motif_de_fin_de_course(kwargs, end, complete):
    cell = course(**kwargs)
    assert cell[f"{end} espace"] == 1 == cell["courses espace"] and cell["courses espace terme"] == complete


def test_une_course_reprise_garde_son_type_et_ne_compte_qu_une_fois():
    probe = sd.RunProbe()
    course(x=61, probe=probe)
    men_, runs = [player("r", x=61, y=30), player("h", x=45, y=34), player("d", "away", x=66, y=30)], {"r": (Vec2(64, 30), 13.0)}
    probe._run(men_[0], ball_with(), men_, 12.2, cerveau.TENIR, None, runs)
    assert "r" not in probe.live
    probe._run(men_[0], ball_with(), men_, 12.5, cerveau.APPEL, None, runs)
    assert probe.live["r"]["type"] == sd.SPACE
    probe._run(men_[0], ball_with(), men_, 13.0, cerveau.TENIR, None, runs)
    assert probe.cells["home"]["courses"] == 1 == probe.cells["home"]["choix"]
    probe._run(men_[0], ball_with(), men_, 13.5, cerveau.APPEL, None, {"r": (Vec2(70, 30), 16.0)})
    assert "r" not in probe.live  # un autre point : pas la même course


def test_une_course_ne_compte_que_si_son_equipe_a_encore_le_ballon():
    assert course("d")["courses"] == 0 and course("d")["courses perdues"] == 1
    assert course(None, "r", "home")["courses"] == 1  # passe pour lui, en vol
    assert course(None, "d", "away")["courses"] == 0 and course(None, None, "home")["courses"] == 0


def reception(kind, x=70.0, rival=74.0, team="home"):
    probe = sd.RunProbe()
    probe.held, probe.apart = {"r": kind}, {"r": 6.5}
    probe._reception(player("r", team, x=x, y=34), [player("d", "away" if team == "home" else "home", x=rival, y=34)])
    return dict(probe.cells[team])


def test_reception_rangee_selon_ce_que_faisait_le_receveur():
    cell = reception(sd.DEEP)
    for key in (" appelant", " appelant dos"):
        assert [cell[f"{w}{key}"] for w in ("réceptions", "seul", "distance", "service", "servi seul")] == [1, 1, 4.0, 6.5, 1]
    assert cell["réceptions"] == cell["seul"] == 1 and "service" not in cell
    assert reception(sd.DEEP, rival=72.0)["servi seul appelant"] == 1 and reception(sd.DEEP, rival=72.0)["seul appelant"] == 0  # l'espace perdu pendant la passe
    assert reception(cerveau.TENIR, rival=72.0) == {"réceptions": 1, "seul": 0, "distance": 2.0, "réceptions autre": 1, "seul autre": 0, "distance autre": 2.0}
    assert reception(sd.SPACE, x=40.0) == {} and reception(sd.SPACE, x=70.0, team="away") == {}  # son propre camp


def test_l_espace_de_l_appelant_se_lit_au_depart_de_la_passe():
    probe, ball = sd.RunProbe(), ball_with()
    probe.role, probe.live = {"r": cerveau.APPEL}, {"r": {"type": sd.SPACE}}
    for now, holder, rival in ((1.0, "h", 78.0), (1.1, "h", 76.0), (1.2, None, 74.0), (2.0, "r", 72.0)):  # l'adversaire revient
        ball.holder = holder
        probe(now, [player("h", x=60, y=34), player("r", x=70, y=34), player("d", "away", x=rival, y=34)], ball, None)
    cell = probe.cells["home"]
    assert (cell["service appelant"], cell["distance appelant"], cell["réceptions appelant espace"]) == (6.0, 2.0, 1)


def test_un_appel_dans_le_dos_tenu_est_la_meme_course(monkeypatch):
    """Tenu : la course continue ; tiré au sort, ou porteur changé : une nouvelle course."""
    monkeypatch.setattr(cerveau, "depth_run", lambda *args: Vec2(80, 30))
    probe = sd.RunProbe()
    restore = probe.install()
    try:
        runner, holder = player("r", x=60, y=30), player("h", x=45, y=34)
        for passer, held_for, kind in ((holder, None, sd.DEEP), (holder, "h", None), (None, "h", None), (holder, "autre", sd.DEEP), (None, None, sd.DEEP)):
            probe.pending.clear()
            cerveau.depth_run(runner, runner.position, holder.position, 80.0, passer, 1.0, (), held_for)
            assert probe.pending.get("r") == kind, (passer, held_for)
    finally:
        restore()


def test_un_appel_dans_le_dos_impossible_n_ouvre_pas_de_course(monkeypatch):
    monkeypatch.setattr(cerveau, "depth_run", lambda *args: None)
    probe = sd.RunProbe()
    restore = probe.install()
    try:
        cerveau.depth_run(player("r", x=60, y=30), Vec2(60, 30), Vec2(45, 34), 80.0, player("h", x=45, y=34), 1.0, (), None)
        assert probe.pending == {}
    finally:
        restore()


def scene(rival=70.0):
    return [player("h", x=60, y=34), player("r", x=70, y=34), player("d", "away", x=rival, y=34), player("g", x=5, y=34, poste="GK")]


@pytest.mark.parametrize("stop", ["restart", "set_piece", "but"])
def test_un_ballon_mort_coupe_la_lecture(stop):
    """Sans arrêt, le second joueur reçoit du premier ; après un ballon mort, non, et la conduite repart de zéro."""
    received, episodes = [], []
    for dead in (False, True):
        probe, ball = sd.RunProbe(), ball_with()
        probe(1.0, scene(61.0), ball, None)
        if dead:
            if stop != "but":
                setattr(ball, stop, object())
            probe(1.5, scene(61.0), ball, "home" if stop == "but" else None)
            if stop != "but":
                setattr(ball, stop, None)
        probe(2.0, scene(61.0), ball, None)  # le même porteur, toujours pressé
        ball.holder = "r"
        probe(2.1, scene(61.0), ball, None)
        received.append(probe.cells["home"]["réceptions"]), episodes.append(probe.reader.counts["épisodes"])
    assert received == [1, 1] and episodes == [1, 2]
    probe, ball = sd.RunProbe(), ball_with()
    probe(1.0, scene(), ball, None)
    if stop != "but":
        setattr(ball, stop, object())
    probe(1.5, scene(), ball, "home" if stop == "but" else None)
    ball.restart = ball.set_piece = None
    ball.holder = "r"
    probe(2.0, scene(), ball, None)
    assert probe.cells["home"]["réceptions"] == 0  # la remise en jeu n'est pas une réception


def test_le_gardien_porteur_coupe_la_conduite_et_ne_recoit_pas():
    probe, ball = sd.RunProbe(), ball_with()
    men_ = [*scene(61.0), player("s", x=50, y=50), player("t", x=40, y=20)]  # trois coéquipiers de champ : l'image compte
    probe(1.0, men_, ball, None)
    ball.holder = "g"
    probe(1.5, men_, ball, None)
    assert probe.reader.spell is None and probe.reader.counts["images"] == 1 and 0 == probe.cells["home"]["réceptions"]
    assert probe.reader.counts["instants"] == 1 and probe.last == ("g", "home")
    ball.holder = "r"
    probe(2.0, scene(61.0), ball, None)
    assert probe.cells["home"]["réceptions"] == 1  # la relance du gardien, elle, en est une


def test_le_gardien_monte_ne_compte_pas_comme_receveur():
    probe, ball = sd.RunProbe(), ball_with()
    team = [player("h", x=60, y=34), player("g", x=80, y=34, poste="GK"), player("d", "away", x=90, y=34)]
    probe(1.0, team, ball, None)
    ball.holder = "g"
    probe(1.1, team, ball, None)
    assert not probe.cells["home"]


# --- suivi réel -----------------------------------------------------------------------------------------------------------

def frame(k, period=1, holder="h", phase="build_up", rival=52.0, seen=("h", "m", "d"), hold_role="CM"):
    """L'image n° `k` (dix par seconde) d'une période : porteur en (50, 34), adversaire à `rival`."""
    who = (("h", "home", 50.0, 34.0, hold_role), ("m", "home", 50.0 + 0.1 * k, 46.0, "CM"), ("d", "away", rival, 34.0, "CB"), ("g", "away", 50.5, 34.0, "GK"))
    return sd.sr.Frame("skillcorner", "1", period, k / 10.0, None, tuple(sd.sr.Player(n, t, x, y, n in seen, r) for n, t, x, y, r in who), "home", phase, holder)


def read_real(monkeypatch, frames):
    fed = []
    monkeypatch.setattr(sd.sr, "read_skillcorner", lambda match_id: iter(frames))
    real = sd.Reader.feed
    monkeypatch.setattr(sd.Reader, "feed", lambda self, now_s, holder, men, seen=None: (fed.append((now_s, holder.name, sorted(m.name for m in men), seen)), real(self, now_s, holder, men, seen))[1])
    return fed, sd.real_match("1")["lecture"]


def test_reel_une_image_toutes_les_demi_secondes_sans_gardien(monkeypatch):
    fed, read = read_real(monkeypatch, [frame(k) for k in range(1, 21)])
    assert [round(t - fed[0][0], 6) for t, *_ in fed] == [0.0, 0.5, 1.0, 1.5]
    assert all(men == ["d", "h", "m"] and seen == {"h", "m", "d"} for _, _, men, seen in fed)
    assert (read["épisodes"], read["instants"], read["coéquipiers"], read["immobiles"]) == (1, 4, 3, 0)  # le coéquipier court à 1 m/s


@pytest.mark.parametrize("change, episodes, instants", [
    ({"phase": "set_play"}, 2, 3), ({"hold_role": "GK"}, 2, 3),  # la conduite est coupée
    ({"holder": None}, 1, 3), ({"seen": ("m", "d")}, 1, 3)])  # ballon libre, porteur hors caméra : image sautée, même conduite
def test_reel_ce_qui_coupe_et_ce_qui_saute(monkeypatch, change, episodes, instants):
    fed, read = read_real(monkeypatch, [frame(k, **(change if k == 10 else {})) for k in range(1, 21)])
    assert (len(fed), read["épisodes"], read["instants"]) == (3, episodes, instants)


def test_reel_un_joueur_hors_camera_place_mais_sans_vitesse(monkeypatch):
    fed, read = read_real(monkeypatch, [frame(k, seen=("h", "d")) for k in range(1, 21)])
    assert all("m" in men for _, _, men, _ in fed) and not read.get("coéquipiers") and read["suivis une"] == 1


def test_reel_les_periodes_ne_se_melangent_pas(monkeypatch):
    fed, read = read_real(monkeypatch, [frame(k) for k in range(1, 14)] + [frame(k, 2) for k in range(1, 11)])  # 13 images : le pas repart de zéro
    assert [round(t % 10_000.0, 6) for t, *_ in fed] == [0.5, 1.0, 0.5, 1.0] and fed[2][0] - fed[1][0] > 9_000.0 and read["épisodes"] == 2 and read["coéquipiers"] == 2


# --- lecteur commun -------------------------------------------------------------------------------------------------------

def test_solutions_courtes():
    holder = sd.neutral("h", "home", 50, 34)
    mates = men((60, 34), (50, 46), (52, 35), (75, 34))  # ligne coupée ; libre ; trop près ; trop loin
    assert sd.short_options(holder, mates, men((55, 34), team="away")) == (1, 1)
    assert sd.short_options(holder, mates, men((90, 60), team="away")) == (2, 2)


def test_ligne_ouverte_par_la_geometrie():
    a, b = Vec2(50, 34), Vec2(60, 34)
    assert not sd.corridor_free(a, b, men((55, 35.4))) and sd.corridor_free(a, b, men((55, 35.6)))
    assert sd.corridor_free(a, b, men((50.3, 34), (61, 34), (48, 34)))  # sur le porteur, au-delà du receveur, derrière


def test_un_episode_par_conduite_et_perte_dans_les_cinq_secondes():
    reader, others = sd.Reader(), men((60, 34), (50, 46), (40, 34))
    near, far = men((52, 34), team="away"), men((58, 60), team="away")
    holder = sd.neutral("h", "home", 50, 34)
    assert reader.feed(0.0, holder, [holder, *others, *far]) is None
    first = reader.feed(0.5, holder, [holder, *others, *near])
    assert first["solutions"] == 2  # le coéquipier à (60, 34) est derrière l'adversaire
    assert reader.feed(1.0, holder, [holder, *others, *near]) is None  # même conduite
    reader.feed(1.5, others[1], [holder, *others, *far])
    again = reader.feed(6.0, holder, [holder, *others, *near])
    assert again is not None
    reader.feed(5.5 + 6.0, near[0], [holder, *others, *near])
    counts = reader.finish()
    assert (counts["instants"], counts["épisodes"], counts["images"]) == (4, 3, 5)  # le nouveau porteur, pressé lui aussi, ouvre le sien
    assert not first["perdue"] and not again["perdue"]  # 5,5 s après : trop tard
    reader.holders[-1] = (10.9, "away")
    reader.finish()
    assert again["perdue"] and not first["perdue"]


def test_vitesse_et_distance_des_coequipiers():
    reader, holder = sd.Reader(), sd.neutral("h", "home", 50, 34)
    away = men((90, 60), team="away")
    reader.feed(0.0, holder, [holder, *men((58, 34), (50, 50), (80, 34)), *away])
    reader.feed(0.5, holder, [holder, *men((58.4, 34), (50, 53), (80, 36)), *away], {"home0", "home1"})  # 0,8 et 6 m/s ; le troisième n'est pas vu
    c = reader.counts
    assert (c["coéquipiers"], c["immobiles"], c["rapides"], c["à moins de 10 m"]) == (2, 1, 1, 2)
    assert c["distance 1"] == pytest.approx(16.4) and c["distance 2"] == pytest.approx(35.0)
    reader.feed(3.0, holder, [holder, *men((58, 34), (50, 50), (80, 34)), *away])  # trou : aucune vitesse
    assert reader.counts["coéquipiers"] == 2


def test_tiers_du_terrain_vu_par_l_equipe_du_porteur():
    for team, x, third in (("home", 10, 0), ("home", 50, 1), ("home", 104, 2), ("away", 10, 2), ("away", 104, 0)):
        reader, holder = sd.Reader(), sd.neutral("h", team, x, 34)
        reader.feed(0.0, holder, [holder, *men((x, 35), team="away" if team == "home" else "home")])
        assert reader.counts[f"épisodes tiers {third}"] == 1 == reader.counts[f"épisodes sans tiers {third}"]


def test_soutien_possible():
    holder, close = player("h", x=50, y=34), player("s", x=52, y=46)
    away = [player("d", "away", x=52, y=34)]
    assert sd.support_possible(holder, [holder, close, *away], set())
    assert not sd.support_possible(holder, [holder, close, *away], {"s"})  # il appelle déjà
    assert not sd.support_possible(holder, [holder, player("s", x=50, y=62), *away], set())  # trop loin
    assert not sd.support_possible(holder, [holder, player("s", x=52, y=46, poste="GK"), *away], set())
    wall = [player(f"d{k}", "away", x=50 + 3 * math.cos(k * math.pi / 8), y=34 + 3 * math.sin(k * math.pi / 8)) for k in range(16)]
    assert not sd.support_possible(holder, [holder, close, *wall], set())


# --- règles ------------------------------------------------------------------------------------------------------------

K, G, U = sd.KEPT_ON, sd.GONE, sd.UNSETTLED


@pytest.mark.parametrize("effect, handed, said", [
    ((0.10, 0.08, 0.12), None, K), ((0.10, 0.08, 0.12), (0.9, 0.6, 1.2), K),
    ((0.02, 0.01, 0.04), None, G),  # établi, mais trop petit
    ((-0.10, -0.12, -0.08), None, G), ((0.02, -0.005, 0.06), None, U), ((0.06, -0.01, 0.13), None, U),
    ((0.06, 0.05, 0.07), (0.3, 0.2, 0.45), G),  # affaibli de plus de moitié
    ((0.06, 0.05, 0.07), (0.45, 0.3, 0.6), U)])
def test_etat_d_un_maillon(effect, handed, said):
    assert sd.state(effect, handed) == said


@pytest.mark.parametrize("states, space, alone, said", [
    ((G, U, U, U, G), (G, G, G, G), 0, "le choix"), ((K, G, U, G, G), (K, G, G, G), 0, "l'espace se perd pendant la course"),
    ((K, K, G, G, G), (K, K, G, G), 0, "le service"), ((K, K, K, G, G), (K, K, K, G), 0, "la passe"),
    ((K, K, K, K, G), (K, K, K, K), 1, "la dilution"), ((K, K, K, K, G), (K, K, K, K), 0, "l'appelant reçoit plus loin"),
    ((K, G, G, G, K), (K, G, G, G), 0, "sonde suspecte"), ((K, U, G, G, G), (K, K, G, G), 0, "non tranché à A2"), ((K, K, K, K, U), (K, K, K, K), 1, "non tranché à A5"),
    ((G, G, G, G, G), (U, G, G, G), 0, "non tranché à A1 (mélange possible)"), ((K, G, G, G, G), (K, U, G, G), 0, "non tranché à A2 (mélange possible)"),
    ((G, G, G, G, G), (K, G, G, G), 0, "mélange à A1"), ((K, K, K, G, G), (K, K, K, K), 0, "mélange à A4")])
def test_cause(states, space, alone, said):
    assert sd.cause(dict(zip(sd.LINKS, states)), dict(zip(sd.CHAIN, space)), alone).startswith(said)


def test_apres_un_melange_la_chaine_se_lit_sur_les_appels_vers_un_espace():
    def said(space, alone=0):
        return sd.cause(dict(zip(sd.LINKS, (G, G, G, G, G))), dict(zip(sd.CHAIN, space)), alone)
    assert said((K, G, G, G)).endswith("seuls : l'espace se perd pendant la course") and said((K, K, U, G)).endswith("non tranché à A3 : extension")
    assert said((K, K, K, K), 1).endswith("trop peu de ballons vont aux appelants")


@pytest.mark.parametrize("read, ceiling, kept, said", [
    (((0.02, 0.01, 0.03), (0.02, 0.01, 0.03)), ((0.07, 0.06, 0.08), (0.08, 0.07, 0.09)), (0.2, 0.1, 0.3), sd.USELESS),
    (((0.02, 0.01, 0.03), (0.02, 0.01, 0.03)), ((0.07, 0.06, 0.08), (0.08, 0.07, 0.09)), (0.3, 0.2, 0.4), sd.OPEN + " : plafond"),  # les deux lignes du contrat se contredisent
    (((0.02, 0.01, 0.03), (0.02, 0.01, 0.03)), ((0.07, 0.06, 0.08), (0.08, 0.07, 0.09)), (0.5, 0.4, 0.6), sd.OPEN + " : plafond"),
    (((0.12, 0.11, 0.13), (0.02, 0.01, 0.03)), ((0.2, 0.19, 0.21), (0.08, 0.07, 0.09)), (0.5, 0.4, 0.6), sd.USEFUL),
    (((0.02, 0.01, 0.03), (0.17, 0.16, 0.18)), ((0.07, 0.06, 0.08), (0.2, 0.19, 0.21)), (0.5, 0.4, 0.6), sd.USEFUL),
    (((0.12, 0.09, 0.13), (0.02, 0.01, 0.03)), ((0.2, 0.19, 0.21), (0.08, 0.07, 0.09)), (0.5, 0.4, 0.6), sd.OPEN),
    (((0.12, 0.11, 0.13), (0.02, 0.01, 0.03)), ((0.2, 0.19, 0.21), (0.08, 0.07, 0.09)), (0.2, 0.1, 0.3), sd.USELESS + " :"),
    (((0.12, 0.11, 0.13), (0.02, 0.01, 0.03)), ((0.2, 0.19, 0.21), (0.08, 0.07, 0.09)), (0.34, 0.3, 0.38), sd.OPEN),  # à cheval sur un tiers
])
def test_verdict_b(read, ceiling, kept, said):
    found = sd.verdict_b(read, ceiling, kept)
    assert found == said or (":" in said and found.startswith(said))


@pytest.mark.parametrize("gap, share, possible, balanced, said", [
    ((0.07, 0.06, 0.08), 0.14, 0.9, 0.06, sd.USEFUL), ((0.03, 0.02, 0.04), 0.1, 0.9, 0.03, sd.USELESS), ((0.045, 0.03, 0.06), 0.1, 0.9, 0.05, sd.OPEN),
    ((0.07, 0.06, 0.08), 0.14, 0.2, 0.06, sd.OPEN), ((0.07, -0.01, 0.15), 0.14, 0.9, 0.06, sd.OPEN),
    ((0.07, 0.06, 0.08), 0.14, 0.9, 0.02, sd.OPEN + " : l'écart tient"), ((0.03, 0.02, 0.04), 0.1, 0.9, 0.06, sd.OPEN + " : l'écart tient")])
def test_verdict_c(gap, share, possible, balanced, said):
    found = sd.verdict_c(gap, share, possible, balanced)
    assert found == said or (":" in said and found.startswith(said))


def test_la_perte_est_attribuee_a_la_majorite_etablie():
    assert [sd.loss(s) for s in ((0.6, 0.51, 0.7), (0.4, 0.3, 0.49), (0.6, 0.45, 0.7))] == ["le point visé s'est refermé", "le joueur n'y est pas", "les deux"]


def paired(end=(10.0, 7.0)):
    """Choix 12 contre 8 m, fin de course `end`, passe servie à 6,5 contre 6 m, reçue à 4 contre 4 m."""
    def cell(high):
        k = 0 if high else 1
        chain = {"espace choisi": (12.0, 8.0), "choix": (1, 1), "fin": end, "courses": (1, 1), "service appelant": (6.5, 6.0), "distance appelant": (4.0, 4.0),
                 "réceptions appelant": (1, 1), "seul": (1, 1), "réceptions": (2, 2), "seul appelant": (1, 1), "servi seul appelant": (1, 1)}
        cells = {n: v[k] for n, v in chain.items()}
        return cells | {f"{n} espace": v for n, v in cells.items()} | {n: 1 for n in ("réceptions autre", "seul autre", "départ", "gain", "atteintes espace", "durée espace", "choix dos")}
    return [{"graine": s, "haute": t, "équipes": {t: cell(True), sd.sp._other(t): cell(False)}} for s in (1, 2, 3) for t in ("home", "away")]


def test_ecart_85_contre_60_par_graine():
    rows = paired()
    g = sd.compare(rows, "A1")
    assert (g["haut"], g["bas"], g["unités"]) == (12.0, 8.0, 3) and g["écart"] == pytest.approx(0.4) and sd.sense(g["ic"]) == 1
    for wrong in (rows[:-1], rows + rows[:1]):
        with pytest.raises(AssertionError):
            sd.compare(wrong, "A1")


def test_chaine_et_rapport_a():
    links = sd.chain(paired())
    assert [round(links[k]["mètres"][0], 6) for k in sd.CHAIN] == [4.0, 3.0, 0.5, 0.0] and links["A2"]["gardée"][0] == pytest.approx(0.75)
    assert [links[k]["état"] for k in sd.CHAIN] == [K, K, G, G]
    text = sd.report_a(paired())
    assert "=> cause : le service" in text and "part de l'écart d'A1 75%" in text
    assert "=> cause : l'espace se perd pendant la course" in sd.report_a(paired((8.0, 7.0)))  # + 13 %, mais le quart de l'écart du choix


def fake(real=False, off_grid=0):
    rng = random.Random(5 + real)
    out = []
    for k in range(6):
        c = {key: 100 + rng.randint(0, 9) for key in sd.COMMON}
        c |= {f"épisodes tiers {t}": n for t, n in enumerate((60, 100, 40))} | {f"épisodes sans tiers {t}": n // (20 if real else 5) for t, n in enumerate((60, 100, 40))}
        cells = {t: {f"{w}{kind}": v for kind in ("", " espace", " dos") for w, v in (
            ("choix", 10), ("espace choisi", 90), ("courses", 10), ("départ", 60), ("promis", 90), ("cible fin", 75), ("fin", 65), ("figée", 85), ("atteintes", 6), ("durée", 15))} for t in ("home", "away")}
        for cell in cells.values():
            cell |= {"départ espace terme": 48, "promis espace terme": 72, "cible fin espace terme": 60, "fin espace terme": 60, "figée espace terme": 70, "courses espace terme": 8}
            cell |= {"atteinte espace": 6, "relancée espace": 2, "interrompue espace": 1, "servie espace": 1}
        spaces = {"recherches": 100, "hors grille": off_grid, "meilleur joué": 70} | {f"trouvable {n}": v for n, v in (("grille", 60), ("jeu", 75), ("plafond", 80))} \
            | {f"distance {n}": v for n, v in (("grille", 1000), ("jeu", 1050), ("plafond", 1100))}
        out.append({"graine": k, "haute": None, "équipes": cells, "espaces": spaces, "lecture": {**c, "épisodes": 200, "épisodes sans": 10 if real else 40, "soutien possible": 35}})
    return out


def test_rapport_b_perte_et_verdict():
    text = sd.report_b(fake())
    assert "courses toutes, part de l'espace gagné gardée à la fin : 16.7 %" in text and "courses menées à terme, part de l'espace gagné gardée à la fin : 50.0 %" in text
    assert "courses toutes, la même si la défense n'avait pas bougé (contrôle) : 83.3 %" in text and "courses toutes, part de la perte au point visé : 60.0 %" in text
    assert "gain jeu, trouvable (points) : +15.0 %" in text and "gain plafond, distance : +10.0 %" in text and "=> 25a : utile" in text  # jugé sur les courses menées à terme
    with pytest.raises(AssertionError):
        sd.report_b(fake(off_grid=1))


def test_rapport_c_compare_au_reel():
    text = sd.report_c(fake(), fake(real=True))
    assert "sans solution courte, moteur : 20.0 %" in text and "sans solution courte, réel : 5.0 %" in text and "tiers du terrain : +15.0 %" in text and "=> 25c : utile" in text


def test_ligne_de_commande(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sd, "play", None)
    paths = [str(tmp_path / n) for n in ("a.json", "b.json", "tout.json", "reel.json")]
    rows = fake()
    sd._write(rows[3:], paths[0]), sd._write(rows[:3], paths[1]), sd._write(fake(real=True), paths[3])
    sd.main(["reunir", *paths[:2], "--json", paths[2]])
    with open(paths[2], encoding="utf-8") as f:
        assert [r["graine"] for r in json.load(f)["matchs"]] == list(range(6))
    sd.main(["lire", "--vraies", paths[2], "--reel", paths[3]])
    assert "25a" in (said := capsys.readouterr().out) and "25c" in said and "OFF THE BALL" not in said
