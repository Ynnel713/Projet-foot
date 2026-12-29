"""Calcul à blanc du passeur (ticket v2-realisme/L190d, dernier essai) : valeur de la règle calculée à la main, témoin, refus du contrat."""
import math

import numpy as np
import pytest

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import sonde_passeur_a_blanc as blank
from v2engine import decision as dec
from v2engine.geometry import Vec2
from v2engine.possession import pressure

MINUTES = 6.0


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(cp, "DRAWS", 60)


def man(name, team, x, y, poste="CM"):
    p = cp.runner(x, y, 0.0, 0.0)
    p.name, p.team, p.poste = name, team, poste
    return p


def option(near, **kwargs):
    """Une passe de 12 m en retrait vers un coéquipier dont l'adversaire est à `near` m."""
    holder, mate = man("P", "home", 50, 34), man("R", "home", 38, 34)
    foes = [man("a", "away", 38, 34 - near), man("k", "away", 104, 34, "GK")]
    judged = blank.judged_twice(dec._pass_option)
    return judged(holder, mate, foes, [], "home", None, 0.0, None, 0.3, None, 0.0, 0.0, False, **kwargs), holder, mate, foes


def test_courbe():
    assert blank.kept_share(0.5) == 0.809 and blank.kept_share(30.0) == 1.0
    assert blank.kept_share(8.2) == pytest.approx(0.9305)
    assert all(a[1] < b[1] for a, b in zip(blank.CURVE, blank.CURVE[1:]))


@pytest.mark.parametrize("near", (2.1, 4.0, 6.5, 9.9))
def test_valeur_de_la_regle_a_la_main(near):
    o, holder, mate, foes = option(near)
    keep = dec.pass_success_probability(holder, mate, foes) * blank.kept_share(near)
    middle = Vec2(44.0, 34.0)
    reached = dec.danger(mate.position, "home")
    assert o.value.new == pytest.approx(dec.option_value(holder, None, keep, reached, middle))
    old = dec.pass_success_probability(holder, mate, foes) * (1 - 0.5 * pressure(mate, foes))
    assert o.value == pytest.approx(dec.option_value(holder, None, old, reached, middle))


def test_un_receveur_tres_libre_garde_sa_valeur():
    o, *_ = option(20.0)
    assert o.value.new == pytest.approx(float(o.value))


@pytest.mark.parametrize("extra", ({"lofted": True}, {"lofted": True, "cross": True}, {"through": True}, {"header_cap_mps": 12.0}))
def test_les_autres_passes_ne_changent_pas(extra):
    o, *_ = option(4.0, **extra)
    assert blank.rule_value(o.value) == o.value


def test_les_fonctions_du_moteur_sont_rendues():
    before = dec.option_value, dec.zone_penalty
    option(4.0)
    assert (dec.option_value, dec.zone_penalty) == before


@pytest.fixture(scope="module")
def played():
    seen = {}

    class Keep(blank.BlankProbe):
        def judge(self, call, *rest):
            super().judge(call, *rest)
            seen.setdefault("appels", []).append(call)
    seen["sonde"] = Keep(41)
    seen["match"] = se.play(41, MINUTES, collector=seen["sonde"])
    return seen


def test_match_inchange_et_temoin_identique(played):
    assert played["match"]["empreinte"] == se.play(41, MINUTES, probe=False)["empreinte"]
    check = played["sonde"].checked
    assert check["décisions"] > 100 and check["témoin identique"] == check["décisions"] == len(played["sonde"].decisions)


def test_la_regle_change_des_choix_mais_pas_les_tirages(played):
    calls = played["appels"]
    changed = [c for c in calls if blank.choice(c, blank.engine_value) is not blank.choice(c, blank.rule_value)]
    assert 0 < len(changed) < 0.5 * len(calls)
    assert all(len(d) == 6 and (d[4] is not None or d[2] is d[3] is None) for d in played["sonde"].decisions)


def test_les_coequipiers_sont_decrits_comme_dans_la_sonde_du_choix():
    men = {"P": se.Man("home", 40, 34, False, True), "R": se.Man("home", 50, 30, False, True), "S": se.Man("home", 30, 54, False, True),
           "G": se.Man("home", 2, 34, True, True), "a": se.Man("away", 46, 33, False, True), "k": se.Man("away", 103, 34, True, True)}
    theirs = cp.candidates("P", "R", men, men, (0.2, 0.08))
    assert list(blank.mates_of("P", men).values()) == [[row[cp.C[n]] for n in blank.MATE] for row in theirs]


