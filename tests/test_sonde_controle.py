"""Direction du contrôle : règle candidate et relevés (ticket v2-realisme/L190e, étape 3)."""
import math

import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_controle as sc
from scripts import sonde_espace_receveur as se
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2


def man(x, y, team="home", vx=0.0, vy=0.0):
    here, dt = se.Man(team, x, y), cp.SPEED_FRAMES / se.FRAMES_PER_S
    return sc.state("p", {"p": here}, {"p": here._replace(x=x - vx * dt, y=y - vy * dt)})


def test_huit_directions_du_but_au_recul():
    ways = sc.headings("home")
    assert len(ways) == 8 and ways[0] == Vec2(1.0, 0.0) and ways[-1].x == pytest.approx(-1.0) and ways[-1].y == 0.0
    assert [w.x for w in sc.headings("away")] == pytest.approx([-w.x for w in ways])


def test_seul_sur_l_aile_il_ne_vise_pas_le_centre_du_but():
    way, free = sc.control_heading(man(60, 63), [man(85, 40, "away")])
    assert free and way == Vec2(1.0, 0.0)  # il longe sa touche


def test_adversaire_devant_il_ne_va_pas_vers_lui():
    way, free = sc.control_heading(man(50, 60), [man(53, 60, "away")])
    assert way.x < 0.0 or abs(way.y) > 0.9


def test_adversaire_dans_le_dos_il_s_en_eloigne():
    way, _ = sc.control_heading(man(50, 34), [man(48, 34, "away")])
    assert way.x > 0.5


def test_encercle_il_va_ou_l_adversaire_arrive_le_plus_tard():
    ring = [man(50 + 3 * math.cos(a), 34 + 3 * math.sin(a), "away") for a in (k * math.pi / 4 for k in range(1, 8))]
    way, free = sc.control_heading(man(50, 34), ring)
    assert not free and way == Vec2(1.0, 0.0)


@pytest.mark.parametrize("x, y", [(0.5, 0.5), (104.5, 67.5), (50, 67.9), (104.9, 34)])
def test_aucun_cap_ne_sort_du_terrain(x, y):
    for foes in ([man(x - 3 if x > 50 else x + 3, 34, "away")], [man(52, 34, "away")]):
        way, _ = sc.control_heading(man(x, y), foes)
        assert 0 <= x + 2 * way.x <= PITCH_LENGTH_M and 0 <= y + 2 * way.y <= PITCH_WIDTH_M


def test_cap_tenu_tant_qu_il_est_libre():
    player, side = man(50, 34), Vec2(0.0, 1.0)
    assert sc.control_heading(player, [man(90, 34, "away")], side) == (side, True)
    assert sc.control_heading(player, [man(50, 38, "away")], side)[0] != side


def test_domicile_et_exterieur_en_miroir():
    a, _ = sc.control_heading(man(40, 50), [man(44, 52, "away"), man(37, 45, "away")])
    b, _ = sc.control_heading(man(65, 18, "away"), [man(61, 16), man(68, 23)])
    assert (a.x, a.y) == pytest.approx((-b.x, -b.y))


def test_le_rejeu_lit_au_contact_puis_deux_fois_par_seconde():
    reads = []
    shadow = sc.Shadow(man(50, 34), sc.RULE)
    for k in range(11):
        shadow.read(k / 10, lambda p: reads.append(p.position.x) or [man(90, 34, "away")])
        shadow.move(0.1)
    assert len(reads) == 3 and shadow.player.position.x > 51 and shadow.changes == 0
    still = sc.Shadow(man(50, 34), sc.RUN)
    still.move(0.1)
    assert still.player.position == Vec2(50, 34)


def test_eloignement_par_son_seul_deplacement():
    assert sc.away([0, 0], [1, 0], [-5, 0]) and not sc.away([0, 0], [1, 0], [5, 0])


def frames(vx=2.0, foe=70.0):
    return {k: {"1": se.Man("home", 30, 34), "2": se.Man("home", 50 + vx * k / 10, 60), "8": se.Man("away", foe, 34), "9": se.Man("away", 103, 34, True)} for k in range(-3, 11)}


