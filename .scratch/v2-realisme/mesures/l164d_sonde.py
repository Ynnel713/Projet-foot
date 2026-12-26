r"""Sonde du `L164d`, étape 1 (aucun code moteur). Joue un match avec les compteurs de `l164c2_sonde_relais.py` et relève :
- M1 : à chaque choix du presseur et du couvreur (`DefensiveRoles._keep`), ce que donnerait la règle « rencontre » (temps
  pour rejoindre la cible en mouvement, `meeting_s`) sur les mêmes joueurs, le même titulaire et le même instant ;
- M3 : les mètres au-dessus de 19,8 km/h des centraux, par rôle (`cerveau.think`).
Lecture seule : ni tirage, ni changement (empreintes comparées à la série du moteur).

À lancer à la racine du moteur mesuré :
  ...python.exe C:\simulafoot\.scratch\v2-realisme\mesures\l164d_sonde.py valider
  ...python.exe ... jouer 100 --processus 18 --sortie F.pkl.gz --empreintes SERIE.pkl.gz [--sans-m1]
  ...python.exe ... m1 APRES.pkl.gz [--debut 0 --fin 50]
  ...python.exe ... m3 AVANT.pkl.gz APRES.pkl.gz"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import l164c2_sonde_relais as relays  # noqa: E402  (importe `scripts.processus` et le moteur du dossier courant)

import argparse  # noqa: E402
import gzip  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from v2engine import defense, match, movement  # noqa: E402
from v2engine.defense import COUVERTURE, PRESSEUR, DefensiveRoles, in_zone  # noqa: E402
from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402

STEP_S = match.TICK_SECONDS  # grille de recherche : le pas du moteur, comme `anticipation.meeting_point`
CONTACT_M, AWAY_MPS, RETURN_S = 2.0, relays.free_ball.AWAY_MPS, relays.RETURN_S  # mêmes définitions que le rejeu du L164c2
FAST_MPS = 19.8 / 3.6  # seuil de `scripts.v2_indicators`
DRAWS = 4000


def can_be_at(player, point: Vec2, t: float) -> bool:
    """`player` peut-il être en `point` À l'instant `t` (et non y être passé avant) ? Même modèle que `time_to_reach_s` :
    élan contraire freiné d'abord, puis disque atteignable de `first_pass_s`, lu à l'instant `t`."""
    v = player.velocity
    x, y = point.x - player.position.x, point.y - player.position.y
    length = math.hypot(x, y)
    if length < 1e-9:  # à sa place : il doit s'arrêter et revenir
        along, side = -v.length(), 0.0
    else:
        along, side = (v.x * x + v.y * y) / length, abs(v.x * y - v.y * x) / length
    if along < 0.0:
        brake_s = -along / movement.decel_max_mps2(movement.effective_rating(player, "Agility"))
        ahead, drift = length - 0.5 * along * brake_s, side * brake_s
        length, t = math.hypot(ahead, drift), t - brake_s
        if t < 0.0:
            return False
        along, side = -side * drift / length, side * ahead / length
    tau = movement.accel_tau_s(player.acceleration)
    gain = tau * (1.0 - math.exp(-t / tau))
    return math.hypot(length - along * gain, side * gain) <= movement.reachable_speed_mps(player) * (t - gain) + 1e-9


def meeting_s(player, place: Vec2, velocity: Vec2, grid_s: float = STEP_S) -> float:
    """Premier instant T où `player` peut être à la place de la cible à cet instant, `place + velocity × T` bornée au
    terrain : grille d'un pas de moteur, puis dichotomie. Cible immobile : `time_to_reach_s`, à l'identique."""
    speed = velocity.length()
    if speed < 1e-9:
        return movement.time_to_reach_s(player, place)
    ceiling = max(player.velocity.length(), movement.reachable_speed_mps(player))

    def there(t: float) -> bool:
        return can_be_at(player, clamp_to_pitch(place + velocity * t), t)
    low = 0.0
    high = grid_s * math.floor(player.position.distance_to(place) / (ceiling + speed) / grid_s)  # jamais avant
    while not there(high):
        low, high = high, high + grid_s
    for _ in range(20):  # 0,1 s / 2^20
        middle = 0.5 * (low + high)
        low, high = (low, middle) if there(middle) else (middle, high)
    return high


def keeps(incumbent, best, arrival) -> bool:
    """Même règle que `DefensiveRoles._keep`, sur les temps `arrival`."""
    return arrival[incumbent.name] <= arrival[best.name] + defense.reaction_delay_s(best)


def shadow_presser(fresh, holder, places, goal, pool, free, incumbent, velocity):
    """Presseur que choisirait la règle « rencontre » : même filtre (`_press_pool`), même titulaire, autres temps."""
    arrival = {p.name: meeting_s(p, holder.position, velocity) for p in fresh}
    limit = min(arrival.values()) + defense.PRESS_ZONE_MARGIN_S
    candidates = fresh if not places else [p for p in fresh if p.name in places and arrival[p.name] <= limit
                                           and in_zone(p.name, places, holder.position, goal)] or fresh
    best = min(candidates, key=lambda p: arrival[p.name])
    if incumbent is None or incumbent.name not in arrival:
        return best
    # titulaire hors du groupe et non ajouté par le moteur (tous les joueurs sans couverture) : il ne compte que dans le groupe
    barred = incumbent not in pool and incumbent not in free and incumbent not in candidates
    return incumbent if not barred and keeps(incumbent, best, arrival) else best


def shadow_cover(covers, spot, incumbent, velocity):
    arrival = {p.name: meeting_s(p, spot, velocity) for p in covers}
    best = min(covers, key=lambda p: arrival[p.name])
    return incumbent if incumbent is not None and keeps(incumbent, best, arrival) else best


def play(job) -> dict:
    i, with_m1 = job
    events, asked, wishes = [], {}, {}
    context = {"t": 0.0, "tenu": False}
    choices, checks = Counter(), Counter()
    fast, last_role, centers = defaultdict(float), {}, set()
    real_update, real_keep, real_pool, real_think = (DefensiveRoles.update, DefensiveRoles._keep,
                                                     DefensiveRoles._press_pool, match.think)

    def update(self, players, ball, bloc, now_s, situations=None, memory=None):
        context.update(t=now_s, tenu=ball.holder is not None)
        return real_update(self, players, ball, bloc, now_s, situations, memory)

    def _press_pool(fresh, holder, places, goal):
        pool = real_pool(fresh, holder, places, goal)
        asked["presseur"] = (fresh, holder, places, goal, pool)
        return pool

    def _keep(self, previous, role, mate, free, point, best, *speed):
        out = real_keep(self, previous, role, mate, free, point, best, *speed)
        if role not in (PRESSEUR, COUVERTURE):
            return out
        t, holder = context["t"], self.pressed_holder
        name = previous.get((role, mate))
        moving = holder.velocity.length() >= 1e-9
        choices[role] += 1
        verify = choices[role] % 97 == 0  # contrôle : cible immobile, la règle doit rendre le choix du moteur
        shadow = out
        for velocity, kind in ((holder.velocity, "règle"), (Vec2(0.0, 0.0), "contrôle")):
            if kind == "règle" and not moving or kind == "contrôle" and not verify:
                continue
            if role == PRESSEUR:
                fresh, carrier, places, goal, pool = asked["presseur"]
                incumbent = next((p for p in fresh if p.name == name), None)
                found = shadow_presser(fresh, carrier, places, goal, pool, free, incumbent, velocity)
            else:
                incumbent = next((p for p in free if p.name == name), None)
                found = shadow_cover(free, point, incumbent, velocity)
            if kind == "règle":
                shadow = found
            else:
                checks["contrôles"] += 1
                checks["égaux"] += found.name == out.name
        if name is None:
            choices[role + ", premier choix différent"] += shadow.name != out.name
            return out
        old = next((p for p in free if p.name == name), None)
        relay, wish = out.name != name, shadow.name != name
        new_wish = wish and t - wishes.get((role, mate, name), -9.0) > 1.5 * STEP_S
        if wish:
            wishes[(role, mate, name)] = t
        if relay or new_wish:
            events.append({"t": t, "rôle": role, "porteur": mate, "titulaire": name, "réel": out.name, "règle": shadow.name,
                           "tenu": context["tenu"], "candidat": old is not None, "relais": relay, "nouveau souhait": new_wish,
                           "distance": old.position.distance_to(point) if old is not None else None,
                           "éloignement": relays.free_ball.away_mps(old, point) if old is not None else None,
                           "porteur m/s": holder.velocity.length()})
        return out

    def think(player, *args, **kwargs):
        intention = real_think(player, *args, **kwargs)
        if player.poste == "DC":
            centers.add(player.name)
            speed = player.velocity.length()  # course du pas précédent, rôle du pas précédent
            if speed > FAST_MPS:
                fast[last_role.get(player.name, "début")] += speed * STEP_S
            last_role[player.name] = intention.role
        return intention
    match.think = think
    if with_m1:
        DefensiveRoles.update, DefensiveRoles._keep, DefensiveRoles._press_pool = update, _keep, staticmethod(_press_pool)
    try:
        result = relays.play(i)
    finally:
        DefensiveRoles.update, DefensiveRoles._keep = real_update, real_keep
        DefensiveRoles._press_pool, match.think = staticmethod(real_pool), real_think
    result.pop("décisions")  # situations du chasseur, inutiles ici
    return {**result, "choix": events, "nombre de choix": dict(choices), "contrôles": dict(checks),
            "centraux": len(centers), "course rapide": dict(fast)}


def contact(e: dict) -> bool:
    """Relais au contact (repère 64,2 du `L164c2`) : ballon tenu, titulaire candidat à 2 m ou moins du point (porteur, ou
    place de couverture) et qui s'en éloigne à plus de 1 m/s, vitesse du porteur non comptée."""
    return e["tenu"] and e["candidat"] and e["distance"] <= CONTACT_M and e["éloignement"] > AWAY_MPS


