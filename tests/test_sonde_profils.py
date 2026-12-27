"""Sonde des niveaux et profils de défenseurs (ticket v2-realisme/L54c, DEC-277)."""

from __future__ import annotations

import math
import random
from collections import Counter
from functools import lru_cache
from types import SimpleNamespace

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_profils as sp
from tests.scenes import player, seed_scene
from v2engine import match
from v2engine.duel import resolve_tackle
from v2engine.geometry import Vec2
from v2engine.situation import DEFENSE_PLACEE
from v2engine.trace import CONTOURNEMENT, CROCHET, PASSE, PERTE, REMISE, EventLog

MINUTES = 6.0


@lru_cache(maxsize=None)
def short(arm, side, probe=True):
    return sp.play(3, arm, side, duration_minutes=MINUTES, probe=probe, keep_cases=probe)


def _squads(monkeypatch, arm, side):
    """Joueurs construits au coup d'envoi, avec et sans les notes du bras ; fiches du club avant et après la pose."""
    seen = {}
    real = match._build_players

    def build(lineup, team, positions):
        cards = {p.name: dict(p.attributes) for p in lineup.players}
        plain = real(lineup, team, positions)
        forced = sp.build_wrap(real, arm, side)(lineup, team, positions)
        seen[team] = (plain, forced, cards, {p.name: p.attributes for p in lineup.players})
        return plain
    monkeypatch.setattr(match, "_build_players", build)
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(1)
    match.simulate_match(clubs[6], clubs[7], duration_minutes=0.02)
    return seen


# --- notes ---------------------------------------------------------------------------------------------------------------

BACKS = {"Marking": 79, "Tackling": 84, "Positioning": 80, "Crossing": 54, "Dribbling": 53, "Passing": 55}
WINGS = {"Marking": 47, "Tackling": 48, "Positioning": 41, "Crossing": 86, "Dribbling": 73, "Passing": 70}
CONTRACT = [  # bras, équipe réglée, groupe, notes de la fiche qui quittent la médiane
    (sp.NEUTRAL, None, None, {}),
    (sp.HIGH, "home", sp.DC, {"Positioning": 80, "Anticipation": 87, "Marking": 80, "Tackling": 80, "Decisions": 77, "Composure": 74}),
    (sp.LOW, "away", sp.DC, {"Positioning": 61, "Anticipation": 57, "Marking": 63, "Tackling": 62, "Decisions": 56, "Composure": 55}),
    (sp.PLAYMAKER, "away", sp.DC, {"Passing": 70, "First Touch": 65, "Composure": 74, "Vision": 65,
                                   "Tackling": 62, "Strength": 66, "Aggression": 57, "Marking": 63}),
    (sp.STOPPER, "home", sp.DC, {"Aggression": 90, "Strength": 85, "Tackling": 80, "Positioning": 61, "Anticipation": 57, "Passing": 50}),
    (sp.COVER, "home", sp.DC, {"Positioning": 80, "Anticipation": 87, "Pace": 75, "Aggression": 57, "Strength": 66, "Passing": 50}),
    (sp.FULLBACK, "away", sp.LAT, BACKS), (sp.WINGBACK, "home", sp.LAT, WINGS)]


@pytest.mark.parametrize("arm, side, target, moved", CONTRACT)
def test_seuls_les_defenseurs_vises_quittent_la_mediane(monkeypatch, arm, side, target, moved):
    seen = _squads(monkeypatch, arm, side)
    assert set(seen) == {"home", "away"}
    for team, (plain, forced, cards, sheets) in seen.items():
        assert sheets == cards  # la fiche du club n'a pas bougé
        assert {p.name: p.attributes for p in plain} == {p.name: cards[p.name] for p in plain}
        for before, after in zip(plain, forced, strict=True):
            group = sp.GROUP.get(before.poste)
            if group is None:
                assert after == before
                continue
            wanted = {n: v[1] for n, v in sp.RATINGS[group].items()} | (moved if (team, group) == (side, target) else {})
            assert after.attributes == before.attributes | wanted
            assert after.pace == wanted["Pace"]
            assert (after.role, after.style_intensity, after.position, after.home_target) == (
                before.role, before.style_intensity, before.position, before.home_target)


