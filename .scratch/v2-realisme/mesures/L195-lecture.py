r"""Lecture des critères du `v2-realisme/L195` (seuils de la fiche, écrits avant le code) ; relevés seulement, PC.
Séries « avant » : moteur `256fb3e7` (porte 2), graines 0 à 99 ; `v2engine/` identique jusqu'à la base du ticket.

- ligne 2 (allers-retours de rôle en 2 s, défense en replacement, par minute) : au plus 2,68 ; ligne 6 (coulissement sur
  5 s) : au moins 0,2575 ; définitions de `scripts.porte` (porte 2) ;
- suivis repris après 0,1 s (`sonde_trace_sans_ballon`) : au plus 100 par match ; après 0,2 à 0,3 s : information ;
- D-21 (passes au sol, un seul adversaire sur la ligne, part non perdue ; dénominateur : ces passes, issue connue) :
  écart apparié au-dessus de - 0,032 ; IC à 95 % par bootstrap sur les matchs (`l164b_analyse`) ;
- information : réceptions de face, buts, tirs, face-à-face ; lignes 9 et 15 contre le `L188` et contre `236986c`.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L195-lecture.py PREFIXE (relevés PREFIXE-trace-100,
-suivi-100, -l99-100, -banc-100) ; `controle` : les séries « avant » contre elles-mêmes (validation du script)."""
import json
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.abspath(os.path.join(HERE, "..", "..", "..")), HERE]
from l164b_analyse import BOOT, SEED, ci, per_match  # noqa: E402
from scripts.porte import CHARGE, PORTES, POSTES, paired, values  # noqa: E402

AVANT = {"trace": "L54a-cand-trace-100", "suivi": "L54a-cand-suivi-100", "l99": "L54a-l99-100", "banc": "L57b-apres2-100"}


def path(name):
    return os.path.join(HERE, name + ".json")


def load(name):
    return json.load(open(path(name), encoding="utf-8"))


def show(label, a, b, rule=None):
    r, c, s = paired(a, b)
    verdict = "" if rule is None else (" ; TENU" if rule(c) else " ; MANQUÉ")
    lo, hi = s["ic95"]
    print(f"{label} : {r:.4g} -> {c:.4g} ; écart {s['moyenne']:+.3g} [{lo:+.3g} ; {hi:+.3g}]"
          f" ({s['moyenne'] / r:+.1%}) ; n = {s['n']}{verdict}")


def main(prefix):
    apres = dict(AVANT) if prefix == "controle" else {k: f"{prefix}-{k}-100" for k in AVANT}
    assert all("1 pas" in m["A1 suivi reprise après"] for m in load(AVANT["trace"])["matchs"]), "clé « 1 pas » absente"
    traces, suivis = [load(d["trace"]) for d in (AVANT, apres)], [load(d["suivi"]) for d in (AVANT, apres)]
    lines = {l.nom.split(".")[0]: l for l in PORTES["2"] if not l.info and l.nom.startswith(("2.", "6."))}
    show("ligne 2, au plus 2,68", *(values(d, lines["2"].extract) for d in traces), lambda c: c <= 2.68)
    show("ligne 6, au moins 0,2575", *(values(d, lines["6"].extract) for d in suivis), lambda c: c >= 0.2575)
    keys = Counter()
    for d in traces:
        for m in d["matchs"]:
            keys.update(m["A1 suivi reprise après"])
    for key in keys:
        rule = (lambda c: c <= 100.0) if key == "1 pas" else None  # un pas : 0,1 s
        show(f"suivis repris après {key}, par match", *({m["match"]: float(m["A1 suivi reprise après"].get(key, 0))
                                                        for m in d["matchs"]} for d in traces), rule)
    show("  dont pour 1 000 pas suivis (information)", *({m["match"]: 1000.0 * m["A1 suivi reprise après"].get("1 pas", 0)
                                                         / m["A1 suivi pas-receveur"] for m in d["matchs"]} for d in traces))
    base, after = per_match(path(AVANT["l99"])), per_match(path(apres["l99"]))
    seeds, rng = sorted(set(base) & set(after)), random.Random(SEED)

    def kept(d, ks):
        return sum(d[k]["g1_non_perdue"] for k in ks) / sum(d[k]["g1"] for k in ks)

    diffs = []
    for _ in range(BOOT):
        sample = [rng.choice(seeds) for _ in seeds]
        diffs.append(kept(after, sample) - kept(base, sample))
    gap = kept(after, seeds) - kept(base, seeds)
    print(f"D-21, écart au-dessus de - 0,032 : {kept(base, seeds):.4f} (n {sum(base[k]['g1'] for k in seeds)}) -> "
          f"{kept(after, seeds):.4f} (n {sum(after[k]['g1'] for k in seeds)}) ; écart {gap:+.4f} "
          f"[{ci(diffs)[0]:+.4f} ; {ci(diffs)[1]:+.4f}] ; {len(seeds)} matchs ; {'TENU' if gap > -0.032 else 'MANQUÉ'}")
    bancs = {"moteur d'avant": load(AVANT["banc"]), "L188": load("L188-apres-100"), "236986c": load("L142-cand-banc-100")}
    cand = load(apres["banc"])
    print("\nInformation, contre le moteur d'avant :")
    for key in ("buts par match", "tirs par équipe", "face-à-face : tirs par match", "gardien : face-à-face par match",
                *[k for k in cand["par match"] if k.startswith("réception") and "de face" in k and "part" in k]):
        show("  " + key, values(bancs["moteur d'avant"], key), values(cand, key))
    print("\nLignes 9 et 15 (D-82, dette n° 17) :")
    for key in ("pressings suivis d'une récupération en 5 s (part)", *[CHARGE + p for p in POSTES]):
        for name, doc in bancs.items():
            show(f"  {key}, contre {name}", values(doc, key), values(cand, key))
    prints = {k: {m["match"]: m["empreinte"] for m in load(apres[k])["matchs"]} for k in ("trace", "suivi", "l99")}
    same = sum(len({prints[k].get(g) for k in prints}) == 1 for g in prints["trace"])
    print(f"\nEmpreintes égales entre les sondes trace, suivi et L99 : {same} sur {len(prints['trace'])}")


if __name__ == "__main__":
    main(sys.argv[1])
