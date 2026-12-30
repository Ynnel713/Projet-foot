"""Le receveur laisse venir le ballon ou l'attaque (ticket v2-realisme/L27b, DEC-349) : règle à la main, rejeu, passes Metrica, verdict."""
import math

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_controle as sc
from scripts import sonde_espace_receveur as se
from scripts import sonde_receveur_a_blanc as rb
from scripts import sonde_venue_au_ballon as v
from scripts import suivi_reel as sr
from v2engine import freinage
from v2engine.anticipation import BallTrack, first_touch
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.movement import accel_tau_s, distance_covered_m, reachable_speed_mps

AXIS = 34.0


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 40)


def man(name, x, y, team="home", vx=0.0, vy=0.0):
    now, past = se.Man(team, x, y), se.Man(team, x - vx * cp.SPEED_FRAMES * v.DT, y - vy * cp.SPEED_FRAMES * v.DT)
    return sc.state(name, {name: now}, {name: past})


def ball_path(start, end, speed=11.31, seconds=1.8):
    """Passe du moteur : 15 m, partie à 11,31 m/s."""
    way, place, out = (Vec2(*end) - Vec2(*start)).normalized() * speed, Vec2(*start), [Vec2(*start)]
    for _ in range(round(seconds / v.DT)):
        way = freinage.step_velocity(way, v.DT)
        place = place + way * v.DT
        out.append(place)
    return out


def scene(receiver, foes, start=None):
    """Passe de 15 m venue de l'axe vers un joueur arrêté en `receiver`."""
    balls = ball_path(start or (receiver[0], receiver[1] + 15.0), receiver)
    return v.Scene(man("R", *receiver), balls, [[man(f"a{k}", *f, team="away") for k, f in enumerate(foes)]])


def side(place):
    return abs(place.y - AXIS)


def test_ailier_libre_reste_ouvert_et_serre_il_attaque():
    wing = (60.0, AXIS - 23.0)
    today, free = (v.replay(scene(wing, [(74.0, AXIS - 23.0)]), rule) for rule in (False, True))
    assert side(today[0]) < 20.2 and side(free[0]) > 22.3 and free[2] and free[1] > today[1] + 0.3
    halfway = v.replay(scene(wing, [(69.0, AXIS - 23.0)]), True)
    assert side(today[0]) + 0.3 < side(halfway[0]) < side(free[0]) - 2.0 and today[1] <= halfway[1] < free[1]  # il vient juste assez
    tight = scene(wing, [(60.0, AXIS - 25.0)])
    now, rule = v.replay(tight, False), v.replay(tight, True)
    assert rule[1] == now[1] and rule[0].distance_to(now[0]) < 0.2  # même point, tenu au lieu d'être relu à chaque pas


def test_milieu_axial():
    """Passe de 15 m dans l'axe : gêné des deux côtés, il l'attaque comme aujourd'hui ; un seul adversaire à 8 m derrière lui, il vient un peu moins ; seul, il attend."""
    def came(foes, rule):
        s = v.Scene(man("R", 60.0, AXIS), ball_path((45.0, AXIS), (60.0, AXIS)), [[man(f"a{k}", *f, team="away") for k, f in enumerate(foes)]])
        got = v.replay(s, rule)
        return 60.0 - got[0].x, got[1]
    behind, lane = (68.0, AXIS), (49.9, AXIS + 5.0)
    today = came([behind], False)
    assert came([behind, lane], True)[0] == pytest.approx(today[0], abs=0.4) and came([behind, lane], True)[1] == today[1]
    assert 2.0 < came([behind], True)[0] < today[0] - 0.4 and came([behind], True)[1] > today[1]
    assert came([], True)[0] < 0.5


def test_sans_adversaire_il_reste_sur_sa_course():
    still = v.replay(scene((60.0, 11.0), []), True)
    assert still[0].distance_to(Vec2(60.0, 11.0)) < 1.0


def choice(foes, receiver=(60.0, 11.0), vx=0.0):
    s = scene(receiver, foes)
    me, path = man("R", *receiver, vx=vx), v.flight_of(s.balls)
    track = BallTrack([(k * v.DT, p, 0.0) for k, p in enumerate(path)], False)
    ball = BallState(position=path[0], velocity=(path[1] - path[0]) * 10.0, receiver="R", landed=True)
    return me, ball, track, s.rivals[0], rb.Course(me.position, me.velocity)