@pytest.mark.parametrize("arm", [a for a in sp.ARMS if a != sp.NEUTRAL])
def test_chaque_note_du_bras_existe_et_ne_va_que_dans_un_sens(arm):
    group, high, low = sp.ARMS[arm]
    assert not set(high) & set(low)
    for name in (*high, *low):
        bottom, median, top = sp.RATINGS[group][name]
        assert bottom < median < top
    if arm not in (sp.HIGH, sp.LOW, sp.PLAYMAKER):
        assert len(high) == len(low) == 3
    if arm == sp.PLAYMAKER:
        assert len(high) == len(low) == 4


# --- neutralité et déterminisme --------------------------------------------------------------------------------------------

def test_la_sonde_ne_change_pas_le_match():
    assert short(None, None)["empreinte"] == short(None, None, probe=False)["empreinte"]
    assert short(sp.STOPPER, "home")["empreinte"] == short(sp.STOPPER, "home", probe=False)["empreinte"]


def test_deux_executions_identiques_et_moteur_restaure():
    names = ("think", "resolve_tackle", "take_on_succeeds", "hook_succeeds", "_record_decision", "_build_players")
    before = [getattr(match, n) for n in names] + [sp.bloc_module.Bloc.update]
    again = sp.play(3, sp.STOPPER, "home", duration_minutes=MINUTES, keep_cases=True)
    assert [getattr(match, n) for n in names] + [sp.bloc_module.Bloc.update] == before
    assert again == short(sp.STOPPER, "home")


# --- comptages --------------------------------------------------------------------------------------------------------------

def test_gestes_et_passes_coupees_retrouves_dans_le_journal(monkeypatch):
    """Contournements et crochets subis, passes coupées : mêmes nombres que le journal, pour les défenseurs suivis."""
    kept = {}
    real = match.simulate_match

    def simulate(*args, **kwargs):
        kept["trace"] = real(*args, **kwargs)
        return kept["trace"]
    monkeypatch.setattr(match, "simulate_match", simulate)
    # l'événement cherché dépend du moteur et de la machine : la première graine qui montre un geste et une passe coupée,
    # chaque match essayé étant vérifié
    for seed in range(15, 35):
        out = sp.play(seed, None, duration_minutes=12.0, keep_cases=True)
        events = kept["trace"].events
        backs = {p.name for t in kept["trace"].ticks[:1] for p in t.players if p.poste in sp.GROUP}
        gestures = [e for e in events if e.kind in (CONTOURNEMENT, CROCHET) and e.other in backs]
        assert Counter(c[1] for c in out["cas"] if c[1] in ("éliminé", "geste arrêté")) == Counter(
            "éliminé" if e.detail.startswith("réussi") else "geste arrêté" for e in gestures)
        cut = [e for e in events if e.kind == PERTE and e.detail == "passe interceptée" and e.other in backs
               and not sp.ProfileProbe._from_restart(e, events)]
        assert len(cut) == sum(c[1] == "coupée" for c in out["cas"]) == sum(c.get("coupées", 0) for c in out["cellules"].values())
        fouls = [f for f in kept["trace"].fouls if f.player in backs]
        assert sum(c.get("fautes", 0) for c in out["cellules"].values()) <= len(fouls) + 1  # une faute hors tacle existe aussi
        if gestures and cut:
            break
    assert gestures and cut


