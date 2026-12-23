"""Diagnostic des attaquants libres et des marqueurs en retard (ticket v2-realisme/L192) : moteur inchangé par le relevé,
règle de réception commune, causes du retard en scènes fixes, attribution des tirs et règles de verdict du contrat."""

from __future__ import annotations

from collections import Counter

from scripts import diagnostic_attaquants_libres as diag
from tests.scenes import player
from v2engine.geometry import Vec2


def test_engine_unchanged_by_the_probe() -> None:
    probed, plain = diag.play(0, 8.0), diag.play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["receptions"] and probed["zone"]


def test_reception_rule() -> None:
    tracker = diag.ReceptionTracker()
    sequence = [("A", "h")] * 4 + [(None, None)] * 2 + [("B", "h")] * 3 + [("X", "a")] * 5 + [("Y", "a")] * 1 + [("A", "h")]
    for i, (name, team) in enumerate(sequence):
        tracker.feed(name, team, lambda i=i, name=name: {"qui": name, "debut": i})
    tracker.reset()
    # B reçoit de A (3 images), Y reçoit de X (1 image, écarté par le filtre) ; X et A gagnent le ballon : pas une réception
    assert [(r["qui"], r["debut"], r["images"]) for r in tracker.done] == [("B", 6, 3), ("Y", 14, 1)]


def _cause(start: Vec2, at_entry: Vec2, now: Vec2, attacker: Vec2, since: float, entered: float, relay: bool = False,
           perceived: Vec2 | None = None) -> str:
    def marker(place: Vec2):
        return player("D", "home", place.x, place.y, "DC")
    stint = diag.Stint("D", 10.0 - since, marker(start), relay)
    return diag.late_cause(stint, (10.0 - entered, {"D": marker(at_entry)}), marker(now), attacker,
                           perceived or attacker, 10.0, True)[0]


def test_late_causes() -> None:
    attacker, far, near = Vec2(15.0, 34.0), Vec2(35.0, 34.0), Vec2(22.0, 34.0)
    assert _cause(far, far, near, attacker, 1.0, 1.0) == "distance de départ"
    assert _cause(far, far, near, attacker, 8.0, 8.0) == "allure"
    assert _cause(far, far, near, attacker, 1.0, 8.0) == "désignation tardive"
    assert _cause(far, far, near, attacker, 1.0, 8.0, relay=True) == "relais"
    assert _cause(far, far, near, attacker, 1.0, 1.0, perceived=Vec2(20.0, 34.0)) == "perception"


def test_shots_go_to_the_last_reception_and_excess_is_measured_against_contested() -> None:
    def reception(t: float, gap: float, shots: list) -> dict:
        return {"t": t, "equipe": "home", "d": 28.0, "ecart": gap, "axe": True, "transition": False, "images": 5, "tirs": shots}
    # le même tir (instant 14 s) suit deux réceptions : il va à la dernière, la libre
    m = {"receptions": [reception(5.0, 2.0, [[9.0, 0.2]]), reception(10.0, 6.0, [[4.0, 0.2]])], "qualite": 0.4}
    count, quality, total = diag.attributed(m, 10.0)
    assert quality == Counter({(False, 0, True, True): 0.2}) and sum(count.values()) == 2
    assert abs(diag.free_share_of_quality([(count, quality, total)]) - 0.5) < 1e-9


def test_verdicts_follow_the_contract() -> None:
    def gap(value: tuple, n: int = 1000) -> dict:
        return {"écart": value, "réceptions moteur (libres, toutes)": [n, 2 * n],
                "réceptions réelles (libres, toutes)": [n, 2 * n]}
    assert diag.verdict_a(gap((0.2, 0.1, 0.3)), (0.2, 0.1, 0.3)) == "positive"
    assert diag.verdict_a(gap((0.0, -0.1, 0.05)), (0.2, 0.1, 0.3)) == "négative"
    assert diag.verdict_a(gap((0.2, 0.1, 0.3)), (0.05, 0.0, 0.09)) == "négative"
    assert diag.verdict_a(gap((0.08, 0.01, 0.15)), (0.2, 0.1, 0.3)) == "ambiguë"
    assert diag.verdict_a(gap((0.2, 0.1, 0.3), n=100), (0.2, 0.1, 0.3)) == "ambiguë (échantillon)"
    causes = {c: (0.0, 0.0, 0.0) for c in diag.CAUSES} | {"allure": (0.6, 0.5, 0.7)}
    late = {"cause, par instant": causes, "cause, par épisode": causes}
    assert diag.verdict_b(gap((0.2, 0.1, 0.3)), late) == "positive (allure)"
    assert diag.verdict_b(gap((0.0, -0.1, 0.05)), late) == "négative"
