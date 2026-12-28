"""Sonde de fidélité aux attributs, défense (ticket methode/ATT-02a, DEC-278)."""

from __future__ import annotations

import json
import math
import random
from collections import Counter
from dataclasses import replace
from functools import lru_cache
from types import SimpleNamespace

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import sonde_profils as sp
from tests.scenes import player
from v2engine import defense, match
from v2engine.defense import COUVERTURE, MARQUAGE, Assignment, own_goal
from v2engine.geometry import Vec2
from v2engine.trace import PASSE, PERTE, REMISE

MINUTES = 6.0


@lru_cache(maxsize=None)
def short(attribute, high, probe=True):
    return sf.play(3, attribute, high, duration_minutes=MINUTES, probe=probe, keep_cases=probe)


# --- forçage --------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("attribute, high", [("Tackling", "home"), ("Work Rate", "away"), (None, None)])
def test_dix_joueurs_de_champ_a_85_contre_dix_a_60_gardien_intact(monkeypatch, attribute, high):
    seen, real = {}, match._build_players

    def build(lineup, team, positions):
        cards = {p.name: dict(p.attributes) for p in lineup.players}
        plain = real(lineup, team, positions)
        seen[team] = (plain, sf.force_wrap(real, attribute, high)(lineup, team, positions), cards,
                      {p.name: p.attributes for p in lineup.players})
        return plain
    monkeypatch.setattr(match, "_build_players", build)
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(1)
    match.simulate_match(clubs[6], clubs[7], duration_minutes=0.02)
    assert set(seen) == {"home", "away"}
    for team, (plain, forced, cards, sheets) in seen.items():
        assert sheets == cards  # la fiche du club n'a pas bougé
        moved = 0
        for before, after in zip(plain, forced, strict=True):
            if attribute is None or before.poste == "GK":
                assert after == before
                continue
            moved += 1
            note = 85 if team == high else 60
            assert after.attributes == {**before.attributes, attribute: note}
            assert replace(after, attributes=before.attributes) == before  # place, rôle, style, vitesse : inchangés
        assert moved == (0 if attribute is None else 10)


def test_la_sonde_ne_change_pas_le_match():
    assert short("Anticipation", "away")["empreinte"] == short("Anticipation", "away", False)["empreinte"]
    names = ("think", "pass_readers", "resolve_tackle", "_build_players")
    before = [getattr(match, n) for n in names] + [defense.DefensiveRoles.update, defense.DefensiveRoles._seen_at]
    sf.play(3, duration_minutes=0.05)
    assert before == [getattr(match, n) for n in names] + [defense.DefensiveRoles.update, defense.DefensiveRoles._seen_at]


@lru_cache(maxsize=None)
def quarter(attribute, high):
    return sf.play(5, attribute, high, duration_minutes=15.0)["équipes"]


def test_play_regle_l_attribut_et_l_equipe_demandes():
    """À 85 en Teamwork, personne ne quitte le bloc ; à 60, on le quitte."""
    for high, low in (("home", "away"), ("away", "home")):
        cells = quarter("Teamwork", high)
        assert cells[high]["équipe"].get("départs", 0) == 0 and cells[low]["équipe"]["départs"] > 0


def test_lecture_et_marquage_atteints_dans_un_vrai_match():
    cells = [quarter("Anticipation", "home")[t]["équipe"] for t in ("home", "away")]
    for what in ("passes lues", "coupées lues", "coupées non lues", "instants de marquage"):
        assert sum(c.get(what, 0) for c in cells) > 0, what
    assert cells[0]["passes lues"] / cells[0]["passes adverses"] > cells[1].get("passes lues", 0) / cells[1]["passes adverses"]


def test_tacles_gagnes_comptes_a_part():
    holder, back = player("p", "away", 60.0, 34.0), player("a", "home", 59.0, 34.0, poste="DC")
    probe, _ = _probe(holder, back)
    for won, outcome in ((True, "tacle gagné"), (False, "faute"), (True, "ballon contré"), (True, "tacle gagné")):
        probe._duel(back, holder, won, outcome)
    assert _whole(probe)["tacles gagnés"] == 2


def test_affiches_toutes_distinctes():
    for start in (2600, 2640, 2760):
        pairs = {sf.fixture(i) for i in range(start, start + 54)}
        assert len(pairs) == 54 and all(a != b for a, b in pairs)
    assert len({sf.fixture(i) for i in range(306)}) == 306


# --- compteurs ------------------------------------------------------------------------------------------------------

def _probe(*men):
    probe = sf.FidelityProbe()
    probe.group = {p.name: (p.team, sp.GROUP.get(p.poste, sf.OTHERS)) for p in men if p.poste != "GK"}
    return probe, {p.name: p for p in men}


def _whole(probe, team="home"):
    return probe.teams()[team]["équipe"]


