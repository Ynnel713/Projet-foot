r"""Tirs par distance : part des notes des tireurs et part de la loi commune du tir (V2, ticket v2-realisme/57a), moteur
inchangé. Lit un relevé de `scripts.shot_calibration relever` (un tir par ligne, penaltys exclus : distance, surface,
note de tir, chance annoncée `évaluée` avec le tireur réel, xG neutre `xg`, issue, match) et rend, par tranche de
distance et par zone (dans et hors de la surface), avec intervalle à 95 % par rééchantillonnage des matchs :
conversion, xG neutre et chance annoncée moyens, buts sur xG neutre et sur chance annoncée, parts contrée, cadrée
(parmi les tirs non contrés) et arrêtée (parmi les tirs cadrés), note de tir moyenne.

Repère réel R-conv (Opta Analyst, Premier League 2024-25) : 14,7 % dans la surface, 4,2 % hors de la surface (penaltys
compris), distance moyenne de tir par équipe de 13,6 à 16,07 m ; part des cadrés arrêtés : environ 60 et 85 %
(soccerment, `05l`). Seuils validés le 03/12/2026 (ticket `.scratch/v2-realisme/issues/57a-*.md`).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.shot_calibration relever 100 --debut 0 --processus 10 --json tirs.json
  analyse : .venv\Scripts\python.exe -m scripts.mesure_tirs_par_distance tirs.json"""

from __future__ import annotations

import argparse
import json
import math
import sys

from scripts.mesure_conduite_surface import _bootstrap, _print
from scripts.shot_calibration import DISTANCE_BINS, SAVED

REAL_IN_BOX = 0.147
REAL_OUT_BOX = 0.042
REAL_MEAN_DISTANCE_M = (13.6, 16.07)
REAL_SAVED = {"dans la surface": 0.60, "hors de la surface": 0.85}
# seuils validés (ticket 57a)
FAR_M = 16.0
RATING_EXCESS = 1.25
GENEROUS = 1.25
COHERENCE = (0.9, 1.1)


def by_match(shots: list[dict]) -> list[dict]:
    """Tirs regroupés par match (unité de rééchantillonnage)."""
    groups: dict[int, list[dict]] = {}
    for s in shots:
        groups.setdefault(s["match"], []).append(s)
    return [{"match": k, "tirs": v} for k, v in sorted(groups.items())]


def _pool(results: list[dict], select) -> list[dict]:
    return [s for r in results for s in r["tirs"] if select(s)]


def _goal(s: dict) -> bool:
    return s["issue"] == "but"


def _ratio(num: float, den: float) -> float:
    return num / den if den else math.nan


# statistiques sur un ensemble de tirs (pris dans des matchs rééchantillonnés)
STATS = {
    "conversion": lambda p: _ratio(sum(map(_goal, p)), len(p)),
    "xG neutre moyen": lambda p: _ratio(sum(s["xg"] for s in p), len(p)),
    "chance annoncée moyenne (tireur réel)": lambda p: _ratio(sum(s["évaluée"] for s in p), len(p)),
    "buts / xG neutre": lambda p: _ratio(sum(map(_goal, p)), sum(s["xg"] for s in p)),
    "buts / chance annoncée": lambda p: _ratio(sum(map(_goal, p)), sum(s["évaluée"] for s in p)),
    "part contrée": lambda p: _ratio(sum(s["issue"] == "contré" for s in p), len(p)),
    "part cadrée (non contrés)": lambda p: _ratio(sum(_goal(s) or s["issue"] in SAVED for s in p),
                                                  sum(s["issue"] != "contré" for s in p)),
    "part arrêtée (cadrés)": lambda p: _ratio(sum(s["issue"] in SAVED for s in p),
                                              sum(_goal(s) or s["issue"] in SAVED for s in p)),
    "note de tir moyenne": lambda p: _ratio(sum(s["note"] for s in p), len(p)),
}
_PERCENT = {"conversion", "xG neutre moyen", "chance annoncée moyenne (tireur réel)", "part contrée",
            "part cadrée (non contrés)", "part arrêtée (cadrés)"}


def interval(results: list[dict], select, name: str) -> tuple[str, tuple[float, float, float]]:
    stat = STATS[name]
    value, low, high = _bootstrap(results, lambda rs: stat(_pool(rs, select)))
    fmt = "{:.1%}" if name in _PERCENT else "{:.2f}"
    return f"{fmt.format(value)} [{fmt.format(low)} ; {fmt.format(high)}]", (value, low, high)


def group(results: list[dict], select) -> dict:
    out = {"tirs": len(_pool(results, select))}
    for name in STATS:
        out[name] = interval(results, select, name)[0]
    return out


