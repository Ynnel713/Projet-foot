"""Séries longues du banc V2 (ticket v2-realisme/01e) : N matchs répartis sur plusieurs processus, une graine par
match (celle de `scripts/measure_v2.run`), agrégés dans l'ordre des matchs : le résultat ne dépend pas du nombre de
processus. Pour chaque indicateur : valeur agrégée (celle de `measure_v2`), puis moyenne par match, écart-type et
intervalle de confiance à 95 % de cette moyenne. Comparaison appariée de deux séries (mêmes matchs, deux versions ou
deux profils) : écart moyen par match et son intervalle de confiance ; lecture assainie (ticket v2-realisme/L115a) :
doublons comptés une fois, écarts sur moins de `MIN_PAIRS` matchs non testés, « écart significatif » réservé aux écarts
qui résistent au contrôle des fausses découvertes (Benjamini-Hochberg), bilan en fin de sortie.

Usage :
  uv run python -m scripts.bench_series 500 --processus 6 --json serie.json [--profil "Work Rate"] [--pas 0.1]
  uv run python -m scripts.bench_series --comparer avant.json apres.json
  uv run python -m scripts.bench_series 50 --neutraliser 11h --json avant.json   (essai A/B, ticket v2-realisme/11q)

La durée machine est estimée et affichée avant le lancement (`SECONDS_PER_MATCH`, mesuré au ticket 01d).
Intervalle de confiance : approximation normale (1,96 écart-type de la moyenne), valable pour les séries longues
(500 matchs et plus) ; indicatif sous une trentaine de matchs. Pour une part, l'intervalle porte sur la moyenne des
parts match par match, qui peut différer de la valeur agrégée (sommes) : la sortie le signale.
Mémoire : le collecteur fusionné garde toutes les valeurs brutes, comme `measure_v2` ; mesurer le pic sur 100 matchs
avant une série de 2 000 (environ 8 à 12 Go estimés par l'expert au ticket 01e)."""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import time
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from scripts.graines_validation import check_series
from scripts.measure_v2 import HIGH, LOW, TICK_S, report, run
from scripts.v2_indicators import Collector

Z_95 = 1.96
# Parts tirées des compteurs (`measure_v2.report`) : absentes d'un match quand le compteur y est nul, elles y valent 0
# (point A2 de l'expert, ticket 01e). Les autres indicateurs absents d'un match (poste absent de la formation) sont
# écartés de ses valeurs.
ZERO_WHEN_ABSENT = ("choix ", "tirs, origine : ", "réceptions contrôlées, origine : ", "réceptions contrôlées, tranche : ", "réceptions contrôlées du gardien, tranche : ", "tirs par tranche d'xG : ", "part du temps en ", "récupération ", "appels du banc, rôle au départ : ", "tirs, rôle du tireur : ")
SECONDS_PER_MATCH = 168.0  # un match court (28,8 min jouées), un processus, GitHub (154 s mesurées à 26,4 min, série `fc1`)
# Accélération en parallèle, mesurée au ticket 01e : 100 matchs sur 7 processus en 48,5 min, soit 2,6 fois plus vite
# qu'un seul processus, sur 8 fils logiques (4 cœurs physiques supposés). Modèle : 0,65 par cœur physique occupé.
# ponytail: modèle calé sur une seule machine ; à recaler si l'estimation s'écarte de plus de 30 % de la durée réelle
PARALLEL_EFFICIENCY = 0.65


def summary(values: Sequence[float]) -> dict[str, float]:
    """Moyenne, écart-type (échantillon) et intervalle de confiance à 95 % de la moyenne."""
    n = len(values)
    mean = statistics.fmean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    half = Z_95 * sd / math.sqrt(n)
    return {"n": n, "moyenne": mean, "écart-type": sd, "ic95": (mean - half, mean + half)}


def _neutral_11h() -> Callable[[], None]:
    """Ticket 11h neutralisé : facteur de tentative de tacle à 1,0 (aucun tirage consommé, séries appariées)."""
    from v2engine import match
    real = match.tackle_attempt_factor
    match.tackle_attempt_factor = lambda tackler, holder, urgent, in_own_box=False: 1.0

    def restore() -> None:
        match.tackle_attempt_factor = real
    return restore