def test_marquage_seulement_cote_but_et_a_25_m_du_but():
    near, far = player("n", "away", 24.9, 34.0), player("f", "away", 25.1, 34.0)
    backs = [player(n, "home", x, 34.0, poste="DC") for n, x in (("a", 22.9), ("b", 22.0), ("c", 20.0), ("d", 24.0))]
    probe, men = _probe(near, far, *backs)
    probe.mate = {"a": ("marquer", "n", ""), "b": ("marquer", "f", ""), "c": ("marquer", "n", ""), "d": ("couvrir", "n", "")}
    probe.goal_side = {"a": "n", "b": "f", "c": "f", "d": "n"}  # c : le côté but est celui d'un autre attaquant
    probe.spot = {"a": Vec2(23.4, 34.0)}
    probe._sample(1.0, men, "home", near, SimpleNamespace(position=Vec2(20.0, 34.0)))
    assert _whole(probe)["écart au marqué"] == pytest.approx(2.0) and _whole(probe)["instants de marquage"] == 1
    assert _whole(probe)["distance demandée"] == pytest.approx(1.5)
    assert "instants de ligne" not in _whole(probe)  # ballon à moins de 25 m


def test_presseur_au_dela_de_3_m_et_retard_de_la_ligne():
    holder = player("p", "away", 60.0, 34.0)
    men = [replace(player("a", "home", 56.9, 34.0, poste="CM"), velocity=Vec2(3.0, 4.0)),
           replace(player("b", "home", 57.0, 34.0, poste="CM"), velocity=Vec2(9.0, 0.0)),
           replace(player("c", "home", 40.0, 34.0, poste="ST"), velocity=Vec2(9.0, 0.0)),
           player("d1", "home", 30.0, 20.0, poste="DC"), player("d2", "home", 27.0, 30.0, poste="DC"),
           player("d3", "home", 31.0, 40.0, poste="LB"), player("d4", "home", 32.0, 50.0, poste="RB"),
           player("g", "home", 5.0, 34.0, poste="GK")]
    probe, names = _probe(holder, *men)
    probe.mate = {"a": ("presser", "p", "presse le porteur adverse"), "b": ("presser", "p", ""), "c": ("aller au ballon", "p", "")}
    probe.pace_asked = {"a": 0.8, "b": 1.0, "c": 1.0}
    probe._sample(1.0, names, "home", holder, SimpleNamespace(position=Vec2(60.0, 34.0)))
    cell = _whole(probe)
    assert cell["allure demandée"] == 0.8
    assert (cell["vitesse du presseur"], cell["instants de presseur"]) == (5.0, 1)  # b est à 3 m pile
    assert (cell["retard"], cell["instants de ligne"]) == (3.5, 1)  # médiane 30,5 ; plus reculé 27


def test_departs_en_episodes(monkeypatch):
    monkeypatch.setattr(sp.ProfileProbe, "__call__", lambda *a: None)
    holder, runner = player("p", "away", 60.0, 34.0), player("a", "home", 50.0, 34.0, poste="CM")
    probe, _ = _probe(holder, runner)
    ball = SimpleNamespace(restart=None, set_piece=None, holder="p", position=Vec2(60.0, 34.0))
    for now, reason in ((0.1, "quitte le bloc pour aller au ballon"), (0.2, "quitte le bloc, couvre derrière le presseur"),
                        (1.2, "quitte le bloc pour aller au ballon"), (2.0, "se replace"),
                        (2.3, "quitte le bloc pour aller au ballon")):
        probe.mate = {"a": ("aller au ballon", "p", reason)}
        probe(now, [holder, runner], ball, None)
    assert _whole(probe)["départs"] == 2  # 1,0 s d'arrêt : même épisode ; 1,1 s : un nouveau
    ball.set_piece = "corner"
    probe(9.0, [holder, runner], ball, None)
    assert _whole(probe)["départs"] == 2


def test_cote_but_contre_cote_ballon():
    marker, other, attacker = player("m", "home", 20.0, 30.0, poste="DC"), player("s", "home", 20.0, 40.0, poste="CM"), player("n", "away", 24.0, 34.0)
    probe, _ = _probe(marker, other, attacker)
    where, goal, presser = attacker.position, own_goal("home"), Vec2(40.0, 10.0)
    probe.seen = {("m", "n"): where, ("s", "n"): where}
    spots = {"m": defense._goal_side(where, goal, defense.marking_distance_m(marker)),
             "s": defense._goal_side(where, presser, defense.marking_distance_m(other))}
    roles = SimpleNamespace(assignments={k: Assignment(MARQUAGE, v, "n", Vec2(0.0, 0.0)) for k, v in spots.items()})
    probe._sides(roles, [marker, other, attacker])
    assert probe.goal_side == {"m": "n"} and probe.spot == {"m": spots["m"]}
    roles.assignments["m"] = Assignment(COUVERTURE, spots["m"], "n", Vec2(0.0, 0.0))
    probe._sides(roles, [marker, other, attacker])
    assert probe.goal_side == {}