@pytest.mark.parametrize("foe", [(74.0, 11.0), (66.0, 11.0), (60.0, 9.0), (52.0, 20.0), (60.0, 18.0), (90.0, 60.0)])
def test_jamais_plus_gene_qu_au_premier_contact(foe):
    me, ball, track, rivals, course = choice([foe])
    got, (when, where) = v.meeting(course, 0.0, me, ball, track, rivals, 0.0), first_touch(me, ball, track)
    limit = v.earliest_rival_s(ball, track, rivals, 0.0)
    if when < limit:
        assert v.hindrance(rivals, got.place, got.when_s) <= v.hindrance(rivals, where, when) + 1e-9 and got.when_s < limit
    else:
        assert got is None or got.when_s < limit


def test_ordre_des_criteres():
    assert v.ahead((0.1, 9.0, 9.0), (0.2, 0.0, 0.0)) and v.ahead((0.1, 1.0, 9.0), (0.1 + 1e-12, 2.0, 0.0)) and v.ahead((0.0, 1.0, 1.0), (0.0, 1.0, 2.0))
    assert not v.ahead((0.0, 1.0, 1.0), (0.0, 1.0, 1.0))


def test_gene_a_cinq_metres():
    foe = man("a", 50.0, AXIS, "away")
    assert v.hindrance([foe], Vec2(50.0, AXIS), 1.0) == 1.0 and v.hindrance([], Vec2(50.0, AXIS), 1.0) == 0.0
    assert v.hindrance([foe], Vec2(70.0, AXIS), 0.5) == 0.0 and 0.0 < v.hindrance([foe], Vec2(54.0, AXIS), 0.5) < 1.0


def test_aucun_point_avant_l_adversaire():
    me, ball, track, rivals, course = choice([(60.0, 25.5)])  # sur le trajet, au départ du ballon
    assert v.meeting(course, 0.0, me, ball, track, rivals, 0.0) is None


def test_le_point_tenu_devient_faux():
    me, ball, track, rivals, course = choice([(74.0, 11.0)])
    kept = v.meeting(course, 0.0, me, ball, track, rivals, 0.0)
    assert v.still_good(kept, me, ball, track, rivals, 0.0)
    assert not v.still_good(kept, me, ball, track, [man("a", kept.place.x, kept.place.y, "away")], 0.0)  # un rival y est avant
    assert not v.still_good(kept, man("R", 40.0, 11.0), ball, track, rivals, 0.0) and not v.still_good(kept._replace(when_s=0.0), me, ball, track, rivals, 0.0)


@pytest.mark.parametrize("vx", (0.0, 4.0))
@pytest.mark.parametrize("ahead_m, seconds", ((3.0, 1.5), (6.0, 1.6)))
def test_l_allure_arrive_a_l_heure(vx, ahead_m, seconds):
    me = man("R", 50.0, AXIS, vx=vx)
    share = v.pace(me, v.Meeting(Vec2(50.0 + ahead_m, AXIS), seconds, False))
    assert 0.0 <= share <= 1.0
    done = distance_covered_m(vx, share * reachable_speed_mps(me), accel_tau_s(me.acceleration), seconds)
    if vx == 4.0 and ahead_m == 3.0:
        assert share < 1e-5 and done >= ahead_m  # son élan suffit
    else:
        assert 0.3 < share < 1.0 and done == pytest.approx(ahead_m, abs=0.01)
    assert v.pace(me, v.Meeting(Vec2(80.0, AXIS), 1.5, False)) == 1.0  # trop loin : pleine vitesse
    assert v.pace(me, v.Meeting(Vec2(53.0, AXIS), 1.5, True)) == 1.0 and v.pace(me, v.Meeting(Vec2(50.0, AXIS), 1.5, False)) == 0.0


def test_trajet_vrai_puis_freine():
    balls = [Vec2(10.0 + k, AXIS) for k in range(6)]
    path = v.flight_of(balls)
    assert path[:6] == balls and 0.9 < path[6].x - path[5].x < 1.0 and path[-1].x > 30.0 and all(b.x >= a.x for a, b in zip(path, path[1:]))
    slowing = [Vec2(x, AXIS) for x in (10.0, 13.0, 15.0, 16.0, 17.0, 17.1)]  # touché à la dernière image : sa vitesse se lit de 0,3 à 0,1 s avant
    assert 0.9 < v.flight_of(slowing)[6].x - 17.1 < 1.0
    assert v.flight_of([Vec2(103.0, AXIS), Vec2(104.0, AXIS), Vec2(104.9, AXIS)])[-1].x <= 105.0


