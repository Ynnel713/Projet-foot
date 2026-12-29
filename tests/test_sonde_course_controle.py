"""Prolonger sa course pendant le contrôle (ticket v2-realisme/L27a) : forme à coder, relevé Metrica, calcul à blanc."""
import math

import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_controle as sc
from scripts import sonde_course_controle as cc
from scripts import sonde_espace_receveur as se
from scripts import sonde_largeur_possession as lp
from scripts import suivi_reel as sr
from tests.test_sonde_controle import frames, man
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2


def test_cap_de_sa_course():
    assert cc.control_run(man(50, 34, vx=0.3, vy=0.3)) is None
    run = cc.control_run(man(50, 34, vx=3.0, vy=4.0))
    assert (run.x, run.y) == pytest.approx((0.6, 0.8))


@pytest.mark.parametrize("position, run, expected", [
    ((50, 34), None, (50, 34)), ((50, 34), (1, 0), (60, 34)), ((50, 67), (0.6, 0.8), (60, 67)), ((50, 67), (0, 1), (50, 67)),
    ((104, 67), (0.6, 0.8), (104, 67)), ((1, 34), (-0.6, 0.8), (1, 44))])
def test_cible(position, run, expected):
    """Droit devant ; près d'une ligne il la longe ; sans course, ou dans un coin, sur place."""
    got = cc.control_target(Vec2(*position), None if run is None else Vec2(*run))
    assert (got.x, got.y) == pytest.approx(expected)


@pytest.mark.parametrize("x, y, vx, vy", [(103, 66, 5, 5), (1, 1, -4, -6), (50, 67, 1, 7), (104, 34, 6, 0)])
def test_il_ne_sort_jamais_du_terrain(x, y, vx, vy):
    shadow = cc.RunShadow(man(x, y, vx=vx, vy=vy))
    for _ in range(30):
        shadow.move(0.1)
    p = shadow.player.position
    assert 0 <= p.x <= PITCH_LENGTH_M and 0 <= p.y <= PITCH_WIDTH_M


def test_il_prolonge_sa_course_et_l_immobile_reste():
    running, still = cc.RunShadow(man(50, 60, vx=3.0)), cc.RunShadow(man(50, 60))
    for _ in range(10):
        running.move(0.1)
        still.move(0.1)
    assert running.player.position.x > 52 and running.player.position.y == pytest.approx(60) and still.player.position == Vec2(50, 60)


# --- Metrica ----------------------------------------------------------------------------------------------------------------------

def event(kind, start, end, who, to="", subtype="", team="Home", period="1"):
    return {"Team": team, "Type": kind, "Subtype": subtype, "Period": period, "Start Frame": str(start), "End Frame": str(end), "From": who, "To": to}


def test_receptions_suivies_d_une_seconde_de_possession():
    rows = [event("PASS", 10, 30, "Player1", "Player 2"), event("PASS", 55, 70, "Player2", "Player3"), event("PASS", 94, 100, "Player3", "Player1"),  # 24 images : trop court
            event("PASS", 200, 210, "Player1", "Player2", "HEAD"), event("SHOT", 300, 310, "Player2"), event("PASS", 400, 410, "Player1", "Player2"),
            event("CHALLENGE", 450, 450, "Player9", team="Away"), event("PASS", 500, 510, "Player1", "Player2"), event("PASS", 600, 610, "Player2", "Player1", period="2")]
    assert cc.receptions(rows) == [(1, 30, "home-Player1", "home-Player2"), (1, 100, "home-Player3", "home-Player1")]


def test_gardiens_reconnus_a_leur_place():
    assert cc.keepers({"home-a": [4, 5, 60], "home-b": [40, 50], "away-a": [101, 102], "away-b": [60, 65]}) == {"home-a", "away-a"}


def test_une_seconde_rejouee_vers_les_deux_cibles():
    out = cc.second_of("2", "1", frames())
    assert out["course"] < out["but"] and out["vitesse"] == pytest.approx(2.0) and out["déplacement"] == pytest.approx(2.0)


def test_match_metrica(monkeypatch, tmp_path):
    folder = tmp_path / "metrica" / "Sample_Game_1"
    folder.mkdir(parents=True)
    header = "Team,Type,Subtype,Period,Start Frame,Start Time [s],End Frame,End Time [s],From,To,Start X,Start Y,End X,End Y\n"
    (folder / "Sample_Game_1_RawEventsData.csv").write_text(header + "Home,PASS,,1,260,0,300,0,Player1,Player2,0,0,0,0\nHOME,SHOT,,1,400,0,410,0,Player2,,0,0,0,0\n".replace("HOME", "Home"))
    places = {"home-Player1": (30, 34), "home-Player2": (50, 60), "home-Player3": (3, 34), "away-Player8": (70, 34), "away-Player9": (103, 34)}

    def film(_):
        for n in range(1, 501):
            yield sr.Frame("metrica", "1", 1, n / 25, None, tuple(sr.Player(i, i.split("-")[0], x + (3.0 * (n - 300) / 25 if i == "home-Player2" else 0.0), y, True) for i, (x, y) in places.items()), None, None)
    monkeypatch.setattr(sr, "DATA_DIR", tmp_path)
    monkeypatch.setattr(sr, "read_metrica", film)
    (one,) = cc.metrica_match(1)
    assert one["receveur"] == "1|home-Player2" and one["vitesse"] == pytest.approx(3.0) and one["déplacement"] == pytest.approx(3.0) and one["course"] < one["but"]