def test_nature_des_passes_coupees():
    probe = sf.FidelityProbe()
    probe.readers = {4: frozenset({"a"}), 9: frozenset()}
    cuts = [probe.cut(SimpleNamespace(cause=c, other=o)) for c, o in ((4, "a"), (4, "b"), (9, "a"), (7, "a"))]
    assert cuts == ["lues", "non lues", "non lues", "en l'air"]


def test_fautes_et_coupes_comptees_a_la_fin(monkeypatch):
    monkeypatch.setattr(sp, "outcomes", lambda *a: None)
    a, b = player("a", "home", 20.0, 30.0, poste="CM"), player("b", "away", 20.0, 30.0)
    probe, _ = _probe(a, b)
    event = lambda **k: SimpleNamespace(**{"cause": None, "detail": "", "other": None, "team": "away", "player": "b", "minute": 0.0, **k})  # noqa: E731
    events = [event(kind=PASSE), event(kind=PERTE, detail="passe interceptée", cause=0, other="a"), event(kind=REMISE),
              event(kind=PERTE, detail="passe interceptée", cause=2, other="a"), event(kind=PERTE, detail="contrôle", cause=0, other="a")]
    probe.trace = SimpleNamespace(events=events, fouls=[SimpleNamespace(player="a"), SimpleNamespace(player="a"), SimpleNamespace(player="gardien")])
    probe.readers = {0: frozenset({"a"})}
    probe.pass_mid = {0: False}
    probe.finish()
    assert _whole(probe)["passes lues"] == 1
    assert _whole(probe)["coupées lues"] == 1 and _whole(probe)["fautes sifflées ou avantage"] == 2
    assert not {"coupées non lues", "coupées en l'air"} & set(_whole(probe))


def test_ballon_et_passes_comptes_une_seule_fois_par_equipe():
    probe = sf.FidelityProbe()
    for group in (sp.DC, sp.LAT, sf.OTHERS):
        probe.cells[("home", group)].update({"ballon adverse": 100.0, "passes adverses": 8, "duels": 2})
    whole = _whole(probe)
    assert (whole["ballon adverse"], whole["passes adverses"], whole["duels"]) == (100.0, 8, 6)


def test_un_vrai_match_recompte_sans_la_sonde(monkeypatch):
    """Fautes, départs et presseurs relevés à part, par un observateur qui n'emploie aucune règle de la sonde."""
    truth: Counter = Counter()
    left, intents, traces = {}, {}, []
    real_think, real_simulate = match.think, match.simulate_match

    def think(p, *args, **kwargs):
        out = real_think(p, *args, **kwargs)
        intents[p.name] = out
        return out

    def simulate(home, away, *, observer, on_start, **kwargs):
        next_s = [0.0]

        def both(now_s, players, ball, scoring_team):
            observer(now_s, players, ball, scoring_team)
            if ball.restart is not None or ball.set_piece is not None or scoring_team is not None or ball.holder is None:
                return
            holder = next(p for p in players if p.name == ball.holder)
            if holder.poste == "GK":
                return
            sampled = now_s + 1e-9 >= next_s[0]
            next_s[0] = now_s + 0.5 if sampled else next_s[0]
            for p in players:
                if p.team == holder.team or p.poste == "GK" or p.name not in intents:
                    continue
                if intents[p.name].reason.startswith("quitte le bloc"):
                    truth["départs"] += now_s - left.get(p.name, -99.0) > 1.0 + 1e-9
                    left[p.name] = now_s
                if sampled and intents[p.name].action == "presser" and p.position.distance_to(holder.position) > 3.0:
                    truth["instants de presseur"] += 1
        trace = real_simulate(home, away, observer=both, on_start=on_start, **kwargs)
        traces.append(trace)
        return trace
    monkeypatch.setattr(match, "think", think)
    monkeypatch.setattr(match, "simulate_match", simulate)
    row = sf.play(5, "Teamwork", "away", duration_minutes=12.0)
    cells = [row["équipes"][t]["équipe"] for t in ("home", "away")]
    assert truth["départs"] > 0 and truth["instants de presseur"] > 50
    assert sum(c.get("passes lues", 0) for c in cells) <= sum(c["passes adverses"] for c in cells)
    for what in ("départs", "instants de presseur"):
        assert sum(c.get(what, 0) for c in cells) == truth[what]
    assert sum(c.get("fautes sifflées ou avantage", 0) for c in cells) == len(traces[0].fouls)


def test_lues_non_lues_et_en_l_air_font_le_total():
    total = 0
    for row in (short("Anticipation", "away"), sf.play(5, "Anticipation", "home", duration_minutes=15.0)):
        for team in ("home", "away"):
            for cell in row["équipes"][team].values():
                parts = sum(cell.get(f"coupées {k}", 0) for k in ("lues", "non lues", "en l'air"))
                assert parts == cell.get("coupées", 0)
                total += parts
    assert total > 0