def _neutral_11p() -> Callable[[], None]:
    """Ticket 11p neutralisé : le plus proche à portée tente le tacle, quel que soit son angle (règle d'avant)."""
    from v2engine import match
    real = match.best_placed_tackler
    match.best_placed_tackler = lambda holder, players, radius_m: real(holder, players, radius_m, math.inf)

    def restore() -> None:
        match.best_placed_tackler = real
    return restore


def _neutral_21c1() -> Callable[[], None]:
    """Ticket 21c1 neutralisé : la charge du duel d'épaule ignore la prudence de surface (même tirage, séries appariées)."""
    from v2engine import duel
    real = duel.shoulder_foul_probability
    duel.shoulder_foul_probability = lambda charger, in_own_box=False: real(charger)

    def restore() -> None:
        duel.shoulder_foul_probability = real
    return restore


def _neutral_inside_winger() -> Callable[[], None]:
    """Lot v2-realisme/L07b : rôle « ailier intérieur » remplacé par « ailier de couloir » (rôle par défaut des ailiers),
    pour mesurer ce que le rôle apporte aux équipes qui l'alignent."""
    from v2engine import match
    real = match.team_roles_from_styles

    def without(formation, players):
        return {n: ("ailier de couloir" if r == "ailier intérieur" else r) for n, r in real(formation, players).items()}
    match.team_roles_from_styles = without

    def restore() -> None:
        match.team_roles_from_styles = real
    return restore


# Neutralisations pour les essais A/B (ticket v2-realisme/11q) : ticket -> remplacement d'une fonction du moteur, appliqué
# dans le processus du match avant l'instrumentation du banc, puis retiré. Chaque entrée renvoie sa restauration.
NEUTRALISATIONS: dict[str, Callable[[], Callable[[], None]]] = {"11h": _neutral_11h, "11p": _neutral_11p,
                                                                 "21c1": _neutral_21c1, "L07b": _neutral_inside_winger}


def parse_neutralised(text: str | None) -> tuple[str, ...]:
    """« 11h,11p » -> ("11h", "11p") ; un ticket inconnu est refusé (ValueError, avec la liste des tickets connus)."""
    names = tuple(dict.fromkeys(n.strip() for n in (text or "").split(",") if n.strip()))
    unknown = [n for n in names if n not in NEUTRALISATIONS]
    if unknown:
        raise ValueError(f"neutralisation inconnue : {', '.join(unknown)} (connues : {', '.join(sorted(NEUTRALISATIONS))})")
    return names


@contextmanager
def neutralised(names: Sequence[str]) -> Iterator[None]:
    """Applique les neutralisations le temps d'un match, puis rétablit le moteur (même en cas d'erreur)."""
    restores = [NEUTRALISATIONS[name]() for name in names]
    try:
        yield
    finally:
        for restore in reversed(restores):
            restore()


def _one_match(args: tuple) -> dict:
    """Un match (indice `i`, donc sa graine) dans un processus : ses compteurs bruts et ses indicateurs. `levels` :
    notes haute et basse du profil testé (`measure_v2 --niveaux`, lot v2-realisme/L42a)."""
    i, profile, duration, tick_s, plans, validation, neutral, levels = args
    with neutralised(neutral):
        c = run(1, profile, duration_minutes=duration, tick_s=tick_s, plans=plans, start=i, validation=validation,
                levels=levels)
    return {
        "match": i,
        "count": dict(c.count),
        "stats": {name: s.values for name, s in c.stats.items()},
        "km": dict(c.km),
        "peak": dict(c.peak),  # maxima (08b, 07g) : fusionnés par le maximum (ticket v2-realisme/07g)
        # tickets v2-realisme/19d et 19f : rendement par tranche de temps joué, hauteur du bloc comprise
        "tranches": (dict(c.minutes.run), dict(c.minutes.events), dict(c.minutes.info)),
        "secondes": c.seconds_per_match,
        "indicateurs": _numeric(report(c)),
    }


def _numeric(indicators: dict) -> dict[str, float]:
    """Indicateurs numériques d'un rapport ; les dictionnaires (km par poste) sont dépliés en « clé : poste »."""
    out = {}
    for key, value in indicators.items():
        if isinstance(value, dict):
            out.update({f"{key} : {sub}": v for sub, v in value.items() if isinstance(v, (int, float))})
        elif isinstance(value, (int, float)) and key != "matchs":
            out[key] = value
    return out