def test_une_seconde_reelle_rejouee():
    out = sc.replayed("2", "1", frames(), 0)
    errors = dict(zip(sc.AIMS, out["écarts"]))
    assert errors["course"] < 0.7 and out["course"] == [2.0, 0.0] and errors["règle"] < errors["but"]  # il longe sa touche, comme la règle
    assert out["place"] == [50.0, 60.0] and out["vrai"] == [52.0, 60.0] and out["adversaire"] == [70.0, 34.0]
    missing = frames()
    del missing[7]["2"]
    assert sc.replayed("2", "1", missing, 0) is None


@pytest.mark.parametrize("goal, run, expected", [((-0.2, -0.3, -0.1), (0.0, -0.1, 0.1), sc.LIKE), ((-0.1, -0.2, 0.0), (0, -0.1, 0.1), sc.UNLIKE), ((-0.2, -0.3, -0.1), (0.2, 0.1, 0.3), sc.UNLIKE)])
def test_premier_verdict(goal, run, expected):
    good = {"règle − but": (-0.2, -0.3, -0.1), "règle − course": (0.0, -0.1, 0.1), "au contact − but": (-0.2, -0.3, -0.1), "au contact − course": (0.0, -0.1, 0.1)}
    for name in ("règle", "au contact"):  # chacune des deux lectures peut refuser
        assert sc.first_verdict([good, good | {f"{name} − but": goal, f"{name} − course": run}]) == expected


def test_la_regle_lue_au_contact_ne_relit_jamais():
    reads, shadow = [], sc.Shadow(man(50, 34), sc.ONCE)
    for k in range(11):
        shadow.read(k / 10, lambda p: reads.append(k) or [man(90, 34, "away")])
        shadow.move(0.1)
    assert reads == [0] and shadow.player.position.x > 51


def test_second_verdict():
    assert sc.second_verdict(0.68, 0.79, 0.90) == sc.GO and sc.second_verdict(0.68, 0.78, 0.90) == sc.TOO_SMALL


def test_part_encore_sur_l_aile(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 10)
    rows = [{"fil": [{"réception": 25, "contrôle fini": 15, "but": [50, 49.0], "règle": [50, 60.0]}, {"réception": -25, "contrôle fini": -25}, {"réception": 10, "contrôle fini": 25}]}] * 2
    assert sc.held(rows, "contrôle fini", 1)[0] == sc.held(rows, sc.GOAL, 1)[0] == 0.5 and sc.held(rows, sc.RULE, 1)[0] == 1.0


@pytest.fixture(scope="module")
def played():
    return sc.play(12100, 12.0)


def test_releve_au_moteur_neutre_et_rejeu_fidele(played):
    assert played["empreinte"] == se.play(12100, 12.0, probe=False)["empreinte"]
    gaps = sorted(math.dist(s["vrai"], s["but"]) for s in played["fil"] if "but" in s)
    assert len(gaps) > 50 and gaps[len(gaps) // 2] < 1e-6  # contacts à part, le contrôle rejoué est celui du match


def test_joueur_hors_du_terrain_revient_vers_le_centre():
    way, free = sc.control_heading(man(50, 72), [man(40, 34, "away")])
    assert way.y < -0.99 and not free


def test_ecart_moyen_par_cible(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 10)
    rows = [{"contrôles": {"0": [{"écarts": [2.0, 1.5, 1.0, 1.6]}, {"écarts": [1.0, 0.5, 0.0, 0.6]}]}}, {"contrôles": {"0": []}}]
    c = sc.alike(rows, "0")
    assert c["contrôles"] == 2 and [c[a][0] for a in sc.AIMS] == pytest.approx([1.5, 1.0, 0.5, 1.1])
    assert (c["règle − but"][0], c["règle − course"][0], c["au contact − but"][0], c["au contact − course"][0]) == pytest.approx((-0.5, 0.5, -0.4, 0.6))