# --- lecture --------------------------------------------------------------------------------------------------------

def _rows(attribute, effects, seeds=36, start=0, noise=0.05, base=None):
    """Matchs fabriqués : `effects` mesure -> écart relatif de l'équipe à 85 ; sans effet, les deux
    équipes d'un match ont la même valeur : un écart nul l'est exactement, jamais par chance."""
    rng, rows = random.Random(start + 7), []
    for i in range(start, start + seeds):
        for high in ("home", "away"):
            teams, shared = {}, {key: rng.gauss(1.0, noise) for key in sf.METRICS}
            for team in ("home", "away"):
                cell = {}
                for key, (num, den, _, _) in sf.METRICS.items():
                    gap = effects.get(key, 0.0)
                    ratio = (1.0 + gap / 2.0 if team == high else 1.0 - gap / 2.0) * (rng.gauss(1.0, noise) if gap else shared[key])
                    cell[den] = 100.0
                    cell[num] = 100.0 * ratio * (base or 0.3)
                teams[team] = {"équipe": cell, sp.DC: dict(cell), sp.LAT: {"couloir": 4, "couloir à 25 m": 1, "couloir marqué": 1}}
            rows.append({"graine": i, "attribut": attribute, "haute": high, "score": [2, 1] if high == "home" else [1, 2], "équipes": teams})
    return rows


def test_ecart_fabrique_retrouve_et_signe():
    got = sf.compare(_rows("Tackling", {"duel": 0.30}), "duel")
    assert got["écart"] == pytest.approx(0.30, abs=0.03) and got["ic"][0] > 0.2 and got["p"] < 0.01 and got["graines"] == 36
    assert got["haut"] == pytest.approx(0.345, abs=0.01) and got["bas"] == pytest.approx(0.255, abs=0.01)
    assert sf.compare(_rows("Marking", {"marquage": -0.30}), "marquage")["ic"][1] < -0.2


def test_un_match_en_double_ou_sans_son_retour_arrete_la_lecture():
    rows = _rows("Tackling", {}, seeds=4)
    with pytest.raises(AssertionError, match="deux fois"):
        sf.compare(rows + rows[:1], "duel")
    with pytest.raises(AssertionError, match="deux sens"):
        sf.compare(rows[:-1], "duel")


def test_mesure_jamais_atteinte_non_tranchee():
    rows = _rows("Tackling", {}, seeds=4)
    for r in rows:
        for t in ("home", "away"):
            r["équipes"][t]["équipe"]["duels"] = 0.0
    got = sf.compare(rows, "duel")
    assert math.isnan(got["écart"]) and sf.verdict(got, 1, True) == sf.OPEN


def _gap(low, mid, high):
    return {"écart": mid, "ic": (low, high)}


@pytest.mark.parametrize("gap, sense, absence, expected", [
    (_gap(0.05, 0.20, 0.35), 1, False, sf.VISIBLE_), (_gap(0.02, 0.15, 0.28), 1, True, sf.VISIBLE_),
    (_gap(0.02, 0.149, 0.28), 1, True, sf.SMALL), (_gap(-0.35, -0.2, -0.05), -1, False, sf.VISIBLE_),
    (_gap(-0.35, -0.2, -0.05), 1, False, sf.INVERSE), (_gap(0.05, 0.2, 0.35), -1, True, sf.INVERSE),
    (_gap(-0.35, -0.2, -0.05), 0, False, sf.VISIBLE_), (_gap(0.01, 0.05, 0.09), 0, False, sf.SMALL),
    (_gap(-0.05, 0.01, 0.07), 1, True, sf.TO_CONFIRM), (_gap(-0.05, 0.01, 0.07), 1, False, sf.OPEN),
    (_gap(-0.05, 0.06, 0.15), 1, True, sf.OPEN), (_gap(-0.15, -0.06, 0.05), 1, True, sf.OPEN),
    (_gap(0.0, 0.1, 0.2), 1, True, sf.OPEN)])
def test_verdict_d_une_serie(gap, sense, absence, expected):
    assert sf.verdict(gap, sense, absence) == expected


def test_marquage_du_couloir_lu_au_depart_de_la_passe(monkeypatch):
    """Pendant le vol, le moteur ne fait plus marquer le receveur : la lecture à la réception valait toujours zéro."""
    monkeypatch.setattr(sp.ProfileProbe, "__call__", lambda self, now_s, players, ball, scoring: self._reception(
        receiver, "home", own_goal("home"), players) if ball.holder == "r" else None)
    passer, receiver = player("p", "away", 40.0, 40.0), player("r", "away", 10.0, 55.0)
    back, middle = player("l", "home", 9.0, 53.0, poste="LB"), player("c", "home", 11.0, 34.0, poste="DC")
    men = [passer, receiver, back, middle]
    for when, expected in (("départ", 1), ("vol", 0)):
        probe, _ = _probe(*men)
        ball = SimpleNamespace(restart="arrêt", set_piece=None, holder="p", position=passer.position)
        probe.goal_side = {"l": "r"} if when == "départ" else {}
        probe(1.0, men, ball, None)
        ball.holder, probe.goal_side = None, {"l": "r"} if when == "vol" else {}
        probe(1.5, men, ball, None)
        ball.holder = "r"
        probe(2.0, men, ball, None)
        cell = probe.teams()["home"][sp.LAT]
        assert (cell["couloir"], cell["couloir à 25 m"], cell["couloir marqué"]) == (1, 1, expected)