def test_duels_plantes_un_par_un(monkeypatch):
    """Chaque issue de tacle et de geste, à une distance connue du but défendu (x = 0 pour domicile, x = 105 pour extérieur)."""
    outcome = {}
    monkeypatch.setattr(match, "resolve_tackle", lambda tackler, holder, **kwargs: SimpleNamespace(**outcome))
    monkeypatch.setattr(match, "take_on_succeeds", lambda holder, defender, side: (outcome["passed"], True))
    monkeypatch.setattr(match, "hook_succeeds", lambda holder, defender, side: (outcome["passed"], False))
    probe = sp.ProfileProbe()
    probe.group = {"D": ("home", sp.DC), "L": ("away", sp.LAT)}
    centre, back, stranger = player("D", "home", 20.0, 34.0, "DC"), player("L", "away", 60.0, 34.0, "LB"), player("M", "home", 20.0, 34.0)

    def tackle(who, x, **result):
        outcome.clear()
        outcome.update(result)
        assert match.resolve_tackle(who, player("P", x=x, y=34.0), sliding=True).won == result["won"]

    def gesture(name, passed):
        outcome.clear()
        outcome["passed"] = passed
        assert getattr(match, name)(player("P", x=20.0, y=34.0), centre, 1)[0] == passed
    restore = probe.install()
    try:
        tackle(centre, 20.0, won=True, foul=False, clean=True)
        tackle(centre, 40.0, won=True, foul=False, clean=False)  # contré : gagné ; à 40 m exactement : hors de la zone 40-70
        tackle(centre, 50.0, won=False, foul=False)
        tackle(centre, 70.0, won=False, foul=True)
        tackle(centre, 71.0, won=True, foul=True)  # une faute n'est jamais un duel gagné
        tackle(stranger, 50.0, won=True, foul=False)  # pas un défenseur suivi
        tackle(back, 60.0, won=True, foul=False)  # à 45 m du but de l'extérieur
        tackle(back, 20.0, won=False, foul=False)  # à 85 m
        for name in ("take_on_succeeds", "hook_succeeds"):
            gesture(name, True)
            gesture(name, False)
            gesture(name, False)
    finally:
        restore()
    cell = probe.cells[("home", sp.DC)]
    assert {k: cell[k] for k in ("tacles", "fautes", "duels", "duels gagnés", "tacles 40-70")} == {
        "tacles": 5, "fautes": 2, "duels": 11, "duels gagnés": 6, "tacles 40-70": 2}
    cell = probe.cells[("away", sp.LAT)]
    assert {k: cell[k] for k in ("tacles", "fautes", "duels", "duels gagnés", "tacles 40-70")} == {
        "tacles": 2, "fautes": 0, "duels": 2, "duels gagnés": 1, "tacles 40-70": 1}
    assert set(probe.cells) == {("home", sp.DC), ("away", sp.LAT)}
    assert Counter(c[1] for c in probe.cases) == {"tacle gagné": 3, "tacle raté": 2, "faute": 2, "éliminé": 2, "geste arrêté": 4}


def test_tacles_d_un_match_recomptes_sous_la_sonde(monkeypatch):
    """Un relevé posé sous l'enveloppe voit les mêmes tacles, fautes et réussites que la sonde, dans un vrai match."""
    seen, real = Counter(), match.resolve_tackle

    def recorder(tackler, holder, **kwargs):
        result = real(tackler, holder, **kwargs)
        if tackler.poste in sp.GROUP:
            key = f"{tackler.team}|{sp.GROUP[tackler.poste]}"
            depth = holder.position.x if tackler.team == "home" else 105.0 - holder.position.x
            seen.update({(key, "tacles"): 1, (key, "fautes"): int(result.foul), (key, "gagnés"): int(result.won and not result.foul),
                         (key, "tacles 40-70"): int(40.0 < depth <= 70.0)})
        return result
    monkeypatch.setattr(match, "resolve_tackle", recorder)
    # la graine qui montre les trois cas dépend du moteur et de la machine : la première, chaque match essayé étant vérifié
    for seed in range(4, 24):
        seen.clear()
        out = sp.play(seed, None, duration_minutes=12.0, keep_cases=True)
        for key, cell in out["cellules"].items():
            assert [cell.get(k, 0) for k in ("tacles", "fautes", "tacles 40-70")] == [
                seen[(key, k)] for k in ("tacles", "fautes", "tacles 40-70")], key
        assert sum(c[1] == "tacle gagné" for c in out["cas"]) == sum(v for (_, k), v in seen.items() if k == "gagnés")
        shown = all(sum(v for (_, k), v in seen.items() if k == kind) for kind in ("tacles", "gagnés", "tacles 40-70"))
        if shown:
            break
    assert shown  # pas à vide


