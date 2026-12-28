"""Script du tableau de porte (ticket v2-realisme/L121a ; contrat : docs/agents/portes.md)."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

import pytest

from scripts import porte
from scripts.porte import BAISSE, DEUX, HAUSSE, Ligne


def _bench(values: dict[str, list[float]], seeds: list[int] | None = None) -> dict:
    n = len(next(iter(values.values())))
    return {"matchs": seeds or list(range(n)), "par match": values}


def _noisy(mean: float, sd: float, n: int = 100, seed: int = 1) -> list[float]:
    rng = random.Random(seed)
    return [rng.gauss(mean, sd) for _ in range(n)]


def _centred(sd: float, n: int) -> list[float]:
    """Bruit de moyenne nulle et d'écart-type exactement `sd` (p de l'écart apparié connue d'avance)."""
    raw = _noisy(0.0, 1.0, n, 9)
    mean = sum(raw) / n
    scale = (sum((v - mean) ** 2 for v in raw) / (n - 1)) ** 0.5
    return [(v - mean) / scale * sd for v in raw]


def test_holm_steps_down_and_stops_at_the_first_failure() -> None:
    # 4 tests : seuils 0,0125, 0,0167, 0,025, 0,05 ; la deuxième (0,02 > 0,0167) arrête la descente
    assert porte.holm([0.001, 0.02, 0.03, 0.04]) == [True, False, False, False]
    assert porte.holm([0.04, 0.001, 0.012, 0.024]) == [True, True, True, True]
    assert porte.holm([0.5]) == [False]


def test_band_and_absolute_threshold_read_the_wrong_side_only() -> None:
    up = Ligne("x", "r", "c", "k", HAUSSE)
    assert porte.wrong_side(up, 100.0, 6.0) and not porte.wrong_side(up, 100.0, 4.0)
    assert not porte.wrong_side(up, 100.0, -20.0)  # baisse : bon sens
    down = Ligne("x", "r", "c", "k", BAISSE)
    assert porte.wrong_side(down, 100.0, -6.0) and not porte.wrong_side(down, 100.0, 6.0)
    both = Ligne("x", "r", "c", "k", DEUX)
    assert porte.wrong_side(both, 100.0, -6.0) and porte.wrong_side(both, 100.0, 6.0)
    absolute = Ligne("x", "r", "c", "k", HAUSSE, absolu=0.05)  # buts sur second ballon : 0,13 par match
    assert porte.wrong_side(absolute, 0.13, 0.05) and not porte.wrong_side(absolute, 0.13, 0.049)
    assert porte.wrong_side(Ligne("x", "r", "c", "k", HAUSSE, bande=0.05), 0.13, 0.01)  # la bande, elle, serait 0,0065


def test_pairing_is_by_seed_not_by_position() -> None:
    ref = porte.values(_bench({"k": [1.0, 2.0, 3.0] * 4}, seeds=list(range(12))), "k")
    cand = porte.values(_bench({"k": list(reversed([1.5, 2.5, 3.5] * 4))}, seeds=list(reversed(range(12)))), "k")
    ref_mean, cand_mean, s = porte.paired(ref, cand)
    assert s["moyenne"] == pytest.approx(0.5) and s["écart-type"] == pytest.approx(0.0)
    with pytest.raises(ValueError):
        porte.paired({0: 1.0}, {0: 2.0})  # moins de 10 graines appariées


