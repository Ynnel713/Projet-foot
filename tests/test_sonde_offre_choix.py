"""Partage offre / choix des passes vers les ailes (ticket v2-realisme/L190e, étape 1) : parts retrouvées sur des passes fabriquées, relevé au moteur."""
import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_offre_choix as oc
from scripts import suivi_reel as sr
from v2engine import couloirs

NARROW, BROAD = (0.1, 0.25, 0.3, 0.25, 0.1), (0.25, 0.15, 0.2, 0.15, 0.25)
EVEN = (0.2,) * 5
MIDDLES = np.array([-27.0, -14.5, 0.0, 14.5, 27.0])


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 40)


def invented(taste, lanes, passer=EVEN, matches=10, passes=260, seed=5, mirror=False):
    """Passes au hasard : `lanes`, couloirs des partenaires ; `passer`, celui du passeur ; `taste`, goût pour un partenaire sur l'aile."""
    rng, rows = np.random.default_rng(seed), []
    for m in range(matches):
        some = []
        for _ in range(passes):
            n, t = 9, np.zeros((9, len(cp.COLUMNS)))
            t[:, cp.C["longueur"]], t[:, cp.C["angle"]], t[:, cp.C["tiers"]] = rng.uniform(3, 35, n), rng.uniform(0, 180, n), rng.integers(0, 3)
            t[:, cp.C["trajet"]], t[:, cp.C["adversaire"]], t[:, cp.C["vu"]] = rng.uniform(0, 8, n), rng.uniform(0.5, 15, n), 1.0
            side, his = rng.choice(MIDDLES, n, p=lanes), rng.choice(MIDDLES, p=passer)
            u = taste * (oc.zones(side) == oc.WIDE) + 0.1 * t[:, cp.C["adversaire"]] - 0.05 * t[:, cp.C["longueur"]]
            p = np.exp(u - u.max())
            t[rng.choice(n, p=p / p.sum()), 0] = 1.0
            sign = -1.0 if mirror else 1.0
            t[:, cp.C["côté"]] = t[:, cp.C["côté prévu"]] = sign * side
            t[:, cp.C["côté du passeur"]] = sign * his
            some.append({"candidats": t.tolist(), "reçue": True, "espace": [6.0, 4.0, 1.0, 1.0]})
        rows.append({"match": f"{seed}-{m}", "présence": [10, 40, 30, 20], "passes": {k: some for k in ("0", "-2", "+2", "-5", "+5")} | {"hautes": []}})
    return rows


def split(ours, real):
    a, b = (oc.Side(oc.pick(r)) for r in (ours, real))
    return oc.reading(oc.shared(a, b))


def served_wide(rows):
    return np.mean([oc.zones(np.array([c[cp.C["côté"]]]))[0] == oc.WIDE for r in rows for one in r["passes"]["0"] for c in one["candidats"] if c[0] == 1.0])


def test_zones_comme_les_couloirs_du_moteur():
    for y in np.arange(0.0, 68.01, 0.01).round(2):
        folded = {0: 2, 1: 1, 2: 0, 3: 1, 4: 2}[couloirs.lane("home", y)]
        assert oc.zones(np.array([couloirs.lateral("home", y)]))[0] == folded


def test_memes_gouts_autres_places_tout_vient_de_l_offre():
    r = split(invented(0.5, NARROW, seed=1), invented(0.5, BROAD, seed=2))
    assert r["offre"][0] == pytest.approx(r["écart"][0], abs=0.04) and oc.verdict([r]) == oc.PLACEMENT


def test_memes_places_autre_gout_tout_vient_du_choix():
    r = split(invented(0.0, NARROW, seed=1), invented(1.5, NARROW, seed=2))
    assert r["choix"][0] == pytest.approx(r["écart"][0], abs=0.04) and oc.verdict([r]) == oc.PASSER
    assert r["goût du couloir"][0] == pytest.approx(r["choix"][0], abs=0.04)


def test_les_trois_parts_font_l_ecart_observe():
    ours, real = invented(0.0, NARROW, seed=1), invented(1.0, BROAD, (0.35, 0.1, 0.1, 0.1, 0.35), seed=2)
    r = split(ours, real)
    assert r["écart"][0] == pytest.approx(served_wide(real) - served_wide(ours), abs=1e-3)
    assert r["place du passeur"][0] + r["offre"][0] + r["choix"][0] == pytest.approx(r["écart"][0])
    assert r["offre A"][0] + r["choix A"][0] == pytest.approx(r["écart"][0])


