"""Contrôle du relevé du L56b : les trois scènes de `l56_sonde_controle.py` (gardien sorti, 200 graines chacune, état complet des flux et ballon
identiques avec et sans relevé), jouées avec les relais ajoutés ; puis ce que ces relais ont vu. Lancer depuis la racine du moteur."""
import os
import sys
from collections import Counter

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
import l56_sonde  # noqa: E402
import l56b_sonde  # noqa: E402

seen = []


class Kept(l56b_sonde.Probe):
    def install(self, on):
        super().install(on)
        if on:
            seen.append(self)


l56_sonde.Probe = Kept
import l56_sonde_controle  # noqa: E402,F401  (joue les scènes)

print("moteur", l56_sonde.porte.engine_fingerprint(".")[:16])
for k, name in enumerate(("il touche le premier", "au duel, à hauteur", "au duel, dessous")):
    part = seen[200 * k:200 * (k + 1)]
    print(f"{name} : anticipation {dict(sum((p.reads for p in part), Counter()))} ; suites du gardien "
          f"{dict(Counter(s[2] for p in part for s in p.keepers))}")
    rows = [l56b_sonde.keeper_duels(p.duels, p.challenges, p.names) for p in part]
    duels = Counter("gagné" if d[1] == "K" else "perdu" for r in rows for d in r["duels du gardien"])
    first = Counter("gardien" if d[3] == "K" else "adversaire" for r in rows for d in r["duels du gardien"])
    print(f"    duels du gardien {dict(duels)}, premier au ballon {dict(first)} ; contacts jugés "
          f"{dict(Counter((c[1], 'gardien fautif' if c[2] == 'K' else 'gardien victime', 'faute' if c[4] else 'loyal') for r in rows for c in r['fautes du gardien']))}")