@pytest.mark.parametrize("x, near", [(24.0, 0), (13.0, 1)])  # à 21 m de l'axe : 25 m du but à 13,6 m de la ligne
def test_couloir_au_dela_de_25_m_du_but(x, near):
    receiver, back = player("r", "away", x, 55.0), player("l", "home", 9.0, 53.0, poste="LB")
    assert (receiver.position.distance_to(own_goal("home")) <= 25.0) == bool(near)
    probe, _ = _probe(receiver, back)
    probe._reception(receiver, "home", own_goal("home"), [receiver, back])
    cell = probe.teams()["home"][sp.LAT]
    assert (cell["couloir"], cell["couloir à 25 m"]) == (1, near)


def test_erreur_de_placement_lue_sans_tirage():
    holder, back = player("p", "away", 60.0, 34.0), player("a", "home", 30.0, 34.0, poste="DC")
    asked = []
    for action, situation, expected in (("se replacer", sp.DEFENSE_PLACEE, 1), ("presser", sp.DEFENSE_PLACEE, 0), ("se replacer", "autre", 0)):
        probe, men = _probe(holder, back)
        probe.bloc = SimpleNamespace(error_at=lambda p, now: asked.append(p.name) or Vec2(3.0, 4.0))
        probe.intent = {"a": (None, action, None, situation)}
        probe.mate = {"a": (action, None, "")}
        probe._sample(1.0, men, "home", holder, SimpleNamespace(position=Vec2(60.0, 34.0)))
        assert (_whole(probe).get("erreur de placement", 0), _whole(probe).get("instants d'erreur", 0)) == (5.0 * expected, expected)
    assert asked == ["a"]


def test_indicateur_direct_exige_pour_visible():
    assert sf.capped(sf.VISIBLE_, None) == sf.VISIBLE_
    assert [sf.capped(sf.VISIBLE_, d) for d in (sf.VISIBLE_, sf.SMALL)] == [sf.VISIBLE_] * 2
    assert sf.capped(sf.VISIBLE_, sf.OPEN) == sf.DIRECT_OPEN and sf.capped(sf.VISIBLE_, sf.TO_CONFIRM) == sf.DIRECT_NULL
    assert sf.capped(sf.VISIBLE_, sf.INVERSE) == sf.SMALL
    assert sf.capped(sf.INVERSE, sf.OPEN) == sf.INVERSE and sf.capped(sf.SMALL, sf.OPEN) == sf.SMALL


def test_absence_demontree_deux_fois_ou_pas_du_tout():
    assert sf.final(sf.TO_CONFIRM, False, sf.TO_CONFIRM) == sf.PROVEN
    assert sf.final(sf.OPEN, False, sf.TO_CONFIRM) == sf.OPEN
    assert sf.final(sf.TO_CONFIRM, False, sf.OPEN) == sf.OPEN
    assert sf.final(sf.TO_CONFIRM, False, sf.SMALL) == sf.SMALL
    assert all("à jouer" in sf.final(first, fragile, None) for first, fragile in (
        (sf.TO_CONFIRM, False), (sf.DIRECT_OPEN, False), (sf.DIRECT_NULL, False), (sf.VISIBLE_, True), (sf.INVERSE, True)))
    assert sf.final(sf.VISIBLE_, True, sf.OPEN) == sf.OPEN
    assert sf.final(sf.VISIBLE_, False, None) == sf.VISIBLE_ and sf.final(sf.INVERSE, False, None) == sf.INVERSE
    assert sf.final(sf.DIRECT_NULL, False, sf.DIRECT_NULL) == sf.SMALL
    assert sf.final(sf.DIRECT_OPEN, False, sf.DIRECT_NULL) == sf.final(sf.DIRECT_OPEN, False, sf.DIRECT_OPEN) == sf.DIRECT_OPEN
    assert sf.final(sf.DIRECT_OPEN, False, sf.VISIBLE_) == sf.VISIBLE_


