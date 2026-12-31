"""Montée des partenaires après une passe (ticket v2-realisme/L27c, D-143, étape 1) : lecture d'une passe, rôles, ligne, repesage, règle de décision."""
from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_montee_partenaires as mp
from v2engine.cerveau import APPEL, TENIR


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 40)


def photo(k: int, team: str = "home", speed: float = 1.0, before: float = 0.5, unseen=(), receiver_x: float = 60.0) -> dict[str, se.Man]:
    """Partenaires à `before` m/s avant la passe, `speed` après ; le receveur est pris à `receiver_x`."""
    t = k / 10.0
    run = (speed if k > 0 else before) * t
    spots = {"P": (50.0, 34.0), "R": (receiver_x, 30.0), "loin": (5.0, 60.0), **{f"m{i}": (45.0 + run, 20.0 + 5 * i) for i in range(5)}}
    out = {}
    for n, (x, y) in spots.items():
        x, y = (x, y) if team == "home" else (105.0 - x, 68.0 - y)
        out[n] = se.Man(team, x, y, False, n not in unseen)
    return out | {"g": se.Man(team, 3.0 if team == "home" else 102.0, 34.0, True, True)}


def read(received=1.0, dead=None, strict=True, roles=None, **shape):
    row = mp.reading("P", "R", lambda k: photo(k, **shape), received, dead, strict, roles)
    return row if row is None else dict(zip(mp.FIELDS, row))


@pytest.mark.parametrize("team", ("home", "away"))
def test_avance_des_partenaires_a_chaque_moment(team):
    row = read(team=team)
    assert [row[m] for m in mp.MOMENTS] == pytest.approx([-1.0, -0.5, 1.0, 2.0, 4.0]) and row["gain"] == pytest.approx(10.0) and row["tiers"] == 1.0 and row["vol"] == 1.0


def test_passes_ecartees_et_perte():
    assert read(dead=2.0) is None and math.isnan(read(dead=3.0)["+ 4 s"]) and read(dead=4.1)["+ 4 s"] == pytest.approx(4.0)
    assert read(receiver_x=49.0) is None and read(receiver_x=50.0) is not None and read(receiver_x=76.0) is None
    assert read(unseen=("P",)) is None and read(unseen=("P",), strict=False) is not None and read(unseen=("m0", "loin")) is None


def test_roles_des_partenaires():
    row = read(roles={"m0": TENIR, "m1": TENIR, "m2": APPEL, "m3": "soutien"})
    assert [row[f"nombre, {n}"] for n in mp.GROUPS] == [2, 1, 2] and row["avance, à leur place"] == pytest.approx(4.0) and row["avance, en appel"] == pytest.approx(2.0)


def test_ligne_des_quatre_derniers():
    men = {f"d{i}": se.Man("home", 20.0 + 2 * i, 10.0 * i) for i in range(4)} | {f"m{i}": se.Man("home", 40.0 + i, 5.0 * i) for i in range(6)} | {"g": se.Man("home", 3.0, 34.0, True)}
    assert mp.line_point(men, "m0") == [40.0, 23.0, 1, 4]
    mirror = {n: m._replace(team="away", x=105.0 - m.x) for n, m in men.items()}
    hidden = mirror | {"d3": mirror["d3"]._replace(seen=False), "m5": mirror["m5"]._replace(seen=False)}
    assert mp.line_point(mirror, "m0") == [40.0, 23.0, 0, 4] and mp.line_point(hidden, "m0") == [40.0, 23.0, 0, 3]
    assert mp.line_point(men, "g") is None and mp.line_point({n: m for n, m in men.items() if n != "m5"}, "m0") is None


def test_possession_posee_au_reel():
    def one(start, end, team, cut="", period="1"):
        return {"frame_start": start, "frame_end": end, "team_id": team, "player_id": f"{team}{start}", "period": period, "game_interruption_after": cut}
    calm = mp.settled([one(0, 40, "A"), one(45, 60, "A"), one(70, 130, "B"), one(140, 200, "B", "touche"), one(210, 250, "B")])
    assert calm == [(50, "A45"), (55, "A45"), (60, "A45"), (120, "B70"), (125, "B70"), (130, "B70"), *((n, "B140") for n in range(140, 201, 5))]


