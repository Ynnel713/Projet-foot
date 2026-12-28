"""Série avant/après du L100e : les critères d'arrêt 1 à 5 du contrat, lus sur les relevés de `l100e_sonde.py` (mêmes graines, ancien et
nouveau moteur). Intervalles à 95 % par tirage des matchs, écarts appariés par graine. Chaque ligne à verdict applique le « Manqué si » du
ticket ; rien n'est réglé ici.
- 1a : plongeons gagnés moins chance moyenne q, lue juste avant ; tous les plongeons, dans un sens ou dans l'autre.
- 1b : plongeons de classe D prévus à la décision ; contacts prévus à 0,5 s suivis d'un plongeon dans les 0,7 s (même marge qu'au diagnostic).
- 1c : passages du gardien choisis et joués, plongeon raté : entrée prévue moins buts dans les 3 s ; verdict à partir de 30 cas.
- 2a, 2b : possessions avec au moins un choix JOUÉ au contact. 2c : la conduite jouée passe le gardien alors que l'ancienne loi, avec les
  tirages mêmes du moteur, n'allait pas au contact.
- 2d : possessions où le porteur décide seul face au gardien à 10 m du but ou moins (une fois, à la première décision relevée) : part avec un but
  de son équipe dans les 4 s (`l100e_sonde.scores`), après moins avant ; baisse établie : manqué. Verdict à partir de 30 cas par moteur.
- 3 : part des choix au contact, mêmes décisions rejouées avec une seule note changée (loi 2, nouveau moteur).
- 4 : possessions où un choix joué au contact est suivi d'un choix sans contact, puis d'un autre au contact (« suites » : tous ses choix, même loin du gardien).
- Validité : ancien moteur, aucun écart avec la loi mesurée ; nouveau, 1 % de meilleures directions différentes au plus. Sinon, série non lue.
- 5 : après un plongeon raté, l'équipe du porteur tire ou marque avant de perdre le ballon (`outcome`).

  python l100e_apres.py AVANT.json APRES.json
"""
import json
import math
import random
import sys

OLD = "e4d0bf4948f0d48e"  # moteur d'avant
CEILING, MISSED, DRAWS = 2 * 0.139, "raté", 4000
NEAR = 10.0  # 2d


def boot(rows: list, value) -> tuple[float, float, float]:
    rng = random.Random(1)
    n = len(rows)
    found = sorted(v for v in (value([rows[rng.randrange(n)] for _ in range(n)]) for _ in range(DRAWS)) if not math.isnan(v))
    return (value(rows), found[int(0.025 * len(found))], found[int(0.975 * len(found)) - 1]) if found else (math.nan,) * 3


def ratio(top, bottom=lambda r: 1.0):
    """Somme de `top` sur somme de `bottom`, sur un tirage de matchs."""
    def value(rows):
        down = sum(bottom(r) for r in rows)
        return sum(top(r) for r in rows) / down if down else math.nan
    return value


def groups(row: dict) -> list[list[dict]]:
    """Décisions relevées, par possession, dans l'ordre."""
    out: dict = {}
    for c in row["décisions"]:
        out.setdefault(c["possession"], []).append(c)
    return list(out.values())


def hit(c: dict) -> bool:
    return c["contact joué"] is not None


def contacts(row: dict) -> int:
    return sum(any(hit(c) for c in g) for g in groups(row))


def alone(row: dict) -> list[dict]:
    """Par possession, la première décision relevée seul face au gardien à 10 m ou moins."""
    firsts = (next((c for c in g if c["s"] is not None and c["face"] and c["but_m"] <= NEAR), None) for g in groups(row))
    return [c for c in firsts if c is not None]


def close(row: dict) -> int:
    return sum(any(hit(c) and c["face"] and c["but_m"] <= NEAR for c in g) for g in groups(row))


def beating(row: dict) -> int:
    return sum(any(c["passe"] and not c["loi 0 au contact"] for c in g) for g in groups(row))


def hesitates(row: dict) -> int:
    """Au contact, puis non, puis au contact de nouveau, dans la même possession ; tous ses choix comptent, loin du gardien compris."""
    def back(flags):
        stage = 0
        for f in flags:
            stage += f == (stage % 2 == 0)
        return stage >= 3
    return sum(back(t) for t in row["suites"])


def soon(row: dict) -> tuple[int, int]:
    near = [c for c in row["décisions"] if hit(c) and c["contact joué"] <= 0.5]
    return sum(c["s"] is not None and any(d[3] == c["joueur"] and -1e-6 <= d[0] - c["s"] <= 0.7 for d in row["plongeons"]) for c in near), len(near)


def foreseen(row: dict) -> tuple[int, int]:
    dives = [d for d in row["plongeons"] if d[7] == "D"]
    return sum(any(c["joueur"] == d[3] and c["s"] is not None and abs(c["s"] - d[8]) < 0.15 and hit(c) for c in row["décisions"]) for d in dives), len(dives)


