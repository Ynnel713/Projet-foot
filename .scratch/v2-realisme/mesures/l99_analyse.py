r"""Analyse du `L99` (DEC-203) : validation de la sonde (C8), puis pivots M, P, E, C (C6), repère réel R1 / R2 (C7).

Usage :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l99_analyse.py valider L99-sonde-100.json [--plat plat.json]
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l99_analyse.py pivots L99-sonde-100.json L99-reel.json
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l99_analyse.py main|complements L99-sonde2-100.json
Intervalles : bootstrap sur les matchs (2 000 tirages, graine 20261221), percentiles 2,5 et 97,5."""

from __future__ import annotations

import json
import random
import sys
from collections import defaultdict

BOOT = 2000
SEED = 20261221


def load(path):
    data = json.load(open(path, encoding="utf-8"))
    rows = [r for m in data["matchs"] for r in m["rows"]]
    return data, [r for r in rows if r["lost"] is not None and not r["lofted"] and not r["cross"]]


def grp(n):
    return min(n, 3)


def boot(per_match, stat):
    """`per_match` : {match: agrégats} ; `stat(liste d'agrégats)` -> valeur. Renvoie (valeur, bas, haut)."""
    keys = sorted(per_match)
    value = stat([per_match[k] for k in keys])
    rng = random.Random(SEED)
    draws = []
    for _ in range(BOOT):
        sample = [per_match[rng.choice(keys)] for _ in keys]
        try:
            draws.append(stat(sample))
        except ZeroDivisionError:
            continue
    draws.sort()
    return value, draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws)) - 1]


def agg(rows, key, fields):
    """{match: {groupe: {champ: somme, 'n': effectif}}}."""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for r in rows:
        g = key(r)
        if g is None:
            continue
        cell = out[r["m"]][g]
        cell["n"] += 1
        for name, fn in fields.items():
            cell[name] += fn(r)
    return out


def total(sample, groups, field):
    n = sum(s[g]["n"] for s in sample for g in groups)
    return sum(s[g][field] for s in sample for g in groups) / n


def fmt(v):
    return f"{v[0]:+.4f} [{v[1]:+.4f} ; {v[2]:+.4f}]"


def counted(r, band=2.0):
    return [o for o in r["opp"] if 3.0 < o["along"] < r["d"] and o["gap"] < band]


def hit(r, o):
    return 1.0 if (r["first"] == o["n"] and r["how"] == "contact") else 0.0