def test_duels_coherents():
    for row in (short(None, None), short(sp.STOPPER, "home")):
        for cell in row["cellules"].values():
            assert cell.get("duels gagnés", 0) <= cell.get("duels", 0)
            assert cell.get("tacles", 0) <= cell.get("duels", 0)
            assert cell.get("fautes", 0) <= cell.get("tacles", 0)
            assert cell.get("couloir tenu", 0) <= cell.get("couloir", 0)
            assert cell.get("pressé perdu", 0) <= cell.get("pressé", 0)
            assert cell.get("coupées 40-70", 0) <= cell.get("coupées", 0)
            assert cell.get("lignes", 0) <= cell.get("passes", 0)
            assert 0 < cell["ballon adverse"] < MINUTES * 60.0


def _scene(probe, players, holder, now_s):
    spot = next(p.position for p in players if p.name == holder)
    probe(now_s, players, SimpleNamespace(restart=None, set_piece=None, holder=holder, position=spot), None)


def test_receptions_et_place_comptees_a_la_main():
    """Domicile défend x = 0. Ballon reçu dans l'axe puis dans le couloir de L (y > 34), de près puis de loin."""
    back, left = player("D", "home", 20.0, 34.0, "DC"), player("L", "home", 20.0, 60.0, "LB")
    right = player("R", "home", 20.0, 8.0, "RB")
    giver, striker, winger = (player("P", "away", 45.0, 34.0, "MC"), player("S", "away", 18.0, 36.0, "ST"),
                              player("W", "away", 20.0, 62.5, "AML"))
    players = [back, left, right, giver, striker, winger]
    probe = sp.ProfileProbe()
    probe.bloc = SimpleNamespace(reference=lambda p, ball, situation, now_s: Vec2(p.position.x - 4.0, p.position.y))
    probe.intent = {"D": (None, "tenir sa place", 1.0, DEFENSE_PLACEE), "L": (None, "presser", 1.0, DEFENSE_PLACEE),
                    "R": (None, "se replacer", 1.0, DEFENSE_PLACEE)}
    _scene(probe, players, "P", 1.0)
    _scene(probe, players, "S", 2.0)  # dans l'axe, D à 2,8 m : pas libre
    _scene(probe, players, "P", 3.0)
    striker.position = Vec2(18.0, 38.0)  # D à 4,5 m : libre
    _scene(probe, players, "S", 4.0)
    _scene(probe, players, "W", 5.0)  # couloir de L, à 2,5 m : tenu
    _scene(probe, players, "P", 6.0)
    winger.position = Vec2(20.0, 63.5)  # à 3,5 m : non tenu
    _scene(probe, players, "W", 7.0)
    _scene(probe, players, "P", 8.0)
    winger.position = Vec2(36.0, 62.5)  # à plus de 35 m du but : hors compte
    _scene(probe, players, "W", 9.0)
    centre, wide = probe.cells[("home", sp.DC)], probe.cells[("home", sp.LAT)]
    assert (centre["axe"], centre["axe libre"], wide["axe"], wide["axe libre"]) == (2, 1, 2, 1)
    assert (wide["couloir"], wide["couloir tenu"], centre["couloir"]) == (2, 1, 0)
    assert centre["ballon adverse"] == wide["ballon adverse"] == pytest.approx(9.0)
    assert centre["ballon adverse 40-70"] == pytest.approx(4.0)  # P à 45 m du but, quatre secondes
    # neuf relevés chacun, à 4 m de la place ; L presse : jamais compté
    assert (centre["instants à la place"], centre["écart à la place"]) == (9, pytest.approx(36.0))
    assert (wide["instants à la place"], wide["écart à la place"]) == (9, pytest.approx(36.0))
    assert not any(k[0] == "away" for k in probe.cells)


