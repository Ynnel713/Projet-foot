r"""Sonde du `L184` (cycle de vie du pressing d'équipe, étape 1, mesure seule) : d'où vient le temps passé en pressing
d'équipe (lancements initiaux, relances, durée fixe). Lecture seule, aucun tirage ajouté : enveloppes de
`DefensiveRoles.update` et `start_team_press`, observateur de `simulate_match` (PPDA, sonde du `L08b`).

Définitions (déclarées avant la série, ticket `L184`, section « Lancement », DEC-168) :
- D1 lancement = appel de `start_team_press`, classé par la pile d'appel et les variables du déclencheur : contre-pressing,
  contrôle raté, passe en retrait, réception en reculant (chevauchement retrait + recul compté à part) ; relance =
  lancement fenêtre ouverte (`trigger_until` au-delà de l'instant) ;
- D2 états d'un pas de fenêtre ouverte de d, exclusifs dans cet ordre : S1 ballon mort, S2 porteur adverse, S3 passe en
  vol vers un receveur adverse, S4 ballon à d, S5 ballon libre ; temps actif T_act = S2 + S3 ;
- D3 dénominateur = pas hors S1 face à un porteur adverse ou une passe adverse en vol, fenêtre ouverte ou non ;
- D4 temps mort = pas de T_act où la raison du dernier lancement s'est éteinte : E1 ballon mort, E2 ballon à d,
  E3 (passe en retrait) terrain repris, E4 (contre-pressing) fin de la transition défensive de d ;
- D5 contrefactuel « une relance ne prolonge pas » : chaîne des lancements survenus fenêtre fermée ; pas non mort couvert
  par la chaîne = Init, sinon Rel ; option A (5 premières secondes de l'épisode) en information.
La mesure de chaque pas se fait après la mise à jour des rôles, sur l'état que le moteur vient de lire.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l184_sonde_cycle_pressing.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L183b-couche-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest du découpage D5 : ... --autotest"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))
sys.path.insert(2, HERE)

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l08b_sonde_equipes as l08b  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import BACKWARD_MPS, BACKWARD_PASS_M, TRIGGER_S, own_goal  # noqa: E402
from v2engine.situation import TRANSITION_DEFENSIVE  # noqa: E402

TICK_S = 0.1
CLASSES = ("contre-pressing", "contrôle raté", "passe en retrait", "réception en reculant", "non classé")
STATES = ("S1 ballon mort", "S2 porteur adverse", "S3 passe adverse en vol", "S4 ballon à l'équipe", "S5 ballon libre")
EXTINCTIONS = ("E1 ballon mort", "E2 ballon à l'équipe", "E3 terrain repris", "E4 fin de transition")
EPS = 1e-9


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


def split_d5(launches: list[float], steps: list[float]) -> tuple[int, int]:
    """Découpage D5 (autotest) : pas couverts par la chaîne (Init) et par une prolongation seule (Rel)."""
    chain_end, real_end, k, init, rel = -1e9, -1e9, 0, 0, 0
    for now in steps:
        while k < len(launches) and launches[k] <= now + EPS:
            t = launches[k]
            if t >= chain_end - EPS:
                chain_end = t + TRIGGER_S
            real_end = t + TRIGGER_S
            k += 1
        if real_end > now + EPS:
            if chain_end > now + EPS:
                init += 1
            else:
                rel += 1
    return init, rel


class TeamState:
    def __init__(self) -> None:
        self.real_end = -1e9  # fin de fenêtre reconstruite
        self.chain_end = -1e9  # fin de fenêtre du contrefactuel
        self.chain_class = None  # classe du lancement qui a ouvert la chaîne
        self.last_class = None  # classe du dernier lancement
        self.last_passer_progress = None  # progression du passeur au lancement (passe en retrait)
        self.extinct = None  # extinction de la raison du dernier lancement
        self.episode_start = None
        self.episode_relaunches = 0
        self.episode_steps_act = 0


class Probe:
    def __init__(self) -> None:
        self.c = {"home": Counter(), "away": Counter()}
        self.episodes: dict[str, list] = {"home": [], "away": []}  # (durée, relances, pas actifs)
        self.roles = None
        self.t: dict[str, TeamState] = {}
        self._reset()

    def _reset(self) -> None:
        for team in ("home", "away"):
            st = self.t.get(team)
            if st is not None and st.episode_start is not None:
                self._close_episode(team, st)
        self.t = {"home": TeamState(), "away": TeamState()}

    def _close_episode(self, team: str, st: TeamState) -> None:
        self.episodes[team].append((round(st.real_end - st.episode_start, 3), st.episode_relaunches,
                                    st.episode_steps_act))
        st.episode_start = None

    # --- lancements ---
    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, excluded=frozenset()):
            frame = sys._getframe(1)
            cls, both, passer = "non classé", False, None
            if frame.f_code.co_name == "_counter_press":
                cls = "contre-pressing"
            elif frame.f_code.co_name == "_watch_triggers":
                loc = frame.f_locals
                if "backward" in loc and "progress" in loc and loc.get("previous") is not None:
                    retreat = loc["progress"] < loc["previous"][2] - BACKWARD_PASS_M
                    back = bool(loc["backward"])
                    cls = "passe en retrait" if retreat else "réception en reculant"
                    both = retreat and back
                    passer = loc["previous"][2]
                elif "missed" in loc:
                    cls = "contrôle raté"
            if probe.roles is not self:  # nouvel objet (mi-temps) : remise à zéro
                probe.roles = self
                probe._reset()
            active = self.trigger_until.get(team, -1e9) > now_s
            real(self, team, players, now_s, excluded)
            probe.launch(team, now_s, cls, both, passer, active)
        return wrapped

    def launch(self, team, now_s, cls, both, passer, active) -> None:
        c, st = self.c[team], self.t[team]
        c["lancements"] += 1
        c[f"lancements | {cls}"] += 1
        c["retrait + recul"] += both
        if active:
            c["relances"] += 1
            c[f"relances | {cls}"] += 1
            st.episode_relaunches += 1
        recon_active = st.real_end > now_s + EPS
        c["désaccord lancement actif"] += recon_active != active
        if not active:
            if st.episode_start is not None:
                self._close_episode(team, st)
            st.episode_start = now_s
            st.episode_relaunches = 0
            st.episode_steps_act = 0
        if now_s >= st.chain_end - EPS:
            st.chain_end = now_s + TRIGGER_S
            st.chain_class = cls
        st.real_end = now_s + TRIGGER_S
        st.last_class = cls
        st.last_passer_progress = passer if cls == "passe en retrait" else None
        st.extinct = None

    # --- pas ---
    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            if probe.roles is not self:
                probe.roles = self
                probe._reset()
            real(self, players, ball, bloc, now_s, situations, memory)
            probe.step(self, players, ball, now_s, situations or {})
        return wrapped

    def step(self, roles, players, ball, now_s, situations) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        receiver = None
        if holder is None and ball.receiver:
            receiver = next((p for p in players if p.name == ball.receiver), None)
            if receiver is not None and ball.last_pass_team != receiver.team:
                receiver = None
        dead = ball.restart is not None
        for d in ("home", "away"):
            c, st = self.c[d], self.t[d]
            # état du ballon vu de d
            if dead:
                state = STATES[0]
            elif holder is not None and holder.team != d:
                state = STATES[1]
            elif receiver is not None and receiver.team != d:
                state = STATES[2]
            elif (holder is not None and holder.team == d) or (receiver is not None and receiver.team == d):
                state = STATES[3]
            else:
                state = STATES[4]
            facing = state in (STATES[1], STATES[2])
            c["pas"] += 1
            c["D face à un porteur"] += facing
            # extinction de la raison du dernier lancement (collante jusqu'au lancement suivant)
            if st.last_class is not None and st.extinct is None:
                if dead:
                    st.extinct = EXTINCTIONS[0]
                elif holder is not None and holder.team == d:
                    st.extinct = EXTINCTIONS[1]
                elif st.last_class == "passe en retrait" and holder is not None and holder.team != d \
                        and st.last_passer_progress is not None \
                        and abs(holder.position.x - own_goal(holder.team).x) >= st.last_passer_progress:
                    st.extinct = EXTINCTIONS[2]
                elif st.last_class == "contre-pressing" and situations.get(d) != TRANSITION_DEFENSIVE:
                    st.extinct = EXTINCTIONS[3]
            engine_open = roles.trigger_until.get(d, -1e9) > now_s
            recon_open = st.real_end > now_s + EPS
            c["pas contrôlés (fenêtre)"] += 1
            c["désaccord fenêtre"] += engine_open != recon_open
            if not engine_open:
                continue
            c["fenêtre ouverte"] += 1
            c[f"fenêtre | {state}"] += 1
            if dead and holder is not None:
                c["S1 avec porteur désigné"] += 1
            if st.episode_start is not None and now_s - st.episode_start < TRIGGER_S - EPS:
                a_part = "A base"
            else:
                a_part = "A prolongation"
            if not facing:
                continue
            c["T_act"] += 1
            c[a_part] += 1
            if st.episode_start is not None:
                st.episode_steps_act += 1
            if st.extinct is not None:
                c["M"] += 1
                c[f"M | {st.extinct}"] += 1
                c[f"M | {st.last_class}"] += 1
            elif st.chain_end > now_s + EPS:
                c["Init"] += 1
                c[f"Init | {st.chain_class}"] += 1
            else:
                c["Rel"] += 1
                c[f"Rel | {st.last_class}"] += 1
            if st.episode_relaunches == 0:
                c["T_act épisodes sans relance"] += 1

    def close(self) -> None:
        for team in ("home", "away"):
            st = self.t[team]
            if st.episode_start is not None:
                self._close_episode(team, st)


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe, teams = Probe(), l08b.Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls.start_team_press)
    cls.update, cls.start_team_press = probe.update(real[0]), probe.start_team_press(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=teams.observer)
    finally:
        cls.update, cls.start_team_press = real
    probe.close()
    teams.close(trace)
    return {"match": i, "empreinte": fingerprint(trace),
            "équipes": {side: dict(probe.c[side]) for side in ("home", "away")},
            "épisodes": probe.episodes,
            "ppda": {k: teams.c["home"][k] + teams.c["away"][k] for k in ("passes adverses zone",
                                                                         "actions défensives zone")},
            "témoins": {"buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots)}}


# --- lecture -------------------------------------------------------------------------------------------------------

def _cluster(pairs):
    K, N, g = sum(k for k, _ in pairs), sum(n for _, n in pairs), len(pairs)
    if not N or g < 2:
        return math.nan, math.nan, math.nan
    p, nbar = K / N, N / g
    var = sum((k - p * n) ** 2 for k, n in pairs) / (g * (g - 1) * nbar * nbar)
    h = 1.96 * math.sqrt(var)
    return p, p - h, p + h


def _fmt(t) -> str:
    p, lo, hi = t
    return "—" if math.isnan(p) else f"{100 * p:5.1f} % [{100 * lo:5.1f} ; {100 * hi:5.1f}]"


def _per_match(results, key, den):
    return [(sum(m["équipes"][s].get(key, 0) for s in ("home", "away")),
             sum(m["équipes"][s].get(den, 0) for s in ("home", "away"))) for m in results]


def analyse(results: list[dict], prints: str | None = None) -> None:
    n = len(results)
    teams = 2 * n
    print(f"matchs : {n}")
    tot = Counter()
    for m in results:
        for s in ("home", "away"):
            tot.update(m["équipes"][s])
    print("== 0. validité de l'instrument")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {n}")
    classed = 1 - tot["lancements | non classé"] / tot["lancements"] if tot["lancements"] else math.nan
    print(f"   lancements classés : {100 * classed:.2f} % (seuil ≥ 99,5 %)")
    agree = 1 - tot["désaccord fenêtre"] / tot["pas contrôlés (fenêtre)"]
    print(f"   fenêtre reconstruite = trigger_until : {100 * agree:.3f} % des pas (seuil ≥ 99,9 %) ; désaccords "
          f"sur l'état actif au lancement : {tot['désaccord lancement actif']}")
    worst = max(abs(m["équipes"][s].get("M", 0) + m["équipes"][s].get("Rel", 0) + m["équipes"][s].get("Init", 0)
                    - m["équipes"][s].get("T_act", 0)) for m in results for s in ("home", "away"))
    print(f"   écart max M + Rel + Init - T_act : {worst} pas (seuil ≤ 1)")
    print("   mi-temps : objet DefensiveRoles neuf détecté, état de la sonde remis à zéro (aucune relance à travers)")

    def mins(k):
        return tot[k] * TICK_S / 60 / teams

    print("\n== 1. excès (issue 4, DEC-168 : P ≤ 17 % = pas d'excès)")
    print(f"   P = T_act / D : {_fmt(_cluster(_per_match(results, 'T_act', 'D face à un porteur')))}")
    print(f"   par équipe et par match : T_act {mins('T_act'):.1f} min ; D {mins('D face à un porteur'):.1f} min ; "
          f"fenêtre ouverte (tout état) {mins('fenêtre ouverte'):.1f} min ; T_act par minute de match "
          f"{tot['T_act'] / tot['pas']:.3f}")
    print("   états pendant la fenêtre ouverte : " + " ; ".join(
        f"{s} {100 * tot[f'fenêtre | {s}'] / tot['fenêtre ouverte']:.1f} %" for s in STATES))
    print(f"   S1 avec porteur désigné : {mins('S1 avec porteur désigné'):.2f} min par équipe et par match")

    print("\n== 2. partition du temps actif (issue = part ≥ 50 %)")
    for k, label in (("M", "temps mort (durée fixe)"), ("Rel", "relances"), ("Init", "lancements initiaux")):
        print(f"   {label:28s} {_fmt(_cluster(_per_match(results, k, 'T_act')))}  ({mins(k):.2f} min par équipe)")
    print("   temps mort par extinction : " + " ; ".join(
        f"{e} {100 * tot[f'M | {e}'] / tot['T_act']:.1f} %" for e in EXTINCTIONS))
    print(f"   option A (information, majorant) : prolongation {_fmt(_cluster(_per_match(results, 'A prolongation', 'T_act')))}")
    print(f"   lecture littérale de l'issue 3 : T_act dans des épisodes sans relance "
          f"{_fmt(_cluster(_per_match(results, 'T_act épisodes sans relance', 'T_act')))}")

    print("\n== 3. par déclencheur")
    for cl in CLASSES:
        L = tot[f"lancements | {cl}"]
        if not L:
            continue
        own = tot[f"Init | {cl}"] + tot[f"Rel | {cl}"] + tot[f"M | {cl}"]
        print(f"   {cl:22s} {L / teams:6.1f} lancements par équipe et par match ; relances "
              f"{100 * tot[f'relances | {cl}'] / L:5.1f} % ; part de T_act {100 * own / tot['T_act']:5.1f} % "
              f"(Init {100 * tot[f'Init | {cl}'] / tot['T_act']:.1f}, Rel {100 * tot[f'Rel | {cl}'] / tot['T_act']:.1f}, "
              f"M {100 * tot[f'M | {cl}'] / tot['T_act']:.1f})")
    print(f"   total : {tot['lancements'] / teams:.1f} lancements par équipe et par match ; relances "
          f"{100 * tot['relances'] / tot['lancements']:.1f} % ; retrait + recul (information) {tot['retrait + recul'] / teams:.1f}")
    durs = [e[0] for m in results for s in ("home", "away") for e in m["épisodes"][s]]
    q = statistics.quantiles(durs, n=10)
    print(f"   épisodes : {len(durs) / teams:.1f} par équipe et par match ; durée médiane {statistics.median(durs):.1f} s, "
          f"9e décile {q[8]:.1f} s, moyenne {statistics.fmean(durs):.1f} s ; sans relance "
          f"{100 * sum(1 for m in results for s in ('home', 'away') for e in m['épisodes'][s] if e[1] == 0) / len(durs):.1f} %")
    pp = sum(m["ppda"]["passes adverses zone"] for m in results) / max(1, sum(m["ppda"]["actions défensives zone"]
                                                                            for m in results))
    print(f"   PPDA (information) : {pp:.2f}")
    print("\n== témoins (jamais une cible)")
    print(f"   buts par match {statistics.fmean(m['témoins']['buts'] for m in results):.2f} ; tirs par match "
          f"{statistics.fmean(m['témoins']['tirs'] for m in results):.1f}")


def autotest() -> None:
    steps = [round(k * TICK_S, 3) for k in range(0, 200)]
    for launches, expected in (([0.0, 4.0, 7.0], (100, 20)), ([0.0, 6.0], (100, 0)), ([0.0, 1.0, 2.0, 3.0], (50, 30))):
        got = split_d5(launches, steps)
        print(f"   {launches} : Init {got[0] * TICK_S:.1f} s, Rel {got[1] * TICK_S:.1f} s -> "
              f"{'OK' if got == expected else 'ÉCHEC ' + str(expected)}")
        assert got == expected


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    parser.add_argument("--autotest", action="store_true")
    args = parser.parse_args(argv)
    print("autotest du découpage D5 :")
    autotest()
    if args.autotest:
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
