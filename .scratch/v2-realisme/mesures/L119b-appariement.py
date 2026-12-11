r"""Smoke test des P-fixes (ticket v2-realisme/L119b) : tableau des métriques, base (moteur du L116, 50b077c) contre état
actuel (moteur du L119), graines 0 à 99, PC. Hors moteur, lecture des relevés JSON seulement.

Test apparié par match (écart après - avant, approximation normale : `bench_series.summary` et `p_value`), correction
de Holm dans la famille des tests, bande de 5 % de la base. Règle du ticket : rouge si significatif après Holm **et**
au-delà de 5 % de la base dans le mauvais sens (« hausse », « baisse ») ou hors de ± 5 % (« deux sens ») ; le tirage
de l'erreur de Positioning est un seuil absolu (au-delà de 1 par minute). Significatif brut mais pas après Holm :
alerte, sans arrêt.

Usage (racine du dépôt) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L119b-appariement.py BASE_TRACE APRES_TRACE BASE_BLOC
      APRES_BLOC BASE_SUIVI APRES_SUIVI BASE_BANC APRES_BANC"""

from __future__ import annotations

import json
import os
import statistics
import sys

sys.path.insert(0, os.getcwd())
from scripts.bench_series import p_value, summary  # noqa: E402

ALPHA, BAND = 0.05, 0.05
TIRAGE = "nouveau tirage de l'erreur de Positioning"


def _matches(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def _rate(counter: dict, key: str, time_s: dict) -> float | None:
    seconds = time_s.get(key, 0.0)
    return counter.get(key, 0) / (seconds / 60.0) if seconds else None


TRACE = {
    "Sauts de place (cible de plus de 1 m en un pas, même rôle), par joueur et par minute sans ballon":
        ("hausse", lambda m: sum(m["sauts de cible par cause"].values()) / (m["secondes"] / 60.0)),
    "Arrêts, défense replacement, par minute":
        ("hausse", lambda m: _rate(m["inv arrêts"], "défense|replacement", m["inv temps"])),
    "Arrêts, possession tenir sa place, par minute":
        ("hausse", lambda m: _rate(m["inv arrêts"], "possession|tenir sa place", m["inv temps"])),
    "Allers-retours en 2 s, défense replacement, par minute":
        ("hausse", lambda m: _rate(m["inv allers-retours"], "défense|replacement", m["inv temps"])),
    "Changements de rôle par match": ("hausse", lambda m: sum(m["rôles par cause"].values())),
}
BLOC = {"Joueurs figés par match": ("hausse", lambda m: sum(m["figés"].values()))}
SUIVI = {"Coulissement sur 5 s (toutes fenêtres, part suivie par le joueur)":
         ("baisse", lambda m: statistics.fmean(r[1] for r in m["coulissement"]["5"]) if m["coulissement"]["5"] else None)}
BANC = {"Compacité autour du ballon (m)": ("deux sens", "compacité autour du ballon (m)"),
        "Course au-dessus de 19,8 km/h, AG (m par joueur)": ("deux sens", "distance au-dessus de 19,8 km/h par joueur (m) : AG"),
        "Course au-dessus de 19,8 km/h, MOC (m par joueur)": ("deux sens", "distance au-dessus de 19,8 km/h par joueur (m) : MOC")}


def _paired(before: list, after: list) -> tuple[float, float, dict]:
    pairs = [(a, b) for a, b in zip(before, after) if a is not None and b is not None]
    s = summary([b - a for a, b in pairs])
    return statistics.fmean(a for a, _ in pairs), statistics.fmean(b for _, b in pairs), s


def main(argv: list[str]) -> None:
    bt, at, bb, ab, bs, as_, bn, an = argv
    rows = []
    for (base_path, after_path, table) in ((bt, at, TRACE), (bb, ab, BLOC), (bs, as_, SUIVI)):
        base, after = _matches(base_path), _matches(after_path)
        assert [m["match"] for m in base] == [m["match"] for m in after], "séries non appariées"
        for name, (sense, f) in table.items():
            rows.append((name, sense, *_paired([f(m) for m in base], [f(m) for m in after])))
        if table is TRACE:
            tir = [sum(m["sauts de cible par cause"].get(TIRAGE, 0) for m in s) / (sum(m["secondes"] for m in s) / 60.0)
                   for s in (base, after)]
    with open(bn, encoding="utf-8") as f:
        base_banc = json.load(f)
    with open(an, encoding="utf-8") as f:
        after_banc = json.load(f)
    assert base_banc["matchs"] == after_banc["matchs"], "bancs non appariés"
    for name, (sense, key) in BANC.items():
        rows.append((name, sense, *_paired(base_banc["par match"][key], after_banc["par match"][key])))
    tests = sorted(((p_value(s), i) for i, (_, _, _, _, s) in enumerate(rows)))
    holm, stop = {}, False
    for rank, (p, i) in enumerate(tests):
        limit = ALPHA / (len(tests) - rank)
        rejected = (not stop) and p <= limit
        stop = stop or not rejected
        holm[i] = (rank + 1, limit, rejected)
    print(f"Famille de {len(tests)} tests appariés (100 matchs), Holm à {ALPHA:g}, bande {BAND:.0%} de la base.\n")
    red = 0
    for i, (name, sense, base_v, after_v, s) in enumerate(rows):
        p = p_value(s)
        rank, limit, rejected = holm[i]
        rel = s["moyenne"] / base_v if base_v else float("nan")
        wrong = {"hausse": rel > BAND, "baisse": rel < -BAND, "deux sens": abs(rel) > BAND}[sense]
        verdict = "ROUGE" if rejected and wrong else ("alerte" if p < ALPHA and wrong else "vert")
        red += verdict == "ROUGE"
        print(f"{name}\n  base {base_v:.4g} ; état actuel {after_v:.4g} ; écart {s['moyenne']:+.4g} ± "
              f"{(s['ic95'][1] - s['ic95'][0]) / 2:.2g} ({rel:+.1%}) ; p = {p:.3g} ; rang de Holm {rank}, seuil {limit:.4f}, "
              f"{'significatif' if rejected else 'non significatif'} après Holm ; rouge si {sense} ; {verdict}")
    t_verdict = "ROUGE" if tir[1] > 1.0 else "vert"
    red += t_verdict == "ROUGE"
    print(f"Dont tirage de l'erreur de Positioning, par minute (seuil absolu 1) : base {tir[0]:.3f} ; "
          f"état actuel {tir[1]:.3f} ; {t_verdict}")
    print(f"\nRouges : {red}")


if __name__ == "__main__":
    main(sys.argv[1:])