def test_cause_unique():
    assert sf.cause(sf.VISIBLE_, 0.0, None) == "—"
    assert sf.cause(sf.OPEN, 0.0, None) == sf.cause(sf.DIRECT_OPEN, 0.5, sf.VISIBLE_) == "trop peu de matchs"
    assert sf.cause(sf.INVERSE, 0.5, sf.VISIBLE_) == sf.cause(sf.SMALL, 0.5, sf.INVERSE) == "inconnue : propriétaire"
    assert sf.cause(sf.PROVEN, 0.149, sf.VISIBLE_) == sf.cause(sf.SMALL, -0.149, None) == "saturation"
    assert sf.cause(sf.SMALL, 0.25, sf.VISIBLE_) == "effet dilué"
    assert sf.cause(sf.SMALL, 0.25, sf.SMALL) == "effet dilué" and sf.cause(sf.SMALL, 0.25, sf.OPEN) == "trop peu de matchs"
    assert sf.cause(sf.SMALL, 0.25, None) == sf.cause(sf.SMALL, 0.25, sf.TO_CONFIRM) == "mauvais branchement"


def test_cause_dans_l_ordre_du_contrat():
    assert sf.cause(sf.OPEN, 0.5, sf.VISIBLE_, reached=False) == "mesure absente"
    assert sf.cause(sf.INVERSE, 0.1, sf.VISIBLE_) == "inconnue : propriétaire"  # avant « saturation » (contrat de la porte 3)
    assert sf.cause(sf.SMALL, 0.5, sf.VISIBLE_, sf.INVERSE) == "inconnue : propriétaire"
    assert sf.cause(sf.SMALL, 0.5, sf.VISIBLE_, sf.OPEN) == "effet dilué"


def test_formules_du_contrat():
    expected = {"Tackling": (0.435, 0.743), "Marking": (2.622, 1.183), "Positioning": (2.162, 0.5), "Anticipation": (0.368, 0.751),
                "Work Rate": (0.780, 1.0), "Teamwork": (0.166, 0.0), "Aggression": (0.280, 0.519)}
    curves = sf.laws()
    assert set(curves) == set(sf.MEASURES)
    for name, (low, high) in expected.items():
        assert (curves[name][1](60), curves[name][1](85)) == pytest.approx((low, high), abs=6e-4)
    assert sf.plateau(lambda n: min(n, 50)) == 50 and sf.plateau(lambda n: 1.0) == 1


def _pilot(spread, matches=36):
    """Équipes à 0,3 +/- `spread` (chacune un match sur deux), dénominateur 100."""
    rows = []
    for i in range(matches):
        cells = [{}, {}]
        for num, den, _, _ in sf.METRICS.values():
            for cell, sign in zip(cells, (1, -1) if i % 2 else (-1, 1)):
                cell[den], cell[num] = 100.0, 100.0 * (0.3 + sign * spread)
        rows.append({"graine": i, "attribut": None, "équipes": {t: {"équipe": c} for t, c in zip(("home", "away"), cells)}})
    return rows


def test_ecart_detectable_et_taille():
    rows = _pilot(0.03)
    # différence +/- 6 pour 100, écart-type 6 x racine(36/35) ; 2 matchs par graine ; niveau 30
    assert sf.detectable(rows, "duel", 36) == pytest.approx(2.8 * 6.0 * math.sqrt(36 / 35) / math.sqrt(72) / 30.0)
    assert sf.detectable(rows, "duel", 36) / sf.detectable(rows, "duel", 144) == pytest.approx(2.0)
    assert sf.plan(rows)["Tackling"] == {
        "graines": 36, "absence": True, "détectable": pytest.approx(0.0669, abs=1e-3), "absence directe": False, "détectable direct": None}
    assert sf.plan(rows)["Positioning"]["absence directe"]
    middle = sf.plan(_pilot(0.06))["Tackling"]
    assert middle["graines"] == 54 and middle["absence"]
    wide = sf.plan(_pilot(0.15))
    assert not any(w["absence"] or w["absence directe"] for w in wide.values())
    assert 1000 < 2 * sum(w["graines"] for w in wide.values()) <= sf.SERIES_MAX  # 1 512 matchs sans le plafond


def test_le_plafond_retire_des_graines_au_moins_demontrable(monkeypatch):
    monkeypatch.setattr(sf, "detectable", lambda rows, key, n: {"duel": 0.5, "marquage": 0.4}.get(key, 0.2) * (36 / n) ** 0.5)
    sizes = {a: s["graines"] for a, s in sf.plan([{"attribut": None}]).items()}
    assert sizes == {**dict.fromkeys(sf.MEASURES, 108), "Tackling": 54, "Marking": 54, "Positioning": 54}


def test_la_taille_sert_aussi_l_indicateur_direct(monkeypatch):
    monkeypatch.setattr(sf, "detectable", lambda rows, key, n: {"lues": 0.15, "départs": 0.3}.get(key, 0.05) * (36 / n) ** 0.5)
    chosen = sf.plan([{"attribut": None}])
    assert chosen["Anticipation"] == {"graines": 54, "absence": True, "détectable": pytest.approx(0.0408, abs=1e-3),
                                      "absence directe": True, "détectable direct": pytest.approx(0.1225, abs=1e-3)}
    assert chosen["Positioning"]["graines"] == 36 and chosen["Teamwork"]["graines"] == 108 and not chosen["Teamwork"]["absence"]


