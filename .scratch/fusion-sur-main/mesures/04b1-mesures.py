"""Mesures reportées du 04a2 au 04b1 (réserves A2 du passage 1 et A1 du passage 3 de l'expert).
(1) ballons aériens (`t.aerial`, lignes de l'équipe qui passe) : première réception contrôlée dans les 6 s qui suivent le
    lancement : tranche touchée par origine ; interception (réception par l'équipe qui défend) par origine ; aucune
    réception contrôlée dans les 6 s.
(2) enquête sur les touches : passes au sol (« passe » sans détail) dans les 10 s qui suivent une passe en l'air du
    journal (« passe | relance longue », « passe | centre ») et hors de ces fenêtres ; touches de cause « passe | None »
    réparties de même ; taux pour 1 000 passes. Fenêtres tirées du journal seul : comparables sur toute révision.
Usage : PYTHONPATH=. PYTHONHASHSEED=0 uv run python <script> <matchs> <processus> <sortie.json>"""
import bisect, collections, json, statistics, sys
from concurrent.futures import ProcessPoolExecutor

WINDOW_AERIAL_S, WINDOW_PHASE_S = 6.0, 10.0


def one(i):
    from scripts.v2_chain import play
    t = play(i)
    out = {"match": i, "bandes": collections.Counter(), "intercept": collections.Counter(), "lances": collections.Counter(),
           "sans_reception": collections.Counter()}
    recs = sorted(t.receptions, key=lambda r: r.minute)
    rmin = [r.minute for r in recs]
    for a in getattr(t, "aerial", []):
        if not a.passing:
            continue
        out["lances"][a.kind] += 1
        k = bisect.bisect_left(rmin, a.minute)
        if k < len(recs) and recs[k].minute - a.minute <= WINDOW_AERIAL_S / 60.0:
            r = recs[k]
            out["bandes"][f"{a.kind} | {r.band}"] += 1
            out["intercept"][a.kind] += r.team != a.team
        else:
            out["sans_reception"][a.kind] += 1
    ev = t.events
    by = {e.id: e for e in ev}
    lofted = sorted(e.minute for e in ev if e.kind == "passe" and e.detail in ("relance longue", "centre"))
    def in_phase(m):
        j = bisect.bisect_right(lofted, m) - 1
        return j >= 0 and m - lofted[j] <= WINDOW_PHASE_S / 60.0
    passes = {"phase": 0, "hors": 0}
    touches = {"phase": 0, "hors": 0}
    for e in ev:
        if e.kind == "passe" and e.detail is None:
            passes["phase" if in_phase(e.minute) else "hors"] += 1
        if e.kind == "remise" and e.detail == "touche":
            c = by.get(e.cause)
            if c is not None and c.kind == "passe" and c.detail is None:
                touches["phase" if in_phase(c.minute) else "hors"] += 1
    out["passes"], out["touches"] = passes, touches
    out["duels"] = len(getattr(t, "aerial_duels", []))
    return {k: dict(v) if isinstance(v, collections.Counter) else v for k, v in out.items()}


if __name__ == "__main__":
    n, p, dest = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    with ProcessPoolExecutor(p) as ex:
        res = list(ex.map(one, range(n)))
    json.dump(res, open(dest, "w"), ensure_ascii=False, indent=1)
    def per(f):
        vals = [f(r) for r in res]
        return f"{statistics.mean(vals):.2f} (é.-t. par match {statistics.pstdev(vals):.2f})"
    print(f"{n} matchs ; duels aériens par match : {per(lambda r: r['duels'])}")
    tot = {k: collections.Counter() for k in ("bandes", "intercept", "lances", "sans_reception")}
    for r in res:
        for k in tot:
            tot[k].update(r[k])
    print("(1) ballons aériens par origine : lancés par match ; première réception contrôlée dans les 6 s (part des lancés)")
    for kind, v in tot["lances"].most_common():
        bands = {key.split(" | ")[1]: round(c / v, 3) for key, c in tot["bandes"].items() if key.split(" | ")[0] == str(kind)}
        print(f"    {str(kind):18} {v / n:5.2f} ; tranches {bands} ; interceptions {tot['intercept'][kind] / v:.3f} ; "
              f"sans réception {tot['sans_reception'][kind] / v:.3f}")
    for zone in ("phase", "hors"):
        print(f"(2) {zone:5} : passes au sol par match {per(lambda r: r['passes'][zone])} ; touches « passe | None » "
              f"{per(lambda r: r['touches'][zone])} ; taux ‰ {per(lambda r: 1000 * r['touches'][zone] / max(1, r['passes'][zone]))}")
