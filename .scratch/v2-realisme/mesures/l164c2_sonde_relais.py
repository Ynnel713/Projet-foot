r"""Sonde du `L164c2`, rejeu de l'alerte C4 (relais) : joue un match avec les compteurs de `l164c2_sonde_libre.py` et relève
en plus chaque relais réel de presseur (le presseur attribué à un même porteur change d'un pas à l'autre) : place du joueur
délogé et du nouveau par rapport au porteur, repos après effort (`rest_until`), et reprise si le délogé redevient presseur
du même porteur en 2 s ou moins, si le retour est lui-même un relais (porteur inchangé). « S'éloigne » : contre la place
du porteur à cet instant, sans sa vitesse ; « écart réel » : vitesse du porteur comprise (le presseur qui recule
devant un porteur lancé ne s'en éloigne pas). « Plus candidat » : le titulaire n'est plus parmi les joueurs que la règle compare
(central qui laisserait un trou). Lecture de l'état après `DefensiveRoles.update`, sans tirage ni changement.

À lancer à la racine du moteur mesuré :
  ...python.exe C:\simulafoot\.scratch\v2-realisme\mesures\l164c2_sonde_relais.py jouer 100 --debut 100 --processus 18 \
      --sortie F.pkl.gz [--empreintes SERIE.pkl.gz]
  ...python.exe ... lire AVANT.pkl.gz APRES.pkl.gz"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import l164c2_sonde_libre as free_ball  # noqa: E402  (importe `scripts.processus` et le moteur du dossier courant)

import argparse  # noqa: E402
import gzip  # noqa: E402
import pickle  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from v2engine.defense import PRESSEUR, DefensiveRoles  # noqa: E402

RETURN_S = 2.0  # reprise, comme au `L164c1`


def play(i: int) -> dict:
    changes, last, compared = [], {}, set()  # last : équipe -> (porteur, presseur) ; compared : joueurs comparés à ce pas
    real, real_keep = DefensiveRoles.update, DefensiveRoles._keep

    def _keep(self, previous, role, mate, free, point, best, *speed):
        if role == PRESSEUR:
            compared.update(p.name for p in free)
        return real_keep(self, previous, role, mate, free, point, best, *speed)

    def update(self, players, ball, bloc, now_s, situations=None, memory=None):
        compared.clear()
        out = real(self, players, ball, bloc, now_s, situations, memory)
        holder = self.pressed_holder
        if holder is None:
            last.clear()
            return out
        team = "away" if holder.team == "home" else "home"
        name = self.holders.get((PRESSEUR, holder.name))
        before = last.get(team)
        if name is not None and before is not None and before[0] == holder.name and before[1] != name:
            old = next((p for p in players if p.name == before[1]), None)
            new = next(p for p in players if p.name == name)
            if old is not None:
                changes.append({"t": now_s, "porteur": holder.name, "délogé": old.name, "nouveau": name,
                                "passe": ball.holder is None, "repos": self.rest_until.get(old.name, -1.0) > now_s,
                                "lecteur": old.name in ball.readers, "candidat": old.name in compared,
                                "distance": old.position.distance_to(holder.position),
                                "éloignement": free_ball.away_mps(old, holder.position),
                                "écart réel": free_ball.away_mps(old, holder.position, holder.velocity),
                                "porteur m/s": holder.velocity.length(),
                                "distance nouveau": new.position.distance_to(holder.position)})
        last.clear()
        if name is not None:
            last[team] = (holder.name, name)
        return out
    DefensiveRoles.update, DefensiveRoles._keep = update, _keep
    try:
        result = free_ball.play(i)
    finally:
        DefensiveRoles.update, DefensiveRoles._keep = real, real_keep
    return {**result, "relais": changes}


def summary(match: dict) -> dict:
    rows = match["relais"]
    out = {"relais du presseur": len(rows), "  sur repos": sum(r["repos"] for r in rows)}
    rest = [r for r in rows if not r["repos"]]
    out["  lit la passe"] = sum(r["lecteur"] for r in rest)
    rest = [r for r in rest if not r["lecteur"]]
    out["  plus candidat (couverture)"] = sum(not r["candidat"] for r in rest)
    rest = [r for r in rest if r["candidat"]]
    out["  passe en vol"] = sum(r["passe"] for r in rest)
    held = [r for r in rest if not r["passe"]]
    away = [r for r in held if r["éloignement"] > free_ball.AWAY_MPS]
    out["  au pied, délogé s'éloigne du porteur"] = len(away)
    out["    dont à 2 m ou moins"] = sum(r["distance"] <= 2.0 for r in away)
    out["    dont à 2 m, écart réel de moins de 1 m/s"] = sum(
        r["distance"] <= 2.0 and r["écart réel"] <= free_ball.AWAY_MPS for r in away)
    out["    dont à plus de 5 m"] = sum(r["distance"] > 5.0 for r in away)
    out["  au pied, délogé ne s'éloigne pas"] = len(held) - len(away)
    out["  (dont) nouveau plus loin de 3 m ou plus"] = sum(r["distance nouveau"] - r["distance"] >= 3.0 for r in held)
    out["reprises en 2 s ou moins"] = sum(
        any(s["nouveau"] == r["délogé"] and s["porteur"] == r["porteur"] and 0 < s["t"] - r["t"] <= RETURN_S for s in rows) for r in rows)
    return out


def read(paths: list[str]) -> None:
    series = []
    for path in paths:
        with gzip.open(path, "rb") as f:
            series.append({m["match"]: summary(m) for m in pickle.load(f)})
    before, after = series
    games = sorted(set(before) & set(after))
    print(f"relais réels du presseur, par match ({len(games)} matchs)")
    for key in before[games[0]]:
        x, y = [before[g][key] for g in games], [after[g][key] for g in games]
        gaps, mean = [b - a for a, b in zip(x, y)], statistics.mean(x)
        half = 1.96 * statistics.stdev(gaps) / len(games) ** 0.5
        band = max(0.05 * mean, half)  # DEC-155
        print(f"  {key:40s} {mean:7.1f} -> {statistics.mean(y):7.1f}  ({statistics.mean(gaps):+.1f} ± {half:.1f} ; "
              f"{100 * statistics.mean(gaps) / max(mean, 1e-9):+.0f} %), {'HORS' if abs(statistics.mean(gaps)) > band else 'dans la bande'}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("jouer", "lire"))
    parser.add_argument("arguments", nargs="+")
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=18)
    parser.add_argument("--sortie")
    parser.add_argument("--empreintes")
    args = parser.parse_args()
    if args.mode == "lire":
        read(args.arguments)
        return 0
    games, started = range(args.debut, args.debut + int(args.arguments[0])), time.time()
    with ProcessPoolExecutor(min(args.processus, len(games))) as pool:
        results = list(pool.map(play, games))
    with gzip.open(args.sortie, "wb") as f:
        pickle.dump(results, f)
    print(f"{len(results)} matchs en {time.time() - started:.0f} s, moteur {os.getcwd()}")
    if args.empreintes:
        with gzip.open(args.empreintes, "rb") as f:
            known = {m["match"]: m["empreinte"] for m in pickle.load(f)}
        same = [known.get(r["match"]) == r["empreinte"] for r in results]
        print(f"empreintes égales à la référence : {sum(same)} sur {len(same)}")
        return 0 if all(same) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