def test_passes_adverses_et_coupees_comptees_a_la_main():
    """Trois passes de l'extérieur, dont une remise : deux comptées, une coupée ; la remise coupée ne compte pas."""
    players = [player("D", "home", 20.0, 34.0, "DC"), player("P", "away", 45.0, 34.0, "MC")]
    probe, events = sp.ProfileProbe(), []
    log = EventLog(events)
    probe.trace = SimpleNamespace(events=events)
    _scene(probe, players, "P", 1.0)
    log.add(0.1, PASSE, "away", "P", other="S")  # à 45 m du but défendu
    _scene(probe, players, "P", 2.0)
    players[1].position = Vec2(25.0, 34.0)
    log.add(0.2, PERTE, "away", "P", detail="passe interceptée", other="D")  # classée au départ de la passe
    _scene(probe, players, "P", 3.0)
    log.add(0.3, PASSE, "away", "P", other="S")  # à 25 m
    log.add(0.4, PERTE, "away", "P", detail="tacle", other="D")
    log.add(0.5, REMISE, "away", "P", detail="touche")
    log.add(0.5, PASSE, "away", "P", other="S")
    log.add(0.6, PERTE, "away", "P", detail="passe interceptée", other="D")
    _scene(probe, players, "P", 4.0)
    cell = probe.cells[("home", sp.DC)]
    assert (cell["passes adverses"], cell["passes adverses 40-70"], cell["coupées"], cell["coupées 40-70"]) == (2, 1, 1, 1)


def test_passes_et_pertes_du_groupe_comptees_a_la_main(monkeypatch):
    monkeypatch.setattr(sp, "outcomes", lambda trace, records: None)
    probe = sp.ProfileProbe()
    probe.group = {"D": ("home", sp.DC)}

    def ball(t, gain, line, received, who="D"):
        return {"instant": t, "joueur": who, "type": "pass", "pressé": False, "renversement": False, "gain": gain,
                "casse une ligne": line, "reçue": received, "vers": "S"}

    def carry(t, lost):
        return {"instant": t, "joueur": "D", "type": "dribble", "pressé": True, "perdue 5 s": lost}
    probe.funnel.records = [ball(0.0, 12.0, True, True), ball(5.0, 12.0, True, False), ball(10.0, 10.0, False, True),
                            ball(15.0, 9.9, False, True), ball(20.0, 30.0, True, True, "M"), carry(30.0, True), carry(40.0, False)]
    probe.finish()
    cell = probe.cells[("home", sp.DC)]
    assert (cell["passes"], cell["lignes"], cell["avant"], cell["pressé"], cell["pressé perdu"]) == (4, 1, 2, 2, 1)


# --- lecture ------------------------------------------------------------------------------------------------------------------

def _row(seed, arm, side, tackles):
    cell = {"tacles": tackles, "ballon adverse": 1800.0}
    return {"graine": seed, "bras": arm, "équipe": side, "cellules": {f"{side}|{sp.DC}": cell}}


def test_les_deux_sens_d_une_affiche_restent_ensemble():
    rows = [_row(1, sp.STOPPER, "home", 4), _row(1, sp.STOPPER, "away", 6), _row(2, sp.STOPPER, "home", 2)]
    cells = sp.by_seed(rows, sp.STOPPER, sp.DC)
    assert {s: c["tacles"] for s, c in cells.items()} == {1: 10, 2: 2}
    assert sp.value(cells.values(), "tacles") == pytest.approx(4.0)


def test_ecart_relatif_a_la_moyenne_des_deux():
    a = {s: Counter({"tacles": 6 + s % 2, "ballon adverse": 1800.0}) for s in range(18)}
    b = {s: Counter({"tacles": 4 + s % 2, "ballon adverse": 1800.0}) for s in range(18)}
    gap = sp.compare(a, b, "tacles", draws=400)
    assert gap["écart"] == pytest.approx(2.0 / 5.5)
    assert 0 < gap["bas"] <= gap["écart"] <= gap["haut"]
    assert gap["affiches"] == pytest.approx((gap["écart"], gap["écart"]))  # neuf affiches identiques : intervalle nul
    assert sp.compare(a, a, "tacles", draws=50)["écart"] == 0.0
    assert math.isnan(sp.compare({1: Counter()}, {1: Counter()}, "tacles", draws=20)["écart"])


@pytest.mark.parametrize("low, middle, high, sense, expected", [
    (0.10, 0.20, 0.30, 1, "visible"), (0.02, 0.10, 0.18, 1, "établi"), (-0.10, 0.02, 0.12, 1, "absent"),
    (-0.05, 0.10, 0.25, 1, "ambigu"), (-0.30, -0.20, -0.10, 1, "inverse"), (-0.30, -0.20, -0.10, -1, "visible"),
    (0.10, 0.20, 0.30, -1, "inverse"), (0.05, 0.15, 0.25, 1, "visible"), (math.nan, math.nan, math.nan, 1, "ambigu")])