def tercile_fn(values):
    """Groupes de DEC-198 : terciles, un ex aequo sur une borne va au groupe du dessous ; dégénérescence (bornes égales
    ou groupe extrême vide) : trois groupes autour du point de masse (valeur commune des bornes)."""
    v = sorted(values)
    q1, q2 = v[len(v) // 3], v[2 * len(v) // 3]
    low = sum(1 for x in v if x <= q1)
    high = sum(1 for x in v if x > q2)
    if q1 == q2 or low == 0 or high == 0:
        print(f"  (terciles dégénérés : repli autour du point de masse {q1})")
        return lambda x: 0 if x < q1 else 1 if x == q1 else 2
    return lambda x: 0 if x <= q1 else 1 if x <= q2 else 2


def along_strata(R):
    """Terciles d'avancée des adversaires comptés à 2 m (DEC-204, point 3)."""
    return tercile_fn([o["along"] for r in R for o in counted(r)])


def mh(sample, strata, g1, g0):
    """Différence de risque de Mantel-Haenszel (part `hit`) entre les groupes g1 et g0, sur les strates."""
    num = den = 0.0
    for s in strata:
        n1 = sum(x[(s, g1)]["n"] for x in sample)
        n0 = sum(x[(s, g0)]["n"] for x in sample)
        if n1 == 0 or n0 == 0:
            continue
        w = n1 * n0 / (n1 + n0)
        num += w * (sum(x[(s, g1)]["hit"] for x in sample) / n1 - sum(x[(s, g0)]["hit"] for x in sample) / n0)
        den += w
    return num / den


def cut_first(r):
    """Premier toucheur adverse de la passe perdue au contact : compté dans la bande, lecteur hors bande, autre."""
    if not r["lost"] or r["how"] != "contact" or r["first"] is None:
        return None
    if any(o["n"] == r["first"] for o in counted(r)):
        return "bande"
    if r["readers"] and r["first"] in r["readers"]:
        return "lecteur hors bande"
    return "autre"


# --- validation (C8) ----------------------------------------------------------------------------------------
def valider(path, flat=None):
    data, R = load(path)
    print(f"{len(data['matchs'])} matchs ; passes au sol résolues {len(R)}")
    by_g = agg(R, lambda r: grp(r["g2"]), {"nl": lambda r: 1.0 - r["lost"]})
    print("part non perdue par groupe (2 m) :")
    for g in range(4):
        v = boot(by_g, lambda s, g=g: total(s, [g], "nl"))
        print(f"  groupe {g}{'+' if g == 3 else ''} : n {sum(m[g]['n'] for m in by_g.values()):.0f}  "
              f"{v[0]:.4f} [{v[1]:.4f} ; {v[2]:.4f}]")
    w = boot(by_g, lambda s: total(s, [0], "nl") - total(s, [2, 3], "nl"))
    print(f"TÉMOIN décroissance non perdue(0) - non perdue(2+) : {fmt(w)}  -> {'OK' if w[1] > 0 else 'ÉCHEC'}")
    # DEC-204, point 2 : reproduction de la condition de `pass_readers` (contrôles durs)
    readers = not_elig = 0
    elig_n = elig_read = 0
    p_sum = p_var = 0.0
    for r in R:
        names = set(r["readers"] or ())
        by_name = {o["n"]: o for o in r["opp"]}
        for name in names:
            readers += 1
            if name not in by_name or not by_name[name].get("elig"):
                not_elig += 1
        for o in r["opp"]:
            if o.get("elig"):
                elig_n += 1
                elig_read += o["n"] in names
                p_sum += o["p_read"]
                p_var += o["p_read"] * (1.0 - o["p_read"])
    share, expected = elig_read / elig_n, p_sum / elig_n
    half = 1.96 * p_var ** 0.5 / elig_n
    print(f"REPRODUCTION lecteurs éligibles : {readers - not_elig} sur {readers}  -> {'OK' if not_elig == 0 else 'ÉCHEC'}")
    ok = abs(share - expected) <= half
    print(f"REPRODUCTION part lue parmi les éligibles {share:.4f} (n {elig_n}) ; attendue {expected:.4f} "
          f"[{expected - half:.4f} ; {expected + half:.4f}]  -> {'OK' if ok else 'ÉCHEC'}")
    # DEC-204, point 4 : contrôle positif par la marge d'avance, lecteurs éligibles comptés, strates d'avancée
    strata = along_strata(R)
    items = [(r, o) for r in R for o in counted(r) if o.get("elig") and r["readers"] and o["n"] in r["readers"]]
    margin_of = tercile_fn([o["marge"] for _, o in items])
    cells = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for r, o in items:
        key = (strata(o["along"]), margin_of(o["marge"]))
        cells[r["m"]][key]["n"] += 1
        cells[r["m"]][key]["hit"] += hit(r, o)
    for s in range(3):
        for g in range(3):
            n = sum(m[(s, g)]["n"] for m in cells.values())
            x = sum(m[(s, g)]["hit"] for m in cells.values())
            print(f"  strate d'avancée {s} tercile de marge {g} : n {n:6.0f}  premier au contact {x / max(n, 1):.4f}")
    c = boot(cells, lambda s_: mh(s_, range(3), 2, 0))
    print(f"CONTRÔLE POSITIF marge forte - faible (Mantel-Haenszel) : {fmt(c)}  -> {'OK' if c[1] > 0 else 'ÉCHEC'}")
    linked = sum(r["dec"] is not None for r in R)
    print(f"passes reliées à leur décision : {linked} sur {len(R)} ; lecteurs renseignés "
          f"{sum(r['readers'] is not None for r in R)}")
    if flat:
        rows = [r for m in data["matchs"] for r in m["rows"]]
        json.dump(rows, open(flat, "w", encoding="utf-8"))
        print(f"fichier plat pour L38b-analyse.py controler : {flat}")


def main_hand(path, n=10, seed=7):
    """10 passes tirées (graine fixe) pour la vérification à la main : groupe 2+ d'abord."""
    _, R = load(path)
    rng = random.Random(seed)
    pool = [r for r in R if r["g2"] >= 2]
    for r in rng.sample(pool, n // 2) + rng.sample([r for r in R if r["g2"] < 2], n - n // 2):
        print(json.dumps({k: r[k] for k in ("m", "t0", "d", "team", "receiver", "g2", "g4", "s2", "readers", "first",
                                            "first_t", "lost", "received", "how", "chance", "keep_cut")},
                         ensure_ascii=False))
        for o in counted(r, 4.0):
            print("   ", json.dumps(o, ensure_ascii=False))
        print("    dec", json.dumps({k: v for k, v in (r["dec"] or {}).items() if k != "alts"}, ensure_ascii=False),
              "alts", (r["dec"] or {}).get("alts", [])[:6])


# --- pivots (C6, C7) ----------------------------------------------------------------------------------------
def pivots(path, real_path=None):
    data, R = load(path)
    print(f"{len(data['matchs'])} matchs ; passes au sol résolues {len(R)}")
    for band_key in ("g2", "g4", "g2_aim"):
        by_g = agg(R, lambda r, k=band_key: grp(r[k]),
                   {"p": lambda r: r["chance"], "nl": lambda r: 1.0 - r["lost"], "rec": lambda r: 1.0 * r["received"],
                    "pc": lambda r: 1.0 - r["keep_cut"],
                    "oc": lambda r: 1.0 if cut_first(r) is not None else 0.0})
        n_all = sum(c["n"] for m in by_g.values() for c in m.values())
        print(f"\n=== Comptage {band_key} ===")
        for g in range(4):
            n = sum(m[g]["n"] for m in by_g.values())
            e = boot(by_g, lambda s, g=g: total(s, [g], "p") - total(s, [g], "nl"))
            print(f"  groupe {g}{'+' if g == 3 else ' '} part jouée {n / n_all:.4f} (n {n:.0f})  évaluée "
                  f"{boot(by_g, lambda s, g=g: total(s, [g], 'p'))[0]:.4f}  non perdue "
                  f"{boot(by_g, lambda s, g=g: total(s, [g], 'nl'))[0]:.4f}  E_mod {fmt(e)}  coupe prévue "
                  f"{boot(by_g, lambda s, g=g: total(s, [g], 'pc'))[0]:.4f} observée "
                  f"{boot(by_g, lambda s, g=g: total(s, [g], 'oc'))[0]:.4f}")
        piv = boot(by_g, lambda s: (total(s, [2, 3], "p") - total(s, [2, 3], "nl")) - (total(s, [0], "p") - total(s, [0], "nl")))
        print(f"  PIVOT M  E_mod(2+) - E_mod(0) : {fmt(piv)}")
    # porte / file
    pf = agg([r for r in R if r["g2"] >= 2], lambda r: "porte" if len(set(r["s2"])) > 1 else "file",
             {"p": lambda r: r["chance"], "nl": lambda r: 1.0 - r["lost"]})
    for k in ("porte", "file"):
        n = sum(m[k]["n"] for m in pf.values())
        print(f"  2+ {k:5s} n {n:5.0f}  E_mod {fmt(boot(pf, lambda s, k=k: total(s, [k], 'p') - total(s, [k], 'nl')))}")
    # strates de longueur et de densité
    def length(r):
        return "<10" if r["d"] < 10 else "10-25" if r["d"] <= 25 else ">25"
    dens = sorted(r["dens"] for r in R)
    t1, t2 = dens[len(dens) // 3], dens[2 * len(dens) // 3]

    def density(r):
        return "bas" if r["dens"] < t1 else "moyen" if r["dens"] < t2 else "haut"
    for label, fn in (("longueur", length), (f"densité (terciles {t1}, {t2})", density)):
        print(f"\n--- strate {label} ---")
        for s in sorted({fn(r) for r in R}):
            sub = [r for r in R if fn(r) == s]
            by_g = agg(sub, lambda r: grp(r["g2"]), {"p": lambda r: r["chance"], "nl": lambda r: 1.0 - r["lost"]})
            n_all = len(sub)
            n2 = sum(m[g]["n"] for m in by_g.values() for g in (2, 3))
            try:
                piv = boot(by_g, lambda s_: (total(s_, [2, 3], "p") - total(s_, [2, 3], "nl"))
                           - (total(s_, [0], "p") - total(s_, [0], "nl")))
                print(f"  {s:6s} n {n_all:6d}  part 2+ {n2 / n_all:.4f}  PIVOT M {fmt(piv)}")
            except ZeroDivisionError:
                print(f"  {s:6s} n {n_all:6d}  part 2+ {n2 / n_all:.4f}  (effectif insuffisant)")
    # P : perception, groupes à la décision
    D = [r for r in R if r["dec"] is not None]
    by_p = agg(D, lambda r: grp(r["dec"]["g2_t"]), {"e": lambda r: r["dec"]["p_vu"] - r["dec"]["p_vrai"]})
    print("\n=== P (perception, groupe à la décision) ===")
    for g in range(4):
        print(f"  groupe {g} n {sum(m[g]['n'] for m in by_p.values()):.0f}  E_perc "
              f"{fmt(boot(by_p, lambda s, g=g: total(s, [g], 'e')))}")
    print(f"  PIVOT P  E_perc(2+) - E_perc(0) : {fmt(boot(by_p, lambda s: total(s, [2, 3], 'e') - total(s, [0], 'e')))}")
    # E : exécution
    # E (DEC-204, point 5) : éligibles lecteurs contre non-lecteurs, par strate d'avancée
    strata = along_strata(R)
    cells = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for r in R:
        for o in counted(r):
            if not o.get("elig"):
                continue
            reader = 1 if (r["readers"] and o["n"] in r["readers"]) else 0
            key = (strata(o["along"]), reader)
            cells[r["m"]][key]["n"] += 1
            cells[r["m"]][key]["hit"] += hit(r, o)
    print("\n=== E (exécution, adversaires comptés à 2 m, éligibles à la lecture) ===")
    q = {}
    for s in range(3):
        n1 = sum(m[(s, 1)]["n"] for m in cells.values())
        n0 = sum(m[(s, 0)]["n"] for m in cells.values())
        r1 = sum(m[(s, 1)]["hit"] for m in cells.values()) / max(n1, 1)
        r0 = sum(m[(s, 0)]["hit"] for m in cells.values()) / max(n0, 1)
        q[s] = max(0.0, r1 - r0)
        print(f"  strate {s} : lecteurs n {n1:.0f} premier {r1:.4f} ; non-lecteurs n {n0:.0f} premier {r0:.4f}")
    print(f"  lecteurs - non-lecteurs (Mantel-Haenszel) : {fmt(boot(cells, lambda s_: mh(s_, range(3), 1, 0)))}")

    def stay(r):
        p = 1.0
        for o in counted(r):
            if o.get("elig") and not (r["readers"] and o["n"] in r["readers"]):
                p *= 1.0 - q[strata(o["along"])]
        return p
    by_e = agg(R, lambda r: grp(r["g2"]), {"d": lambda r: (1.0 - r["lost"]) * (1.0 - stay(r)),
                                           "any": lambda r: 1.0 if (not r["lost"] and stay(r) < 1.0) else 0.0})
    for g in range(4):
        print(f"  groupe {g}  Δ_exec {fmt(boot(by_e, lambda s, g=g: total(s, [g], 'd')))}  part non perdue avec au "
              f"moins un éligible non lecteur {boot(by_e, lambda s, g=g: total(s, [g], 'any'))[0]:.4f}")
    print(f"  PIVOT E  Δ_exec(2+) - Δ_exec(0-1) : "
          f"{fmt(boot(by_e, lambda s: total(s, [2, 3], 'd') - total(s, [0, 1], 'd')))}")
    # C : choix
    def alt(r, seen=False):
        dec = r["dec"]
        ref = dec["seen_value"] if seen and dec["seen_value"] is not None else dec["value"]
        return 1.0 if any(a[2] <= 1 and (a[1] if seen else a[0]) >= ref for a in dec["alts"]) else 0.0
    by_c = agg(D, lambda r: "2+" if r["dec"]["g2_t"] >= 2 else "0-1",
               {"alt": alt, "alt_vu": lambda r: alt(r, True), "best": lambda r: 1.0 * r["dec"]["best"],
                "unseen": lambda r: 1.0 if r["dec"]["unseen_free"] > 0 else 0.0})
    print("\n=== C (choix, groupe à la décision) ===")
    for g in ("0-1", "2+"):
        print(f"  {g:3s} n {sum(m[g]['n'] for m in by_c.values()):.0f}  décalage réel "
              f"{boot(by_c, lambda s, g=g: total(s, [g], 'alt'))[0]:.4f}  décalage vu "
              f"{boot(by_c, lambda s, g=g: total(s, [g], 'alt_vu'))[0]:.4f}  meilleur choix "
              f"{boot(by_c, lambda s, g=g: total(s, [g], 'best'))[0]:.4f}  coéquipier libre non vu "
              f"{boot(by_c, lambda s, g=g: total(s, [g], 'unseen'))[0]:.4f}")
    print(f"  PIVOT C  décalage réel 2+ - 0-1 : {fmt(boot(by_c, lambda s: total(s, ['2+'], 'alt') - total(s, ['0-1'], 'alt')))}")
    print(f"           décalage vu   2+ - 0-1 : {fmt(boot(by_c, lambda s: total(s, ['2+'], 'alt_vu') - total(s, ['0-1'], 'alt_vu')))}")
    if real_path:
        real(R, real_path)


def real(R, path):
    rows = json.load(open(path, encoding="utf-8"))["passes"]
    print(f"\n=== Repère réel (SkillCorner, {len({r['m'] for r in rows})} matchs, {len(rows)} passes) ===")
    for z in ("1.0", "2.0"):
        ground = [r for r in rows if r["air"][z] is False]
        unknown = sum(1 for r in rows if r["air"][z] is None)
        ok = [r for r in ground if r["outcome"] == "successful"]
        by = agg(ok, lambda r: "2+" if r["g2"] >= 2 else "0-1", {"x": lambda r: 0.0})
        r1 = boot(by, lambda s: sum(x["2+"]["n"] for x in s) / sum(x["2+"]["n"] + x["0-1"]["n"] for x in s))
        print(f"  tri à {z} m : passes au sol {len(ground)} (hauteur inconnue {unknown})")
        print(f"   R1 réel : part des passes réussies de groupe 2+ {r1[0]:.4f} [{r1[1]:.4f} ; {r1[2]:.4f}]")
        clean = [r for r in ok if r["undetected"] == 0]
        byc = agg(clean, lambda r: "2+" if r["g2"] >= 2 else "0-1", {"x": lambda r: 0.0})
        r1c = boot(byc, lambda s: sum(x["2+"]["n"] for x in s) / sum(x["2+"]["n"] + x["0-1"]["n"] for x in s))
        print(f"   R1 réel sans joueur non détecté à 8 m : {r1c[0]:.4f} [{r1c[1]:.4f} ; {r1c[2]:.4f}]")
        byg = agg(ground, lambda r: grp(r["g2"]), {"ok": lambda r: 1.0 if r["outcome"] == "successful" else 0.0})
        for g in range(4):
            n = sum(m[g]["n"] for m in byg.values())
            if n:
                v = boot(byg, lambda s, g=g: total(s, [g], "ok"))
                print(f"   R2 réel groupe {g} n {n:5.0f}  réussie {v[0]:.4f} [{v[1]:.4f} ; {v[2]:.4f}]")
    allp = agg(rows, lambda r: grp(r["g2"]), {"ok": lambda r: 1.0 if r["outcome"] == "successful" else 0.0})
    for g in range(4):
        n = sum(m[g]["n"] for m in allp.values())
        if n:
            print(f"   R2 réel sans tri groupe {g} n {n:5.0f}  réussie {boot(allp, lambda s, g=g: total(s, [g], 'ok'))[0]:.4f}")
    rec = [r for r in R if r["received"]]
    by = agg(rec, lambda r: "2+" if r["g2"] >= 2 else "0-1", {"x": lambda r: 0.0})
    m1 = boot(by, lambda s: sum(x["2+"]["n"] for x in s) / sum(x["2+"]["n"] + x["0-1"]["n"] for x in s))
    print(f"  R1 moteur : part des passes reçues de groupe 2+ {m1[0]:.4f} [{m1[1]:.4f} ; {m1[2]:.4f}]")
    byg = agg(R, lambda r: grp(r["g2"]), {"rec": lambda r: 1.0 * r["received"], "nl": lambda r: 1.0 - r["lost"]})
    for g in range(4):
        v = boot(byg, lambda s, g=g: total(s, [g], "rec"))
        print(f"   R2 moteur groupe {g}  reçue {v[0]:.4f} [{v[1]:.4f} ; {v[2]:.4f}]  non perdue "
              f"{boot(byg, lambda s, g=g: total(s, [g], 'nl'))[0]:.4f}")


def complements(path):
    """Compléments descriptifs (Fred, niveau 1, sans verdict ; produit `L99-complements.log`) : chaîne additive sur une
    seule population (groupe à la décision) : perçue - issue = perception (p_vu - p_vrai) + délai décision -> départ
    (p_vrai - p_lancement) + modèle (p_lancement - non perdue) ; test sélection / défaut approché sur les VALEURS (la
    chance des options non jouées n'est pas stockée) : écart valeur vue - valeur réelle des options 2+ jouées et non
    jouées, et des options de groupe 0 non jouées (moyenne seulement pour ces dernières)."""
    _, R = load(path)
    R = [r for r in R if r["dec"]]
    for label, keep in (("0", lambda r: r["dec"]["g2_t"] == 0), ("2+", lambda r: r["dec"]["g2_t"] >= 2)):
        sub = [r for r in R if keep(r)]
        n = len(sub)
        pv = sum(r["dec"]["p_vu"] for r in sub) / n
        pr = sum(r["dec"]["p_vrai"] for r in sub) / n
        pl = sum(r["chance"] for r in sub) / n
        ob = sum(1 - r["lost"] for r in sub) / n
        print(label, n, "P", round(pv - pr, 4), "D", round(pr - pl, 4), "M", round(pl - ob, 4), "total", round(pv - ob, 4))
    played = [r["dec"]["seen_value"] - r["dec"]["value"] for r in R
              if r["dec"]["g2_t"] >= 2 and r["dec"]["seen_value"] is not None]
    other = [a[1] - a[0] for r in R for a in r["dec"]["alts"] if a[2] >= 2]
    free = [a[1] - a[0] for r in R for a in r["dec"]["alts"] if a[2] == 0]
    mean = lambda xs: sum(xs) / len(xs)  # noqa: E731
    print("ecart valeur vue-reelle : 2+ jouees", len(played), round(mean(played), 5), " 2+ non jouees", len(other),
          round(mean(other), 5), " 0 non jouees", len(free), round(mean(free), 5))
    print("part >0 : jouees", round(sum(x > 0 for x in played) / len(played), 3), " non jouees",
          round(sum(x > 0 for x in other) / len(other), 3), " 0 non jouees", round(sum(x > 0 for x in free) / len(free), 3))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "valider":
        valider(sys.argv[2], sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == "--plat" else None)
    elif mode == "main":
        main_hand(sys.argv[2])
    elif mode == "complements":
        complements(sys.argv[2])
    else:
        pivots(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
