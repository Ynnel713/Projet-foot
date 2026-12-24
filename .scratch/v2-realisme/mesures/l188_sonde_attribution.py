r"""Diagnostic du `L188` (étape 1, mesure seule, DEC-213, M1 de Fred) : la poursuite d'une passe adverse non lue
(rôle `BALLON_LIBRE` pendant une passe adverse en vol qui a un receveur) explique-t-elle la baisse des pressings suivis
d'une récupération en 5 s et de la course rapide MDC du `L164b` ?

Rejoue chaque match comme `bench_series` (`measure_v2.run`, vrai collecteur d'indicateurs), avec des enveloppes sans
tirage :
  - `cerveau.interpret` : dernier rôle de chaque joueur et contexte du ballon (A passe adverse en vol avec receveur,
    B passe de son équipe en vol, C ballon libre, D porteur) ; prises du rôle `BALLON_LIBRE` en contexte A, classées
    « éligible au tirage raté » (le joueur avait un point de lecture de la passe en cours, `reading_point`, mais le
    tirage d'Anticipation ne l'a pas retenu) ou « non éligible » ;
  - `match.pass_readers` : éligibles (`anticipation.reading_point` non nul, aucun tirage) et lecteurs retenus de la
    passe en cours ;
  - `Collector._pressing` : chaque récupération comptée au numérateur « pressings suivis d'une récupération en 5 s »
    est créditée au canal du joueur qui prend le ballon, lu sur son dernier rôle avant de devenir porteur
    (L : LECTURE ; A : BALLON_LIBRE en contexte A ; C : BALLON_LIBRE en contexte C ; R : rôle de défense attribué ;
    O : autre) ; mètres au-dessus de 19,8 km/h des MDC, par rôle courant (même calcul que `hi_by`) ; gains du ballon
    pendant une passe adverse par un éligible de cette passe, par canal et par tiers d'Anticipation.

Validité (DEC-185) : numérateur de la sonde égal au compteur du collecteur, match par match ; empreintes (indicateurs
du match) identiques à la série de référence ; prises du contexte A comparées à la sonde des chasseurs du `L164b`.

Usage (à la racine du moteur mesuré, base dans un worktree) :
  .venv\Scripts\python.exe <chemin>\l188_sonde_attribution.py 100 --processus 18 --json sortie.json"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(1, os.path.join(os.getcwd(), "src"))

import scripts.processus  # noqa: E402,F401  (en premier : mémoire par processus, L159)

import argparse  # noqa: E402
import json  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from scripts import v2_indicators  # noqa: E402
from scripts.bench_series import _numeric  # noqa: E402
from scripts.measure_v2 import report, run  # noqa: E402
from v2engine import anticipation, cerveau, match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.defense import COMPENSATION, COUVERTURE, MARQUAGE, PRESSEUR, ZONE_SURFACE  # noqa: E402

NUM = "pressings suivis d'une récupération en 5 s"
DEFENCE_ROLES = {PRESSEUR, COUVERTURE, MARQUAGE, COMPENSATION, ZONE_SURFACE}
TIERS = ((0.0, 55.0, "[0 ; 55["), (55.0, 70.0, "[55 ; 70["), (70.0, 1e9, "[70 ; +["))  # strates usuelles des profils


def _tier(rating: float) -> str:
    return next(label for low, high, label in TIERS if low <= rating < high)


def _eligible(start, velocity, aim, opponent) -> bool:
    """Éligibilité à la lecture selon la loi du moteur mesuré, sans tirage : `anticipation.reading_point` (depuis le
    `L164b`) ; sinon (base `9416403c`), le critère en ligne de l'ancienne `pass_readers` (couloir, vitesse de pointe,
    ballon à vitesse constante), recopié à l'identique."""
    if hasattr(anticipation, "reading_point"):
        return anticipation.reading_point(start, velocity, aim, opponent) is not None
    from v2engine.movement import max_speed_mps
    path, speed = aim - start, velocity.length()
    length = path.length()
    if length < 1e-9 or speed < 1e-9:
        return False
    direction = path * (1.0 / length)
    rel = opponent.position - start
    along = min(length, max(0.0, rel.x * direction.x + rel.y * direction.y))
    point = start + direction * along
    if opponent.position.distance_to(point) > anticipation.READING_LANE_M:
        return False
    return opponent.position.distance_to(point) / max_speed_mps(effective_rating(opponent, "Pace")) <= along / speed


def _context(player, ball) -> str:
    if ball.holder is None and ball.receiver is not None:
        return "A" if ball.last_pass_team not in (None, player.team) else "B"
    return "C" if ball.holder is None else "D"


def _channel(role: str | None, ctx: str | None) -> str:
    if role == cerveau.LECTURE:
        return "L"
    if role == cerveau.BALLON_LIBRE:
        return "A" if ctx == "A" else "C"
    if role in DEFENCE_ROLES:
        return "R"
    return "O"