def test_ecarts_d_une_passe():
    s = scene((60.0, 11.0), [(74.0, 11.0)])
    row = v.judged(s, Vec2(60.0, 13.0), Vec2(60.0, 26.0), {"receveur": "1|R"})
    assert row["venue"] == pytest.approx(2.0) and row["adversaire"] == 14.0 and row["côté"] == 23.0 and row["côté vrai"] == 21.0 and row["attend"]
    now, rule = v.replay(s, False)[0], v.replay(s, True)[0]
    assert row["moteur"] == now.distance_to(Vec2(60.0, 13.0)) and row["règle"] == rule.distance_to(Vec2(60.0, 13.0))


# --- Metrica ------------------------------------------------------------------------------------------------------------------------

def event(kind="PASS", sub="", who="Player1", to="Player2", start=10, end=60):
    return {"Team": "Home", "Type": kind, "Subtype": sub, "Period": "1", "Start Frame": str(start), "End Frame": str(end), "From": who, "To": to}


def test_passes_metrica():
    got = v.metrica_passes([event(), event(sub="HEAD"), event(sub="CROSS-X"), event(kind="SHOT"), event(to="")])
    assert got == [(1, 10, 60, "home-Player1", "home-Player2")]
    for restart, kept in (("THROW IN", 0), ("CORNER KICK", 0), ("FREE KICK", 1), ("KICK OFF", 1)):
        assert len(v.metrica_passes([event(kind="SET PIECE", sub=restart), event()])) == kept


def test_un_match_metrica(monkeypatch, tmp_path):
    """Passe de 12 m en 1,2 s (31 images à 25 par seconde) ; le receveur avance de 1 m/s."""
    folder = tmp_path / "metrica" / "Sample_Game_1"
    folder.mkdir(parents=True)
    head = list(event())
    (folder / "Sample_Game_1_RawEventsData.csv").write_text("\n".join(",".join(row) for row in ([head] + [[str(e[h]) for h in head] for e in (event(start=100, end=130), event(who="Player2", to="Player9", start=100, end=130))])), encoding="utf-8")

    def frame(n):
        t = (n - 100) / 25.0
        spots = {"home-Player1": (40.0, AXIS), "home-Player2": (52.0, AXIS + t), "home-Player9": (3.0, AXIS), "away-Player7": (70.0, AXIS), "away-Player8": (102.0, AXIS)}
        ball = (40.0 + 10.0 * max(0.0, t), AXIS)
        return sr.Frame("metrica", "1", 1, n / 25.0, ball, tuple(sr.Player(i, i.split("-")[0], *xy, True) for i, xy in spots.items()), None, None)
    monkeypatch.setattr(sr, "DATA_DIR", tmp_path)
    monkeypatch.setattr(sr, "read_metrica", lambda game: (frame(n) for n in range(1, 400)))
    (row,) = v.metrica_match(1)  # l'autre passe va au gardien
    assert row["receveur"] == "1|home-Player2" and row["durée"] == pytest.approx(1.2) and row["adversaire"] == pytest.approx(18.0) and row["côté"] == 0.0
    assert row["venue"] == pytest.approx(0.0, abs=0.01) and row["côté vrai"] == pytest.approx(1.2)


def test_image_manquante():
    men = [{"R": se.Man("home", 50, 30), "P": se.Man("home", 40, 30), "a": se.Man("away", 60, 30)}] * 5
    good = v.scene_of("R", "P", men, men, [(40.0 + k, 30.0) for k in range(5)])
    assert len(good.balls) == 5 and [r.name for r in good.rivals[0]] == ["a"]
    assert v.scene_of("R", "P", men, men, [(40.0, 30.0)] * 4 + [None]) is None and v.scene_of("X", "P", men, men, [(40.0, 30.0)] * 5) is None


# --- lecture --------------------------------------------------------------------------------------------------------------------------

def data(one=-0.4, two=-0.4, waits=True):
    def rows(shift, tag):
        return [{"receveur": f"{tag}|{k % 6}", "moteur": 2.0, "règle": 2.0 + shift + 0.01 * (k % 3), "attend": waits or k % 2 == 0, "venue": 0.5, "adversaire": 6.0, "côté": 25.0, "côté vrai": 25.0,
                 "côté moteur": 15.0, "côté règle": 25.0, "durée": 1.0, "durée moteur": 1.0, "durée règle": 1.2} for k in range(30)]
    return {"metrica 1": rows(one, 1), "metrica 2": rows(two, 2), "x": rows(5.0, 3)}


