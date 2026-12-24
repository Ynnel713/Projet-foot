"""Sonde de la dernière ligne (ticket v2-realisme/L54b2a) : partage exact, rythme du recul, règle de lecture, neutralité."""

import statistics
from types import SimpleNamespace

import numpy as np
import pytest

from scripts import rapport_defensif as rd
from scripts import sonde_derniere_ligne as sl
from v2engine import bloc as bloc_module
from v2engine import match


@pytest.mark.parametrize("depths", [[20.0, 24.0, 25.0, 31.0], [20.0, 24.0, 25.0, 31.0, 32.0], [22.0, 22.0, 22.0, 22.0]])
def test_poids_du_retard(depths):
    values = {f"d{i}": x for i, x in enumerate(depths)}
    weights = sl.lag_weights(values)
    assert sum(w * values[k] for k, w in weights.items()) == pytest.approx(statistics.median(depths) - min(depths))
    assert sum(weights.values()) == pytest.approx(0.0)


def test_poids_du_plus_grand_ecart():
    values = {"a": 12.0, "b": -20.0, "c": 3.0, "d": -5.0}
    weights = sl.gap_weights(values)
    assert weights == {"b": -1.0, "d": 1.0}
    assert sum(w * values[k] for k, w in weights.items()) == pytest.approx(15.0)


def men(depths, sides=(-20.0, -7.0, 7.0, 20.0, 0.0), seen=True):
    return [rd.Man(f"d{i}", x, y, True, seen) for i, (x, y) in enumerate(zip(depths, sides))]


def test_lecteur_partage_le_retard_et_ventile_par_role():
    def split(team, backs):
        assert team == "home"
        out = {}
        for k, b in backs.items():
            depth, side = [30.0, *[0.0] * 9], [b.side, *[0.0] * 9]
            depth[-1] = b.depth - 30.0  # tout l'écart est « en route »
            out[k] = (depth, side, "marquer" if k == "d0" else "se replacer", "descend")
        return out
    reader = sl.LineReader(split)
    reader.team = "away"
    reader._instant((30.0, 0.0), men([24.0, 30.0, 30.0, 32.0]), [])
    cells = reader.cells
    base = "retard|25-40 m|quatre"
    assert cells[f"{base}|total"] == pytest.approx(6.0)
    assert cells[f"{base}|{sl.SHAPE}"] == pytest.approx(0.0)
    assert cells[f"{base}|{sl.WAY} : marquer"] == pytest.approx(6.0)
    assert cells["place|25-40 m|marquer|descend|en route"] == pytest.approx(-6.0)
    assert cells["trou|25-40 m|quatre|total"] == pytest.approx(14.0)


def test_lecteur_ecarte_ligne_incomplete_ou_position_estimee():
    reader = sl.LineReader()
    reader.team = "away"
    reader._instant((30.0, 0.0), men([24.0, 30.0, 30.0]), [])
    reader._instant((30.0, 0.0), men([24.0, 30.0, 30.0, 31.0], seen=False), [])
    reader._instant((15.0, 0.0), men([10.0, 12.0, 12.0, 12.0]), [])
    assert not reader.cells


def feed(rhythm, ball, depth, team="away", start=0.0, stop=3.0):
    for i in range(round((stop - start) * 10) + 1):
        t = start + i / 10.0
        rhythm.feed(t, team, ball(t), {f"d{k}": rd.Man(f"d{k}", depth(t) + k, 0.0, True, True) for k in range(4)})


def advance(t):
    return 50.0 - 6.0 * t


def test_rythme_releve_un_cas_et_ses_reculs():
    r = sl.Rhythm()
    feed(r, advance, lambda t: 35.0 - 2.0 * t)
    assert len(r.cases) == 1
    assert r.cases[0]["ballon"] == pytest.approx([50.0, 47.0, 44.0, 38.0, 32.0])
    assert r.cases[0]["métier"] == pytest.approx([36.5, 35.5, 34.5, 32.5, 30.5])


def test_rythme_releve_la_place_du_moteur():
    r = sl.Rhythm()
    for i in range(31):
        t = i / 10.0
        r.feed(t, "away", advance(t), {f"d{k}": rd.Man(f"d{k}", 35.0, 0.0, True, True) for k in range(4)}, {f"d{k}": 34.0 - t for k in range(4)})
    assert r.cases[0]["place"] == pytest.approx([34.0, 33.5, 33.0, 32.0, 31.0])