def test_table_gives_red_alert_green_and_info(tmp_path) -> None:
    n = 100
    docs = {
        "ref": _bench({"stable": _noisy(10, 1, n, 1), "monte": _noisy(10, 1, n, 2), "peu": _noisy(10, 1, n, 3),
                       "bruit": _noisy(10, 3, n, 4)}),
        "cand": _bench({"stable": _noisy(10, 1, n, 1), "monte": [v + 2.0 for v in _noisy(10, 1, n, 2)],
                        "peu": [v + 0.2 for v in _noisy(10, 1, n, 3)], "bruit": [v + 0.7 + e for v, e in zip(_noisy(10, 3, n, 4), _centred(3.04, n))]}),
        "autre": _bench({"monte": [v + 2.0 for v in _noisy(10, 1, n, 2)]}),
    }
    lignes = (Ligne("stable", "ref", "cand", "stable", DEUX), Ligne("monte", "ref", "cand", "monte", HAUSSE),
              Ligne("peu", "ref", "cand", "peu", HAUSSE), Ligne("bruit", "ref", "cand", "bruit", HAUSSE),
              Ligne("monte, autre référence", "autre", "cand", "monte", HAUSSE),  # exception : même valeur -> vert
              Ligne("monte (info)", "ref", "cand", "monte", HAUSSE, info=True))
    rows = {r["ligne"].nom: r for r in porte.table(lignes, docs)}
    assert rows["stable"]["verdict"] == "vert"
    assert rows["monte"]["verdict"] == "ROUGE"  # + 20 %, significatif après Holm
    assert rows["peu"]["verdict"] == "vert"  # + 2 % : significatif peut-être, mais dans la bande
    assert 0.0167 < rows["bruit"]["p"] < 0.05  # + 7 % : significatif à 95 %, pas après Holm (rang 3 sur 5)
    assert rows["bruit"]["verdict"] == "alerte"
    assert rows["monte, autre référence"]["verdict"] == "vert"
    assert rows["monte (info)"]["verdict"] == "info" and "holm" not in rows["monte (info)"]
    text = porte.render(list(rows.values()))
    assert "Famille de 5 tests" in text and "Rouges : 1 ; alertes : 1" in text


def test_gate_a_contract_matches_portes_md() -> None:
    lignes = porte.PORTES["A"]
    tested = [ligne for ligne in lignes if not ligne.info]
    assert len(tested) == 25  # 15 métriques : arrêts x 2, distances x 2, charge x 9 postes
    second = next(ligne for ligne in tested if ligne.nom.startswith("12."))
    assert second.absolu == 0.05
    assert next(ligne for ligne in tested if ligne.nom.startswith("5.")).ref == "bloc-ref"
    for p in ("MC", "MDC"):  # réserve du L117 : base d'après le L117, et l'écart à main en info
        assert next(ligne for ligne in tested if ligne.nom.startswith(f"15. Course au-dessus de 19,8 km/h, {p} ")).ref \
            == "banc-l117"
        assert any(ligne.info and f", {p}," in ligne.nom for ligne in lignes)
    assert all(ligne.ref == "banc-ref" for ligne in tested if ", AG " in ligne.nom or ", DC " in ligne.nom)


def test_gate_0_contract_matches_portes_md() -> None:
    """Porte 0 (ticket v2-realisme/L141, DEC-054) : 25 tests comme la porte A ; ligne 13 contre le L140b ; course rapide
    AD, AG, MOC, MC, MDC, LB contre le L140c ; BU, DC, RB contre la référence par défaut ; L117 en information."""
    lignes = porte.PORTES["0"]
    tested = [ligne for ligne in lignes if not ligne.info]
    assert len(tested) == 25
    assert next(ligne for ligne in tested if ligne.nom.startswith("13.")).ref == "banc-l140b"
    for p in ("AD", "AG", "MOC", "MC", "MDC", "LB"):
        assert next(ligne for ligne in tested if f", {p} " in ligne.nom).ref == "banc-l140c"
        assert any(ligne.info and ligne.ref == "banc-ref" and f", {p}," in ligne.nom for ligne in lignes)
    for p in ("BU", "DC", "RB"):
        assert next(ligne for ligne in tested if f", {p} " in ligne.nom).ref == "banc-ref"
    assert all(ligne.ref != "banc-l117" for ligne in tested)
    assert {ligne.ref for ligne in lignes if ligne.info and "L117" in ligne.nom} == {"banc-l117"}
    assert [ligne.nom for ligne in tested if ligne.nom[:2] in ("1.", "5.", "6.")] == \
        [ligne.nom for ligne in porte.PORTES["A"] if ligne.nom[:2] in ("1.", "5.", "6.")]


