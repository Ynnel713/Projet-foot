"""Diagnostic A4 (fusion-sur-main/04a1) : causes des touches. Pour chaque remise en jeu « touche » du journal, l'événement
qui la précède (sa cause) ; matchs du banc (`scripts.v2_chain.play`). Usage : PYTHONPATH=. PYTHONHASHSEED=0 uv run python
<ce script> <matchs> <processus> <sortie.json>"""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor

def one(i):
    from scripts.v2_chain import play
    t = play(i)
    ev = t.events
    by_id = {e.id: e for e in ev}
    kinds = collections.Counter((e.kind, e.detail) for e in ev if e.kind == "remise")
    causes = collections.Counter()
    for e in ev:
        if e.kind == "remise" and e.detail == "touche":
            c = by_id.get(e.cause)
            causes[f"{c.kind} | {c.detail}" if c else "aucune"] += 1
    restarts = collections.Counter(r.kind for r in t.restarts)
    passes = sum(1 for e in ev if e.kind == "passe")
    return {"match": i, "remises": {f"{k}|{d}": n for (k, d), n in kinds.items()}, "causes_touche": dict(causes),
            "restarts": dict(restarts), "passes": passes}

if __name__ == "__main__":
    n, p, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(p) as ex:
        res = list(ex.map(one, range(n)))
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    tot = collections.Counter(); rs = collections.Counter(); rk = collections.Counter()
    for r in res:
        tot.update(r["causes_touche"]); rs.update(r["restarts"]); rk.update(r["remises"])
    print(f"{n} matchs ; remises par type et par match :", {k: round(v / n, 2) for k, v in rs.items()})
    print("journal, remises par détail et par match :", {k: round(v / n, 2) for k, v in rk.items()})
    t = sum(tot.values())
    print(f"touches (journal) par match : {t / n:.2f} ; causes :")
    for k, v in tot.most_common():
        print(f"  {k:45} {v / n:6.2f} par match ({100 * v / t:.0f} %)")