# --- lecture ------------------------------------------------------------------------------------------------------------------

def rows_of(serve, matches=8, passes=300, seed=1):
    """Matchs fabriqués : le moteur sert au hasard, la règle comme `serve(places)` ; un receveur serré au départ l'est à l'arrivée."""
    rng, out = np.random.default_rng(seed), []
    for g in range(matches):
        decisions, done = [], []
        for _ in range(passes):
            angle = float(rng.uniform(0, 180))  # le même pour tous : la part vers l'avant ne bouge pas
            mates = [[float(rng.uniform(5, 25)), angle, 1, 10.0, float(rng.uniform(1, 15))] for _ in range(6)]
            decisions.append([0, 0, int(rng.integers(0, 6)), serve([m[4] for m in mates]), mates, 0])
            near = float(rng.uniform(1, 15))
            done.append(pass_row(longueur=float(rng.uniform(5, 25)), adversaire=near, **{"arrivée": near}))
        out.append({"graine": g, "contrôle": {"décisions": passes, "témoin identique": passes}, "décisions": decisions, "jouées": done})
    return out


def figures(rows):
    return blank.compared(np.array([blank.one_match(r, blank.tight_table(rows)) for r in rows]))


def test_une_regle_qui_sert_le_plus_libre_n_est_pas_refusee():
    c = figures(rows_of(lambda near: int(np.argmax(near))))
    assert c["avance de liberté du visé (m)"]["écart"][1] > 3.0 and c["réceptions serrées prévues"]["écart"][2] < 0.0
    assert blank.refusals(c, 0.33) == []


def test_une_regle_qui_sert_le_plus_serre_est_refusee():
    missing = blank.refusals(figures(rows_of(lambda near: int(np.argmin(near)))), 0.33)
    assert len(missing) >= 2 and missing[0].startswith("avance de liberté")


def test_d_ou_vient_le_gain():
    mates = [[12.0, 90.0, 1, 10.0, 2.0], [12.0, 90.0, 1, 10.0, 14.0]]
    rows = [{"décisions": [[0, 0, 0, 1, mates, 0], [0, 3, 0, None, mates, 0], [0, 0, 0, None, mates, 0], [0, 0, None, None, None, 0]], "jouées": [pass_row(adversaire=2.0, perdue=1), pass_row(adversaire=14.0)]}]
    said = blank.moves(rows, blank.lost_table(rows))
    assert said[0].endswith("1.0000 -> 0.0000") and said[1].endswith("1.0000 -> 0.0000")
    assert said[2].endswith("25.00 % des décisions, adversaire +12.00 m") and said[3] == "  passe au sol -> conduite : 25.00 % des décisions"


def test_une_regle_sans_effet_est_refusee():
    rows = rows_of(lambda near: 0)
    for r in rows:
        for d in r["décisions"]:
            d[3] = d[2]
    assert len(blank.refusals(figures(rows), 0.33)) == 2


def made(forward):
    good = {"moteur": 0.5, "règle": 0.5, "écart": (0.0, 0.0, 0.0), "bande": 0.025}
    return {n: dict(good) for n in blank.SHARES} | {"avance de liberté du visé (m)": {"écart": (0.2, 0.1, 0.3)}, "réceptions serrées prévues": {"écart": (-0.005, -0.008, -0.002)},
                                                    "passes au sol vers l'avant": {"moteur": 0.40, "règle": forward, "écart": (forward - 0.40, 0, 0), "bande": 0.02}}


def test_les_passes_vers_l_avant_peuvent_se_rapprocher_du_reel():
    assert blank.refusals(made(0.35), 0.33) == []
    assert blank.refusals(made(0.45), 0.33) == ["passes au sol vers l'avant : hors de la bande"]


def test_un_gain_incertain_ou_une_part_en_baisse_sont_refuses():
    free, share = "avance de liberté du visé (m)", blank.SHARES[0]
    assert blank.refusals(made(0.40) | {free: {"écart": (0.1, -0.1, 0.3)}}, 0.33) == ["avance de liberté du visé : hausse non établie"]
    lower = {"moteur": 0.5, "règle": 0.4, "écart": (-0.1, -0.12, -0.08), "bande": 0.025}
    assert blank.refusals(made(0.40) | {share: lower}, 0.33) == [f"{share} : hors de la bande"]