def test_gate_2_contract_matches_portes_md() -> None:
    """Porte 2 (ticket v2-realisme/L54a, DEC-253) : 27 tests ; lignes 9, 13 et 15 contre le L188, cumul depuis la porte 1
    en information sauf la ligne 13 ; hors-jeu contre la porte 1 ; ligne 18, alignement, en hausse ; ligne 6 en lecture seule (DEC-264)."""
    lignes = porte.PORTES["2"]
    tested = [ligne for ligne in lignes if not ligne.info]
    assert len(tested) == 27
    assert [ligne.info for ligne in lignes if ligne.nom.startswith("6")] == [True]
    against = {ligne.nom.split(".")[0] for ligne in tested if ligne.ref == "banc-l188"}
    assert against == {"9", "13", "15"} and sum(ligne.ref == "banc-l188" for ligne in tested) == 11
    assert all(ligne.ref.endswith("-ref") for ligne in tested if ligne.ref != "banc-l188")
    infos = [ligne.nom for ligne in lignes if ligne.info and "cumul" in ligne.nom]
    assert len(infos) == 10 and not any(nom.startswith("13") for nom in infos)
    last = next(ligne for ligne in tested if ligne.nom.startswith("18."))
    assert (last.sens, last.bande) == (HAUSSE, 0.05)
    assert porte.values({"matchs": [{"match": 7, last.extract: 3.5}]}, last.extract) == {7: 3.5}


def test_witness_rule_asks_proof_for_shots_and_a_falling_mean_for_goals() -> None:
    keys = [k for k, _ in porte.TEMOINS_PORTE_2]
    base = {k: _noisy(10, 1, 100, 5) for k in keys}
    def series(shift: float, noise: float) -> dict:
        return _bench({k: [v + shift + e for v, e in zip(base[k], _centred(noise, 100))] for k in keys})
    faible = porte.witnesses([(_bench(base), series(-0.1, 2.0))] * 2)  # baisse moyenne, non démontrée
    assert [r["verdict"] for r in faible] == ["tenue"] + ["DIAGNOSTIC"] * 3 and faible[0]["n"] == 200
    assert all(r["verdict"] == "tenue" for r in porte.witnesses([(_bench(base), series(-1.0, 1.0))]))
    assert all(r["verdict"] == "DIAGNOSTIC" for r in porte.witnesses([(_bench(base), series(0.5, 1.0))]))


def test_gate_1_contract_matches_portes_md() -> None:
    """Porte 1 (ticket v2-realisme/L142, DEC-153) : 27 tests ; lignes 1 à 15 contre la référence par défaut, sauf la
    ligne 14 contre le L53b ; lignes 16 et 17 (sonde de la ligne) en hausse ; dettes n° 4 et n° 17 en information."""
    lignes = porte.PORTES["1"]
    tested = [ligne for ligne in lignes if not ligne.info]
    assert len(tested) == 27
    assert next(ligne for ligne in tested if ligne.nom.startswith("14.")).ref == "banc-l53b"
    assert any(ligne.info and ligne.nom.startswith("14 ") and ligne.ref == "banc-ref" for ligne in lignes)
    assert all(ligne.ref.endswith("-ref") for ligne in tested if not ligne.nom.startswith("14."))
    assert next(ligne for ligne in tested if ligne.nom.startswith("12.")).absolu == 0.05
    for numero in ("16.", "17."):
        ligne = next(ligne for ligne in tested if ligne.nom.startswith(numero))
        assert (ligne.ref, ligne.sens, ligne.bande) == ("ligne-ref", porte.HAUSSE, 0.05)
    assert {ligne.ref for ligne in lignes if ligne.info and "n° 4" in ligne.nom} == {"banc-l117"}
    assert {ligne.ref for ligne in lignes if ligne.info and "n° 17" in ligne.nom} == {"banc-l133"}
    flips = next(ligne for ligne in tested if ligne.nom.startswith("16.")).extract
    jumps = next(ligne for ligne in tested if ligne.nom.startswith("17.")).extract
    match = {"retournements": 30, "temps dernière ligne (s)": 600.0, "pas": 6000, "sauts": {"a": 5, "b": 15}}
    assert flips(match) == pytest.approx(3.0) and jumps(match) == pytest.approx(2.0)


