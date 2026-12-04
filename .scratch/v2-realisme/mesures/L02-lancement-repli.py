"""Mesure de lancement du L02 (10m1) : après une perte dans le jeu, quand le ballon est-il « contenu » (définition du
26/11/2026 : passe adverse en retrait d'au moins 3 m, réception en reculant, ou porteur adverse pressé à 3 m ou moins
depuis T s sans progresser ni passer), pour T = 1,0 et 1,5 s ; et où se tient l'équipe qui a perdu par rapport au
ballon (dernier défenseur, centre), à la perte puis 2 et 4 s après. Lecture seule, par l'observer du match."""
import random
import statistics
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match

SEED = 20260923
WINDOW_S = 8.0
PRESSED_M, BACKWARD_PASS_M, BACKWARD_MPS, PROGRESS_M = 3.0, 3.0, 0.5, 1.0
THRESHOLDS = (1.0, 1.5)


def prog(team, x):  # distance à son propre but
    return x if team == "home" else 105.0 - x


def zone(p):
    return "tiers défensif" if p < 35 else "tiers médian" if p < 70 else "tiers offensif"


def one(k):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(SEED + k)
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    st = {"owner": None, "ep": None}
    done = []

    def close(ep):
        done.append(ep)
        st["ep"] = None

    def obs(now_s, players, ball, scoring):
        ep = st["ep"]
        if scoring or ball.restart is not None:
            if ep:
                close(ep)
            st["owner"] = ball.restart.team if ball.restart is not None else None
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is not None and st["owner"] is not None and holder.team != st["owner"] and holder.poste != "GK":
            if ep:
                close(ep)
            lost = st["owner"]
            ep = st["ep"] = {"team": lost, "t0": now_s, "zone": zone(prog(lost, ball.position.x)),
                             "holder": holder.name, "hprog": prog(holder.team, holder.position.x),
                             "press_since": None, "press_prog": None, "contained": {}, "snap": {}}
        if holder is not None:
            st["owner"] = holder.team
        if ep is None:
            return
        el = now_s - ep["t0"]
        if el > WINDOW_S or (holder is not None and holder.team == ep["team"]):
            close(ep)
            return
        lost = ep["team"]
        own = [p for p in players if p.team == lost and p.poste != "GK"]
        for mark in (0.0, 2.0, 4.0):
            if mark not in ep["snap"] and el >= mark:
                b = prog(lost, ball.position.x)
                ep["snap"][mark] = (b, min(prog(lost, p.position.x) for p in own),
                                    statistics.fmean(prog(lost, p.position.x) for p in own))
        if holder is None:
            return
        hp = prog(holder.team, holder.position.x)
        if holder.name != ep["holder"]:  # passe reçue
            toward_own = -holder.velocity.x if holder.team == "home" else holder.velocity.x
            if hp < ep["hprog"] - BACKWARD_PASS_M or toward_own > BACKWARD_MPS:
                for t in THRESHOLDS:
                    ep["contained"].setdefault(t, (el, "retrait"))
            ep["holder"], ep["hprog"], ep["press_since"] = holder.name, hp, None
            return
        gap = min(p.position.distance_to(holder.position) for p in own)
        if gap <= PRESSED_M:
            if ep["press_since"] is None or hp > ep["press_prog"] + PROGRESS_M:
                ep["press_since"], ep["press_prog"] = now_s, hp
            for t in THRESHOLDS:
                if now_s - ep["press_since"] >= t:
                    ep["contained"].setdefault(t, (el, "pressé"))
        else:
            ep["press_since"] = None

    match.simulate_match(home, away, observer=obs)
    return done


if __name__ == "__main__":
    n = int(sys.argv[1])
    eps = []
    with ProcessPoolExecutor(min(n, 19)) as ex:
        for d in ex.map(one, range(n)):
            eps.extend(d)
    print(f"pertes dans le jeu : {len(eps)} ({len(eps) / n:.1f} par match)")
    for z in ("tous", "tiers défensif", "tiers médian", "tiers offensif"):
        sel = [e for e in eps if z == "tous" or e["zone"] == z]
        if not sel:
            continue
        print(f"\n== {z} : {len(sel)} pertes ({len(sel) / n:.1f} par match)")
        for t in THRESHOLDS:
            c = [e["contained"][t] for e in sel if t in e["contained"]]
            how = defaultdict(int)
            for _, h in c:
                how[h] += 1
            times = sorted(x for x, _ in c)
            med = times[len(times) // 2] if times else float("nan")
            print(f"  T = {t} s : contenu dans {len(c) / len(sel):.0%} des pertes, médiane {med:.1f} s après la perte ; "
                  + ", ".join(f"{h} {v / max(len(c), 1):.0%}" for h, v in how.items()))
        for mark in (0.0, 2.0, 4.0):
            s = [e["snap"][mark] for e in sel if mark in e["snap"]]
            if s:
                print(f"  à {mark:.0f} s ({len(s)}) : ballon {statistics.median(x[0] for x in s):5.1f} m, dernier défenseur "
                      f"{statistics.median(x[1] for x in s):5.1f} m, centre {statistics.median(x[2] for x in s):5.1f} m, "
                      f"ballon - dernier {statistics.median(x[0] - x[1] for x in s):5.1f} m, ballon - centre "
                      f"{statistics.median(x[0] - x[2] for x in s):5.1f} m")