def _per_match(results: list[dict]) -> dict[str, list[float | None]]:
    """Valeurs par match de chaque indicateur, sur l'union des clés de tous les matchs (ordre trié, stable)."""
    keys = sorted({k for r in results for k in r["indicateurs"]})

    def default(key: str) -> float | None:
        # sommes divisées par le nombre de matchs (« …, par match », tickets 06b et 06c) : nulles quand rien n'est compté
        return 0.0 if key.startswith(ZERO_WHEN_ABSENT) or key.endswith(", par match") else None

    return {k: [r["indicateurs"].get(k, default(k)) for r in results] for k in keys}


def _merge_into(merged: Collector, r: dict) -> None:
    """Ajoute un match au collecteur fusionné, équivalent à un seul `run` sur tous les matchs : compteurs sommés,
    valeurs mises bout à bout, dans l'ordre des matchs (le découpage par zone, score et minute n'est pas repris)."""
    merged.matches += 1
    merged.count.update(r["count"])
    for name, values in r["stats"].items():
        merged.stats[name].values.extend(values)
    for poste, values in r["km"].items():
        merged.km[poste].extend(values)
    merged.minutes.merge(*r.get("tranches", ({}, {}, {})))  # tickets v2-realisme/19d et 19f
    for name, value in r.get("peak", {}).items():  # maxima sur tous les matchs (ticket v2-realisme/07g)
        merged.peak[name] = max(merged.peak[name], value)


def run_series(n_matches: int, processes: int = 1, profile: str | None = None, duration: float = 28.8,
               tick_s: float = TICK_S, plans: bool = True, start: int = 0, validation: bool = False,
               neutral: Sequence[str] = (), levels: tuple[int, int] = (HIGH, LOW)) -> dict:
    check_series(start, n_matches, bool(profile), validation)  # avant tout lancement (ticket v2-realisme/18b)
    neutral = parse_neutralised(",".join(neutral))  # ticket inconnu refusé avant tout lancement (11q)
    jobs = [(i, profile, duration, tick_s, plans, validation, neutral, tuple(levels))
            for i in range(start, start + n_matches)]
    merged, results = Collector(), []
    merged.minutes_per_match = duration
    # fusion au fil de l'eau, dans l'ordre des matchs : les valeurs brutes d'un match ne sont gardées qu'une fois, dans
    # le collecteur fusionné (point A3 de l'expert, ticket 01e)
    pool = ProcessPoolExecutor(max_workers=processes) if processes > 1 else None
    try:
        stream = pool.map(_one_match, jobs) if pool else map(_one_match, jobs)
        for r in stream:
            _merge_into(merged, r)
            results.append({"match": r["match"], "indicateurs": r["indicateurs"], "secondes": r["secondes"]})
    finally:
        if pool:
            pool.shutdown()
    per_match = _per_match(results)
    per_match.pop("temps de calcul par match (s)", None)
    parameters = {"durée (min)": duration, "profil": profile, "pas (s)": tick_s, "plans": plans}
    if profile and tuple(levels) != (HIGH, LOW):
        parameters["niveaux"] = list(levels)  # lot v2-realisme/L42a
    if neutral:
        parameters["neutralisés"] = list(neutral)  # ticket v2-realisme/11q
    return {
        "paramètres": parameters,
        "matchs": [r["match"] for r in results],
        "agrégé": {k: v for k, v in report(merged).items() if k != "temps de calcul par match (s)"},
        "par match": per_match,
        "secondes par match": statistics.fmean(r["secondes"] for r in results),
    }


def confidence(series: dict) -> dict[str, dict]:
    """Intervalle de confiance de la moyenne par match de chaque indicateur (valeurs absentes ignorées)."""
    out = {}
    for key, values in series["par match"].items():
        present = [v for v in values if v is not None]
        if present:
            out[key] = summary(present)
    return out


def compare(before: dict, after: dict) -> dict[str, dict]:
    """Écart apparié après − avant, match par match (mêmes matchs exigés)."""
    if before["matchs"] != after["matchs"]:
        raise ValueError("séries non appariées : les deux séries doivent porter sur les mêmes matchs")
    if before.get("paramètres") != after.get("paramètres"):  # deux profils, par exemple : voulu, mais à savoir
        print(f"attention, paramètres différents : {before.get('paramètres')} contre {after.get('paramètres')}",
              file=sys.stderr)
    out = {}
    for key in before["par match"].keys() & after["par match"].keys():
        pairs = [(a, b) for a, b in zip(before["par match"][key], after["par match"][key]) if a is not None and b is not None]
        if pairs:
            out[key] = summary([b - a for a, b in pairs])
    return out


