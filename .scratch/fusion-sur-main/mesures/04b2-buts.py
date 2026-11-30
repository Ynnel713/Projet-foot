"""Réserve A1 de l'expert au fusion-sur-main/04b1 (acceptée par le propriétaire, mesure au 04b2) : buts marqués dans les
10 s qui suivent (a) un duel aérien (`t.aerial_duels`, par l'équipe du gagnant ou l'autre) ; (b) une interception
aérienne : ballon aérien lancé (`t.aerial`, ligne de l'équipe qui passe) dont la première réception contrôlée dans
les 6 s est faite par l'équipe qui défend (par l'équipe qui intercepte ou l'autre). Plus : buts par match, fautes
aériennes et penaltys par match (journal). Usage : PYTHONPATH=. PYTHONHASHSEED=0 uv run python <script> <matchs> <processus> <sortie.json>"""
import bisect, json, statistics, sys
from concurrent.futures import ProcessPoolExecutor

AFTER_S, RECEPTION_S = 10.0, 6.0


def one(i):
    from scripts.v2_chain import play
    t = play(i)
    goals = [(e.minute, e.team) for e in t.events if e.kind == "but"]
    def goals_after(minute, team):
        own = sum(1 for m, g in goals if 0.0 <= m - minute <= AFTER_S / 60.0 and g == team)
        other = sum(1 for m, g in goals if 0.0 <= m - minute <= AFTER_S / 60.0 and g != team)
        return own, other
    out = {"match": i, "buts": len(goals), "duels": 0, "duel_buts_gagnant": 0, "duel_buts_autre": 0,
           "interceptions": 0, "inter_buts_intercepteur": 0, "inter_buts_autre": 0,
           "penaltys": sum(1 for f in t.fouls if f.outcome == "penalty"),
           "fautes_aeriennes": sum(1 for c in getattr(t, "aerial_challenges", []) if c.foul)}
    for d in getattr(t, "aerial_duels", []):
        own, other = goals_after(d.minute, d.team)
        out["duels"] += 1; out["duel_buts_gagnant"] += own; out["duel_buts_autre"] += other
    recs = sorted(t.receptions, key=lambda r: r.minute)
    rmin = [r.minute for r in recs]
    for a in getattr(t, "aerial", []):
        if not a.passing:
            continue
        k = bisect.bisect_left(rmin, a.minute)
        if k < len(recs) and recs[k].minute - a.minute <= RECEPTION_S / 60.0 and recs[k].team != a.team:
            own, other = goals_after(recs[k].minute, recs[k].team)
            out["interceptions"] += 1; out["inter_buts_intercepteur"] += own; out["inter_buts_autre"] += other
    return out


if __name__ == "__main__":
    n, p, dest = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(p) as ex:
        res = list(ex.map(one, range(n)))
    json.dump(res, open(dest, "w"), ensure_ascii=False, indent=1)
    print(f"{n} matchs (par match ; écart-type par match entre parenthèses)")
    for key in ("buts", "penaltys", "fautes_aeriennes", "duels", "duel_buts_gagnant", "duel_buts_autre",
                "interceptions", "inter_buts_intercepteur", "inter_buts_autre"):
        vals = [r[key] for r in res]
        print(f"  {key:26} {statistics.mean(vals):6.2f} ({statistics.pstdev(vals):.2f}) ; total {sum(vals)}")