def play(i: int) -> dict:
    count, metres = Counter(), Counter()
    last: dict[str, tuple[str, str]] = {}  # dernier rôle (hors porteur) et contexte, par joueur
    current: dict[str, str] = {}  # rôle au dernier appel, par joueur
    pas = {"team": None, "eligible": set(), "readers": set()}  # passe en cours (dernier appel de pass_readers)
    real_interpret, real_readers, real_pressing = cerveau.interpret, match.pass_readers, v2_indicators.Collector._pressing

    def interpret(player, ball, *args, **kwargs):
        role = real_interpret(player, ball, *args, **kwargs)
        if player.poste != "GK":
            ctx = _context(player, ball)
            if role == cerveau.BALLON_LIBRE and current.get(player.name) != role:
                count[f"prises BALLON_LIBRE, contexte {ctx}"] += 1
                if ctx == "A":
                    kind = ("éligible au tirage raté" if player.name in pas["eligible"] - pas["readers"]
                            else "lecteur" if player.name in pas["readers"] else "non éligible")
                    count[f"prises BALLON_LIBRE, contexte A : {kind}"] += 1
            current[player.name] = role
            if role != cerveau.PORTEUR:
                last[player.name] = (role, ctx)
        return role

    def readers(start, velocity, aim, opponents):
        eligible = {o.name for o in opponents if _eligible(start, velocity, aim, o)}
        chosen = real_readers(start, velocity, aim, opponents)
        pas["team"] = "away" if opponents and opponents[0].team == "home" else "home"
        pas["eligible"], pas["readers"] = eligible, set(chosen)
        for o in opponents:
            if o.name in eligible:
                count[f"éligibles, Anticipation {_tier(effective_rating(o, 'Anticipation'))}"] += 1
        count["passes au sol avec lecture calculée"] += 1
        return chosen

    def pressing(self, now_s, players, ball, by_name, dt):
        before = self.count[NUM]
        holder_before = getattr(self, "_l188_holder", None)
        real_pressing(self, now_s, players, ball, by_name, dt)
        holder = by_name.get(ball.holder) if ball.holder else None
        if self.count[NUM] > before:
            role, ctx = last.get(holder.name, (None, None)) if holder is not None else (None, None)
            count[f"numérateur, canal {_channel(role, ctx)}"] += 1
            count["numérateur (sonde)"] += 1
        # gain du ballon pendant une passe adverse par un éligible de cette passe (double comptage d'Anticipation)
        if holder is not None and holder.name != holder_before and holder_before is None and pas["team"] is not None \
                and holder.team != pas["team"] and holder.name in pas["eligible"]:
            role, ctx = last.get(holder.name, (None, None))
            tier = _tier(effective_rating(holder, "Anticipation"))
            count[f"gains par un éligible, canal {_channel(role, ctx)}, Anticipation {tier}"] += 1
            count[f"gains par un éligible, canal {_channel(role, ctx)}"] += 1
        self._l188_holder = holder.name if holder is not None else None
        for p in players:
            if p.poste == "MDC":
                v = p.velocity.length()
                if v > v2_indicators.HIGH_INTENSITY_MPS:
                    role, ctx = current.get(p.name), _context(p, ball)
                    label = f"{role} {ctx}" if role == cerveau.BALLON_LIBRE else str(role)
                    metres[label] += v * dt
                    metres["total"] += v * dt

    cerveau.interpret, match.pass_readers, v2_indicators.Collector._pressing = interpret, readers, pressing
    try:
        c = run(1, start=i)
    finally:
        cerveau.interpret, match.pass_readers, v2_indicators.Collector._pressing = (
            real_interpret, real_readers, real_pressing)
    count["numérateur (collecteur)"] = c.count[NUM]
    count["pressings (collecteur)"] = c.count["pressings"]
    return {"match": i, "compte": dict(count), "metres_mdc": dict(metres), "indicateurs": _numeric(report(c))}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json", required=True)
    args = parser.parse_args()
    seeds = range(args.debut, args.debut + args.matchs)
    with ProcessPoolExecutor(max_workers=max(1, min(args.processus, args.matchs))) as pool:
        results = list(pool.map(play, seeds))
    total, metres = Counter(), Counter()
    for r in results:
        total.update(r["compte"])
        metres.update(r["metres_mdc"])
    n = len(results)
    for key in sorted(total):
        print(f"{key} : {total[key] / n:.2f} par match")
    for key in sorted(metres):
        print(f"MDC au-dessus de 19,8 km/h, rôle {key} : {metres[key] / n:.1f} m par match")
    gaps = sum(r["compte"].get("numérateur (sonde)", 0) != r["compte"].get("numérateur (collecteur)", 0) for r in results)
    print(f"matchs où le numérateur de la sonde diffère du collecteur : {gaps}")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": results}, f)


if __name__ == "__main__":
    main()