def test_suivi_d_une_passe_au_moteur():
    probe, shots = mp.RiseProbe(1), {k: photo(k) for k in range(-25, 60)}
    probe.intent = {f"m{i}": TENIR for i in range(5)}

    def step(k, holder=None, restart=None):
        players = [SimpleNamespace(name=n, team=m.team, position=SimpleNamespace(x=m.x, y=m.y), poste="GK" if m.keeper else "MC") for n, m in shots[k].items()]
        probe(round(10.0 + k / 10.0, 1), players, SimpleNamespace(holder=holder, restart=restart), None)
    for k in range(-25, 1):
        step(k, "P")
    probe.open = ("P", "R", shots[0], 10.0)
    probe.intent = dict(probe.intent)
    for k in range(1, 45):
        step(k, None if k < 10 else "R")
    (row,) = probe.table
    assert row[mp.N["- 2 s"]] == pytest.approx(-1.0) and row[mp.N["réception"]] == pytest.approx(1.0) and row[mp.N["+ 4 s"]] == pytest.approx(4.0) and row[mp.N["nombre, à leur place"]] == 5
    assert not probe.follow and probe.line == []  # huit joueurs : pas de ligne


def rows(rise: float, gain: float, matches: int = 6, held: int = 5, line: float = 0.5, noise: float = 0.0, seed: int = 0) -> list[dict]:
    rng, out = np.random.default_rng(seed), []
    for m in range(matches):
        lines = []
        for _ in range(30):
            up = rise + noise * rng.normal()
            lines.append([gain, 1, 1.0, -0.5, -0.2, 0.6 * up, up, 1.5 * up, held, held * up, 5 - held, (5 - held) * up, 0, 0.0])
        out.append({"graine": m, "match": m, "lignes": lines, "larges": lines, "ligne": [[b, 10 + line * b, side, 4] for b in range(20, 70, 5) for side in (0, 1)], "à part": {"écartée": 0}})
    return out


def test_repesage_sur_les_vraies_passes():
    """Nos passes courtes montent peu, les longues beaucoup ; le réel n'a que des longues : seules les longues comptent."""
    ours = [a | {"lignes": a["lignes"] + b["lignes"]} for a, b in zip(rows(1.0, 3.0), rows(4.0, 20.0))]
    a, b = mp.pair(ours, rows(2.0, 20.0), mp.column("+ 2 s"))
    assert a[0] == pytest.approx(4.0) and b[0] == pytest.approx(2.0) and np.allclose(a - b, 2.0)


def test_parts_de_l_exces_font_un():
    shares = mp.carried(rows(2.5, 10.0, held=4), rows(1.0, 10.0))
    assert sum(v[0] for v in shares.values()) == pytest.approx(1.0) and shares["à leur place"][0] == pytest.approx(0.8)


def test_pente_a_equipe_egale():
    """Dans chaque équipe la ligne ne bouge pas ; celle qui domine l'a plus haute : la pente doit rester nulle."""
    match = {"ligne": [[b, 15.0, 0, 4] for b in range(12, 40, 2)] + [[b, 45.0, 1, 4] for b in range(50, 78, 2)]}
    assert mp.slope([match] * 3, 1)[0] == pytest.approx(0.0)
    assert mp.slope(rows(1.0, 5.0, line=0.35), 1)[0] == pytest.approx(0.35)


def test_pente_sur_les_seuls_joueurs_vus_et_memes_hauteurs():
    """Ligne courbe : pente 0,2 en bas, 0,8 en haut. Vue seulement en bas au réel, elle se compare à notre bas."""
    def curve(b):
        return 10 + 0.2 * b if b < 45 else 10 + 0.2 * 45 + 0.8 * (b - 45)
    every = [[b, curve(b), 1, 4 if b < 45 else 2] for b in range(10, 80)]
    ours, real = ([{"ligne": every}] * 3 for _ in range(2))
    engine, truth = mp.slopes(ours, real)["quatre derniers vus"]
    assert truth[0] == pytest.approx(0.2) and engine[0] == pytest.approx(0.2, abs=0.05) and mp.slope(ours, 1)[0] > 0.4


@pytest.mark.parametrize("excess, wide, shares, wanted", (((1.3, 1.0, 1.6), (1.0, 0.8, 1.2), (0.6, 0.3), mp.PLACES), ((1.3, 1.0, 1.6), (1.0, 0.8, 1.2), (0.3, 0.6), mp.RUNS),
                                                         ((1.3, 1.0, 1.6), (1.0, 0.8, 1.2), (0.4, 0.4), mp.MIXED), ((0.6, 0.4, 0.8), (1.0, 0.8, 1.2), (0.9, 0.1), mp.NOTHING),
                                                         ((0.9, -0.1, 1.9), (1.0, 0.8, 1.2), (0.9, 0.1), mp.NOTHING), ((1.3, 1.0, 1.6), (0.2, -0.1, 0.5), (0.9, 0.1), mp.NOTHING)))
def test_regle_de_la_cause(excess, wide, shares, wanted):
    assert mp.cause(excess, wide, dict(zip(mp.GROUPS, shares))) == wanted


