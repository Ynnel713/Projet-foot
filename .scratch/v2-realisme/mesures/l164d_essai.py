r"""`L164d`, étape 1 : la règle « rencontre » branchée par la sonde, moteur du dépôt non modifié. Les matchs divergent.
Variantes : `aucune` (moteur actuel) ; `tout` (le presseur et le couvreur sont choisis et gardés au temps de rencontre) ;
`titulaire` (candidats au point fixe d'aujourd'hui, seule la comparaison avec le titulaire, `_keep`, lit la rencontre) ;
`titulaire-presseur` (la même, pour le presseur seul) ; `toujours` (contrôle positif de G3, règle volontairement mauvaise :
le presseur en place encore candidat n'est jamais délogé).

  ...python.exe .scratch\v2-realisme\mesures\l164d_essai.py jouer VARIANTE N --debut D --processus P --sortie F.pkl.gz
  ...python.exe ... lire AVANT.pkl.gz APRES.pkl.gz"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import l164d_sonde as probe  # noqa: E402  (importe `scripts.processus` et le moteur du dossier courant)

import argparse  # noqa: E402
import gzip  # noqa: E402
import pickle  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from v2engine import anticipation, defense  # noqa: E402
from v2engine.defense import COUVERTURE, PRESSEUR, DefensiveRoles  # noqa: E402


BEATEN_M, CLOSER_M = 1.0, 2.0  # seuils de mesure de G3 (contrôleur de sonde), déclarés à la fiche


def left_behind(roles, players, ball, holder, presser, now_s) -> bool:
    """G3 : presseur dépassé (plus loin de son but que le porteur, de plus de 1 m) alors qu'un partenaire disponible, côté
    but, est plus près du porteur d'au moins 2 m. Positions seules : la loi testée n'y entre pas."""
    goal, place = defense.own_goal(presser.team), holder.position
    depth = place.distance_to(goal)
    if presser.position.distance_to(goal) <= depth + BEATEN_M:
        return False
    limit = presser.position.distance_to(place) - CLOSER_M
    return any(q.team == presser.team and q.poste != "GK" and q is not presser and not roles.resting(q, now_s)
               and q.name not in ball.readers and q.position.distance_to(goal) < depth
               and q.position.distance_to(place) <= limit for q in players)


def play(job) -> dict:
    i, variant = job
    state = {"roles": None, "spot": None, "keep": False}
    cover, last = Counter(), {}
    real_reading = anticipation.reading_point

    def reading_point(start, velocity, aim, opponent):
        """C2 des lecteurs, à chaque appel (un sur 113 dans `l164c1_sonde.py`) : admis à lire en courant à contresens."""
        out = real_reading(start, velocity, aim, opponent)
        path = aim - start
        length = path.length()
        if length >= 1e-9 and velocity.length() >= 1e-9:
            u, rel = path * (1.0 / length), opponent.position - start
            point = start + u * min(length, max(0.0, rel.x * u.x + rel.y * u.y))
            if opponent.position.distance_to(point) <= anticipation.READING_LANE_M:
                cover["dans le couloir"] += 1
                cover["lecteurs admis"] += out is not None
                cover["lecteurs à contresens"] += out is not None and probe.relays.free_ball.away_mps(
                    opponent, point) > probe.AWAY_MPS
        return out
    real_arrival, real_side, real_keep, real_update = (defense.arrival_time_s, defense._goal_side, DefensiveRoles._keep,
                                                       DefensiveRoles.update)

    def goal_side(point, goal, distance):
        spot = real_side(point, goal, distance)
        holder = state["roles"].pressed_holder if state["roles"] is not None else None
        if distance == defense.COVER_DEPTH_M and holder is not None and point is holder.position:
            state["spot"] = spot
        return spot

    def arrival(player, point, *velocity):  # `velocity` : moteur du `L164d` codé, où `aucune` est ce moteur tel quel
        holder = state["roles"].pressed_holder if state["roles"] is not None else None
        if holder is None or point is not holder.position and point is not state["spot"]:
            return real_arrival(player, point, *velocity)
        if variant == "tout" or variant.startswith("titulaire") and state["keep"]:
            return probe.meeting_s(player, point, holder.velocity)
        return real_arrival(player, point, *velocity)

    def keep(self, previous, role, mate, free, point, best, *speed):
        if variant == "toujours" and role == PRESSEUR:
            incumbent = next((p for p in free if p.name == previous.get((role, mate))), None)
            if incumbent is not None:
                self.holders[(role, mate)] = incumbent.name
                return incumbent
        state["keep"] = role == PRESSEUR or role == COUVERTURE and variant == "titulaire"
        try:
            out = real_keep(self, previous, role, mate, free, point, best, *speed)
        finally:
            state["keep"] = False
        if role == COUVERTURE and previous.get((role, mate)) is not None:
            cover["relais du couvreur"] += previous[(role, mate)] != out.name
        return out

    def update(self, players, ball, bloc, now_s, situations=None, memory=None):
        state.update(roles=self, spot=None)
        try:
            out = real_update(self, players, ball, bloc, now_s, situations, memory)
        finally:
            state["roles"] = None
        holder = self.pressed_holder
        if holder is not None and ball.holder is not None:  # G1 : le presseur en place s'éloigne-t-il vraiment du porteur ?
            name = self.holders.get((PRESSEUR, holder.name))
            presser = next((p for p in players if p.name == name), None)
            if presser is not None:
                cover["pas pressés"] += 1
                cover["pas où il s'éloigne"] += probe.relays.free_ball.away_mps(
                    presser, holder.position, holder.velocity) > probe.AWAY_MPS
                cover["pas où il est dépassé"] += left_behind(self, players, ball, holder, presser, now_s)
        return out
    defense.arrival_time_s, defense._goal_side = arrival, goal_side
    DefensiveRoles._keep, DefensiveRoles.update = keep, update
    anticipation.reading_point = reading_point
    try:
        result = probe.play((i, False))
    finally:
        defense.arrival_time_s, defense._goal_side = real_arrival, real_side
        DefensiveRoles._keep, DefensiveRoles.update = real_keep, real_update
        anticipation.reading_point = real_reading
    return {**result, "couvreur": dict(cover)}


BEHIND = "presseur dépassé, partenaire mieux placé (% pas)"


def summary(m: dict) -> dict:
    out = probe.relays.summary(m)
    out["relais hors contact (information)"] = out["relais du presseur"] - out[CONTACT]
    out["relais du couvreur"] = m["couvreur"].get("relais du couvreur", 0)
    out["presseur qui s'éloigne vraiment (% des pas)"] = 100.0 * m["couvreur"]["pas où il s'éloigne"] / m["couvreur"]["pas pressés"]
    out[BEHIND] = 100.0 * m["couvreur"]["pas où il est dépassé"] / m["couvreur"]["pas pressés"]
    out["course rapide des centraux (m)"] = sum(m["course rapide"].values()) / m["centraux"]
    return out


CONTACT = "    dont à 2 m ou moins"
GUARDS = (("K2", "reprises en 2 s ou moins"), ("G1", "presseur qui s'éloigne vraiment (% des pas)"),
          ("G2", "relais du couvreur"), ("G2", "relais du presseur"), ("G3", BEHIND))


def read(before: str, after: str, first: int = 0) -> None:
    a, b = ({m["match"]: summary(m) for m in probe.load(p) if m["match"] >= first} for p in (before, after))
    games = sorted(set(a) & set(b))
    print(f"par match, {len(games)} matchs, graines {games[0]} à {games[-1]}")

    def gap(key, factor=1.0):  # écart moyen contre `factor` x la base, demi-intervalle à 95 %, base
        gaps = [b[g][key] - factor * a[g][key] for g in games]
        return statistics.mean(gaps), 1.96 * statistics.stdev(gaps) / len(games) ** 0.5, statistics.mean(a[g][key] for g in games)
    for key in a[games[0]]:
        mean, half, base = gap(key)
        print(f"  {key:44s} {base:7.1f} -> {base + mean:7.1f}  ({mean:+.1f} ± {half:.1f})")
    mean, half, base = gap(CONTACT, 0.5)
    print(f"K1  au contact, après moins la moitié d'avant : {mean:+.1f} ± {half:.1f} : {'TENU' if mean + half <= 0 else 'MANQUÉ'}")
    for label, key in (*GUARDS, ("(information)", "relais hors contact (information)")):
        mean, half, base = gap(key)
        band = max(0.05 * base, half)  # DEC-155
        print(f"{label}  {key} : {mean:+.2f}, bande ± {band:.2f} : {'TENU' if mean <= band else 'MANQUÉ'}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("jouer", "lire"))
    parser.add_argument("arguments", nargs="+")
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=18)
    parser.add_argument("--sortie")
    parser.add_argument("--empreintes", help="série .pkl.gz du même moteur")
    args = parser.parse_args()
    if args.mode == "lire":
        read(*args.arguments[:2], first=args.debut)
        return 0
    variant, n = args.arguments[0], int(args.arguments[1])
    assert variant in ("aucune", "tout", "titulaire", "titulaire-presseur", "toujours"), variant
    games, started = range(args.debut, args.debut + n), time.time()
    with ProcessPoolExecutor(min(args.processus, n)) as pool:
        results = list(pool.map(play, [(i, variant) for i in games]))
    with gzip.open(args.sortie, "wb") as f:
        pickle.dump(results, f)
    print(f"{variant} : {n} matchs en {time.time() - started:.0f} s, moteur {os.getcwd()}")
    if args.empreintes:
        known = {m["match"]: m["empreinte"] for m in probe.load(args.empreintes)}
        same = sum(known.get(r["match"]) == r["empreinte"] for r in results)
        print(f"empreintes égales à la référence : {same} sur {n}")
        return 0 if same == n else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
