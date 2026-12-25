"""Gardes exécutables des dettes acceptées (DEC-155, ticket v2-realisme/L173 ; contrat : docs/agents/portes.md,
section « Batterie de non-dégradation et gardes des dettes »).

Série périmée = échec : tout changement d'un fichier `.py` de `v2engine/` exige une nouvelle série de 100 matchs
(graines 0 à 99, PC, 18 processus), enregistrée au registre `docs/agents/gardes-dettes.json`, avant que la suite repasse
(décision du propriétaire du 19/12/2026 : « (a) Échec jusqu'à nouvelle série (Recommandé) »).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import pytest

from scripts import porte

ROOT = Path(__file__).resolve().parents[1]


def _registre() -> dict:
    return json.loads((ROOT / porte.REGISTRE_GARDES).read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _doc(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_registry_names_the_three_accepted_debts() -> None:
    cles = [d["clé"] for d in _registre()["dettes"]]
    assert cles == ["ballon libre : épisodes disputés par match",
                    "distance au-dessus de 19,8 km/h par joueur (m) : DC",
                    "distance au-dessus de 19,8 km/h par joueur (m) : MDC"]


def test_current_series_matches_the_engine() -> None:
    serie = _registre()["série courante"]
    assert serie["empreinte v2engine"] == porte.engine_fingerprint(str(ROOT)), (
        "série périmée : v2engine/ a changé depuis la série courante du registre ; jouer 100 matchs (graines 0 à 99, "
        "PC, 18 processus) et l'enregistrer dans docs/agents/gardes-dettes.json (DEC-155)")


@pytest.mark.parametrize("dette", [d["dette"] for d in _registre()["dettes"]])
def test_debt_stays_in_its_band(dette: str) -> None:
    registre = _registre()
    docs = {p: _doc(p) for p in {registre["série courante"]["fichier"], *(d["référence"] for d in registre["dettes"])}}
    row = next(r for r in porte.debt_guards(registre, docs) if r["dette"] == dette)
    ref = docs[next(d["référence"] for d in registre["dettes"] if d["dette"] == dette)]
    attendu = sum(v is not None for v in ref["par match"][row["clé"]])  # MDC : 78 matchs sur 100 ont un MDC
    assert row["n"] == attendu, "graines manquantes dans la série courante"
    assert not row["hors bande"], (
        f"{dette} : {row['référence']:.4g} → {row['candidat']:.4g} ({row['écart'] / row['référence']:+.1%}), "
        f"bande ± {row['bande']:.1%} ; le statut de la dette se décide et s'écrit (DEC-155)")


@pytest.mark.parametrize("dette", [d["dette"] for d in _registre()["dettes"] if "plafond" in d])
def test_debt_stays_under_its_ceiling(dette: str) -> None:
    """Plafond fixe contre la porte 1 (DEC-287) : une référence déplacée ne laisse pas la dette monter de lot en lot."""
    registre = _registre()
    entry = next(d for d in registre["dettes"] if d["dette"] == dette)
    values = [v for v in _doc(registre["série courante"]["fichier"])["par match"][entry["clé"]] if v is not None]
    assert sum(values) / len(values) <= entry["plafond"], f"{dette} : diagnostic des sorties du central, propriétaire"


def test_guard_turns_red_on_a_series_with_dc_ten_percent_higher() -> None:  # critère d'arrêt de l'outillage
    registre = _registre()
    ref_path = registre["dettes"][1]["référence"]
    ref = _doc(ref_path)
    cle = registre["dettes"][1]["clé"]
    # Depuis le L164b (DEC-211), les dettes n'ont plus toutes la même référence : la série modifiée reprend, pour
    # chaque dette, la valeur de sa propre référence (écart nul), sauf la course rapide DC, majorée de 10 %.
    docs = {d["référence"]: _doc(d["référence"]) for d in registre["dettes"]}
    cand = {"matchs": ref["matchs"], "par match": {d["clé"]: docs[d["référence"]]["par match"][d["clé"]]
                                                   for d in registre["dettes"]}}
    cand["par match"][cle] = [v * 1.10 if v is not None else None for v in ref["par match"][cle]]
    modifie = {**registre, "série courante": {**registre["série courante"], "fichier": "modifiée"}}
    rows = porte.debt_guards(modifie, {**docs, "modifiée": cand})
    assert [r["hors bande"] for r in rows] == [False, True, False]


def test_battery_of_the_reference_against_itself_gives_twelve_zero_gaps() -> None:  # critère d'arrêt
    ref = _doc(_registre()["dettes"][0]["référence"])
    rows = porte.battery(ref, ref)
    assert len(rows) == 12
    assert all(r["écart"] == 0.0 and r["verdict"] == "vert" for r in rows)
