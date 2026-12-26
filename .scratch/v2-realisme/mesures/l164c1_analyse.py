r"""Analyse du `L164c1` : rejuge hors match les choix relevés par `l164c1_sonde.py` et applique le contrat de la fiche.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c1_analyse.py SERIE.pkl.gz [--cas 10] [--json SORTIE.json]"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import l164c_instrument as ins  # noqa: E402  (importe `scripts.processus` en premier)

import argparse  # noqa: E402
import gzip  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from l164c1_sonde import FAMILIES, kept_momentum_s, time_to_meet_s  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402

CHOICES = ("presseur", "couvreur", "chasseur")
GAPS = ("sortie couverte", "compensation")
LAWS_BEFORE = 50  # lois A et B lues sur les graines 0 à 49 seulement (50 à 99 réservées au jugement, contrat)
RADII_M = (0.3, 0.41, 0.6)  # contrôle de D-54
BOUND_S = 0.03  # la loi A minore l'instrument à 0,02 s près (1 500 situations) ; dépassée par 26 joueurs sur 30 700 en match,
# 0,061 s au plus hors de deux cas (réserve A1 de l'expert), sans effet sur une décision comptée
SHARE, GAP_S = 0.02, 0.2  # seuils du contrat
DRAWS = 2000
PRESS_SHARE, MOVED_M, NEAR_M = 0.2, 1.0, 15.0  # D-22 : seuils du contrat (DEC-284)


class Unsolved(Exception):
    """L'instrument n'a pas trouvé de course passant par le point."""


def instrument(state, point):
    found = ins.reference_s(state, point)
    if found is None:
        raise Unsolved
    return found


def shifted(law, radius):
    """`law` jusqu'au point situé à `radius` du vrai point, sur la ligne du joueur (0 si le joueur y est déjà)."""
    def at(state, point):
        gap = point - state.position
        return 0.0 if gap.length() <= radius else law(state, point - gap * (radius / gap.length()))
    return at


def within(radius):
    def at(state, point):
        found = ins.reference_within_s(state, point, radius)
        if found is None:
            raise Unsolved
        return found
    return at


def fastest(players, point, law, floor=None):
    """(temps, joueur) du plus rapide ; `floor` minore `law` : les joueurs qu'il exclut ne sont pas calculés."""
    ranked = sorted(((floor or law)(p, point), p.name, p) for p in players)
    best = (math.inf, "", None)
    for low, name, p in ranked:
        if low > best[0]:
            break
        best = min(best, (law(p, point) if floor else low, name, p), key=lambda x: x[:2])
    return best[0], best[2]


def by(law, state, point, limit, floor=None) -> bool:
    return not (floor and floor(state, point) > limit) and law(state, point) <= limit


def decide(d: dict, law, floor=None, delayed=None):
    """(décision, joueur en jeu, point) sous `law`. `delayed(joueur, point, délai)` : modèle du délai (défaut : temps mort)."""
    delayed = delayed or (lambda p, at, delay: delay + law(p, at))
    family = d["famille"]
    if family in ("presseur", "couvreur", "chasseur"):
        best_s, best = fastest([p for p in d["joueurs"] if p.name != d.get("hors")], d["point"], law, floor)
        held = next((p for p in d["joueurs"] if p.name == d["titulaire"]), None)
        if held is not None and held is not best and d.get("vitesse") is not None:
            # presseur depuis le `L164d` : titulaire et candidat comparés à leur temps de rencontre, loi du moteur dans tous
            # les cas (l'instrument ne sait pas viser une cible en mouvement) ; seul le choix du candidat est donc jugé
            if time_to_meet_s(held, d["point"], d["vitesse"]) <= time_to_meet_s(best, d["point"], d["vitesse"]) + reaction_delay_s(best):
                best = held
        elif held is not None and held is not best and by(law, held, d["point"], best_s + reaction_delay_s(best), floor):
            best = held
        return best.name, best, d["point"]
    if family in GAPS:
        runner, attacker = d["joueurs"]
        limit = law(attacker, d["point"])
        if floor and floor(runner, d["point"]) > limit:
            return False, runner, d["point"]
        return delayed(runner, d["point"], d["délai"]) <= limit, runner, d["point"]
    if family == "dans le dos":
        if d["contact"] or not d["rivaux"]:
            return d["contact"], None, None
        for p, spot, delay in d["rivaux"]:
            if not (floor and floor(p, spot) > d["reste"]) and delayed(p, spot, delay) <= d["reste"]:
                return True, p, spot
        return False, None, None
    if family == "lecteur":
        reader = d["joueurs"][0]
        return d["reste"] is None or by(law, reader, d["point"], d["reste"], floor), reader, d["point"]
    keeper, *rivals = d["joueurs"]  # gardien
    if not rivals:
        return True, keeper, d["point"]
    mine = law(keeper, d["point"]) + d["marge"]
    return mine <= fastest(rivals, d["point"], law, floor)[0], keeper, d["point"]


