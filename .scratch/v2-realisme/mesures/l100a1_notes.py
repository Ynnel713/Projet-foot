"""One on Ones 85 contre 60 au plongeon (`L100a1`, critère d'arrêt) : dans chaque match, un gardien a 85, l'autre 60 (camp alterné selon
la graine), toutes les autres notes inchangées ; part des plongeons gagnés, lue au journal.

  python l100a1_notes.py DEBUT N SORTIE.jsonl [--processus 4] ; python l100a1_notes.py --lire SORTIE.jsonl
"""
import hashlib
import json
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402

NOTE, SEED = "One on Ones", 20260923
MOTEUR = hashlib.sha256(b"".join(open(os.path.join("v2engine", f), "rb").read() for f in sorted(os.listdir("v2engine")) if f.endswith(".py"))).hexdigest()[:16]


def play(i: int) -> dict:
    clubs, build, high = load_clubs(CLUBS_PATH, "Ligue 1"), match._build_players, "home" if i % 2 == 0 else "away"

    def forced(lineup, team, positions):
        return [replace(p, attributes={**(p.attributes or {}), NOTE: 85 if team == high else 60}) if p.poste == "GK" else p
                for p in build(lineup, team, positions)]
    match._build_players = forced
    try:
        random.seed(SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        match._build_players = build
    return {"graine": i, "moteur": MOTEUR, "haut": high, "plongeons": [[e.team, e.detail] for e in trace.events if e.kind == "plongeon"]}


def read(path) -> None:
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]

    def share(sample, top):
        kept = [d for r in sample for d in r["plongeons"] if (d[0] == r["haut"]) == top]
        return 100.0 * sum(d[1] != "raté" for d in kept) / len(kept), len(kept)
    rng = random.Random(1)
    boots = []
    for _ in range(4000):
        sample = rng.choices(rows, k=len(rows))
        boots.append(share(sample, True)[0] - share(sample, False)[0])
    boots.sort()
    (a, na), (b, nb) = share(rows, True), share(rows, False)
    print(f"{len(rows)} matchs, moteur {sorted({r['moteur'] for r in rows})} ; plongeons gagnés : One on Ones 85 {a:.1f} % ({na}) ; 60 {b:.1f} % ({nb}) ; écart {a - b:+.1f} points "
          f"[{boots[100]:+.1f} ; {boots[3899]:+.1f}]")


if __name__ == "__main__":
    if sys.argv[1] == "--lire":
        read(sys.argv[2])
    else:
        start, number, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else os.cpu_count()
        have = {json.loads(line)["graine"] for line in open(out, encoding="utf-8")} if os.path.exists(out) else set()
        with ProcessPoolExecutor(workers) as pool, open(out, "a", encoding="utf-8") as file:
            for job in as_completed([pool.submit(play, i) for i in range(start, start + number) if i not in have]):
                file.write(json.dumps(job.result(), ensure_ascii=False) + "\n")
                file.flush()
        read(out)