def test_plan_refuse_un_attribut_regle():
    with pytest.raises(AssertionError, match="vraies notes"):
        sf.plan(_rows("Tackling", {}, seeds=2))


SIZE = {a: {"graines": 36, "absence": True, "absence directe": True} for a in sf.MEASURES}
GAPS = {"Tackling": {"duel": 0.3}, "Marking": {"marquage": -0.3}, "Positioning": {"place": -0.3}, "Anticipation": {"coupées": 0.08, "passes lues": 0.5},
        "Work Rate": {"allure": 0.25}, "Teamwork": {"départs": 0.3}, "Aggression": {"fautes": 0.3}}


def _section(text, name):
    return text.split(name.upper() + " (")[1].split("\n\n")[0]


def test_rapport_complet():
    rows = [r for a, g in GAPS.items() for r in _rows(a, g)]
    text = sf.report(rows, SIZE)
    assert "=> visible ; cause : —" in _section(text, "Tackling") and "=> visible" in _section(text, "Aggression")
    assert "extension à jouer" in _section(text, "Positioning")  # retard non établi : proxy plafonné
    assert "=> établi, peu visible ; cause : effet dilué" in _section(text, "Anticipation") and "lectures de D-90" in _section(text, "Anticipation")
    assert "extension à jouer" in _section(text, "Work Rate") and "=> inverse" in _section(text, "Teamwork")
    assert "à 25 m ou moins du but 25.0%" in _section(text, "Marking")
    more = _rows("Work Rate", {}, start=400)
    assert "EXTENSION DEMANDÉE : 144 matchs" in text
    assert "=> absence démontrée ; cause : effet dilué" in _section(sf.report(rows, SIZE, more), "Work Rate")
    closed = {**SIZE, "Work Rate": {"graines": 36, "absence": False, "absence directe": False}}
    assert "=> non tranché ; cause : trop peu de matchs" in _section(sf.report(rows, closed, more), "Work Rate")
    assert "Tackling : 2.00, 1.00" in text and "plus de fautes) : tenus" in text
    calm = [r for r in rows if r["attribut"] != "Aggression"] + _rows("Aggression", {"fautes": -0.3})
    assert "=> visible" in _section(sf.report(calm, SIZE), "Aggression") and "NON TENUS (Aggression)" in sf.report(calm, SIZE)
    with pytest.raises(AssertionError, match="au lieu de"):
        sf.report(rows[2:], SIZE)
    with pytest.raises(AssertionError, match="taille différente"):
        sf.report(rows, SIZE, more[2:])
    with pytest.raises(AssertionError, match="reprend des graines"):
        sf.report(rows, SIZE, _rows("Work Rate", {}, start=35))
    part = sf.report(_rows("Tackling", GAPS["Tackling"]), SIZE)
    assert "LECTURE PROVISOIRE" in part and "cause : provisoire" in part


def _alone(effects, attribute, more=()):
    rows = [r for a, g in GAPS.items() if a != attribute for r in _rows(a, g)] + _rows(attribute, effects)
    return _section(sf.report(rows, SIZE, more), attribute)


def test_compteur_d_une_formule_decroissante():
    """La distance demandée baisse quand la note monte : un compteur qui baisse va dans le bon sens."""
    text = _alone({"marquage": -0.08, "marquage demandé": -0.5}, "Marking")
    assert "=> établi, peu visible ; cause : effet dilué" in text
    assert "inconnue : propriétaire" in _alone({"marquage": -0.08, "marquage demandé": 0.5}, "Marking")


def test_l_extension_garde_l_exigence_de_l_indicateur_direct():
    alone, both = {"place": -0.3}, {"place": -0.3, "retard": -0.3}
    assert "=> établi, peu visible" in _alone(alone, "Positioning", _rows("Positioning", alone, start=400))
    assert "=> visible" in _alone(alone, "Positioning", _rows("Positioning", both, start=400))
    against = _alone({"place": -0.3, "retard": 0.3, "erreur": -0.9}, "Positioning")
    assert "=> établi, peu visible ; cause : inconnue : propriétaire" in against


def test_mesure_absente_dite_sans_extension():
    rows = [r for a, g in GAPS.items() for r in _rows(a, g)]
    for r in rows:
        if r["attribut"] == "Tackling":
            for t in ("home", "away"):
                r["équipes"][t]["équipe"]["duels"] = 0.0
    text = _section(sf.report(rows, SIZE), "Tackling")
    assert "=> aucun geste relevé ; cause : mesure absente" in text and "PROPRIÉTAIRE : mesure absente" in text
    assert "à jouer" not in text.split("=>")[1].lower()  # rien à étendre : aucune série de plus demandée pour lui