def kinematics(p, point) -> tuple[float, float]:
    """(élan contraire au point, élan de côté), m/s."""
    gap = point - p.position
    length = max(gap.length(), 1e-9)
    along = (p.velocity.x * gap.x + p.velocity.y * gap.y) / length
    return max(0.0, -along), abs(p.velocity.x * gap.y - p.velocity.y * gap.x) / length


def low(state, point):
    return ins.law_disk_s(state, point) - BOUND_S


def judge(d: dict) -> dict:
    out = {"famille": d["famille"], "match": d["match"],
           "choix": d["famille"] not in CHOICES or len(d["joueurs"]) > 1}
    now, actor, point = decide(d, time_to_reach_s)
    out["pris"] = now is not False  # joueur retenu par le moteur (il part, il lit, il sort)
    out["moteur"] = d["retenu"] == now if "retenu" in d else (
        d["temps"] == (time_to_reach_s(d["joueurs"][0], d["point"]),
                       fastest(d["joueurs"][1:], d["point"], time_to_reach_s)[0]) if "temps" in d else None)
    try:
        true, other, spot = decide(d, instrument, low)
        actor, point = (actor, point) if actor is not None else (other, spot)
        out["change"] = now != true
        out["A"] = decide(d, ins.law_disk_s)[0] != true
        out["B"] = decide(d, ins.law_brake_s)[0] != true
        if d["famille"] in (*GAPS, "dans le dos"):
            out["délai"] = now != decide(d, time_to_reach_s,
                                         delayed=lambda p, at, delay: kept_momentum_s(p, at, delay))[0]
        if actor is not None:
            ref = instrument(actor, point)
            look = ins.reference_s(actor, point, look_at=d["ballon"])
            away, side = kinematics(actor, point)
            out |= {"erreur": ref - time_to_reach_s(actor, point), "erreur A": ref - ins.law_disk_s(actor, point),
                    "erreur B": ref - ins.law_brake_s(actor, point), "cap": None if look is None else look - ref,
                    "écarté": away > 1.0 or side > 1.0, "contraire": away, "côté": side, "référence": ref,
                    "distance": actor.position.distance_to(point), "agility": effective_rating(actor, "Agility"),
                    "nom": actor.name, "t": d["t"]}
    except Unsolved:
        out["non résolu"] = True
        return out
    try:
        out["rayons"] = [decide(d, shifted(time_to_reach_s, r))[0] != decide(d, within(r), shifted(low, r))[0]
                         for r in RADII_M]
    except Unsolved:
        out["rayon non résolu"] = True
    return out


def quantile(values, q):
    values = sorted(values)
    return values[round(q * (len(values) - 1))] if values else math.nan


def interval(rows, value, rng):
    """Moyenne de `value` et intervalle à 95 % par rééchantillonnage des matchs."""
    totals = {}
    for r in rows:
        cell = totals.setdefault(r["match"], [0.0, 0])
        cell[0] += value(r)
        cell[1] += 1
    cells = list(totals.values())
    if not cells:
        return math.nan, math.nan, math.nan
    draws = []
    for _ in range(DRAWS):
        picked = rng.choices(cells, k=len(cells))
        draws.append(sum(c[0] for c in picked) / sum(c[1] for c in picked))
    return sum(c[0] for c in cells) / sum(c[1] for c in cells), quantile(draws, 0.025), quantile(draws, 0.975)