MIN_PAIRS = 10  # constante d'outil (ticket v2-realisme/L115a) : en deçà, un écart n'est pas testé
FALSE_DISCOVERY_RATE = 0.05  # Benjamini-Hochberg (ticket v2-realisme/L115a)
SIGNIFICATIF, BRUT, NON_SIGNIFICATIF, NON_TESTE, DOUBLON = (
    "significatif", "significatif brut", "non significatif", "non testé", "doublon")


def p_value(s: dict) -> float:
    """Probabilité bilatérale d'un écart moyen nul, approximation normale (la même que l'intervalle de `summary`)."""
    if s["écart-type"] == 0.0:
        return 1.0 if s["moyenne"] == 0.0 else 0.0
    z = s["moyenne"] / (s["écart-type"] / math.sqrt(s["n"]))
    return math.erfc(abs(z) / math.sqrt(2.0))


def screen(diffs: dict[str, dict], before: dict, after: dict, min_pairs: int = MIN_PAIRS,
           rate: float = FALSE_DISCOVERY_RATE, declared: Sequence[str] = ()) -> dict[str, dict]:
    """Lecture des écarts de `compare` (ticket v2-realisme/L115a) : statut de chaque indicateur.
    - doublon : mêmes valeurs par match, avant et après, qu'un indicateur précédent (ordre alphabétique), compté une fois ;
    - non testé : moins de `min_pairs` matchs appariés ;
    - déclaré (nom commençant par l'un des préfixes `declared` : critères écrits avant la série, tronc commun d'une
      porte) : testé seul, à 95 %, hors du contrôle des fausses découvertes (sinon une hausse réelle, comme la charge
      du `L113`, première version, serait noyée parmi 3 600 indicateurs) ;
    - autres : significatif s'il résiste au contrôle des fausses découvertes (Benjamini-Hochberg au taux `rate`) ;
      significatif brut si l'intervalle à 95 % exclut 0 sans y résister ; sinon non significatif."""
    out: dict[str, dict] = {}
    seen: dict[tuple, str] = {}
    tested: list[tuple[float, str]] = []
    for key in sorted(diffs):
        signature = (tuple(before["par match"][key]), tuple(after["par match"][key]))
        is_declared = key.startswith(tuple(declared)) if declared else False
        if signature in seen and not is_declared:
            out[key] = {"statut": DOUBLON, "doublon de": seen[signature], "p": None}
            continue
        seen.setdefault(signature, key)
        if diffs[key]["n"] < min_pairs:
            out[key] = {"statut": NON_TESTE, "p": None, "déclaré": is_declared}
            continue
        p = p_value(diffs[key])
        out[key] = {"statut": NON_SIGNIFICATIF, "p": p, "déclaré": is_declared}
        if is_declared:
            low, high = diffs[key]["ic95"]
            if not low <= 0.0 <= high:
                out[key]["statut"] = SIGNIFICATIF
            continue
        tested.append((p, key))
    tested.sort()
    m = len(tested)
    cutoff = max((rank for rank, (p, _) in enumerate(tested, start=1) if p <= rank / m * rate), default=0)
    for rank, (p, key) in enumerate(tested, start=1):
        low, high = diffs[key]["ic95"]
        if rank <= cutoff:
            out[key]["statut"] = SIGNIFICATIF
        elif not low <= 0.0 <= high:
            out[key]["statut"] = BRUT
    return out


_FLAGS = {SIGNIFICATIF: "  <- écart significatif", BRUT: "  (significatif brut, pas après contrôle des fausses découvertes)",
          NON_SIGNIFICATIF: "", NON_TESTE: f"  (non testé : moins de {MIN_PAIRS} matchs)"}


