"""Lecture de la série ATT-01 (DEC-115) : métrique déclarée par attribut, écart apparié haut - bas, IC 95 % Student,
écart relatif, classement visible / jaune / rouge / non mesuré, contrôle du forçage inopérant.
Usage : python .scratch/methode/mesures/att01_analyse.py att01-serie.jsonl"""
import json
import statistics
import sys

T95_9 = 2.262  # Student, 9 degrés de liberté


def part_perdue(t, o):
    return 1.0 - t["passes réussies (part)"]


def ratio(a, b):
    return a / b if b else float("nan")


def first_touch(t, o):
    return ratio(t["contrôles ratés"], t["passes"] * t["passes réussies (part)"])


def finition(t, o):
    xg = t["buts sur tir"] - t["buts moins qualité des tirs"]
    return ratio(t["buts sur tir"], xg)


def gardien(t, o):  # buts encaissés / xG concédé : les tirs de l'adversaire
    xg = o["buts sur tir"] - o["buts moins qualité des tirs"]
    return ratio(o["buts sur tir"], xg)


def hors_surface(t, o):
    return ratio(t["tirs hors surface"], t["tirs"])


def champ(nom):
    return lambda t, o: t[nom]


METRIQUES = {  # attribut -> (métrique, sens attendu : +1 haut plus élevé, -1 haut plus faible)
    "Passing": (part_perdue, -1), "First Touch": (first_touch, -1), "Dribbling": (champ("pertes en conduite"), -1),
    "Flair": (champ("gestes du duel"), +1), "Tackling": (champ("tacles gagnés"), +1), "Aggression": (champ("fautes"), +1),
    "Decisions": (champ("écart au meilleur choix (moyenne)"), -1),
    "Vision": (champ("écart au meilleur choix (moyenne)"), -1), "Anticipation": (champ("interceptions"), +1),
    "Finishing": (finition, +1), "Long Shots": (hors_surface, +1), "Work Rate": ("temps de pressing par match (s)", +1),
    "Off the Ball": ("appels par joueur", +1), "Reflexes": (gardien, -1), "One on Ones": (gardien, -1),
    "Handling": (gardien, -1),
}
TEMOINS = ("passes", "tirs", "buts sur tir")


def valeur(r, niveau, metrique):
    t, o = (r["tally"]["haut"], r["tally"]["bas"]) if niveau == "haut" else (r["tally"]["bas"], r["tally"]["haut"])
    if isinstance(metrique, str):
        return r["profil"].get(f"profil {niveau} : {metrique}", float("nan"))
    return metrique(t, o)


def main(path):
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    par_attr = {}
    for r in rows:
        par_attr.setdefault(r["attribut"], []).append(r)
    print("| Attribut | Métrique | Haut (80) | Bas (20) | Écart haut - bas [IC 95 %] | Écart relatif | Matchs | Inopérant | Classement |")
    print("|---|---|---|---|---|---|---|---|---|")
    for attr, (metrique, sens) in METRIQUES.items():
        rs = sorted(par_attr.get(attr, []), key=lambda r: r["match"])
        paires = [(valeur(r, "haut", metrique), valeur(r, "bas", metrique)) for r in rs]
        paires = [(h, b) for h, b in paires if h == h and b == b]
        # forçage inopérant : les deux matchs d'une affiche (rôles inversés) identiques sur tout le relevé par équipe
        par_affiche = {}
        for r in rs:
            par_affiche.setdefault(r["match"] // 2, {})[r["haute"]] = r
        def par_equipe(r):
            return {r["haute"]: r["tally"]["haut"], ("away" if r["haute"] == "home" else "home"): r["tally"]["bas"]}
        inop = all(len(d) == 2 and par_equipe(d["home"]) == par_equipe(d["away"]) for d in par_affiche.values()) and par_affiche
        nom = metrique if isinstance(metrique, str) else metrique.__name__
        if len(paires) < 2:
            print(f"| {attr} | {nom} | — | — | — | — | {len(paires)} | {'oui' if inop else 'non'} | non mesuré |")
            continue
        gaps = [h - b for h, b in paires]
        m = statistics.fmean(gaps)
        half = T95_9 * statistics.stdev(gaps) / len(gaps) ** 0.5 if len(gaps) == 10 else float("nan")
        hm, bm = statistics.fmean(h for h, _ in paires), statistics.fmean(b for _, b in paires)
        rel = m / ((hm + bm) / 2) if (hm + bm) else float("nan")
        lo, hi = m - half, m + half
        bon = (lo > 0) if sens > 0 else (hi < 0)
        mauvais = (hi < 0) if sens > 0 else (lo > 0)
        if inop:
            cl = "non mesuré (inopérant)"
        elif bon and abs(rel) >= 0.15:
            cl = "visible"
        elif mauvais:
            cl = "rouge"
        else:
            cl = "jaune" + (" (sens établi)" if bon else "")
        print(f"| {attr} | {nom} | {hm:.4g} | {bm:.4g} | {m:+.4g} [{lo:+.4g} ; {hi:+.4g}] | {rel:+.1%} | {len(paires)} | "
              f"{'oui' if inop else 'non'} | {cl} |")
    print()
    print("Témoins (jamais critères), moyenne par équipe et par match, haut / bas :")
    for attr in METRIQUES:
        rs = par_attr.get(attr, [])
        if rs:
            print(f"- {attr} : " + " ; ".join(
                f"{k} {statistics.fmean(r['tally']['haut'][k] for r in rs):.2f} / {statistics.fmean(r['tally']['bas'][k] for r in rs):.2f}"
                for k in TEMOINS))


if __name__ == "__main__":
    main(sys.argv[1])
