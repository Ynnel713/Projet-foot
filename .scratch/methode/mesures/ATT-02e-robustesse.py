"""Solidité du verdict de Throwing seul (methode/ATT-02e), lue après lui, sans vote.

Usage, depuis la racine :
.venv\\Scripts\\python.exe .scratch/methode/mesures/ATT-02e-robustesse.py .scratch/methode/mesures/ATT-02e-serie.json"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import scripts.processus  # noqa: E402, F401
import numpy as np  # noqa: E402
from scripts import sonde_gardien as sg  # noqa: E402


def table(rows: list[dict], keep) -> np.ndarray:
    seeds = sorted({r["graine"] for r in rows})
    out = np.zeros((len(seeds), 4))
    for r in rows:
        for f in r["lancers"]:
            if f["gardé"] is not None and keep(f):
                c = 0 if f["équipe"] == r["haute"] else 2
                out[seeds.index(r["graine"]), c:c + 2] += f["gardé"], 1
    return out


def main(path: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)["matchs"]
    declared = sg.control_table(rows, sg.THROWING, "lancer")
    assert (table(rows, lambda f: True) == declared).all(), "la liste des lancers ne redonne pas la mesure"
    print("Lu après le verdict, sans vote (ATT-02e)")
    for label, keep in (("compte du contrat", lambda f: True), ("sans les relances jouées au pied", lambda f: f["main"])):
        t = table(rows, keep)
        g, s = sg.gap(t), t.sum(axis=0)
        print(f"{label} : {s[1] - s[0]:.0f} pertes sur {s[1]:.0f} à 85, {s[3] - s[2]:.0f} sur {s[3]:.0f} à 60 ; "
              f"écart {g['écart']:.4f} [{g['ic'][0]:.4f} ; {g['ic'][1]:.4f}] ; {sg.throw_verdict(*g['ic'])}")
    print("relances jouées au pied (graine, distance, gardée) :",
          [(r["graine"], round(f["distance"], 1), f["gardé"]) for r in rows for f in r["lancers"] if not f["main"]])
    lows = []
    for seed in range(1000, 1200):
        x = declared[np.random.default_rng(seed).integers(0, len(declared), (sg.DRAWS, len(declared)))].sum(axis=1)
        high, low = x[:, 0] / x[:, 1], x[:, 2] / x[:, 3]
        lows.append(np.sort((high - low) / ((high + low) / 2.0))[int(0.025 * sg.DRAWS)])
    print(f"borne basse sur 200 autres tirages du même calcul : {min(lows):.4f} à {max(lows):.4f}, médiane {np.median(lows):.4f} ; "
          f"au-dessus du seuil {sg.THROW_FLOOR} : {sum(v > sg.THROW_FLOOR for v in lows)} fois sur 200")


if __name__ == "__main__":
    main(sys.argv[1])