@pytest.mark.parametrize("ball", [lambda t: 50.0 - 2.0 * t, lambda t: 70.0 - 6.0 * t, lambda t: 50.0 - (6.0 * t - 3.0 if t > 0.5 else 0.0)])
def test_rythme_ecarte_avance_lente_ballon_loin_ou_depart_mou(ball):
    r = sl.Rhythm()
    feed(r, ball, lambda t: 35.0)
    assert not r.cases


def test_rythme_coupe_au_changement_d_equipe():
    r = sl.Rhythm()
    feed(r, advance, lambda t: 35.0, stop=1.5)
    feed(r, advance, lambda t: 35.0, team="home", start=1.6, stop=3.0)
    assert not r.cases


def rows(n, slow, rng):
    """Recul de 6 m en 3 s ; part faite à 1 et 2 s : un tiers et deux tiers, moins `slow`."""
    out = []
    for _ in range(n):
        cases = []
        for _ in range(6):
            y0 = 32.0 + rng.uniform(0.0, 4.0)
            cases.append({"ballon": [50.0, 47.0, 44.0, 38.0, 32.0],
                          "métier": [y0, y0 - 1.0, y0 - 6.0 * (1 / 3 - slow), y0 - 6.0 * (2 / 3 - slow), y0 - 6.0]})
        out.append({"rythme": cases})
    return out


def test_part_du_recul_retrouve_un_retard_injecte():
    rng = np.random.default_rng(3)
    out = sl.rhythm(rows(20, 0.10, rng), rows(20, 0.0, rng), "métier")
    engine, real = out["défenseurs"]
    assert real[0] == pytest.approx(0.5)
    assert (engine - real)[0] == pytest.approx(-0.10)
    assert out["couverture"] == 1.0


def part_rows(n, terms, rng, kind="quatre"):
    out = []
    for _ in range(n):
        cells = {f"retard|25-40 m|{kind}|n": 100.0}
        values = {k: 100.0 * (v + rng.normal(0.0, 0.1)) for k, v in terms.items()}
        cells |= {f"retard|25-40 m|{kind}|{k}": v for k, v in values.items()}
        cells[f"retard|25-40 m|{kind}|total"] = sum(values.values())
        out.append({"partage": cells})
    return out


@pytest.mark.parametrize("terms, expected", [
    ({sl.SHAPE: 0.0, sl.COVER: 1.5, sl.ERROR: 0.5, "cible du rôle : marquer": 1.5}, "AUCUNE CAUSE NOMMÉE"),  # à égalité
    ({sl.SHAPE: 0.0, sl.COVER: 2.0, sl.ERROR: 0.5, "cible du rôle : marquer": 1.0}, "CAUSE NOMMÉE : couverture"),
    ({sl.SHAPE: 0.0, sl.COVER: 0.8, sl.ERROR: 0.6, "a": 0.6, "b": 0.6, "c": 0.6, "d": 0.6}, "AUCUNE CAUSE NOMMÉE"),  # sous le tiers
    ({sl.SHAPE: 0.0, sl.COVER: 0.5, "en route : marquer": 1.0, "cible du rôle : marquer": 1.0, "cible du rôle : presser": 1.2},
     "CAUSE NOMMÉE : rôle « marquer »"),  # cible et course sommées
    ({sl.SHAPE: 0.0, sl.COVER: 0.5, "en route : autre": 2.0}, "AUCUNE CAUSE NOMMÉE"),  # rôle sans nom
])
def test_regle_du_tiers(terms, expected):
    rng = np.random.default_rng(5)
    real = [{"partage": {"retard|25-40 m|quatre|n": 100.0, "retard|25-40 m|quatre|total": 100.0 + rng.normal(0.0, 5.0)}} for _ in range(20)]
    excess, names, parts = sl.excess_parts(part_rows(60, terms, rng), real, sl.LAG, "25-40 m")
    assert parts.sum(axis=1) == pytest.approx(excess)  # partage exact à chaque tirage
    assert sl.named(excess, names, parts).startswith(expected)


def test_mecanismes_somment_cible_et_course():
    names, parts = sl.mechanisms(["cible du rôle : marquer", sl.COVER, "en route : marquer"], np.array([[1.2, 0.5, -0.2]]))
    assert names == ["rôle « marquer »", sl.COVER]
    assert parts[0] == pytest.approx([1.0, 0.5])


def test_sans_exces_aucune_cause():
    assert sl.named(np.zeros(50), ["a", "b"], np.zeros((50, 2))).startswith("pas d'excès")