def test_etats(low, middle, high, sense, expected):
    assert sp.state({"bas": low, "écart": middle, "haut": high}, sense) == expected


@pytest.mark.parametrize("states, expected", [
    (["visible", "visible"], "reconnu"), (["visible", "établi"], "établi, peu visible"), (["visible", "ambigu"], "ambigu"),
    (["ambigu", "absent"], "négatif"), (["visible", "inverse"], "négatif"), (["non jugeable", "non jugeable"], "non jugeable en match")])
def test_verdict_de_signature(states, expected):
    assert sp.signature_verdict(states) == expected


def test_holm_et_niveau():
    assert sp.holm([0.001, 0.04, 0.012, 0.5]) == [True, False, True, False]
    for states, kept, expected in (
            (["visible", "visible", "établi", "ambigu"], [True, True, True, False], "se distingue"),
            (["visible", "établi", "établi", "absent"], [True, True, True, False], "ne se distingue pas"),
            (["visible", "établi", "établi", "ambigu"], [True, True, True, False], "non tranché"),
            (["visible", "visible", "établi", "absent"], [True, True, False, False], "non tranché"),
            (["visible", "absent", "absent", "ambigu"], [True, False, False, False], "ne se distingue pas"),
            (["visible", "visible", "non jugeable", "non jugeable"], [True, True, False, False], "non tranché"),
            (["visible", "visible", "visible", "inverse"], [True] * 4, "ne se distingue pas")):
        assert sp.level_verdict(states, kept) == expected, states


@pytest.mark.parametrize("found, expected", [("visible", "présente"), ("établi", "présente"), ("ambigu", "non tranchée"),
                                             ("non jugeable", "non tranchée"), ("absent", "absente (profil sans faiblesse)"),
                                             ("inverse", "absente (profil sans faiblesse)")])
def test_un_manque_de_donnees_n_est_pas_une_absence_de_faiblesse(found, expected):
    assert sp.weakness_verdict(found) == expected


def test_une_seule_perte_par_conduite():
    def rec(t, who, kind="dribble", pressed=True):
        return {"instant": t, "joueur": who, "type": kind, "pressé": pressed}
    records = [rec(0.0, "A", pressed=False), rec(0.5, "A"), rec(1.0, "A"), rec(1.5, "A", "pass"),  # une conduite
               rec(3.0, "A"), rec(3.5, "B"), rec(4.0, "A"), rec(9.0, "A")]  # après sa passe ; autre joueur ; repris plus tard
    assert [r["instant"] for r in sp.first_pressed(records)] == [0.5, 3.0, 3.5, 4.0, 9.0]


def test_puissance_sur_le_seul_bras_neutre():
    with pytest.raises(AssertionError):
        sp.power([_row(1, sp.STOPPER, "home", 4)])
    def team(t):
        return Counter({"tacles": t, "ballon adverse": 1800.0})
    linked = [[team(3), team(3)], [team(5), team(5)]]  # équipes du même match semblables : la dispersion par match compte
    opposed = [[team(3), team(5)], [team(5), team(3)]]  # opposées : par match, aucune dispersion ; par équipe, si
    base = 2.8 * math.sqrt(2.0) / (8.0 * math.sqrt(54))
    assert sp.detectable(linked, "tacles", 54) == pytest.approx(base * math.sqrt(8.0))
    assert sp.detectable(opposed, "tacles", 54) == pytest.approx(base * math.sqrt(2.0) * math.sqrt(4.0 / 3.0))
    assert math.isnan(sp.detectable([[team(0), team(0)]] * 3, "tacles", 54))


def test_travaux():
    work = sp.jobs(range(2), sp.ARMS)
    assert len(work) == 2 * 15 and len(set(work)) == 30