def pct(x):
    return f"{100 * x[0]:5.1f} % [{100 * x[1]:.1f} ; {100 * x[2]:.1f}]"


def verdict(share, positive_extra=True):
    if share[1] > SHARE and positive_extra:
        return "POSITIVE"
    return "NÉGATIVE" if share[2] < SHARE else "AMBIGUË"


def pressing(openings, matches, rng) -> None:
    """D-22 (DEC-284) : départs ensemble avant le délai ET visibles, contre des partenaires proches qui ne suivent pas."""
    kept = [p for p in openings if p["complet"]]
    followers, others = [], []
    for p in kept:
        early = {name: t for name, (t, delay) in p["départs"].items() if t < delay}
        seen = Counter(round(t, 3) for name, t in early.items() if p["écarts"][name] >= MOVED_M)
        p["visible"] = max(seen.values(), default=0) >= 2
        for name, (_, _, away, _) in p["départ de"].items():
            row = {"match": p["match"], "déplacé": p["écarts"][name] >= MOVED_M, "écart": p["écarts"][name]}
            if name in early:
                followers.append(row)
            elif name not in p["presseurs"] and away <= NEAR_M:
                others.append(row)
    share = interval(kept, lambda p: p["visible"], rng)
    cells = {}
    for k, group in enumerate((followers, others)):
        for r in group:
            cell = cells.setdefault(r["match"], [0, 0, 0, 0])
            cell[2 * k] += r["déplacé"]
            cell[2 * k + 1] += 1

    def difference(picked):
        a, n, b, m = (sum(c[k] for c in picked) for k in range(4))
        return a / max(1, n) - b / max(1, m)
    cells = list(cells.values())
    draws = [difference(rng.choices(cells, k=len(cells))) for _ in range(DRAWS)]
    gap = difference(cells), quantile(draws, 0.025), quantile(draws, 0.975)
    print(f"\nD-22 : {len(openings) / matches:.0f} pressings ouverts par match hors contre-pressing, suivis jusqu'au bout "
          f"{len(kept)} sur {len(openings)} ; au moins deux partenaires partis ensemble avant leur délai et déplacés d'au moins "
          f"1 m {pct(share)}")
    for label, group in (("partis avant leur délai", followers), ("témoins à 15 m ou moins", others)):
        print(f"  {label:24s} n {len(group):6d}  déplacés {100 * sum(r['déplacé'] for r in group) / max(1, len(group)):.1f} %, "
              f"écart médian {quantile([r['écart'] for r in group], 0.5):.2f} m")
    print(f"  différence {pct(gap)}  ->",
          "POSITIVE" if share[1] >= PRESS_SHARE and gap[1] > 0.0 else
          "NON CONCLU : seuil hors d'atteinte pour les délais courts, propriétaire"
          if share[2] < PRESS_SHARE or gap[2] <= 0.0 else "AMBIGUË : propriétaire")