@pytest.mark.parametrize("each, both, expected", [([-0.1, -0.2], (-0.15, -0.2, -0.1), cc.BETTER), ([-0.1, 0.01], (-0.05, -0.1, -0.01), cc.WORSE), ([-0.1, -0.1], (-0.1, -0.2, 0.0), cc.WORSE)])
def test_verdict_metrica(each, both, expected):
    assert cc.metrica_verdict(each, both) == expected


def test_lecture_metrica(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 20)
    match = [{"receveur": str(k % 5), "but": 1.7, "course": 1.4, "vitesse": 2.0, "déplacement": 2.4} for k in range(20)]
    text = cc.metrica_report([match, match])
    assert cc.BETTER in text and "-0.300" in text


# --- calcul à blanc ----------------------------------------------------------------------------------------------------------------

def spell(start, got, done, goal, run):
    return {"départ": start, "réception": got, "contrôle fini": done, "fin": done, "comment": "pass", "place": [50.0, 34.0 + got], "vrai": [51.0, 34.0 + done],
            "but": [51.0, 34.0 + goal], "règle": [51.0, 34.0 + run], "adversaire": [60.0, 34.0], "domicile": True, "caps": 0}


@pytest.mark.parametrize("run, known, expected", [(25, True, sc.GO), (15, True, sc.TOO_SMALL), (25, False, sc.UNREADABLE)])
def test_portee(monkeypatch, run, known, expected):
    monkeypatch.setattr(cp, "DRAWS", 10)
    ours = [{"fil": [spell(26, 25, 15, 15, run), spell(25, 25, 25, 25, 25)]}] * 3
    real = [{"fil": [{"départ": 25, "réception": 25, "contrôle fini": None, "fin": 25, "comment": "pass"}] * 9 + [{"départ": 25, "réception": 25, "contrôle fini": None, "fin": 10, "comment": "pass"}]}] * 3
    monkeypatch.setattr(sc, "KNOWN", {"réception": (1.0, 1.0), "contrôle fini": (0.5 if known else 0.6, None), "fin": (0.5, 0.9)})
    text = cc.reach_report(ours, real)
    assert expected in text and ("non rentré" in text) is known


def test_portee_refusee_si_le_temoin_s_ecarte(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 10)
    monkeypatch.setattr(sc, "KNOWN", {"réception": (1.0, 1.0), "contrôle fini": (0.5, None), "fin": (0.5, 1.0)})
    ours = [{"fil": [spell(25, 25, 15, 25, 25), spell(25, 25, 25, 25, 25)]}] * 3
    assert sc.UNREADABLE in cc.reach_report(ours, [{"fil": [{"départ": 25, "réception": 25, "contrôle fini": None, "fin": 25, "comment": "pass"}]}] * 3)


def test_releves_reels_du_l190e(monkeypatch):
    """`lp.real_match` et `sc.real_match`, sans test propre jusqu'ici (contrôle qualité du L190e)."""
    def row(start, stop, who, **more):
        return {"event_type": "player_possession", "frame_start": str(start), "frame_end": str(stop), "player_id": str(who), "team_id": "1", "period": "1",
                "end_type": "pass", "start_type": "pass_reception", "is_header": "False", "hand_pass": "False", "pass_outcome": "successful",
                "player_targeted_id": "", "game_interruption_before": "", "game_interruption_after": "", "team_in_possession_phase_type": "create"} | more

    def men(k):
        field = {str(i): (50.0, 10.0 + 5 * i) for i in range(1, 10)} | {"0": (50.0 + 0.2 * k, 62.0)}
        rest = {"g": (2.0, 34.0), "8a": (60.0, 40.0), "9a": (103.0, 34.0)}
        return tuple(sr.Player(i, "away" if i.endswith("a") else "home", *xy, True, "GK" if i in ("g", "9a") else "CM") for i, xy in (field | rest).items())
    phases = ("create", "set_play")
    monkeypatch.setattr(se, "possessions", lambda mid: [row(10, 20, 1), row(32, 50, 0, end_type="possession_loss")])
    monkeypatch.setattr(se, "ball_heights", lambda mid: {k: 0.1 for k in range(90)})
    monkeypatch.setattr(sr, "read_skillcorner", lambda mid: (sr.Frame("s", mid, 1, k / 10, None, men(k), "home", phases[k >= 30], "1", k) for k in range(60)))
    wide = lp.real_match("x")
    assert wide["présence"][0] == 6 and wide["largeur"] == [3.0, pytest.approx(3 * 47.0), 6.0]  # images 0, 10, 20 : les suivantes sont sur coup de pied arrêté
    assert wide["fil"] == [{"départ": 28.0, "réception": 28.0, "contrôle fini": None, "fin": 28.0, "comment": "perdu"}]
    controls = sc.real_match("x")["contrôles"]
    assert [len(controls[n]) for n in cp.VOTING] == [1, 1, 1]
    one = controls["0"][0]
    assert one["place"] == [56.4, 62.0] and one["vrai"] == [58.4, 62.0] and one["course"] == [2.0, 0.0] and one["écarts"][2] < one["écarts"][0]


def test_releve_au_moteur_neutre():
    out = cc.play(12100, 8.0)
    assert out["empreinte"] == se.play(12100, 8.0, probe=False)["empreinte"]
    gaps = sorted(math.dist(s["vrai"], s["but"]) for s in out["fil"] if "but" in s)
    assert len(gaps) > 30 and gaps[len(gaps) // 2] < 1e-6 and any(s["règle"] != s["but"] for s in out["fil"] if "but" in s)