def tally(events: list[dict], role: str) -> Counter:
    out, avoided = Counter(), {}
    for e in (e for e in events if e["rôle"] == role):
        key = (e["porteur"], e["règle"])
        if e["relais"]:
            kept = e["candidat"] and e["règle"] == e["titulaire"]
            out["relais"] += 1
            out["évités"] += kept
            out["au contact"] += contact(e)
            out["au contact, évités"] += contact(e) and kept
            if kept:
                avoided[(e["porteur"], e["titulaire"])] = e["t"]
        elif e["nouveau souhait"]:
            # la règle voudrait revenir au titulaire qu'elle n'aurait pas délogé : ce relais n'existerait pas
            if e["t"] - avoided.get(key, -9.0) <= RETURN_S:
                out["retours"] += 1
                continue
            out["créés"] += 1
            out["créés à 2 m ou moins"] += bool(e["tenu"] and e["candidat"] and e["distance"] <= CONTACT_M)
    return out


def share(cells: list[Counter], top, bottom: str, rng) -> tuple[float, float, float]:
    def ratio(picked):
        return sum(top(c) for c in picked) / max(1, sum(c[bottom] for c in picked))
    draws = sorted(ratio(rng.choices(cells, k=len(cells))) for _ in range(DRAWS))
    return ratio(cells), draws[round(0.025 * (DRAWS - 1))], draws[round(0.975 * (DRAWS - 1))]