def test_main_runs_on_files_and_reports_missing_records(tmp_path, capsys) -> None:
    lignes = (Ligne("a", "banc-ref", "banc-cand", "k", DEUX),)
    porte.PORTES["test"] = lignes
    try:
        for role, shift in (("banc-ref", 0.0), ("banc-cand", 0.0)):
            (tmp_path / f"{role}.json").write_text(json.dumps(_bench({"k": [v + shift for v in _noisy(5, 1, 20)]})),
                                                   encoding="utf-8")
        porte.main(["test", f"banc-ref={tmp_path / 'banc-ref.json'}", f"banc-cand={tmp_path / 'banc-cand.json'}"])
        assert "Rouges : 0" in capsys.readouterr().out
        with pytest.raises(SystemExit):
            porte.main(["test", f"banc-ref={tmp_path / 'banc-ref.json'}"])
    finally:
        del porte.PORTES["test"]


def test_line_4_reads_the_defending_side_only() -> None:  # A1 de l'expert (L121a) : même camp en haut et en bas
    match = {"secondes": 120.0, "inv discontinuités": {"défense|replacement|10": 6, "défense|presseur|10": 2,
                                                       "défense|replacement|5": 50, "possession|replacement|10": 40}}
    line = next(ligne for ligne in porte.PORTES["A"] if ligne.nom.startswith("4."))
    assert line.extract(match) == 8 / 2.0  # 8 discontinuités du camp défense en 2 minutes du camp défense

# Batterie de non-dégradation (DEC-155, ticket v2-realisme/L173)
def test_guard_band_is_five_percent_when_noise_is_small() -> None:
    s = {"n": 100, "écart-type": 1.0, "moyenne": 0.0}  # 1,96·SE = 0,196, soit 0,2 % d'une référence de 100
    assert porte.guard_band(100.0, s) == pytest.approx(0.05)


def test_guard_band_follows_the_noise_when_se_dominates() -> None:
    s = {"n": 100, "écart-type": 40.0, "moyenne": 0.0}  # 1,96·SE = 7,84, soit 7,84 % de 100
    assert porte.guard_band(100.0, s) == pytest.approx(0.0784)
    assert not porte.out_of_band(DEUX, 100.0, 7.0, porte.guard_band(100.0, s))  # 7 % : dans la bande élargie
    assert porte.out_of_band(DEUX, 100.0, -8.0, porte.guard_band(100.0, s))


def test_battery_reads_paired_seeds_only_and_refuses_unpaired_series() -> None:
    cles = [ligne.extract for ligne in porte.BATTERIE]
    ref = _bench({k: [100.0] * 20 for k in cles})
    cand = _bench({k: [100.0] * 20 for k in cles})
    cand["par match"][cles[0]] = [None] * 5 + [110.0] * 15  # n incomplet : 15 graines appariées sur cette ligne
    rows = porte.battery(ref, cand)
    assert rows[0]["n"] == 15 and rows[0]["verdict"] == "alerte" and rows[1]["n"] == 20
    with pytest.raises(ValueError):
        porte.battery(ref, _bench({k: [100.0] * 20 for k in cles}, seeds=list(range(1, 21))))


def test_battery_witnesses_alert_on_a_rise_only() -> None:
    cles = [ligne.extract for ligne in porte.BATTERIE]
    ref = _bench({k: [100.0] * 20 for k in cles})
    cand = _bench({k: [90.0] * 20 for k in cles})  # tout baisse de 10 %
    verdicts = {r["ligne"].nom.split(".")[0]: r["verdict"] for r in porte.battery(ref, cand)}
    assert verdicts["10"] == verdicts["11"] == verdicts["12"] == "baisse rapportée"
    assert verdicts["7"] == "vert" and verdicts["5"] == "alerte" and verdicts["1"] == "alerte"