def test_les_reperes_connus_valident_le_calcul():
    good = dict(blank.KNOWN)
    assert blank.valid(good, 1.0) and not blank.valid(good, 0.98)
    assert not blank.valid(good | {"avance de liberté": 0.60}, 1.0)
    assert blank.valid(good | {"avance de liberté": 0.55}, 1.0) and not blank.valid(good | {"adversaire au départ": 8.7}, 1.0)


def pass_row(**known):
    return [known.get(n, d) for n, d in zip(blank.PLAYED, (12.0, 7.8, 0.46, 1, 0, 0, 90.0, 1, 5.0))]


def zone_rows(extra, matches=8, passes=1500, seed=4, forward=0.06):
    """Passes plus courtes et vers l'avant plus souvent en zone saturée ; `extra` : perte propre à la zone."""
    rng, out = np.random.default_rng(seed), []
    for _ in range(matches):
        some = []
        for _ in range(passes):
            zone, ahead = rng.uniform() < 0.25, rng.uniform()
            angle = 30.0 if ahead < (0.6 if zone else 0.3) else 90.0
            lost = rng.uniform() < 0.10 + forward * (angle < 60) + extra * zone
            some.append(pass_row(longueur=float(rng.uniform(5, 14) if zone else rng.uniform(5, 28)), adversaire=float(rng.uniform(5, 8)), zone=int(zone), angle=angle, perdue=int(lost)))
        out.append({"jouées": some + [pass_row(reçue=0, perdue=1, zone=1, adversaire=6.0, **{"arrivée": None})] * 50})
    return out


def test_zone_saturee_comparee_a_place_egale():
    none, real = blank.crowded(zone_rows(0.0)), blank.crowded(zone_rows(0.08))
    assert none["à place égale"][0] == pytest.approx(0.0, abs=0.02) and none["brut"][0] > 0.005
    assert real["à place égale"][0] == pytest.approx(0.08, abs=0.025) and sum(real["passes"]) == 12000


def test_le_sens_de_la_passe_ne_passe_pas_pour_un_effet_de_zone():
    z = blank.crowded(zone_rows(0.0, forward=0.4))
    assert z["brut"][0] > 0.08 and z["à place égale"][0] == pytest.approx(0.0, abs=0.02)


@pytest.mark.parametrize("raw, level, said", [
    ((0.03, 0.01, 0.05), (0.005, -0.01, 0.02), "en partie deux fois"), ((0.03, 0.01, 0.05), (0.03, 0.01, 0.05), "à garder"),
    ((0.03, 0.01, 0.05), (0.02, -0.01, 0.05), "non tranché"), ((-0.02, -0.03, 0.01), (0.005, -0.01, 0.02), "non retrouvé")])
def test_verdict_de_la_zone(raw, level, said):
    assert said in blank.zone_verdict({"brut": raw, "à place égale": level})


def test_la_table_redonne_le_taux_des_receptions_du_moteur(played):
    """Longueur et place lues au départ des deux côtés : sinon la moitié des passes changent de case."""
    rows = [{"jouées": blank.lines(played["sonde"].passes)}]
    got = blank.played(rows[0])
    got = got[got[:, blank.P["reçue"]] == 1.0]
    assert len(got) > 40
    assert blank.foretold(rows, blank.tight_table(rows)) == pytest.approx((got[:, blank.P["arrivée"]] <= 3.0).mean())
    assert blank.known(rows)["réceptions à 3 m ou moins"] == pytest.approx(np.mean([r[se.C["d1"]] <= 3.0 for r in played["match"]["passes"]["base"]]), abs=0.05)


def test_decisions_d_avant_le_controle_a_part():
    rows = rows_of(lambda near: 0, matches=1, passes=10)
    rows[0]["décisions"][0][5] = 1
    table = blank.tight_table(rows)
    assert blank.one_match(rows[0], table)[0, 0] == 10 and blank.one_match(rows[0], table, settled=True)[0, 0] == 9


def test_le_choix_rejuge_se_relit_avec_la_sonde_du_choix():
    rows = rows_of(lambda near: int(np.argmax(near)))
    ours, rule = (cp.preference(blank.as_choices(rows, s))[0] for s in (0, 1))
    assert rule > ours + 1.0 and math.isfinite(ours)