def test_indicateur_a_3_m_lu_ou_refuse():
    rows = [{"sommes": {f"{sl.TRAILING} | toutes": [1, 4]}}, {"sommes": {f"{sl.TRAILING} | toutes": [2, 2]}}]
    assert sl.trailing(rows, "toutes") == pytest.approx(0.5)
    with pytest.raises(ZeroDivisionError):
        sl.trailing(rows, "détectés")


def test_mouvement_de_la_place():
    assert [sl.movement(*x) for x in ((30.0, 29.0), (30.0, 31.0), (30.0, 30.3), (30.0, 29.6), (None, 20.0))] == [
        "descend", "monte", "stable", "stable", "inconnu"]


def test_ecart_a_la_place_et_part_qui_rejoint():
    """L'écart va de la place qu'il perçoit à lui (erreur comprise), jamais la forme, la couverture ni les retards de place."""
    terms = [30.0, -3.0, 1.0, 2.0, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2]
    reader = sl.LineReader()
    reader._places("25-40 m", {"a": (terms, None, "se replacer", "descend"), "b": (terms, None, "marquer", "descend"),
                               "c": (terms, None, "se replier", "descend"), "d": (terms, None, "se replacer", "monte")})
    rows = [{"partage": dict(reader.cells)}, {"partage": dict(reader.cells)}]
    keys, table = sl.place_table(rows, "25-40 m", "écart")
    assert table.sum(axis=1) == pytest.approx(6.3)
    assert sl.joining(keys, table) == pytest.approx(6.3 / 2.0)  # deux défenseurs sur quatre
    keys, table = sl.place_table(rows, "25-40 m", "en route")
    assert sl.joining(keys, table) == pytest.approx(3.2 / 2.0)
    assert reader.cells["cumul|25-40 m|couvreur|n"] == 4.0
    assert reader.cells["cumul|25-40 m|couvreur et Teamwork|n"] == 0.0  # retard de Teamwork de l'autre côté


@pytest.mark.parametrize("value, expected", [((0.9, 0.8, 1.0), "tenue"), ((0.75, 0.74, 0.77), "non tenue"), ((0.8, 0.7, 0.9), "entre les deux")])
def test_seuil_du_retard_sur_la_place(value, expected):
    assert sl.held(value) == expected


@pytest.mark.parametrize("cas, couverture, expected", [([30, 30], 0.5, True), ([500, 29], 1.0, False), ([500, 500], 0.49, False)])
def test_rythme_lisible(cas, couverture, expected):
    assert sl.readable({"cas": cas, "couverture": couverture}) is expected


def test_rythme_ligne_partielle():
    """Trois défenseurs vus suffisent à « métier », jamais à « tous vus » ni aux quatre derniers ; deux ne suffisent pas."""
    for hidden, expected in ((1, {"ballon", "métier"}), (2, {"ballon"})):
        r = sl.Rhythm()
        for i in range(31):
            t = i / 10.0
            r.feed(t, "away", advance(t), {f"d{k}": rd.Man(f"d{k}", 35.0 + k, 0.0, True, k >= hidden) for k in range(4)})
        assert set(r.cases[0]) == expected


@pytest.mark.parametrize("before, after, expected", [
    (3.0, 1.5, " : confirmé"), (3.0, 2.8, " : non confirmé"), (0.0, 1.0, "pas d'excès établi avant"), (3.0, 4.0, " : non confirmé")])
def test_comparer_rend_son_verdict(before, after, expected):
    rng = np.random.default_rng(7)

    def side(excess, real=False):
        out = []
        for i in range(36):
            cells = {}
            for measure in (sl.LAG, sl.GAP):
                for zone in sl.ZONES:
                    total = 100.0 * (1.0 + excess + rng.normal(0.0, 0.02))
                    cells |= {f"{measure}|{zone}|quatre|{k}": v for k, v in (("n", 100.0), ("total", total), (sl.SHAPE, total))}
            out.append({"match": i, "partage": cells, "sommes": {k: [i % 5, 1] for k in (
                "hors-jeu sifflés par match", "tirs par match", "buts par match")}})
        return out
    text = sl.compare(side(before), side(after), {"skillcorner": side(0.0)})
    lines = [line for line in text.splitlines() if "ballon à 25-40 m : excès" in line]
    assert len(lines) == 2 and all(expected in line for line in lines)


def test_comparer_refuse_des_matchs_differents():
    with pytest.raises(ValueError):
        sl.compare([{"match": 1}], [{"match": 2}], {})