def report(results, rows, cases) -> None:
    rng = random.Random(20260923)
    solved = [r for r in rows if "non résolu" not in r]
    print(f"{len(results)} matchs, {len(rows)} décisions, non résolues {len(rows) - len(solved)}, "
          f"rayon non résolu {sum('rayon non résolu' in r for r in rows)}")
    checked = [r for r in rows if r["moteur"] is not None]
    print(f"contrôle : décision du moteur retrouvée {sum(r['moteur'] for r in checked)} sur {len(checked)}\n")
    print("D-54 : décisions changées par l'instrument (cap libre)")
    issues = []
    for family in FAMILIES:
        every = [r for r in solved if r["famille"] == family]
        mine = [r for r in every if r["choix"]]  # vote : un vrai choix, deux candidats ou plus
        share = interval(mine, lambda r: r["change"], rng)
        gap = quantile([r["erreur"] for r in mine if r["change"] and "erreur" in r], 0.5)
        radii = [r["rayons"] for r in mine if "rayons" in r]
        sides = [sum(r[k] for r in radii) / max(1, len(radii)) for k in range(len(RADII_M))]
        votes = all((s > SHARE) == (share[0] > SHARE) for s in sides)
        issue = verdict(share, gap >= GAP_S)
        wide = verdict(interval(every, lambda r: r["change"], rng),
                       quantile([r["erreur"] for r in every if r["change"] and "erreur" in r], 0.5) >= GAP_S)
        if issue == "POSITIVE" and wide != issue:  # condition de Fred : elle ne crée pas seule le L164c2
            issue = "POSITIVE sur les vrais choix seulement"
        issues.append(issue if votes else "SANS VOTE")
        early = [r for r in mine if r["match"] % 100 < LAWS_BEFORE]
        left = {law: sum(r[law] for r in early) / max(1, len(early)) for law in "AB"}
        whole = 100 * sum(r["change"] for r in every) / max(1, len(every))
        print(f"  {family:15s} n {len(mine):5d} sur {len(every)} (sur toutes : {whole:.1f} %)  {pct(share)}  erreur médiane {gap:+.2f} s  rayons "
              f"{' / '.join(f'{100 * s:.1f}' for s in sides)} % (n {len(radii)})  reste A {100 * left['A']:.1f} %, "
              f"B {100 * left['B']:.1f} %  {issues[-1]}")
    print("  issue D-54 :", "POSITIVE" if "POSITIVE" in issues else
          "NÉGATIVE" if all(i == "NÉGATIVE" for i in issues) else "AMBIGUË")
    judged = [r for r in solved if "erreur" in r]
    away = [r for r in judged if r["écarté"]]
    early = [r for r in away if r["match"] % 100 < LAWS_BEFORE]
    print(f"\ninformation : élan de côté ou contraire > 1 m/s {100 * len(away) / len(judged):.1f} % des joueurs en jeu ; "
          f"erreur médiane de la loi actuelle {quantile([r['erreur'] for r in away], 0.5):+.3f} s ; lois sur les graines 0 à 49 :")
    away = early
    thirds = [quantile([r["agility"] for r in away], q) for q in (1 / 3, 2 / 3)]
    groups = [("tous", away), (f"Agility <= {thirds[0]:.0f}", [r for r in away if r["agility"] <= thirds[0]]),
              ("milieu", [r for r in away if thirds[0] < r["agility"] <= thirds[1]]),
              (f"Agility > {thirds[1]:.0f}", [r for r in away if r["agility"] > thirds[1]])]
    for label, group in groups:
        print(f"  {label:14s}", "  ".join(
            f"{name}: médiane {quantile([r[key] for r in group], 0.5):+.3f}, |e| {quantile([abs(r[key]) for r in group], 0.5):.3f}"
            f" / p90 {quantile([abs(r[key]) for r in group], 0.9):.3f}"
            for name, key in (("actuelle", "erreur"), ("A", "erreur A"), ("B", "erreur B"))))
    cap = interval([r for r in judged if r["cap"] is not None and r["pris"]], lambda r: r["cap"] >= GAP_S, rng)
    print(f"\ncap du corps : coût d'au moins 0,2 s pour {pct(cap)} des joueurs retenus ->",
          "DETTE" if cap[1] >= 0.05 else "rien" if cap[2] < 0.05 else "ambigu")
    print(f"  regard sur le ballon non résolu (hors du calcul) : {sum(r['cap'] is None for r in judged if r['pris'])} joueurs")
    print("\nD-44 : délai en gardant l'élan")
    for family in (*GAPS, "dans le dos"):
        share = interval([r for r in solved if r["famille"] == family], lambda r: r["délai"], rng)
        print(f"  {family:14s} {pct(share)}  {verdict(share)}")
    for family in ("presseur", "couvreur", "chasseur"):
        both = {}
        for model in ("actuelle", "élan gardé"):
            both[model] = [sum(m["titulaires"][family][model][k] for m in results) for k in range(5)]
        a, b = both["actuelle"], both["élan gardé"]
        up = [100 * (b[k] / max(1, a[k]) - 1) for k in (2, 3)]
        pairs = [(m["titulaires"][family]["actuelle"][2], m["titulaires"][family]["élan gardé"][2]) for m in results]
        draws = [rng.choices(pairs, k=len(pairs)) for _ in range(DRAWS)]
        rises = [100 * (sum(y for _, y in d) / max(1, sum(x for x, _ in d)) - 1) for d in draws]
        ends = quantile(rises, 0.025), quantile(rises, 0.975)
        n = len(results)
        print(f"  {family:14s} contrôle {a[1]} sur {a[0]} ; relais par match {a[2] / n:.1f} -> {b[2] / n:.1f} ({up[0]:+.1f} % [{ends[0]:+.1f} ; {ends[1]:+.1f}], majorant) ; "
              f"reprises {a[3] / n:.1f} -> {b[3] / n:.1f} ({up[1]:+.1f} %)  "
              f"titulaire réel délogé {b[4] / n:.1f} par match (information)  "
              f"{'DEC-207 peut être essayé au L164c3' if ends[1] <= 5 else 'NON CONCLU à blanc : L117 gardée, propriétaire'}")
    openings = [{"match": m["match"], **p} for m in results for p in m["pressings"] if not p["contre-pressing"]]
    pressing(openings, len(results), rng)
    for p in openings:
        at = Counter(round(t, 3) for t, _ in p["départs"].values())
        p["ensemble"] = max(at.values(), default=0) >= 2
        p["avant"] = [delay - t for t, delay in p["départs"].values() if t < delay]
        early = Counter(round(t, 3) for t, delay in p["départs"].values() if t < delay)
        p["ensemble avant"] = max(early.values(), default=0) >= 2
    together = interval(openings, lambda p: p["ensemble avant"], rng)
    print(f"D-22, information : au moins deux départs au même pas, à tout moment de l'épisode "
          f"{pct(interval(openings, lambda p: p['ensemble'], rng))} ; suiveurs partis avant leur délai "
          f"{sum(len(p['avant']) for p in openings)} sur {sum(len(p['départs']) for p in openings)}")
    leads = {}
    for p in openings:
        leads.setdefault(p["match"], []).extend(p["avant"])
    cells = [v for v in leads.values() if v]
    medians = [quantile(sum(rng.choices(cells, k=len(cells)), []), 0.5) for _ in range(300)] if cells else []
    lead = quantile(sum(cells, []), 0.5), quantile(medians, 0.025), quantile(medians, 0.975)
    print(f"D-22, information : au moins deux départs au même pas avant leur délai, déplacés ou non {pct(together)} ; avance "
          f"médiane de ceux partis avant {lead[0]:.2f} s [{lead[1]:.2f} ; {lead[2]:.2f}]")
    turns = Counter()
    for m in results:
        turns.update(m["tours"])
    print("\nbase écran : prises de rôle suivies d'un demi-tour dans la seconde")
    for role in sorted({r for r, _ in turns}):
        print(f"  {role:14s} {turns[(role, 'prises')] / len(results):6.0f} prises par match, demi-tour "
              f"{100 * turns[(role, 'demi-tour')] / turns[(role, 'prises')]:.1f} %, arrêt "
              f"{100 * turns[(role, 'arrêt')] / turns[(role, 'prises')]:.1f} %")
    if cases:
        changed = [r for r in solved if r["change"] and "erreur" in r]
        picked = ([r for r in changed if r["côté"] > 2.0 > r["contraire"]][:3] + [r for r in changed if r["contraire"] > 1.0][:4]
                  + [r for r in judged if not r["écarté"]][:3] + [r for r in judged if not r["change"] and r["écarté"]][:2])
        print("\ncas à relire")
        for r in [r for k, r in enumerate(picked) if r not in picked[:k]][:cases]:
            print(f"  match {r['match']} t {r['t']:.1f} {r['famille']} {r['nom']} : {r['distance']:.1f} m, côté {r['côté']:.1f}, "
                  f"contraire {r['contraire']:.1f}, loi {r['référence'] - r['erreur']:.2f}, instrument {r['référence']:.2f}, "
                  f"B {r['référence'] - r['erreur B']:.2f}, change {r['change']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("serie")
    parser.add_argument("--processus", type=int, default=18)
    parser.add_argument("--cas", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args()
    with gzip.open(args.serie, "rb") as f:
        results = pickle.load(f)
    jobs = [d | {"match": m["match"]} for m in results for d in m["décisions"]]
    t0 = time.time()
    with ProcessPoolExecutor(args.processus) as pool:
        rows = list(pool.map(judge, jobs, chunksize=20))
    print(f"jugé en {time.time() - t0:.0f} s")
    report(results, rows, args.cas)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