def load(path: str) -> list[dict]:
    with gzip.open(path, "rb") as f:
        return pickle.load(f)


def read_m1(path: str, first: int, last: int) -> None:
    games, rng = [m for m in load(path) if first <= m["match"] < last], random.Random(20260923)
    checks = sum((Counter(m["contrôles"]) for m in games), Counter())
    print(f"M1, matchs {first} à {last - 1} ({len(games)}) ; contrôle cible immobile : {checks['égaux']} sur {checks['contrôles']}")
    for role in (PRESSEUR, COUVERTURE):
        cells = [tally(m["choix"], role) for m in games]
        total, n = sum(cells, Counter()), len(games)
        print(f"{role}, par match : " + " ; ".join(f"{k} {total[k] / n:.1f}" for k in (
            "relais", "évités", "au contact", "au contact, évités", "créés", "créés à 2 m ou moins", "retours")))
        for label, top, bottom in (
                ("M1, part nette évitée au contact", lambda c: c["au contact, évités"] - c["créés à 2 m ou moins"], "au contact"),
                ("  sans retirer les créés", lambda c: c["au contact, évités"], "au contact"),
                ("  retours comptés comme créés", lambda c: c["au contact, évités"] - c["créés à 2 m ou moins"] - c["retours"], "au contact"),
                ("  tous relais, part nette", lambda c: c["évités"] - c["créés"], "relais")):
            value, low, high = share(cells, top, bottom, rng)
            verdict = "" if not label.startswith("M1") else " : CODER" if low >= 0.5 else " : NE PAS CODER" if high < 0.5 else " : AMBIGU"
            print(f"  {label:36s} {100 * value:6.1f} % [{100 * low:.1f} ; {100 * high:.1f}]{verdict}")


def read_m3(before: str, after: str) -> None:
    series = [{m["match"]: m for m in load(path)} for path in (before, after)]
    games = sorted(set(series[0]) & set(series[1]))

    def per_player(m, role=None):
        return (sum(m["course rapide"].values()) if role is None else m["course rapide"].get(role, 0.0)) / m["centraux"]
    gap = statistics.mean(per_player(series[1][g]) - per_player(series[0][g]) for g in games)
    print(f"M3, course rapide des centraux (m par joueur, {len(games)} matchs), écart total {gap:+.1f}")
    rows = []
    for role in {r for s in series for m in s.values() for r in m["course rapide"]}:
        x, y = ([per_player(s[g], role) for g in games] for s in series)
        gaps = [b - a for a, b in zip(x, y)]
        rows.append((statistics.mean(gaps), role, statistics.mean(x), statistics.mean(y),
                     1.96 * statistics.stdev(gaps) / len(gaps) ** 0.5))
    for mean, role, x, y, half in sorted(rows, reverse=True):
        print(f"  {role:28s} {x:6.1f} -> {y:6.1f}  ({mean:+5.1f} ± {half:.1f}), {100 * mean / (gap or 1e-9):+4.0f} % de l'écart")