def test_seule_la_place_du_passeur_change():
    """Partenaires répartis pareil dans chaque case ; le passeur sur l'aile a deux fois plus de goût pour l'aile."""
    def rows(passer, seed):
        out = invented(0.0, NARROW, passer, seed=seed, matches=14)
        rng = np.random.default_rng(seed)
        for one in (o for r in out for o in r["passes"]["0"]):
            t = np.array(one["candidats"])
            u = 2.0 * (oc.zones(t[:, cp.C["côté"]]) == oc.WIDE) * (abs(t[0, cp.C["côté du passeur"]]) > oc.WIDE_M)
            p = np.exp(u) / np.exp(u).sum()
            t[:, 0] = 0.0
            t[rng.choice(len(t), p=p), 0] = 1.0
            one["candidats"] = t.tolist()
        return out
    r = split(rows((0.05, 0.2, 0.5, 0.2, 0.05), 1), rows((0.4, 0.05, 0.1, 0.05, 0.4), 2))
    assert r["place du passeur"][0] == pytest.approx(r["écart"][0], abs=0.04) and r["écart"][0] > 0.1


def test_gauche_et_droite_se_valent():
    a = split(invented(0.0, NARROW, seed=1), invented(1.0, BROAD, seed=2))
    b = split(invented(0.0, NARROW, seed=1, mirror=True), invented(1.0, BROAD, seed=2, mirror=True))
    assert a["offre"] == pytest.approx(b["offre"], abs=1e-6) and a["choix"] == pytest.approx(b["choix"], abs=1e-6)


def test_validite_du_modele():
    held, by_place = oc.Side(oc.pick(invented(1.0, NARROW))).misfit()
    assert held < oc.VALID_GAP and by_place < 0.001


def test_le_reajustement_rapide_donne_le_meme_resultat():
    side = oc.Side(oc.pick(invented(1.0, NARROW)))
    whole = side.data.fit()
    for w in cp.resampled(side.n)[:5]:
        assert side.refit(w, whole, side.curve(whole)) == pytest.approx(side.data.fit(w, whole), abs=1e-4)


def case(gap=(0.2, 0.1, 0.3), diff=(0.1, 0.05, 0.15), literal=0.12, offer=(0.1, 0.05, 0.15)):
    return {"écart": gap, "offre": offer, "choix − offre": diff, "choix A": (literal, 0.0, 1.0)}


@pytest.mark.parametrize("cases, expected", [
    ([case()] * 3, oc.PASSER), ([case(diff=(-0.1, -0.15, -0.05))] * 3, oc.PLACEMENT), ([case(), case(), case(gap=(0.1, -0.1, 0.3))], oc.NO_GAP),
    ([case(diff=(-0.04, -0.06, -0.02), offer=(-0.01, -0.02, 0.0))] * 3, oc.UNCLEAR), ([case(literal=0.09)] * 3, oc.UNCLEAR), ([case(), case(), case(diff=(0.1, -0.01, 0.2))], oc.UNCLEAR),
    ([case(), case(diff=(-0.1, -0.15, -0.05))], oc.UNCLEAR)])
def test_chaque_verdict(cases, expected):
    assert oc.verdict(cases) == expected


def test_portrait_compte_les_passes():
    t = np.zeros((2, len(cp.COLUMNS)))
    t[0, 0], t[0, cp.C["longueur"]], t[0, cp.C["angle"]], t[0, cp.C["côté"]] = 1.0, 20.0, 180.0, 25.0
    t[1, cp.C["longueur"]], t[1, cp.C["côté"]], t[1, cp.C["adversaire"]] = 8.0, -25.0, 9.0
    rows = [{"présence": [2, 6, 8, 4], "passes": {"0": [{"candidats": t.tolist(), "reçue": False, "espace": None},
                                                          {"candidats": t.tolist(), "reçue": True, "espace": [6.0, 4.0, 1.0, 1.0]}]}}]
    p = {k: v[0] for k, v in oc.portrait(rows).items()}
    assert p["passes vers : ailes"] == p["passeur : axe"] == p["recule de 10 m ou plus"] == 1.0 and p["passes reçues"] == 0.5
    assert p["coéquipiers au moment d'une passe : ailes"] == p["coéquipiers pendant toute la possession : ailes"] == 2.0
    assert p["coéquipiers seuls à 8 m sur les ailes, par passe"] == 1.0
    assert (p["D-59, libre à 5 m à la réception"], p["D-59, libre à 5 m au départ"], p["cas de D-59"]) == (0.0, 1.0, 1.0)


def test_centre_et_changement_d_aile():
    t = np.zeros((2, len(cp.COLUMNS)))
    t[:, cp.C["tiers"]], t[:, cp.C["côté du passeur"]], t[0, 0], t[0, cp.C["avance"]] = 2, 25.0, 1.0, 95.0
    assert oc.is_cross(t)
    for column, value in (("côté", -25.0), ("avance", 80.0), ("tiers", 1), ("côté du passeur", 5.0)):
        other = t.copy()
        other[:, cp.C[column]] = value
        assert not oc.is_cross(other)