def test_resultat_fragile_part_a_l_extension(monkeypatch):
    rows = [r for a, g in GAPS.items() for r in _rows(a, g)]
    monkeypatch.setattr(sp, "holm", lambda ps: [False] + [True] * (len(ps) - 1))
    assert "(fragile)" in _section(sf.report(rows, SIZE), "Tackling") and "à jouer" in _section(sf.report(rows, SIZE), "Tackling")


def test_commandes_pilote_plan_serie_et_lecture(tmp_path, capsys):
    pilot, plan, series = (str(tmp_path / n) for n in ("p.json", "plan.json", "s.json"))
    sf.main(["loi"])
    sf.main(["pilote", "2", "--debut", "2600", "--processus", "2", "--minutes", "8", "--json", pilot])
    sf.main(["plan", pilot, "--json", plan])
    with open(plan, encoding="utf-8") as f:
        sizes = json.load(f)
    assert set(sizes) == set(sf.MEASURES) and {s["graines"] for s in sizes.values()} <= set(sf.SIZES)
    with open(plan, "w", encoding="utf-8") as f:
        json.dump({a: {"graines": 1, "absence": False, "absence directe": False} for a in sizes}, f)
    sf.main(["jouer", "--plan", plan, "--debut", "2640", "--attributs", "Marking", "--processus", "2", "--minutes", "4", "--json", series])
    capsys.readouterr()
    sf.main(["lire", "--plan", plan, series])
    assert "MARKING (absence démontrable : non)" in capsys.readouterr().out


# --- règle E de la porte 3 (contrat du `L106`) --------------------------------------------------------------------------

def _gap(value, low, high):
    return {"écart": value, "ic": (low, high)}


@pytest.mark.parametrize("gap, sense, seen, absence, pooled, expected", [
    ((0.03, -0.05, 0.11), 1, False, True, False, sf.EXTEND),  # effet non établi : une extension d'abord
    ((0.03, -0.05, 0.11), 1, False, True, True, sf.RED_NONE),
    ((0.03, -0.05, 0.11), 1, False, False, True, "trop peu de matchs"),  # le pilote n'autorisait pas à conclure
    ((0.09, -0.05, 0.23), 1, False, True, True, "trop peu de matchs"),
    ((-0.2, -0.3, -0.1), 1, True, True, False, sf.RED_INVERSE),
    ((-0.05, -0.08, -0.02), 1, False, True, False, sf.RED_INVERSE),
    ((-0.2, -0.3, -0.1), 0, True, True, False, sf.HELD),  # tendance : sens libre
    ((-0.2, -0.3, -0.1), -1, True, True, False, sf.HELD),
    ((0.08, 0.05, 0.1), 1, False, True, False, sf.HELD),  # pas visible avant la phase : un effet établi suffit
    ((0.151, 0.13, 0.17), 1, True, True, False, sf.HELD),
    ((0.10, 0.08, 0.12), 1, True, True, False, sf.EXTEND),
    ((0.14, 0.12, 0.16), 1, True, True, False, sf.EXTEND),
    ((0.10, 0.08, 0.12), 1, True, True, True, sf.RED_LOST),
    ((-0.10, -0.12, -0.08), -1, True, True, True, sf.RED_LOST),
    ((0.14, 0.12, 0.16), 1, True, True, True, sf.EDGE),
    ((-0.14, -0.16, -0.12), -1, True, True, True, sf.EDGE),
    ((math.nan, math.nan, math.nan), 1, True, True, False, "mesure absente"),
])
def test_regle_e(gap, sense, seen, absence, pooled, expected):
    assert expected in sf.gate(_gap(*gap), sense, seen, absence, None, pooled)


def test_regle_e_indicateur_direct():
    good = _gap(-0.2, -0.22, -0.18)
    assert sf.gate(good, -1, True, True, sf.SMALL) == sf.HELD
    assert "sens inverse" in sf.gate(good, -1, True, True, sf.INVERSE)
    assert sf.gate(good, -1, True, True, sf.OPEN) == sf.EXTEND and "non établi" in sf.gate(good, -1, True, True, sf.OPEN, True)


def test_regle_e_au_rapport():
    rows = [r for a, g in GAPS.items() for r in _rows(a, g)]
    text = sf.report(rows, SIZE)
    assert f"règle E (une série) : {sf.HELD}" in _section(text, "Tackling") and sf.RED_INVERSE in _section(text, "Teamwork")
    assert sf.EXTEND in _section(text, "Positioning") and sf.EXTEND in _section(text, "Work Rate")
    again = _section(sf.report(rows, SIZE, _rows("Work Rate", {}, start=400)), "Work Rate")
    assert f"règle E (deux séries réunies) : {sf.RED_NONE}" in again
    settled = _section(sf.report(rows, SIZE, _rows("Tackling", {}, start=400)), "Tackling")  # déjà tranché : pas rejugé sur l'extension
    assert f"règle E (une série) : {sf.HELD}" in settled and "deux séries" not in settled