def test_moteur_partage_exact_neutre_et_remis_en_place():
    before = engine_state()
    plain, probed = rd.play(3, 6.0), sl.play(3, 6.0)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["sommes"] == plain["sommes"]
    count, gap = probed["contrôle"]
    assert count > 0 and gap < 0.01
    cells = probed["partage"]
    for base in {k.rsplit("|", 1)[0] for k in cells if k.startswith(("retard|", "trou|"))}:
        terms = sum(v for k, v in cells.items() if k.startswith(f"{base}|") and k.rsplit("|", 1)[1] not in ("n", "total"))
        assert terms == pytest.approx(cells[f"{base}|total"], abs=0.01)
    moves = {m: sum(v for k, v in cells.items() if k.startswith("place|") and k.endswith(f"|{m}|n")) for m in sl.MOVES}
    assert moves["inconnu"] < 0.35 * sum(moves.values())  # place d'il y a une seconde retrouvée hors du calage à 0,5 s
    assert moves["descend"] > 0 and moves["monte"] > 0
    assert engine_state() == before


def engine_state():
    return (bloc_module.DEPTH_DROP_M, bloc_module.LINE_LAG_MAX_S, bloc_module._POSITIONING_ERROR_M, match.avoid_teammates,
            match.think, bloc_module.Bloc.update, match.pass_launch, match._play_restart)


def captured(monkeypatch, without=None):
    """(couvreur ?, retard de Teamwork du joueur, termes en profondeur, ligne abaissée) de chaque défenseur relevé."""
    out, split = [], sl.LineProbe.split

    def seen(self, team, names):
        parts = split(self, team, names)
        out.extend((self.bloc.depth_cover.get(team) == p.name, bloc_module.line_lag_s(p), parts[p.name][0], parts[p.name][2])
                   for p in self.players if p.name in parts)
        return parts
    monkeypatch.setattr(sl.LineProbe, "split", seen)
    before = engine_state()
    result = sl.play(3, 12.0, without=without)
    assert engine_state() == before
    assert result["contrôle"][0] > 0 and result["contrôle"][1] < 0.01
    return out


def test_termes_du_moteur_a_leur_place(monkeypatch):
    rows = captured(monkeypatch)
    covers = [terms[1] for cover, _, terms, _ in rows if cover]
    assert covers and min(covers) == pytest.approx(-bloc_module.DEPTH_DROP_M)  # le couvreur recule de 3 m
    assert all(terms[1] == pytest.approx(0.0) for cover, _, terms, _ in rows if not cover)
    assert any(abs(terms[2]) > 0.2 for _, lag, terms, _ in rows if lag > 0.0)  # il suit sa ligne en retard
    assert any(abs(terms[4]) > 0.2 for _, _, terms, _ in rows)
    assert all(terms[4] == pytest.approx(0.0) for _, _, terms, role in rows if role in ("marquer", "presser"))


@pytest.mark.parametrize("without, index", [("couverture", 1), ("teamwork", 2), ("positioning", 4)])
def test_ablation_coupe_son_terme_et_lui_seul(monkeypatch, without, index):
    rows = captured(monkeypatch, without)
    assert all(terms[index] == pytest.approx(0.0, abs=1e-6) for _, _, terms, _ in rows)
    for other in {1, 2, 4} - {index}:
        assert any(abs(terms[other]) > 0.2 for _, _, terms, _ in rows)


def test_ligne_abaissee_par_la_vitesse(monkeypatch):
    players = [SimpleNamespace(name=n, team=team, poste="DC", home_target=SimpleNamespace(x=20.0)) for n, team in (("d", "home"), ("a", "away"))]
    ball = SimpleNamespace(position=SimpleNamespace(x=60.0))
    monkeypatch.setattr(sl, "reachable_speed_mps", lambda p: {"d": 7.2, "a": 9.0}[p.name])
    gain = 0.2 * bloc_module.CUSHION_RUN_M
    monkeypatch.setattr(sl, "components", lambda *args: (40.0, 0.0, 35.0, True, "a", ""))
    assert sl.LineProbe._lowered(None, "home", players, ball, 0.0, None) == pytest.approx(min(40.0, 35.0 + gain) - 35.0)
    monkeypatch.setattr(sl, "components", lambda *args: (40.0, 0.0, 45.0, False, "a", ""))
    assert sl.LineProbe._lowered(None, "home", players, ball, 0.0, None) == 0.0