def test_regle_de_la_forme():
    good, weaker = ((0.50, 0.49, 0.51), (0.30, 0.25, 0.35), (0.6, 0.5, 0.7)), ((0.52, 0.5, 0.54), (0.36, 0.3, 0.42), (0.7, 0.6, 0.8))
    yes, no = (0.3, 0.1, 0.5), (0.1, -0.1, 0.3)
    assert mp.form([good, weaker], yes, yes) == (mp.SLOPE, 0.35)  # la correction la moins forte
    assert mp.form([good, ((0.5, 0.49, 0.51), (0.48, 0.44, 0.52), (0.96, 0.9, 1.02))], yes, yes) == (mp.EARLY, None)  # une seule lecture passe
    assert mp.form([((0.70, 0.6, 0.8), *good[1:]), good], yes, no) == (mp.NO_FORM, None)  # notre pente illisible ; déjà lancés avant la passe
    assert mp.form([((0.5, 0.49, 0.51), (0.45, 0.42, 0.48), (1.1, 1.0, 1.2))] * 2, no, yes) == (mp.NO_FORM, None)


def test_un_exces_a_vitesse_constante_n_est_pas_trop_tot():
    """Vol de 1 s, montée deux fois trop rapide du début à la fin : 50 % de l'excès est là à la réception, sans rien de propre au vol."""
    def steady(v):
        return [r | {"lignes": [[10.0, 1, 1.0, -2 * v, -v, v, 2 * v, 4 * v, 5, 10 * v, 0, 0.0, 0, 0.0]] * 5} for r in rows(1.0, 10.0)]
    pace = mp.speeds(steady(2.0), steady(1.0))
    assert all(v[0] == pytest.approx(1.0) for v in pace.values())


def test_egalites_des_regles():
    edge = lambda a, b: dict(zip(mp.GROUPS, (a, b)))
    assert mp.cause((mp.LEAST_M, 0.1, 1.0), (0.5, 0.1, 1.0), edge(0.5, 0.4)) == mp.PLACES and mp.cause((1.0, 0.0, 1.5), (0.5, 0.1, 1.0), edge(0.5, 0.4)) == mp.NOTHING
    assert mp.cause((1.0, 0.1, 1.5), (0.5, 0.0, 1.0), edge(0.5, 0.4)) == mp.NOTHING and mp.cause((1.0, 0.1, 1.5), (0.5, 0.1, 1.0), edge(0.4, 0.5)) == mp.RUNS
    none, truth, ratio = (0.0, 0.0, 0.0), (0.3, 0.2, 0.4), (0.6, 0.4, 0.8)
    for own, wanted in ((0.40, mp.SLOPE), (0.60, mp.SLOPE), (0.39, mp.NO_FORM), (0.61, mp.NO_FORM)):
        assert mp.form([((own, 0.3, 0.7), truth, ratio)] * 2, none, none)[0] == wanted
    assert mp.form([((0.5, 0.4, 0.6), (0.3, 0.2, 0.5), ratio)] * 2, none, none)[0] == mp.NO_FORM and mp.form([((0.5, 0.4, 0.6), truth, (0.6, 0.4, 1.0))] * 2, none, none)[0] == mp.NO_FORM
    assert mp.form([((0.7, 0.4, 0.6), truth, ratio)], (0.1, 0.0, 0.2), (0.1, 0.05, 0.2))[0] == mp.NO_FORM


def follow(plan, frames=None):
    """Passe de P vers R partie à 10 s, suivie jusqu'à 14,4 s ; `plan(k)` : (porteur, arrêt de jeu)."""
    probe, shots = mp.RiseProbe(1), frames or {k: photo(k) | {"a": se.Man("away", 80.0, 10.0)} for k in range(-25, 60)}
    for k in range(-25, 45):
        if k == 1:
            probe.open = ("P", "R", shots[0], 10.0)
        holder, restart = ("P", None) if k <= 0 else plan(k)
        players = [SimpleNamespace(name=n, team=m.team, position=SimpleNamespace(x=m.x, y=m.y), poste="GK" if m.keeper else "MC") for n, m in shots[k].items()]
        probe(round(10.0 + k / 10.0, 1), players, SimpleNamespace(holder=holder, restart=restart), None)
    return probe


def test_ballon_perdu_au_moteur():
    lost, late, cut = (follow(p) for p in (lambda k: (None if k < 10 else "R" if k < 15 else "a", None), lambda k: (None if k < 10 else "R" if k < 30 else "a", None),
                                           lambda k: (None if k < 10 else "R", "touche" if k >= 18 else None)))
    assert lost.table == [] and lost.lost["non reçue ou perdue avant 2 s"] == 1 and cut.table == []
    assert math.isfinite(late.table[0][mp.N["+ 2 s"]]) and math.isnan(late.table[0][mp.N["+ 4 s"]])


