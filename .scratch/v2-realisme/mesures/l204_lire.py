"""Lecture du `L204` : critères C1 à C4 du ticket, écrits avant la série (moteur corrigé contre moteur d'avant, appariés par
graine, chacun jugé sur son propre point). C5 et C6 : `scripts.porte` et les outils de la porte 3, tels quels.

  python l204_lire.py --avant POINT --apres POINT --reference TRACE --trace TRACE --trace-avant TRACE
      --deja TRACE
      (`deja` : trace du même moteur d'avant, déjà jouée à la porte 3 ; `POINT` : relevés `point204` ; `reference` : trace de `d26dc1aa` ; `trace-avant` : trace du moteur d'avant)"""
import argparse
import statistics

from l203_lire import line_two, load, per_pass, show, spread, step

FORMER_LAST_M, FORMER_MEAN_M = 0.43, 0.45  # ancienne loi, `L203`
BAND = 0.05  # bande des portes : max(5 %, 1,96 x erreur type)
LINE_TWO = 0.05  # DEC-325


def own(match: dict) -> str:
    return "nouvelle" if match["corrige"] else "ancienne"  # colonne du point que le moteur mesuré suit


def no_contact(match: dict) -> float:
    return match["sans_contact"] / (match["sans_contact"] + sum(k["passes"] for k in match["genres"].values()))


def rise(before: dict, after: dict) -> tuple[tuple[float, float, float], float, bool]:
    """Écart apparié en part de la base, demi-bande, et « hausse hors de la bande »."""
    change = step(before, after, statistics.fmean(before.values()))
    band = max(BAND, change[2] - change[0])
    return change, band, change[0] > band


def below(values: list[float], limit: float) -> tuple[tuple[float, float, float], bool]:
    bounds = spread(values)
    return bounds, bounds[2] < limit


def prints(data: dict) -> dict:
    return {m["match"]: m["empreinte"] for m in data["matchs"]}


def verdict(held: bool) -> str:
    return "TENU" if held else "MANQUÉ"


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("--avant", "--apres", "--reference", "--trace", "--trace-avant", "--deja"):
        parser.add_argument(name, required=True)
    args = parser.parse_args()
    points, traces = [load(args.avant), load(args.apres)], [load(args.trace_avant), load(args.trace)]
    before, after = ({m["match"]: m for m in d["matchs"]} for d in points)
    for name, point, trace in (("avant", points[0], traces[0]), ("corrigé", points[1], traces[1]), ("déjà joué", points[0], load(args.deja))):
        assert prints(point) == prints(trace), f"{name} : la trace et le point ne viennent pas des mêmes matchs"
        print(f"moteur {name} : {trace['moteur']}, {len(prints(trace))} matchs aux mêmes empreintes")
    assert set(before) == set(after) and len(before) == 100, "graines différentes ou série incomplète : refusée"
    assert not any(m["corrige"] for m in before.values()) and all(m["corrige"] for m in after.values()), "moteurs intervertis"
    assert not any(m["points_etrangers"] for d in (before, after) for m in d.values()), "la sonde ne lit pas le point du moteur"

    def series(key: str, kinds=("sol", "vol")) -> tuple[dict, dict]:
        return tuple({i: per_pass(m, own(m), key, kinds) for i, m in d.items()} for d in (before, after))
    for name, d in (("avant", before), ("corrigé", after)):
        passes = sum(k["passes"] for m in d.values() for k in m["genres"].values())
        print(f"{name} : {passes} passes reçues, {sum(m['sans_contact'] for m in d.values())} sans contact du receveur")
    for label, key, limit in (("C1, erreur dans la dernière demi-seconde", "fin", FORMER_LAST_M),
                              ("C1 bis, erreur moyenne des pas", "erreur", FORMER_MEAN_M)):
        old, new = series(key)
        bounds, held = below(list(new.values()), limit)
        print("{} : {:.3f} -> {:.3f} m [{:.3f} ; {:.3f}], borne haute sous {:.2f} : {}".format(
            label, statistics.fmean(old.values()), *bounds, limit, verdict(held)))
    rows = [("C2, erreur au départ (m)", *series("depart")), ("C2, erreur avant la dernière demi-seconde (m)", *series("avant")),
            ("C3, part des passes sans contact du receveur", *({i: no_contact(m) for i, m in d.items()} for d in (before, after)))]
    for label, old, new in rows:
        change, band, bad = rise(old, new)
        print(f"{label} : {statistics.fmean(old.values()):.4f} -> {statistics.fmean(new.values()):.4f}, {show(change)}, "
              f"bande {100 * band:.1f} % : {verdict(not bad)}")
    reference, traced, traced_before = (line_two(path) for path in (args.reference, args.trace, args.trace_avant))
    level = statistics.fmean(reference.values())
    change = step(reference, traced, level)
    print(f"C4, ligne 2 : référence {level:.3f}, avant {statistics.fmean(traced_before.values()):.3f} "
          f"({show(step(reference, traced_before, level))}), corrigé {statistics.fmean(traced.values()):.3f} ({show(change)}) : "
          f"{verdict(change[0] <= LINE_TWO)}")
    print(f"    contre le moteur d'avant : {show(step(traced_before, traced, level))} de la référence")
    print("sans seuil, avant -> corrigé :")
    for label, key in (("chemin du point pendant la passe (m)", "chemin"), ("sauts de plus de 1 m, par passe", "sauts"),
                       ("partenaires entrés ou sortis des 15 m, par passe", "bascules")):
        old, new = series(key)
        print(f"  {label} : {statistics.fmean(old.values()):.3f} -> {statistics.fmean(new.values()):.3f}")
    for kind, label in (("sol", "au sol"), ("vol", "en l'air au départ")):
        old, new = ([per_pass(m, own(m), "erreur", (kind,)) for m in d.values() if kind in m["genres"]] for d in (before, after))
        print(f"  erreur moyenne, passes {label} (m) : {statistics.fmean(old):.3f} -> {statistics.fmean(new):.3f}")
    for name, d in (("avant", before), ("corrigé", after)):
        parts = ["{} {:.3f} / {:.3f}".format(label, *(statistics.fmean(per_pass(m, law, key) for m in d.values()) for law in ("ancienne", "nouvelle")))
                 for label, key in (("moyenne", "erreur"), ("départ", "depart"), ("fin", "fin"))]
        print(f"  même jeu ({name}), point d'avant / corrigé (m) : {', '.join(parts)}")
        passes, steps = (sum(k[key] for m in d.values() for k in m["genres"].values()) for key in ("passes", "pas"))
        aimed = passes + sum(m["sans_contact"] for m in d.values())
        print(f"  {name} : vitesse du receveur au contact {sum(m['vitesse'] for m in d.values()) / passes:.2f} m/s, "
              f"{0.1 * steps / passes:.3f} s jusqu'au contact, contrôles ratés pour 100 passes visées "
              f"{100 * sum(m['rates'] for m in d.values()) / aimed:.2f}")
        print(f"  {name} : passe jouée avant le receveur, part des {aimed} passes : " + ", ".join(
            f"{who} {100 * sum(m['suites'][who] for m in d.values()) / aimed:.2f} %" for who in ("adversaire", "partenaire", "personne")))


if __name__ == "__main__":
    main()