def speedup(processes: int) -> float:
    """Accélération attendue avec `processes` processus (1 pour un seul) : cœurs physiques supposés = fils / 2."""
    if processes <= 1:
        return 1.0
    return max(1.0, min(processes, max(1, (os.cpu_count() or 2) // 2)) * PARALLEL_EFFICIENCY)


def estimate_seconds(n_matches: int, processes: int, duration: float = 28.8) -> float:
    return n_matches * SECONDS_PER_MATCH * duration / 28.8 / speedup(processes)


def _fmt(s: dict) -> str:
    low, high = s["ic95"]
    return f"{s['moyenne']:.4g} ± {(high - low) / 2:.2g} [{low:.4g} ; {high:.4g}] (é.-t. {s['écart-type']:.3g}, n = {s['n']})"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matches", nargs="?", type=int, default=500)
    parser.add_argument("--processus", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--profil", default=None)
    parser.add_argument("--niveaux", nargs=2, type=int, default=[HIGH, LOW], metavar=("HAUT", "BAS"),
                        help="notes haute et basse du profil (lot v2-realisme/L42a)")
    parser.add_argument("--pas", type=float, default=TICK_S)
    parser.add_argument("--sans-plan", action="store_true")
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--validation", action="store_true", help="graines réservées (ticket v2-realisme/18b)")
    parser.add_argument("--json", default=None)
    parser.add_argument("--comparer", nargs=2, metavar=("AVANT", "APRES"))
    parser.add_argument("--criteres", default=None, metavar="PREFIXES",
                        help="avec --comparer : préfixes d'indicateurs déclarés avant la série, séparés par « ; » "
                             "(testés seuls, à 95 %%, hors contrôle des fausses découvertes ; ticket v2-realisme/L115a)")
    parser.add_argument("--neutraliser", default=None, metavar="TICKETS",
                        help=f"essai A/B (ticket v2-realisme/11q) : tickets séparés par des virgules, parmi "
                             f"{', '.join(sorted(NEUTRALISATIONS))}")
    args = parser.parse_args(argv)
    try:
        neutral = parse_neutralised(args.neutraliser)
    except ValueError as error:
        parser.error(str(error))
    if args.comparer:
        before, after = (json.load(open(p, encoding="utf-8")) for p in args.comparer)
        diffs = compare(before, after)
        declared = [p.strip() for p in (args.criteres or "").split(";") if p.strip()]
        status = screen(diffs, before, after, declared=declared)
        for key, s in sorted(diffs.items()):
            st = status[key]
            flag = f"  (doublon de « {st['doublon de']} »)" if st["statut"] == DOUBLON else _FLAGS[st["statut"]]
            if st.get("déclaré"):
                flag += "  [critère déclaré]"
            print(f"{key} : écart {_fmt(s)}{flag}")
        counts = {name: sum(1 for st in status.values() if st["statut"] == name)
                  for name in (DOUBLON, NON_TESTE, SIGNIFICATIF, BRUT)}
        n_declared = sum(1 for st in status.values() if st.get("déclaré") and st["statut"] != NON_TESTE)
        declared_hits = sum(1 for st in status.values() if st.get("déclaré") and st["statut"] == SIGNIFICATIF)
        n_tested = len(status) - counts[DOUBLON] - counts[NON_TESTE]
        print(f"bilan : {len(status)} indicateurs, {counts[DOUBLON]} doublons, {counts[NON_TESTE]} non testés "
              f"(moins de {MIN_PAIRS} matchs), {n_tested} testés dont {n_declared} critères déclarés "
              f"(testés seuls, à 95 % : {declared_hits} significatifs) ; autres : significatifs bruts "
              f"{counts[SIGNIFICATIF] - declared_hits + counts[BRUT]}, après contrôle des fausses découvertes "
              f"(Benjamini-Hochberg, {FALSE_DISCOVERY_RATE:.0%}) {counts[SIGNIFICATIF] - declared_hits}")
        return
    eta = estimate_seconds(args.matches, args.processus)
    print(f"{args.matches} matchs sur {args.processus} processus : durée machine estimée {eta / 60:.0f} min", flush=True)
    if neutral:
        print(f"tickets neutralisés : {', '.join(neutral)}", flush=True)
    started = time.perf_counter()
    series = run_series(args.matches, args.processus, args.profil, tick_s=args.pas, plans=not args.sans_plan,
                        start=args.debut, validation=args.validation, neutral=neutral, levels=tuple(args.niveaux))
    ci = confidence(series)
    for key, value in _numeric(series["agrégé"]).items():
        if key not in ci:
            print(f"{key} : {value}")
            continue
        low, high = ci[key]["ic95"]
        # point A1 de l'expert : pour une part, la valeur agrégée (sommes) et la moyenne par match diffèrent
        flag = "" if low <= value <= high else "  (valeur agrégée hors de l'IC de la moyenne par match)"
        print(f"{key} : {value:.4g} | par match : {_fmt(ci[key])}{flag}")
    print(f"durée machine réelle : {(time.perf_counter() - started) / 60:.1f} min", file=sys.stderr)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(series, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
