"""Ligne 2 de la porte 3, gardes des dettes et témoins du banc (ticket v2-realisme/L27a) : écarts appariés par graine.

  uv run python .scratch/v2-realisme/mesures/l27a_gardes.py TRACE_AVANT TRACE_APRES BANC_AVANT BANC_APRES REFERENCE_LIGNE_2
"""
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), "."]
from l203_lire import line_two  # noqa: E402
from scripts.porte import guard_band, paired, values  # noqa: E402

GUARDS = ("ballon libre : épisodes disputés par match", "distance au-dessus de 19,8 km/h par joueur (m) : DC", "distance au-dessus de 19,8 km/h par joueur (m) : MDC")
WITNESSES = ("grosses occasions de l'adversaire dans les 15 s d'une perte, par match", "passes par match", "passes réussies (part)", "passes reçues, couloir : axe (part des passes reçues)",
             "durée moyenne d'une séquence de possession (s)", "tirs cadrés (part)")


def main(trace_a: str, trace_b: str, bench_a: str, bench_b: str, level: str) -> None:
    a, b = line_two(trace_a), line_two(trace_b)
    before, after, _ = paired(a, b)
    print(f"ligne 2 de la porte 3 : {before:.3f} -> {after:.3f}, {100 * (after / before - 1):+.1f} % ; plafond {level} + 5 % = {1.05 * float(level):.3f} : "
          f"{'tenu' if after <= 1.05 * float(level) else 'DÉPASSÉ'}")
    x, y = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (bench_a, bench_b))
    for names, voting in ((GUARDS, True), (WITNESSES, False)):
        for name in names:
            try:
                before, after, stats = paired(values(x, name), values(y, name))
            except KeyError:
                print(f"{name} : clé absente du banc")
                continue
            band = guard_band(before, stats)
            print(f"{'garde' if voting else 'témoin'}, {name} : {before:.3f} -> {after:.3f}, {100 * (after / before - 1):+.1f} % ; bande ± {100 * band:.1f} % : "
                  f"{'dans la bande' if abs(after / before - 1) <= band else 'HORS BANDE'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
