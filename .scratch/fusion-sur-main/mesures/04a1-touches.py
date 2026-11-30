"""Diagnostic A4 (fusion-sur-main/04a1) : causes des touches ; repris au 04a2 avec la mesure A3 du 15a1 (distance
entre le receveur et l'adversaire le plus proche à chaque réception aérienne, origine « centre » : ballon reçu sur sa
première retombée, ticket v2-hauteur-ballon/02c ; positions du tick enregistré le plus proche). Pour chaque remise en jeu « touche » du journal, l'événement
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
    import bisect
    minutes = [tk.minute for tk in t.ticks]
    gaps = []
    for r in t.receptions:
        if r.origin != "centre" or not minutes:
            continue
        k = min(max(bisect.bisect_left(minutes, r.minute), 0), len(minutes) - 1)
        if k > 0 and abs(minutes[k - 1] - r.minute) <= abs(minutes[k] - r.minute):
            k -= 1  # instantané enregistré le plus proche (réserve A3 de l'expert au 04a2 : le suivant jusqu'ici)
        snap = t.ticks[k]
        me = next((p for p in snap.players if p.name == r.player), None)
        if me is None:
            continue
        rivals = [p.position.distance_to(me.position) for p in snap.players if p.team != me.team and p.poste != "GK"]
        if rivals:
            gaps.append(min(rivals))
    return {"aerial_gaps": gaps, "match": i, "remises": {f"{k}|{d}": n for (k, d), n in kinds.items()}, "causes_touche": dict(causes),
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
    gaps = [g for r in res for g in r.get("aerial_gaps", [])]
    if gaps:
        gaps.sort()
        print(f"réceptions aériennes (centre) : {len(gaps) / n:.2f} par match ; adversaire le plus proche : moyenne "
              f"{sum(gaps) / len(gaps):.2f} m, médiane {gaps[len(gaps) // 2]:.2f} m, à moins de 2 m {sum(g < 2.0 for g in gaps) / len(gaps):.0%}")
    t = sum(tot.values())
    print(f"touches (journal) par match : {t / n:.2f} ; causes :")
    for k, v in tot.most_common():
        print(f"  {k:45} {v / n:6.2f} par match ({100 * v / t:.0f} %)")