def test_ligne_au_moteur_apres_cinq_secondes():
    """Une équipe complète tient le ballon : un point toutes les 0,5 s, à partir de 5 s ; l'arrêt de jeu ou l'adversaire remet le compte à zéro."""
    men = {f"h{i}": se.Man("home", 20.0 + 3 * i, 6.0 * i) for i in range(10)} | {f"a{i}": se.Man("away", 90.0 - 3 * i, 6.0 * i) for i in range(10)}
    players = [SimpleNamespace(name=n, team=m.team, position=SimpleNamespace(x=m.x, y=m.y), poste="MC") for n, m in men.items()]

    def line(plan):
        probe = mp.RiseProbe(1)
        for k in range(0, 121):
            holder, restart = plan(k)
            probe(round(k / 10.0, 1), players, SimpleNamespace(holder=holder, restart=restart), None)
        return probe.line
    assert len(line(lambda k: ("h5", None))) == 15 and line(lambda k: ("h5", None))[0] == [35.0, 24.5, 1, 4]
    assert len(line(lambda k: ("h5" if k < 60 else "a5", None))) == 2 + 1 + 2  # 5,0 et 5,5 s, puis l'adversaire de 11,0 à 12,0 s
    assert len(line(lambda k: ("h5", "touche" if k == 80 else None))) == 6


@pytest.mark.parametrize("change, wanted", (({}, mp.PLACES), ({"held": 1}, mp.RUNS), ({"rise": 1.1}, mp.NOTHING)))
def test_verdict_du_rapport(monkeypatch, change, wanted):
    """Du relevé au verdict, graines et matchs en règle."""
    monkeypatch.setattr(mp, "SEEDS", range(6))
    monkeypatch.setattr(mp, "REAL", 6)
    ours, real = rows(**({"rise": 2.5, "gain": 10.0, "noise": 0.2} | change)), rows(1.0, 10.0, line=0.3, noise=0.2, seed=1)
    text = mp.report(ours, real)
    assert f"=> VERDICT : {wanted}" in text and ("=> " + mp.SLOPE + ", 0.5 -> 0.3" in text) is (wanted == mp.PLACES)


def test_rapport_prefere_la_vitesse_pendant_le_vol(monkeypatch):
    """Notre ligne suit comme la vraie : seule la forme 2 reste, et elle se lit pendant le vol, pas l'inverse."""
    monkeypatch.setattr(mp, "SEEDS", range(6))
    monkeypatch.setattr(mp, "REAL", 6)

    def shaped(caught, after):
        return [r | {"lignes": [[10.0, 1, 1.0, -0.2, -0.1, caught, after, after, 5, 5 * after, 0, 0.0, 0, 0.0]] * 5} for r in rows(1.0, 10.0)]
    real = [r | {"larges": r["lignes"]} for r in shaped(0.1, 0.2)]
    assert "=> " + mp.EARLY in mp.report(shaped(1.5, 1.8), real) and "=> " + mp.NO_FORM in mp.report(shaped(0.3, 1.8), real)


def test_rapport_sans_puissance(monkeypatch):
    """Avances trop dispersées d'un match à l'autre : 0,65 m ne se verrait pas, aucun verdict."""
    monkeypatch.setattr(mp, "SEEDS", range(6))
    monkeypatch.setattr(mp, "REAL", 6)
    wild = [a | {"graine": k, "match": k} for k, a in enumerate(x for n in (0.0, 6.0) for x in rows(n, 10.0, matches=3))]
    text = mp.report(wild, rows(1.0, 10.0))
    assert "NE PAS LIRE" in text and "mesure illisible" in text


def test_rapport_refuse_un_sens_contraire(monkeypatch):
    """Repesé, l'excès est positif ; toutes passes réunies il est négatif : illisible."""
    monkeypatch.setattr(mp, "SEEDS", range(6))
    monkeypatch.setattr(mp, "REAL", 6)
    ours = [a | {"lignes": a["lignes"] * 9 + b["lignes"]} for a, b in zip(rows(0.1, 3.0), rows(3.0, 20.0))]
    real = [a | {"lignes": a["lignes"][:1] + b["lignes"], "larges": a["lignes"][:1] + b["lignes"]} for a, b in zip(rows(0.05, 3.0), rows(1.5, 20.0))]
    assert "mesure illisible" in mp.report(ours, real)


def test_rapport_complet():
    text = mp.report(rows(2.5, 10.0, noise=0.2), rows(1.0, 10.0, line=0.3, noise=0.2, seed=1))
    assert "mesure illisible" in text  # graines et nombre de matchs contrôlés
