r"""Analyse du `L164b` (critères C1, C2 et rapport DEC-210, écrits au contrat avant la série).

C1 : lecteurs (tirage compris, champ `readers` de la sonde du `L99`) par passe au sol lancée (non lobée, non centrée,
lecteurs enregistrés), après contre base ; baisse attendue entre 35 et 55 % (prévision 44,7 %).
C2 : D-21, part non perdue des passes au sol frôlées par un seul adversaire (comptage g2 = 1, issue connue ; même
sélection que `l99_analyse.load`) ; IC à 95 % par bootstrap sur les matchs (2 000 tirages, graine 20261221).
Rapport : part des appels d'éligibilité du couloir où le ballon s'arrête avant le point (`l164b`, sonde du `L164b`).

Usage : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164b_analyse.py BASE.json APRES.json"""

from __future__ import annotations

import json
import random
import sys

BOOT = 2000
SEED = 20261221


def per_match(path):
    data = json.load(open(path, encoding="utf-8"))
    out = {}
    for m in data["matchs"]:
        ground = [r for r in m["rows"] if not r["lofted"] and not r["cross"]]
        launched = [r for r in ground if r["readers"] is not None]
        g1 = [r for r in ground if r["lost"] is not None and r["g2"] == 1]
        out[m["match"]] = {"passes": len(launched), "lecteurs": sum(len(r["readers"]) for r in launched),
                           "g1": len(g1), "g1_non_perdue": sum(1 for r in g1 if not r["lost"]),
                           "l164b": m.get("l164b")}
    return out


def ci(values):
    values = sorted(values)
    return values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1]


def main(base_path, after_path):
    base, after = per_match(base_path), per_match(after_path)
    seeds = sorted(set(base) & set(after))
    rng = random.Random(SEED)

    def readers_rate(d, keys):
        return sum(d[k]["lecteurs"] for k in keys) / max(1, sum(d[k]["passes"] for k in keys))

    def kept(d, keys):
        return sum(d[k]["g1_non_perdue"] for k in keys) / max(1, sum(d[k]["g1"] for k in keys))

    rb, ra = readers_rate(base, seeds), readers_rate(after, seeds)
    drops = []
    kb, ka, diffs = kept(base, seeds), kept(after, seeds), []
    boots_a = []
    for _ in range(BOOT):
        sample = [rng.choice(seeds) for _ in seeds]
        drops.append(1.0 - readers_rate(after, sample) / readers_rate(base, sample))
        boots_a.append(kept(after, sample))
        diffs.append(kept(after, sample) - kept(base, sample))
    print(f"matchs appariés : {len(seeds)}")
    print(f"C1 lecteurs par passe au sol : base {rb:.4f} ({sum(base[k]['passes'] for k in seeds)} passes) -> après "
          f"{ra:.4f} ({sum(after[k]['passes'] for k in seeds)} passes) ; baisse {1.0 - ra / rb:.1%} "
          f"[{ci(drops)[0]:.1%} ; {ci(drops)[1]:.1%}] ; fourchette 35 à 55 % : "
          f"{'TENU' if 0.35 <= 1.0 - ra / rb <= 0.55 else 'HORS FOURCHETTE'}")
    lo, hi = ci(boots_a)
    dlo, dhi = ci(diffs)
    print(f"C2 D-21 non perdue (g2 = 1) : base {kb:.4f} (n {sum(base[k]['g1'] for k in seeds)}) -> après {ka:.4f} "
          f"[{lo:.4f} ; {hi:.4f}] (n {sum(after[k]['g1'] for k in seeds)}) ; écart {ka - kb:+.4f} [{dlo:+.4f} ; {dhi:+.4f}]"
          f" ; exclut 0,585 : {'oui' if lo > 0.585 else 'non'} ; borne basse au-delà de 0,801 : "
          f"{'oui' if lo > 0.801 else 'non'}")
    lanes = sum((after[k]["l164b"] or {}).get("couloir", 0) for k in seeds)
    stops = sum((after[k]["l164b"] or {}).get("arret_avant", 0) for k in seeds)
    if lanes:
        print(f"rapport DEC-210 : appels du couloir {lanes}, ballon arrêté avant le point {stops} ({stops / lanes:.2%})"
              f" ; seuil de dette 2 % : {'au-delà' if stops / lanes > 0.02 else 'en deçà'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