def test_battery_keys_are_those_of_portes_md() -> None:
    texte = (Path(__file__).resolve().parents[1] / "docs" / "agents" / "portes.md").read_text(encoding="utf-8")
    section = texte.split("## Batterie de non-dégradation")[1].split("**Gardes exécutables")[0]
    assert [ligne.extract for ligne in porte.BATTERIE] == re.findall(r"^\| \d+ \| `([^`]+)`", section, re.M)


def test_gate_3_contract_matches_portes_md() -> None:
    """Porte 3 (ticket v2-realisme/L106, DEC-323), partie A : huit lignes de défense, toutes en hausse, bande de 5 %, définitions de la porte 2."""
    lignes = porte.PORTES["3"]
    assert [ligne.nom.split(".")[0] for ligne in lignes] == ["1", "2", "3a", "3b", "4", "16", "17", "18"]
    assert all(ligne in porte.PORTE_2 and (ligne.sens, ligne.bande, ligne.absolu, ligne.info) == (HAUSSE, 0.05, None, False) for ligne in lignes)
    assert {ligne.ref for ligne in lignes} == {"trace-ref", "ligne-ref", "alignement-ref"}


def _drift_docs(cand: dict[str, float], again: dict[str, float], l188: dict[str, float]) -> dict:
    cles = {ligne.nom.split(".")[0]: ligne.extract for ligne in porte.BATTERIE}

    def doc(shift: dict[str, float], start: int) -> dict:
        return _bench({cle: [100.0 * (1.0 + shift.get(n, 0.0))] * 20 for n, cle in cles.items()}, seeds=list(range(start, start + 20)))
    return {"banc-ref": doc({}, 0), "banc-l188": doc(l188, 0), "banc-cand": doc(cand, 0),
            "banc-ref-rejeu": doc({}, 100), "banc-l188-rejeu": doc(l188, 100), "banc-cand-rejeu": doc(again, 100)}


def test_drift_is_red_only_when_both_series_leave_the_band_on_the_same_side() -> None:
    text = porte.drift(_drift_docs({"1": 0.1, "2": 0.1, "3": 0.1, "7": 0.1}, {"1": 0.1, "2": 0.02, "3": -0.1, "7": 0.1}, {}))
    last = text.splitlines()[-1]
    assert "1. Compacité" in last and "7. Tirs de l'adversaire" in last
    assert "2. Distance" not in last and "3. Hauteur" not in last  # non confirmée ; sens opposés
    assert porte.drift(_drift_docs({}, {}, {})).endswith("aucune")


def test_drift_reads_line_9_against_l188_and_can_hide_line_4() -> None:
    down = {"4": -0.2, "9": -0.3}
    text = porte.drift(_drift_docs(down, down, {"9": -0.3}))
    assert "4. Pressings" in text.splitlines()[-1] and "9. Distance" not in text.splitlines()[-1]
    assert text.count("info, contre la porte 1") == 2 and "-30.0%" in text  # l'écart contre la porte 1 reste affiché
    assert "9. Distance" in porte.drift(_drift_docs(down, down, {})).splitlines()[-1]
    hidden = porte.drift(_drift_docs(down, down, {"9": -0.3}), ("4.",))
    assert "4. Pressings" not in hidden and "Lignes non lues : 4." in hidden
    docs = _drift_docs({}, {}, {})
    docs["banc-cand-rejeu"] = docs["banc-ref-rejeu"] = docs["banc-l188-rejeu"] = docs["banc-ref"]
    with pytest.raises(ValueError, match="reprend des graines"):
        porte.drift(docs)


def test_main_reads_the_drift_files(tmp_path, capsys) -> None:
    pairs = []
    for role, doc in _drift_docs({}, {}, {}).items():
        (tmp_path / f"{role}.json").write_text(json.dumps(doc), encoding="utf-8")
        pairs.append(f"{role}={tmp_path / role}.json")
    porte.main(["derive", "--sans-ligne-4", *pairs])
    out = capsys.readouterr().out
    assert "SÉRIE" in out and "REJEU" in out and "4. Pressings" not in out
    with pytest.raises(SystemExit, match="banc-cand"):
        porte.main(["derive", *pairs[:2]])
