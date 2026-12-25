r"""`L164c2`, critère C2, lecteurs de passe : adversaires admis à lire une passe (avant le tirage d'Anticipation) alors
qu'ils courent à contresens de sa ligne (élan contraire de plus de 1 m/s), lus sur les choix relevés par `l164c1_sonde.py`.
En information : la même part chez les chasseurs désignés, passes en vol comprises (91 % des désignations ; le critère C2 du
chasseur est lu par `l164c2_sonde_libre.py`), relais et demi-tours. Lecture seule.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_effet.py AVANT.pkl.gz            (base et prévision)
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_effet.py AVANT.pkl.gz APRES.pkl.gz"""

import gzip
import os
import pickle
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import l164c_instrument as ins  # noqa: E402  (importe `scripts.processus` en premier)
from l164c1_analyse import decide, kinematics, quantile  # noqa: E402

AWAY_MPS = 1.0  # même seuil que le `L164c1`
DRAWS = 2000


def load(path: str) -> dict:
    with gzip.open(path, "rb") as f:
        return {m["match"]: m for m in pickle.load(f)}


def counts(result: dict, law=None) -> dict:
    """Par match : (chasseurs à contresens, chasseurs), (lecteurs admis à contresens, adversaires dans le couloir de la
    passe), les mêmes parmi les seuls admis, et part des admis. Avec `law`, le choix est rejoué (prévision) ; sinon c'est
    celui du moteur (`retenu`)."""
    out = {"chasseur": [0, 0], "lecteur": [0, 0], "parmi les admis": [0, 0], "lecteurs admis": [0, 0]}
    for d in result["décisions"]:
        if d["famille"] not in ("chasseur", "lecteur"):
            continue
        kept = decide(d, law)[0] if law else d["retenu"]
        if d["famille"] == "chasseur":
            player = next(p for p in d["joueurs"] if p.name == kept)
        else:
            player = d["joueurs"][0]
            out["lecteurs admis"][0] += bool(kept)
            out["lecteurs admis"][1] += 1
        wrong = bool(kept) and kinematics(player, d["point"])[0] > AWAY_MPS
        out[d["famille"]][0] += wrong
        if d["famille"] == "lecteur":
            out["parmi les admis"][0] += wrong
            out["parmi les admis"][1] += bool(kept)
        out[d["famille"]][1] += 1
    return out


def compare(label: str, before: dict, after: dict) -> None:
    rng, games = random.Random(20260923), sorted(set(before) & set(after))
    print(f"{label} ({len(games)} matchs)")
    names = {"lecteur": "lecteur à contresens (C2)", "parmi les admis": "  parmi les seuls admis", "lecteurs admis": "lecteurs admis",
             "chasseur": "chasseur, passes en vol comprises"}
    for key, name in names.items():
        cells = [(*before[g][key], *after[g][key]) for g in games]

        def gap(picked):
            a, n, b, m = (sum(c[k] for c in picked) for k in range(4))
            return a / n, b / m
        base, now = gap(cells)
        draws = [gap(rng.choices(cells, k=len(cells))) for _ in range(DRAWS)]
        ends = [quantile([y - x for x, y in draws], q) for q in (0.025, 0.975)]
        print(f"  {name:34s} {100 * base:5.2f} % -> {100 * now:5.2f} %  écart {100 * (now - base):+.2f} points "
              f"[{100 * ends[0]:+.2f} ; {100 * ends[1]:+.2f}]  ({100 * (now / base - 1):+.0f} %)")


def main() -> None:
    before = load(sys.argv[1])
    base = {g: counts(m) for g, m in before.items()}
    if len(sys.argv) > 2:
        after = load(sys.argv[2])
        compare("moteur avant -> après", base, {g: counts(m) for g, m in after.items()})
        for family in ("presseur", "couvreur", "chasseur"):  # relais et reprises de la règle du titulaire, par match
            for k, name in ((2, "relais"), (3, "reprises")):
                x, y = ([s[g]["titulaires"][family]["actuelle"][k] for g in sorted(set(before) & set(after))]
                        for s in (before, after))
                gaps = [b - a for a, b in zip(x, y)]
                mean, gap = statistics.mean(x), statistics.mean(gaps)
                half = 1.96 * statistics.stdev(gaps) / len(gaps) ** 0.5
                band = max(0.05 * mean, half)  # DEC-155
                print(f"  {family} {name} par match : {mean:.1f} -> {statistics.mean(y):.1f} ({100 * gap / mean:+.1f} % ± "
                      f"{100 * half / mean:.1f}), bande ± {100 * band / mean:.1f} % : {'HORS' if abs(gap) > band else 'dans la bande'}")
        for role in sorted({r for m in before.values() for r, _ in m["tours"]}):
            shares = [100 * sum(m["tours"].get((role, "demi-tour"), 0) for m in s.values())
                      / sum(m["tours"].get((role, "prises"), 0) for m in s.values()) for s in (before, after)]
            pairs = [100 * (after[g]["tours"].get((role, "demi-tour"), 0) / max(1, after[g]["tours"].get((role, "prises"), 0))
                            - before[g]["tours"].get((role, "demi-tour"), 0) / max(1, before[g]["tours"].get((role, "prises"), 0)))
                     for g in before if g in after]
            print(f"  demi-tour dans la seconde, {role} : {shares[0]:.1f} % -> {shares[1]:.1f} % "
                  f"(± {1.96 * statistics.stdev(pairs) / len(pairs) ** 0.5:.1f} par match)")
    else:
        compare("prévision sur les mêmes situations, moteur actuel -> loi B", base,
                {g: counts(m, ins.law_brake_s) for g, m in before.items()})


if __name__ == "__main__":
    main()
