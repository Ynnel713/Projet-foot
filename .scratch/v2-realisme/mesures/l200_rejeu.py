"""Rejeu de M1 (`L200`) sur le moteur d'après le `L100a1`, réparti sur GitHub ; la sonde `l200_sonde.py` n'est pas modifiée.

  python l200_rejeu.py jouer DEBUT N DOSSIER      un fichier par match ; les 8 premières graines jouées aussi sans sonde
  python l200_rejeu.py reunir DEBUT N DOSSIER SORTIE     vérifie que tous les matchs sont là, neutralité, puis lecture de M1
"""
import json
import os
import sys
from contextlib import redirect_stdout

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import l200_sonde as s  # noqa: E402  (importe `scripts.processus` en premier)
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

FIRST, BARE = 2800, 8

if __name__ == "__main__":
    action, start, count, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seeds = range(start, start + count)
    if action == "jouer":
        from scripts import porte
        with ProcessPoolExecutor(os.cpu_count()) as pool:
            played = [pool.submit(s.play, i) for i in seeds]
            bare = {i: pool.submit(s.bare, i) for i in seeds if i < FIRST + BARE}
            for i, job in zip(seeds, played):
                row = job.result() | {"moteur": porte.engine_fingerprint("."), "profils": [f"{x}@{k}" for k in s.K55 for x in (*s.NOTES, "sienne")] + ["nulle"]}
                if i in bare:
                    row["sans sonde"] = bare[i].result()
                with open(os.path.join(folder, f"{i}.json"), "w", encoding="utf-8") as f:
                    json.dump(row, f, ensure_ascii=False)
    else:
        rows = [json.load(open(os.path.join(folder, f"{i}.json"), encoding="utf-8")) for i in seeds]
        engines = {r["moteur"] for r in rows}
        assert [r["graine"] for r in rows] == list(seeds) and len(engines) == 1
        with open(sys.argv[5] + ".json", "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False)
        with open(sys.argv[5] + ".log", "w", encoding="utf-8") as f, redirect_stdout(f):
            twice = [r for r in rows if "sans sonde" in r]
            print("moteur", engines.pop()[:16], "; graines", start, "à", start + count - 1, "; GitHub")
            print("empreintes égales avec et sans sonde :", sum(r["empreinte"] == r["sans sonde"] for r in twice), "sur", len(twice))
            s.read(rows)