def analyse(shots: list[dict]) -> dict:
    results = by_match(shots)
    n = max(1, len(results))
    out: dict = {"matchs": len(results), "tirs par match (penaltys exclus)": round(len(shots) / n, 2)}
    mean_distance = sum(s["distance"] for s in shots) / max(1, len(shots))
    out[f"distance moyenne de tir (repère par équipe {REAL_MEAN_DISTANCE_M[0]} à {REAL_MEAN_DISTANCE_M[1]} m)"] = (
        round(mean_distance, 2))
    out["par tranche de distance (m)"] = {
        f"[{lo:g} ; {hi:g}[": group(results, lambda s, lo=lo, hi=hi: lo <= s["distance"] < hi)
        for lo, hi in zip(DISTANCE_BINS, DISTANCE_BINS[1:]) if any(lo <= s["distance"] < hi for s in shots)}
    zones = (("dans la surface", lambda s: s["surface"], REAL_IN_BOX),
             ("hors de la surface", lambda s: not s["surface"], REAL_OUT_BOX))
    out["par zone"] = {label: {**group(results, select), "repère conversion": f"{real:.1%}",
                               "repère part arrêtée": f"{REAL_SAVED[label]:.0%}"}
                       for label, select, real in zones}
    # verdicts
    far = lambda s: s["distance"] >= FAR_M  # noqa: E731
    text, (value, low, _) = interval(results, far, "buts / xG neutre")
    out[f"buts / xG neutre au-delà de {FAR_M:g} m (IC 95 %)"] = text
    out["(n) notes des tireurs (1,25 et IC au-dessus de 1)"] = bool(value >= RATING_EXCESS and low > 1.0)
    text, (value, _, _) = interval(results, lambda s: s["distance"] < FAR_M, "buts / xG neutre")
    out[f"buts / xG neutre en deçà de {FAR_M:g} m (IC 95 %)"] = text
    generous = {}
    for label, select, real in zones:
        _, (value, _, _) = interval(results, select, "xG neutre moyen")
        out[f"xG neutre moyen / repère, {label}"] = f"{value / real:.2f}"
        generous[label] = value >= GENEROUS * real
    out["(l) loi commune trop généreuse (1,25 fois le repère)"] = bool(any(generous.values()))
    coherent = {}
    for label, select, _ in zones:
        _, (value, _, _) = interval(results, select, "buts / chance annoncée")
        coherent[label] = COHERENCE[0] <= value <= COHERENCE[1]
    out["cohérence buts / chance annoncée entre 0,9 et 1,1 par zone"] = bool(all(coherent.values()))
    return out


# Rejeu hors ligne des arrêts (pistes du `57b`) : un tir cadré jugé est arrêté si son écart au gardien est dans la portée
# `min(portée max, debout + plongeon x (temps - réaction))` au temps de vol jusqu'à lui. Approximation : ni l'élan du
# gardien (03f), ni ses notes (03b1), ni les ballons au-dessus de ses mains (03b) ; l'écart au rejeu des constantes
# actuelles mesure cette approximation.
REPLAY_GRID = {"plongeon (m/s)": (6.0, 8.0, 10.0), "réaction (s)": (0.30, 0.25, 0.20), "portée max (m)": (2.8, 3.2)}
STANDING_M = 1.0


def replay_saved(shots: list[dict], dive: float, reaction: float, reach_max: float) -> float:
    judged = [s for s in shots if s.get("écart au gardien") is not None and (_goal(s) or s["issue"] in SAVED)]
    saved = sum(s["écart au gardien"] <= min(reach_max, STANDING_M + dive * max(0.0, s["temps au gardien"] - reaction))
                for s in judged)
    return _ratio(saved, len(judged))


def replay(shots: list[dict]) -> dict:
    out: dict = {}
    for label, select in (("dans la surface", lambda s: s["surface"]), ("hors de la surface", lambda s: not s["surface"])):
        zone = [s for s in shots if select(s)]
        judged = [s for s in zone if _goal(s) or s["issue"] in SAVED]
        rows = {"observé": f"{_ratio(sum(s['issue'] in SAVED for s in judged), len(judged)):.1%}",
                "repère": f"{REAL_SAVED[label]:.0%}"}
        for dive in REPLAY_GRID["plongeon (m/s)"]:
            for reaction in REPLAY_GRID["réaction (s)"]:
                for reach_max in REPLAY_GRID["portée max (m)"]:
                    rows[f"plongeon {dive:g}, réaction {reaction:.2f}, portée {reach_max:g}"] = (
                        f"{replay_saved(zone, dive, reaction, reach_max):.1%}")
        out[f"part arrêtée des cadrés, rejeu, {label}"] = rows
    return out


# Tirs servis et non servis (ticket v2-realisme/57c). Repère R-assist, indicatif (analyse Opta d'environ deux saisons de
# Premier League, blog « Intentional assists and shooting in the Premier League », extrait seul, page injoignable) :
# conversion en jeu ouvert 14,09 % des tirs assistés, 6,71 % des non assistés ; équipe la plus assistée 46,95 %.
SERVED = ("passe au sol", "passe en profondeur", "passe en retrait", "centre")
UNSERVED = ("dribble", "récupération", "rebond")
REAL_SERVED = 0.1409
REAL_UNSERVED = 0.0671
REAL_UNSERVED_SHARE_MIN = 1.0 - 0.4695
CLOSE_M = 12.0
MAX_PRESSURE = 0.40  # palier le plus haut de `shooting.SHOT_PRESSURE_TIERS` (défenseur à 1 m)
# seuils validés (ticket 57c)
UNSERVED_EXCESS = 1.25
PRESSED_CLOSE = (0.15, 0.10)  # conversion d'au moins 15 %, IC au-dessus de 10 %