def test_selection_des_passes():
    rows = invented(0.0, NARROW, matches=1, passes=3)
    ones = rows[0]["passes"]["0"]
    ones[0]["arrêt"] = True
    next(c for c in ones[1]["candidats"] if c[0] == 1.0)[cp.C["vu"]] = 0.0
    for c in ones[2]["candidats"]:
        c[cp.C["longueur"]] = 30.0 if c[0] == 1.0 else 10.0
    assert len(oc.pick(rows)[0]) == 3 and len(oc.pick(rows, running=True)[0]) == 2 and len(oc.pick(rows, seen=True)[0]) == 2
    assert all(t[:, cp.C["longueur"]].max() <= 25 for t in oc.pick(rows, reach=25.0)[0])
    rows[0]["passes"]["hautes"] = [ones[0]]
    assert len(oc.pick(rows, high=True)[0]) == 4


def test_seules_les_passes_hautes_perdent_leurs_centres(monkeypatch):
    rows = invented(0.0, NARROW, matches=1, passes=3)
    rows[0]["passes"]["hautes"] = rows[0]["passes"]["0"][:1]
    monkeypatch.setattr(oc, "is_cross", lambda t: True)
    assert len(oc.pick(rows, high=True)[0]) == 3


@pytest.mark.parametrize("wrong, readable", [(False, True), (True, False)])
def test_un_chiffre_connu_manque_arrete_la_lecture(monkeypatch, wrong, readable):
    monkeypatch.setattr(cp, "DRAWS", 4)
    monkeypatch.setattr(oc, "SILENT", {})
    monkeypatch.setattr(oc, "known", lambda *_: {"x": (2.0 if wrong else 1.0, 1.0, 0.1)})
    text = oc.report(invented(0.0, NARROW, matches=5, seed=1), invented(1.0, BROAD, matches=5, seed=2))
    assert ("Portrait" in text) is readable and (oc.UNREADABLE in text) is not readable


# --- relevés --------------------------------------------------------------------------------------------------------------------

def test_match_reel(monkeypatch):
    def event(start, stop, who, **more):
        return {"event_type": "player_possession", "frame_start": str(start), "frame_end": str(stop), "player_id": str(who), "team_id": "1", "period": "1",
                "end_type": "pass", "start_type": "pass_reception", "is_header": "False", "hand_pass": "False", "pass_outcome": "successful",
                "player_targeted_id": "", "game_interruption_before": "", "game_interruption_after": "", "team_in_possession_phase_type": "create"} | more

    def men(k):
        out = {"1": (85, 34), "2": (80, 60), "3": (80, 34), "4": (2, 34), "8": (80, 40 - 0.1 * k), "9": (103, 34)}
        return tuple(sr.Player(i, "home" if i < "8" else "away", *xy, True, "GK" if i in "49" else "CM") for i, xy in out.items())
    heights = {k: 3.0 if 41 < k < 60 else 0.1 for k in range(90)}
    monkeypatch.setattr(se, "possessions", lambda mid: [event(10, 20, 1), event(32, 40, 3, game_interruption_before="throw_in_for"), event(60, 70, 2, end_type="shot")])
    monkeypatch.setattr(se, "ball_heights", lambda mid: heights)
    monkeypatch.setattr(sr, "read_skillcorner", lambda mid: (sr.Frame("s", mid, 1, k / 10, None, men(k), "home", None, "1" if k < 30 else None, k) for k in range(90)))
    out = oc.real_match("x")
    ground, high = out["passes"]["0"], out["passes"]["hautes"]
    assert len(ground) == len(high) == 1 and len(out["passes"]["-5"]) == 1
    assert ground[0]["espace"] == [4.0, 2.8, 1.0, 1.0] and not ground[0]["arrêt"] and high[0]["arrêt"]
    chosen = next(c for c in high[0]["candidats"] if c[0] == 1.0)
    assert (chosen[cp.C["côté"]], chosen[cp.C["avance"]], chosen[cp.C["avance du passeur"]]) == (26.0, 80.0, 80.0)
    assert out["présence"] == [3, 3, 0, 3]


@pytest.fixture(scope="module")
def played():
    return oc.play(12100, 12.0)


def test_releve_au_moteur_neutre_et_complet(played):
    assert played["empreinte"] == se.play(12100, 12.0, probe=False)["empreinte"]
    before = cp.play(12100, 12.0)
    assert [one["candidats"] for one in played["passes"]["0"]] == [one["candidats"] for one in before["passes"]["0"]] and played["comptes"] == before["comptes"]
    assert played["passes"]["hautes"] and played["présence"][0] > 100
    assert sum(played["présence"][1:]) == 9 * played["présence"][0]
    assert all((one["espace"] is not None) == one["reçue"] for one in played["passes"]["0"])