def _real_run_s(p, place, u, aims: int = 72, radius: float = 0.15) -> float:
    """Meilleure course du vrai `step`, à direction constante puis visant la cible à partir d'un instant quelconque."""
    best = math.inf
    for k in range(aims):
        aim = Vec2(math.cos(2 * math.pi * k / aims), math.sin(2 * math.pi * k / aims))
        for hold in (0.0, 0.2, 0.4, 0.8, 99.0):
            state, t = p, 0.0
            while t < min(best, 14.0):
                target = clamp_to_pitch(place + u * t)
                state = movement.step(state, 0.05, state.position + aim * 40.0 if t < hold else target, 0.0,
                                      target_velocity=Vec2(0.0, 0.0) if t < hold else u)
                t += 0.05
                if state.position.distance_to(clamp_to_pitch(place + u * t)) <= radius:
                    best = t
    return best


def validate() -> int:
    """La recherche contre une grille de 0,002 s, la cible immobile, et la vraie course du moteur (`step`)."""
    from tests.test_v2_l164c2_virage import _player
    rng, gaps, still = random.Random(1), [], 0.0
    situations = []
    for _ in range(400):
        p = _player((rng.uniform(-7, 7), rng.uniform(-5, 5)), agility=rng.randint(20, 95))
        place = Vec2(50.0 + rng.uniform(-12, 12), 34.0 + rng.uniform(-12, 12))
        situations.append((p, place, Vec2(rng.uniform(-7, 7), rng.uniform(-5, 5))))
    for p, place, velocity in situations:
        gaps.append(meeting_s(p, place, velocity) - meeting_s(p, place, velocity, 0.002))
        still = max(still, abs(meeting_s(p, place, Vec2(0.0, 0.0)) - movement.time_to_reach_s(p, place)))
    print(f"400 situations, grille de 0,1 s contre 0,002 s : écart de plus de 0,01 s dans {sum(abs(g) > 0.01 for g in gaps)}, "
          f"pire {max(gaps):.2f} s ; cible immobile : {still:.1e} s")
    real = [(meeting_s(*s), _real_run_s(*s), movement.time_to_reach_s(s[0], s[1])) for s in situations[:120]]
    for label, k in (("rencontre", 0), ("point fixe (aujourd'hui)", 2)):
        errors = sorted(r[k] - r[1] for r in real if r[1] < 14.0)
        print(f"  {label:26s} moins la vraie course : médiane {statistics.median(errors):+.2f} s, 10e et 90e centiles "
              f"{errors[len(errors) // 10]:+.2f} et {errors[9 * len(errors) // 10]:+.2f} s ({len(errors)} situations)")
    for label, v, place, u in (("recule devant le porteur", (-5.0, 0.0), Vec2(51.5, 34.0), Vec2(-6.0, 0.0)),
                               ("court avec lui", (-6.0, 0.0), Vec2(51.5, 35.0), Vec2(-6.0, 0.0)),
                               ("vraiment dépassé", (0.0, 0.0), Vec2(48.0, 34.0), Vec2(-7.0, 0.0)),
                               ("porteur face à lui", (0.0, 0.0), Vec2(60.0, 34.0), Vec2(-6.0, 0.0))):
        p = _player(v)
        print(f"  {label:26s} rencontre {meeting_s(p, place, u):.2f} s ; vraie course {_real_run_s(p, place, u):.2f} s ; "
              f"point fixe (aujourd'hui) {movement.time_to_reach_s(p, place):.2f} s")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("valider", "jouer", "m1", "m3"))
    parser.add_argument("arguments", nargs="*")
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--fin", type=int, default=50)
    parser.add_argument("--processus", type=int, default=18)
    parser.add_argument("--sortie")
    parser.add_argument("--empreintes")
    parser.add_argument("--sans-m1", action="store_true")
    args = parser.parse_args()
    if args.mode == "valider":
        return validate()
    if args.mode == "m1":
        read_m1(args.arguments[0], args.debut, args.fin)
        return 0
    if args.mode == "m3":
        read_m3(*args.arguments)
        return 0
    games, started = range(args.debut, args.debut + int(args.arguments[0])), time.time()
    with ProcessPoolExecutor(min(args.processus, len(games))) as pool:
        results = list(pool.map(play, [(i, not args.sans_m1) for i in games]))
    with gzip.open(args.sortie, "wb") as f:
        pickle.dump(results, f)
    print(f"{len(results)} matchs en {time.time() - started:.0f} s, moteur {os.getcwd()}")
    known = {m["match"]: m["empreinte"] for m in load(args.empreintes)}
    same = [known.get(r["match"]) == r["empreinte"] for r in results]
    print(f"empreintes égales à la référence : {sum(same)} sur {len(same)}")
    return 0 if all(same) else 1


if __name__ == "__main__":
    sys.exit(main())