CELL = {"tacles": 10, "duels": 20, "duels gagnés": 8, "fautes": 5, "ballon adverse": 1800.0, "coupées": 4, "passes adverses": 200,
        "lignes": 14, "avant": 18, "passes": 100, "pressé perdu": 8, "pressé": 40, "écart à la place": 400.0,
        "instants à la place": 100, "couloir": 20, "couloir tenu": 4, "axe": 20, "axe libre": 14, "tacles 40-70": 2,
        "ballon adverse 40-70": 600.0, "coupées 40-70": 2, "passes adverses 40-70": 100}
PLANTED = {sp.HIGH: {"écart à la place": 300.0, "duels gagnés": 12, "pressé perdu": 4}, sp.PLAYMAKER: {"lignes": 20, "duels gagnés": 4},
           sp.STOPPER: {"tacles": 20, "fautes": 16}, sp.FULLBACK: {"avant": 12}}


def _planted(seeds=9):
    """Série fabriquée : effets connus, sans bruit."""
    rows = []
    for seed, arm, side in sp.jobs(range(seeds), sp.ARMS):
        cells = {f"{t}|{g}": CELL | (PLANTED.get(arm, {}) if (t, g) == (side, sp.ARMS[arm][0]) else {})
                 for t in ("home", "away") for g in (sp.DC, sp.LAT)}
        rows.append({"graine": seed, "bras": arm, "équipe": side, "score": [1, 2] if side != "away" else [2, 1],
                     "tirs": {"home": 10, "away": 11}, "cellules": cells})
    return rows


def _section(text, title):
    return next(part for part in text.split("\n\n") if part.startswith(title))


def test_le_rapport_retrouve_les_effets_plantes():
    text = sp.report(_planted())
    level = _section(text, "NIVEAU")
    assert "=> se distingue" in level and "porteur gagne 40.0% [40.0% ; 40.0%]" in level and "-> tenu" in level
    for title, signature, weakness in (("RELANCEUR", "reconnu", "présente"), ("STOPPEUR", "reconnu", "présente"),
                                       ("COUVERTURE", "négatif", "absente"), ("LATÉRAL DÉFENSIF", "négatif", "présente")):
        part = _section(text, title)
        assert f"=> signature : {signature}" in part and f"=> contrepartie : {weakness}" in part, part
    assert "relanceur 20.000, stoppeur 14.000" in _section(text, "RELANCEUR")
    assert "stoppeur : 1.00, 2.00" in _section(text, "TÉMOINS")
    unfit = sp.report(_planted(), ("tacles", "gagnés"))
    assert "=> signature : non jugeable en match" in _section(unfit, "STOPPEUR")
    assert "=> contrepartie : non tranchée" in _section(unfit, "RELANCEUR") and "non jugeable" not in text


def test_un_match_en_double_ou_manquant_arrete_la_lecture():
    rows = _planted(1)
    with pytest.raises(AssertionError, match="deux fois"):
        sp.report(rows + rows[:1])
    with pytest.raises(AssertionError, match="deux sens"):
        sp.report(rows[:-1])


def test_garde_du_surhomme_non_tenue():
    cells = {s: Counter({"duels gagnés": 17, "duels": 20}) for s in range(5)}
    assert sp.compare_level(cells) == pytest.approx((0.15, 0.15, 0.15))
    rows = [{**r, "cellules": {k: c | {"duels gagnés": 17} for k, c in r["cellules"].items()}} for r in _planted()]
    assert "NON TENU" in sp.report(rows)


# --- garde : pas de surhomme ---------------------------------------------------------------------------------------------------

def test_le_meilleur_defenseur_perd_encore_des_duels():
    """Tacle de face, défenseur du niveau haut contre un porteur moyen : il gagne souvent, jamais toujours."""
    notes = {n.replace(" ", "_"): v for n, v in sp.ratings(sp.HIGH, sp.DC, True).items()}
    back = player("D", "home", 50.0, 34.0, "DC", **notes)
    carrier = player("A", "away", 51.2, 34.0, "ST", Strength=60)
    carrier.facing = Vec2(-1.0, 0.0)  # le porteur va vers lui : tacle de face, pas par derrière
    lost = 0
    for seed in range(400):
        seed_scene(seed)
        lost += not resolve_tackle(back, carrier).won
    assert sp.SURHUMAN < lost / 400 < 0.6  # au moins 20 % (DEC-277)