@pytest.mark.parametrize("one, two, said", [(-0.4, -0.4, v.BETTER), (-0.4, 0.1, v.WORSE), (0.3, 0.3, v.WORSE), (-0.02, -0.005, v.WORSE)])
def test_verdict(one, two, said):
    text = v.report(data(one, two))
    assert text.count("VERDICT") == 1 and f"VERDICT A1 : {said}" in text and "premier contact 0.000 ; règle 1.000" in text
    assert v.verdict([-0.1, -0.1], (-0.1, -0.2, 0.0)) == v.WORSE


def test_seules_les_passes_ou_le_point_change_votent():
    rows = dict(v.groups(data(waits=False)))
    assert len(rows["Metrica 1"]) == 15 and len(rows["Metrica réunis"]) == 30 and len(rows["SkillCorner"]) == 15


def test_la_puissance_ne_montre_aucun_ecart():
    text = v.power(data())
    assert "demi-intervalle" in text and "règle" not in text and "-0." not in text and math.isfinite(np.mean([v.gap(r) for r in data()["x"]]))


# --- étape 2, nos matchs --------------------------------------------------------------------------------------------------------------

def flight(foes, receiver=(60.0, 11.0), seen=None, frames=40):
    """Passe de 15 m du moteur vers un receveur arrêté ; adversaires immobiles dans le relevé."""
    away = [man(f"a{k}", *f, team="away") for k, f in enumerate(foes)]
    held = {n: {} for n in rb.HELD}
    path = ball_path((receiver[0], receiver[1] + 15.0), receiver)
    return rb.Flight(man("R", *receiver), path[0], (path[1] - path[0]) * (1.0 / v.DT), 0.0, [rb.Frame(away, away if seen is None else seen, held)] * frames)


def test_le_presseur_court_vers_le_point_de_chaque_rejeu():
    """Même point que le match : course relevée, au centimètre ; point plus éloigné de lui ou plus près : il suit."""
    f, still = flight([(69.0, 11.0)]), Vec2(69.0, 11.0)

    def near(note):
        c = v.replay_ours(f, {k: note for k in range(40)}, v.TODAY)
        return c.near_m, c.man.position
    alone, place = near(v.Note())
    first = v.receiving_point(f.receiver, rb.loose_ball(f, f.position, f.velocity, f.frames[0]))
    same = near(v.Note(False, "a0", still, 0.9, first))[0]
    toward = near(v.Note(False, "a0", still, 0.9, first + Vec2(6.0, 0.0)))[0]  # le match visait 6 m plus loin vers lui : ici il doit avancer
    assert same == pytest.approx(alone, abs=0.15) and toward < alone - 1.0


def test_le_role_du_pas_suivant_guide_la_course(monkeypatch):
    """La note `k + 1` porte le rôle qui a servi à aller de `k` à `k + 1` ; le tour de tête se lit au pas `k`."""
    used, read = [], []
    monkeypatch.setattr(v.Pressers, "follow", lambda self, note, *a: used.append(note.intensity))
    monkeypatch.setattr(v, "meeting", (lambda real: lambda *a: read.append(round(a[1], 1)) or real(*a))(v.meeting))
    v.replay_ours(flight([], frames=6), {k: v.Note(k == 3, None, None, float(k), None) for k in range(6)}, v.RULE)
    assert used[:8] == [1.0, 2.0, 3.0, 4.0, 5.0, 5.0, 5.0, 5.0] and read[:2] == [0.0, 0.3]


def test_un_presseur_relaye_garde_son_ecart_mais_reprend_sa_course():
    men, p = [man("a0", 69.0, 11.0, team="away"), man("a1", 75.0, 11.0, team="away")], v.Pressers()
    for _ in range(5):
        p.follow(v.Note(False, "a0", Vec2(69.0, 11.0), 0.9, Vec2(60.0, 11.0)), men, Vec2(50.0, 11.0), Vec2(0.0, 0.0))
    first = p.moved(men)[0]
    assert first.position.x < 69.0 and first.velocity.x < -0.5
    p.follow(v.Note(False, "a1", Vec2(75.0, 11.0), 0.9, Vec2(60.0, 11.0)), men, Vec2(60.0, 11.0), Vec2(0.0, 0.0))
    assert p.moved(men)[0].position == first.position and p.moved(men)[0].velocity == men[0].velocity