def _open_play(s: dict) -> bool:
    return s["origine"] in SERVED or s["origine"] in UNSERVED


def _ci(results: list[dict], select, stat, fmt: str = "{:.1%}") -> tuple[str, tuple[float, float, float]]:
    value, low, high = _bootstrap(results, lambda rs: stat(_pool(rs, select)))
    return f"{fmt.format(value)} [{fmt.format(low)} ; {fmt.format(high)}]", (value, low, high)


def _origin_group(results: list[dict], select) -> dict:
    pool = _pool(results, select)
    return {
        "tirs": len(pool),
        "conversion": _ci(results, select, STATS["conversion"])[0],
        "xG neutre moyen": _ci(results, select, STATS["xG neutre moyen"])[0],
        "distance moyenne (m)": _ci(results, select, lambda p: _ratio(sum(s["distance"] for s in p), len(p)),
                                    "{:.1f}")[0],
        f"part à moins de {CLOSE_M:g} m": _ci(results, select,
                                              lambda p: _ratio(sum(s["distance"] < CLOSE_M for s in p), len(p)))[0],
        "part sous la pression maximale": _ci(results, select,
                                              lambda p: _ratio(sum(s["pression"] >= MAX_PRESSURE for s in p), len(p)))[0],
        "part sans défenseur dans le cône": _ci(results, select,
                                                lambda p: _ratio(sum(s["dans le cône"] == 0 for s in p), len(p)))[0],
    }


def origins(shots: list[dict]) -> dict:
    """Tirs en jeu ouvert (coups francs et penaltys exclus) : servis contre non servis, face à R-assist."""
    results = by_match(shots)
    open_play = [s for s in shots if _open_play(s)]
    out: dict = {"matchs": len(results), "tirs en jeu ouvert": len(open_play)}
    out["part des tirs non servis (réel : au moins 53 %)"] = _ci(
        results, _open_play, lambda p: _ratio(sum(s["origine"] in UNSERVED for s in p), len(p)))[0]
    served, unserved = (lambda s: s["origine"] in SERVED), (lambda s: s["origine"] in UNSERVED)
    out["tirs servis (repère 14,09 %)"] = _origin_group(results, served)
    out["tirs non servis (repère 6,71 %)"] = _origin_group(results, unserved)
    out["par origine"] = {o: _origin_group(results, lambda s, o=o: s["origine"] == o)
                          for o in (*SERVED, *UNSERVED) if any(s["origine"] == o for s in shots)}
    text, (value, low, _) = _ci(results, unserved, STATS["conversion"])
    out["conversion des tirs non servis / repère"] = f"{value / REAL_UNSERVED:.2f}"
    out["(u) tirs non servis trop efficaces (1,25 fois, IC au-dessus de 6,71 %)"] = bool(
        value >= UNSERVED_EXCESS * REAL_UNSERVED and low > REAL_UNSERVED)
    value, _, _ = _bootstrap(results, lambda rs: STATS["conversion"](_pool(rs, served)))
    out["conversion des tirs servis / repère"] = f"{value / REAL_SERVED:.2f}"
    close = {}
    for label, low_p, high_p in (("nulle", 0.0, 1e-9), ("intermédiaire", 1e-9, MAX_PRESSURE),
                                 ("maximale", MAX_PRESSURE, math.inf)):
        def select(s, low_p=low_p, high_p=high_p):
            return s["origine"] in UNSERVED and s["distance"] < CLOSE_M and low_p <= s["pression"] < high_p
        text, interval_ = _ci(results, select, STATS["conversion"])
        close[f"pression {label}"] = f"{text} (n = {len(_pool(results, select))})"
        if label == "maximale":
            pressed = interval_
    out[f"tirs non servis à moins de {CLOSE_M:g} m, conversion selon la pression"] = close
    out["(p) tirs de près efficaces sous la pression maximale (15 %, IC au-dessus de 10 %)"] = bool(
        pressed[0] >= PRESSED_CLOSE[0] and pressed[1] > PRESSED_CLOSE[1])
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fichier", help="JSON d'un relevé de `scripts.shot_calibration relever`")
    parser.add_argument("--rejeu", action="store_true", help="rejeu hors ligne des arrêts sur la grille du `57b`")
    parser.add_argument("--origine", action="store_true", help="tirs servis et non servis (ticket `57c`)")
    args = parser.parse_args(argv)
    with open(args.fichier, encoding="utf-8") as f:
        shots = json.load(f)
    _print(replay(shots) if args.rejeu else origins(shots) if args.origine else analyse(shots))


if __name__ == "__main__":
    main(sys.argv[1:])
