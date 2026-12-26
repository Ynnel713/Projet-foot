r"""`L164d`, critère K3, parties C2 et C3 : parts groupées sur les matchs appariés, bande DEC-155 = max(5 % de la base,
demi-largeur à 95 % de l'écart, matchs rééchantillonnés). C1 : `l164c2_c1.py`, ligne « sans le presseur ».

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164d_k3.py AVANT.pkl.gz APRES.pkl.gz [L99-AVANT.json L99-APRES.json]
(sorties de `l164d_essai.py jouer aucune`, puis de `l164b_sonde_passes_bloc.py`)"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import l164d_essai as trial  # noqa: E402  (importe `scripts.processus` en premier)
from l164b_analyse import per_match  # noqa: E402

DRAWS = 4000


def line(label: str, before: dict, after: dict, top: str, bottom: str, worse: str, percent=True) -> None:
    """`worse` : « hausse », « baisse », « deux sens » (hors de la bande), ou « démontrée » (baisse, intervalle sous 0)."""
    games = sorted(set(before) & set(after))
    cells = [(before[g].get(top, 0), before[g].get(bottom, 0), after[g].get(top, 0), after[g].get(bottom, 0)) for g in games]

    def shares(picked):
        a, n, b, m = (sum(c[k] for c in picked) for k in range(4))
        return a / n, b / m
    rng = random.Random(20260923)
    base, now = shares(cells)
    draws = sorted(y - x for x, y in (shares(rng.choices(cells, k=len(cells))) for _ in range(DRAWS)))
    low, high = draws[round(0.025 * (DRAWS - 1))], draws[round(0.975 * (DRAWS - 1))]
    gap, band = now - base, max(0.05 * base, (high - low) / 2.0)
    alert = {"hausse": gap > band, "baisse": gap < -band, "deux sens": abs(gap) > band, "démontrée": high < 0.0}[worse]
    k, unit = (100.0, " %") if percent else (1.0, "")
    print(f"{label:44s} {k * base:.4g}{unit} -> {k * now:.4g}{unit}  écart {k * gap:+.3g} [{k * low:+.3g} ; {k * high:+.3g}], "
          f"bande ± {k * band:.3g} ({100 * band / base:.0f} %), {worse} : {'ALERTE' if alert else 'TENU'}  ({len(games)} matchs)")


def main() -> None:
    before, after = ({m["match"]: {**m["compte"], **m["couvreur"]} for m in trial.probe.load(p)} for p in sys.argv[1:3])
    line("C2  chasseur à contresens, ballon libre", before, after, "contresens", "désignations", "hausse")
    line("C2  lecteurs à contresens, tous les appels", before, after, "lecteurs à contresens", "dans le couloir", "hausse")
    line("    lecteurs admis (information)", before, after, "lecteurs admis", "dans le couloir", "deux sens")
    if len(sys.argv) > 3:
        old, new = (per_match(p) for p in sys.argv[3:5])
        line("C3  lecteurs par passe au sol", old, new, "lecteurs", "passes", "deux sens", percent=False)
        line("C3  D-21, passes frôlées non perdues", old, new, "g1_non_perdue", "g1", "démontrée")


if __name__ == "__main__":
    main()