def test_libre_il_attend_serre_il_attaque_dans_nos_matchs():
    free, today = (v.replay_ours(flight([(75.0, 11.0)]), {}, m) for m in (v.RULE, v.TODAY))
    assert free.waited and v.aside(free.man.position) > 22.3 > 20.2 > v.aside(today.man.position) and not today.waited and free.seconds > today.seconds
    tight = [v.replay_ours(flight([(60.0, 9.0)]), {}, m) for m in (v.RULE, v.TODAY)]
    assert abs(tight[0].seconds - tight[1].seconds) < 0.11 and tight[0].near_m >= tight[1].near_m - 0.2


def test_il_ne_voit_que_ce_qu_il_percoit(monkeypatch):
    """Adversaire non perçu : il attend comme s'il était seul ; relu au tour de tête."""
    read = []
    monkeypatch.setattr(v, "meeting", (lambda real: lambda *a: read.append(a[1]) or real(*a))(v.meeting))
    unseen = v.replay_ours(flight([(60.0, 9.0)], seen=[]), {}, v.RULE)
    alone = v.replay_ours(flight([]), {}, v.RULE)
    assert unseen.man.position == alone.man.position and unseen.near_m < 5.0
    before = len(read)
    v.replay_ours(flight([]), {k: v.Note(True) for k in range(40)}, v.RULE)
    assert before < 6 < len(read) - before


def test_ballon_a_portee_d_un_adversaire():
    assert v.replay_ours(flight([(60.2, 20.0)], seen=[]), {}, v.RULE).cut and not v.replay_ours(flight([(75.0, 11.0)]), {}, v.RULE).cut


def test_apres_le_controle():
    goal, course = v.after_control(man("R", 60.0, 11.0, vy=-3.0))
    assert goal < 24.0 < course


@pytest.fixture(scope="module")
def played():
    return v.play(12100, 5.0)


def test_match_inchange(played):
    assert played["empreinte"] == se.play(12100, 5.0, probe=False)["empreinte"]
    t = np.array(played["passes"])
    assert t.shape[1] == len(v.FIELDS) and len(t) > 20 and np.isfinite(t).all() and v.col(t, "attend").any()
    assert np.percentile(np.abs(v.col(t, "témoin, adversaire") - v.col(t, "match, adversaire")), 75) < 0.1  # le témoin redonne le match


def table(wing_rule, tight_rule=30, cut_rule=4, tight_old=38, tight_today=30, wing=67.5, seeds=v.SEEDS, n=200):
    """`n` passes par match vers une aile ; parts en pour cent."""
    def share(k, percent, yes, no):
        return yes if k < percent * n / 100 else no
    out = []
    for g in seeds:
        rows = []
        for k in range(n):
            row = dict.fromkeys(v.FIELDS, 1.0) | {"côté au départ": 25.0, "Vision": 65.0, "Anticipation": 65.0, "match, côté": share(k, wing, 25.0, 15.0), "match, adversaire": share(k, 30, 2.0, 6.0)}
            for m, w, t, c in ((v.TODAY, wing, tight_today, 4), (v.RULE, wing_rule, tight_rule, cut_rule), (v.OLD, 80, tight_old, 5)):
                row |= {f"{m}, côté": share(k, w, 25.0, 15.0), f"{m}, adversaire": share(k + g % 2, t, 2.0, 6.0), f"{m}, coupée": share(k, c, 1.0, 0.0)}
            rows.append([row[f] for f in v.FIELDS])
        out.append({"graine": g, "passes": rows, "à part": {"autre joueur": 1}})
    return out


@pytest.mark.parametrize("change, said", [
    ({}, "calcul à blanc tenu"), ({"wing_rule": 82}, "PAS DE CODE"), ({"tight_rule": 32}, "PAS DE CODE"), ({"cut_rule": 6}, "PAS DE CODE"), ({"tight_old": 33}, "AUCUNE CONCLUSION"),
    ({"tight_today": 33, "tight_rule": 33, "tight_old": 40}, "AUCUNE CONCLUSION"), ({"wing": 71}, "AUCUNE CONCLUSION"), ({"seeds": range(12524, 12559)}, "AUCUNE CONCLUSION")])
def test_verdict_a_blanc(change, said):
    text = v.judgement(table(**({"wing_rule": 83} | change)))
    assert text.count("VERDICT") == 1 and f"VERDICT : {said}" in text