def through(row: dict) -> list[tuple[float, bool]]:
    """Plongeons ratés contre une conduite choisie pour passer le gardien : (entrée dans le but prévue, but de son équipe dans les 3 s)."""
    out = []
    for d in row["plongeons"]:
        mine = [c for c in row["décisions"] if c["joueur"] == d[3] and c["s"] is not None and 0.0 <= d[0] - c["s"] <= 1.0]
        if d[1] == MISSED and mine and mine[-1]["passe"] and mine[-1]["passé"]:
            out.append((mine[-1]["passé"], d[4]))
    return out


def missed(row: dict, *kinds: str) -> list:
    return [d for d in row["plongeons"] if d[1] == MISSED and (not kinds or d[7] in kinds)]


def main(before_path: str, after_path: str) -> None:
    before, after = (json.load(open(p, encoding="utf-8")) for p in (before_path, after_path))
    seeds = [r["graine"] for r in before]
    assert seeds == [r["graine"] for r in after] and len({r["moteur"] for r in before}) == len({r["moteur"] for r in after}) == 1
    assert before[0]["moteur"] != after[0]["moteur"]
    pairs, failed, sound = list(zip(before, after)), [], True
    print(f"{len(seeds)} matchs par moteur, graines {seeds[0]} à {seeds[-1]} ; avant {before[0]['moteur']}, après {after[0]['moteur']}")

    def line(label, got, verdict=None, number=None):
        judged = "" if verdict is None else f"  => {number} {'MANQUÉ' if verdict else 'TENU'}"
        if verdict:
            failed.append(number)
        print(f"  {label:<108}{got[0]:8.3f} [{got[1]:.3f} ; {got[2]:.3f}]{judged}")
        return got

    def both(label, top, bottom=lambda r: 1.0, missed_if=None, number=None):
        value = ratio(top, bottom)
        line(f"{label}, avant", boot(before, value))
        line(f"{label}, après", boot(after, value))
        got = boot(pairs, lambda ps: value([b for _, b in ps]) - value([a for a, _ in ps]))
        return line(f"{label}, écart", got, None if missed_if is None else missed_if(got), number)

    print("VALIDITÉ (sonde)")
    for name, rows in (("avant", before), ("après", after)):
        total, again = sum(len(r["décisions"]) for r in rows), sum(c["rejoué"] for r in rows for c in r["décisions"])
        gaps, values, other = (sum(r["écarts"][k] for r in rows) for k in (0, 1, 2))
        twice = [r for r in rows if "sans sonde" in r]
        same = sum(r["sans sonde"] == r["empreinte"] for r in twice)
        good = again == total and (gaps == 0 if rows[0]["moteur"][:16] == OLD else other <= 0.01 * 2 * total) and same == len(twice) > 0
        sound = sound and good
        print(f"  {name} : choix refaits {again} sur {total} ; loi mesurée contre moteur, valeurs différentes {gaps} sur {values}, "
              f"meilleures directions différentes {other} sur {2 * total} ; "
              f"matchs identiques sans la sonde {same} sur {len(twice)}  => {'BON' if good else 'SONDE REFUSÉE'}")
    every = lambda r: r["plongeons"]  # noqa: E731
    known = lambda r: [d for d in r["plongeons"] if d[11] is not None]  # noqa: E731
    print("1. LE PLONGEON PRÉVU EST CELUI QUI EST JOUÉ (nouveau moteur)")
    line("1a plongeons gagnés moins chance q", got := boot(after, ratio(lambda r: sum((d[1] != MISSED) - d[11] for d in known(r)), lambda r: len(known(r)))),
         abs(got[0]) > 0.05, "1a")
    one = line("1b plongeons de classe D prévus à la décision", boot(after, ratio(lambda r: foreseen(r)[0], lambda r: foreseen(r)[1])))
    two = line("1b contacts prévus à 0,5 s, suivis d'un plongeon", boot(after, ratio(lambda r: soon(r)[0], lambda r: soon(r)[1])))
    print(f"  comptes : {sum(foreseen(r)[0] for r in after)} sur {sum(foreseen(r)[1] for r in after)} ; {sum(soon(r)[0] for r in after)} sur {sum(soon(r)[1] for r in after)}"
          f"  => 1b {'MANQUÉ' if not (one[0] >= 0.5 and two[0] >= 0.5) else 'TENU'}")
    if not (one[0] >= 0.5 and two[0] >= 0.5):
        failed.append("1b")
    size = sum(len(through(r)) for r in after)
    got = boot(after, ratio(lambda r: sum(p - g for p, g in through(r)), lambda r: len(through(r))))
    line("1c entrée dans le but prévue moins buts en 3 s" + (" (sous 30 cas : rapporté)" if size < 30 else ""), got, None if size < 30 else got[1] > 0.10, "1c")
    print(f"  cas : {size}")
    print("2. IL Y VA MOINS SOUVENT, ET PARFOIS POUR LE PASSER")
    both("2a possessions avec un choix au contact, par match", contacts, missed_if=lambda g: not g[2] < 0.0, number="2a")
    line("2b les mêmes, pour un tir seul face au gardien, après", got := boot(after, ratio(contacts, lambda r: r["tirs seul face au gardien"])), got[1] > CEILING, "2b")
    line("2c éliminations choisies, par match, après", got := boot(after, ratio(beating)), not got[1] > 0.05, "2c")
    sizes = [sum(len(alone(r)) for r in rows) for rows in (before, after)]
    print(f"  2d, possessions seul face au gardien à {NEAR:.0f} m ou moins : {sizes[0]} avant, {sizes[1]} après" + (" (sous 30 : rapporté)" if min(sizes) < 30 else ""))
    both("2d part avec un but de son équipe dans les 4 s", lambda r: sum(c["but en 4 s"] for c in alone(r)), lambda r: len(alone(r)),
         None if min(sizes) < 30 else lambda g: g[2] < 0.0, "2d")
    count = lambda r: len(alone(r))  # noqa: E731
    both("    ces possessions, par match (rapporté)", count)
    both("    buts issus d'elles, par match (rapporté)", lambda r: sum(c["but en 4 s"] for c in alone(r)))
    both("    distance au but à cette décision, m (rapporté)", lambda r: sum(c["but_m"] for c in alone(r)), count)
    both("    gardien à cette distance de sa ligne, m (rapporté)", lambda r: sum(min(c["gardien"][0], 105.0 - c["gardien"][0]) for c in alone(r)), count)
    both("    choix joué au contact, seul et à 10 m ou moins, possessions par match (rapporté)", close)
    print("3. LES NOTES SE VOIENT (nouveau moteur, mêmes décisions, une note changée)")
    count = lambda r: len(r["décisions"])  # noqa: E731
    share = lambda k: ratio(lambda r: sum(c["contact"][k] for c in r["décisions"]), count)  # noqa: E731
    change = lambda hi, lo: ratio(lambda r: sum(c["contact"][hi] - c["contact"][lo] for c in r["décisions"]), count)  # noqa: E731
    for k, name in enumerate(("One on Ones 60", "One on Ones 85", "Dribbling 60", "Dribbling 85"), 3):
        line(f"part des choix au contact, {name}", boot(after, share(k)))
    a, b = (line("Dribbling 85 moins 60", boot(after, change(6, 5))), line("One on Ones 85 moins 60", boot(after, change(4, 3))))
    print(f"  => 3 {'TENU' if a[1] > 0.0 > b[2] else 'MANQUÉ'}")
    if not a[1] > 0.0 > b[2]:
        failed.append("3")
    print("4 et 5. PAS D'HÉSITATION, ET UN PLONGEON RATÉ PROFITE")
    both("4 possessions « y va, renonce, y retourne », par match", hesitates, missed_if=lambda g: g[1] > 0.0, number="4")
    both("5 plongeon raté, son équipe tire ou marque avant de perdre le ballon", lambda r: sum(d[12] for d in missed(r)), lambda r: len(missed(r)),
         lambda g: g[2] < 0.0, "5")
    both("    classe D seule (rapporté)", lambda r: sum(d[12] for d in missed(r, "D")), lambda r: len(missed(r, "D")))
    print("6. GARDE DES ISSUES, ET TÉMOINS")
    whole = sum(len(every(r)) for r in after)
    for kind in sorted({d[1] for r in after for d in every(r)}):
        got = boot(after, ratio(lambda r, kind=kind: sum(d[1] == kind for d in every(r)), lambda r: len(every(r))))
        line(f"issue « {kind} », part des {whole} plongeons ; arrêt au-dessus de 0,80", got, got[0] > 0.8, f"6 ({kind})")
    both("plongeons par match", lambda r: len(every(r)))
    for kind in ("A", "B", "D", "2"):
        both(f"plongeons de classe {kind}, par match (rapporté)", lambda r, kind=kind: sum(d[7] == kind for d in every(r)))
    both("tirs seul face au gardien, par match", lambda r: r["tirs seul face au gardien"])
    both("buts balle au pied, par match", lambda r: r["buts au pied"])
    both("tirs, par match", lambda r: r["tirs"])
    both("buts, par match ; arrêt et diagnostic si entièrement au-dessus de + 1,0", lambda r: r["buts"], missed_if=lambda g: g[1] > 1.0, number="6 (buts)")
    if not sound:
        print("RÉSULTAT : SÉRIE NON LUE, SONDE REFUSÉE")
    else:
        print("RÉSULTAT (hors batterie, effet écran et gardes) :", "aucun critère manqué" if not failed else "MANQUÉS : " + ", ".join(failed))


if __name__ == "__main__":
    main(*sys.argv[1:3])
