"""Lecture du contrôle court de la ligne 2 (`L203`) ; règles écrites au ticket avant la série.

  python l203_lire.py DOSSIER          (DOSSIER/<variante>/L203-<variante>-{trace,point,empreintes}.json, tels que `recuperer` les rend)
      --reference TRACE --avant EMPREINTES --l164c2 EMPREINTES     (relevés de la porte 3 : `d26dc1aa`, puis `6d52f4a0`)"""
import argparse
import json
import math
import os
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "src")]
from scripts.porte import PORTES, Ligne  # noqa: E402

LOWER = -0.05  # M1 : baisse d'au moins 5 points de la référence
READERS = ("reception", "lecteurs", "defense")  # les trois groupes de la DEC-325 ; `reste` : information


def spread(values: list[float]) -> tuple[float, float, float]:
    mean = statistics.fmean(values)
    half = 1.96 * statistics.stdev(values) / math.sqrt(len(values))
    return mean, mean - half, mean + half


def step(base: dict, other: dict, reference: float) -> tuple[float, float, float]:
    """Écart apparié par graine, en part de la référence, avec son intervalle à 95 %."""
    assert set(base) == set(other), "graines différentes"
    return tuple(v / reference for v in spread([other[i] - base[i] for i in sorted(base)]))


def named(change: tuple[float, float, float]) -> bool:
    return change[0] <= LOWER and change[2] < 0.0


def less_accurate(change: tuple[float, float, float]) -> bool:
    return change[1] > 0.0


def outcome(changes: dict, error: tuple[float, float, float]) -> str:
    if named(changes["reception"]) and less_accurate(error):
        return "POSITIF : point de réception désigné et moins juste, correctif à la cause"
    return "NÉGATIF OU AMBIGU : D-126 garde son porteur, pas d'extension"


def per_pass(match: dict, law: str, key: str, kinds: tuple[str, ...] = ("sol", "vol")) -> float:
    rows = [match["genres"][k] for k in kinds if k in match["genres"]]
    return sum(r[law][key] for r in rows) / sum(r["longues" if key == "avant" else "passes"] for r in rows)


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def line_two(path: str) -> dict:
    line = next(x for x in PORTES["3"] if isinstance(x, Ligne) and x.nom.startswith("2. "))
    return {m["match"]: line.extract(m) for m in load(path)["matchs"]}


def show(change: tuple[float, float, float], scale: float = 100.0, unit: str = " %") -> str:
    return "{:+.1f}{} [{:+.1f} ; {:+.1f}]".format(change[0] * scale, unit, change[1] * scale, change[2] * scale)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dossier")
    for name in ("--reference", "--avant", "--l164c2"):
        parser.add_argument(name, required=True)
    parser.add_argument("--matchs", type=int, default=100)
    parser.add_argument("--temoins", type=int, default=4)  # série `tous`
    args = parser.parse_args()

    def path(variante: str, what: str) -> str:
        return os.path.join(args.dossier, variante, f"L203-{variante}-{what}.json")

    def prints(source: str) -> dict:
        return load(source)["empreintes"]
    for variante, source, label in (("aucun", args.l164c2, "au L164c2 déjà joué"), ("tous", args.avant, "à d26dc1aa")):
        mine, known = prints(path(variante, "empreintes")), prints(source)
        same = sum(known[i] == mark for i, mark in mine.items())
        print(f"contrôle, {variante} : {same} matchs sur {len(mine)} identiques {label}")
        assert same == len(mine) == (args.matchs if variante == "aucun" else args.temoins), "sonde non neutre ou série incomplète : refusée"
    untouched = prints(path("aucun", "empreintes"))
    for variante in ("aucun", "tous", *READERS, "reste"):
        matches = load(path(variante, "point"))["matchs"]
        assert all(m["variante"] == variante for m in matches), "série rangée sous un autre nom"
        other = sum(mark != untouched[i] for i, mark in prints(path(variante, "empreintes")).items())
        print(f"contrôle, {variante} : {other} matchs sur {len(matches)} différents du moteur tel quel")
        assert variante == "aucun" or other > 0, "substitution sans effet"
    reference = statistics.fmean(line_two(args.reference).values())
    base = line_two(path("aucun", "trace"))
    print(f"ligne 2, par minute : référence {reference:.3f}, L164c2 {statistics.fmean(base.values()):.3f} "
          f"({show(step(line_two(args.reference), base, reference))}), {len(base)} matchs appariés")
    changes = {}
    for variante in (*READERS, "reste"):
        got = line_two(path(variante, "trace"))
        changes[variante] = step(base, got, reference)
        mark = "information" if variante == "reste" else "DÉSIGNÉ" if named(changes[variante]) else "non désigné"
        print(f"M1, ancienne loi pour {variante} : {statistics.fmean(got.values()):.3f}, {show(changes[variante])} de la référence : {mark}")
    print(f"M1, somme des quatre groupes : {100 * sum(c[0] for c in changes.values()):+.1f} % (effets non additifs)")
    for variante in ("aucun", "reception"):
        matches = load(path(variante, "point"))["matchs"]
        rows = [k for m in matches for k in m["genres"].values()]
        total = sum(k["passes"] for k in rows)
        print(f"M2, receveur guidé par {'la nouvelle loi' if variante == 'aucun' else chr(39).join(('l', 'ancienne loi'))} : {total} passes reçues, "
              f"{sum(m['sans_contact'] for m in matches)} sans contact du receveur, deux points différents pour "
              f"{100 * sum(k['lois_differentes'] for k in rows) / total:.0f} %")
        for key, label in (("erreur", "erreur, moyenne des pas de la passe (m)"), ("depart", "erreur au départ (m)"),
                           ("avant", "erreur avant la dernière demi-seconde (m)"), ("fin", "erreur dans la dernière demi-seconde (m)"),
                           ("chemin", "chemin du point pendant la passe (m)"), ("sauts", "sauts du point de plus de 1 m, par passe"),
                           ("bascules", "partenaires entrés ou sortis des 15 m, par passe")):
            new, old = ([per_pass(m, law, key) for m in matches] for law in ("nouvelle", "ancienne"))
            change = spread([a - b for a, b in zip(new, old)])
            print(f"  {label} : ancienne {statistics.fmean(old):.2f}, nouvelle {statistics.fmean(new):.2f}, écart "
                  "{:+.2f} [{:+.2f} ; {:+.2f}]".format(*change))
            if variante == "aucun" and key == "erreur":
                error = change
                for kind in ("sol", "vol"):
                    pairs = [(per_pass(m, "nouvelle", key, (kind,)), per_pass(m, "ancienne", key, (kind,))) for m in matches if kind in m["genres"]]
                    print(f"    {kind} : ancienne {statistics.fmean(b for _, b in pairs):.2f}, nouvelle {statistics.fmean(a for a, _ in pairs):.2f}")
    print("M2 :", "MOINS JUSTE" if less_accurate(error) else "non établi")
    print("=>", outcome(changes, error))


if __name__ == "__main__":
    main()
