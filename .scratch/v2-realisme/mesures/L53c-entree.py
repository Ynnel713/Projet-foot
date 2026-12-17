r"""Mesure d'entrée du ticket v2-realisme/L53c (mesure seule, moteur inchangé ; contrat DEC-068, validé par le
propriétaire le 16/12/2026 : « Go »).

Enveloppes en lecture seule : `Bloc.update` (via `scripts.sonde_hauteur_ligne.Probe`, mêmes termes que le moteur) et
`match.think` (rôle de chaque joueur) ; l'observateur lit l'état après chaque pas. Aucun tirage : empreintes inchangées.

- Q1, vol des passes adverses : pour chaque vol (état « passe adverse » de la décomposition), avancée réelle du ballon
  vers le but défendu entre le départ et la fin du vol (contrôle, interception, sortie) ; vers l'avant si au moins
  `BACKWARD_PASS_M` (3 m), en retrait si au plus - 3 m, latérale sinon (sensibilité à 0 m dans l'analyse). Par vol :
  montée maximale de la ligne de référence (`bloc.lines`) au-dessus de sa valeur au départ, mètres de montée et de
  descente pas à pas, répartis par cause : ballon (contrôle du classement), pression (0 attendu), plafond qui s'applique
  ou cesse, plafond (i) autre attaquant le plus avancé, (ii) autre ancre (défenseur le plus bas), (iii) nouvelle
  perception (position perçue de l'attaquant qui bouge plus que sa vitesse atteignable sur le pas), (iv) mouvement
  continu ; montée maximale de la moyenne de la dernière ligne réelle ; étiquette du départ.
- Q2, départ des passes en profondeur (même sélection que M2 du L53a) : défenseur dont la place est à la ligne mais qui
  est derrière elle (écart au-delà de `TRAIL_M`, attaquant entre lui et la ligne) : (1) transition (possession perdue
  depuis moins que son délai de réaction + son temps d'arrivée à sa place) ; (2) retard Teamwork exact (sur la ligne qu'il
  voit, `Bloc._line_for` ; sous-classe « saut » si la ligne a monté depuis plus que `line_lag_s` x vitesse atteignable) ;
  (3) poursuite (dernier instant t0 sur la ligne vue : la ligne vue a monté depuis plus vite qu'il ne court) ; (4) propre
  au joueur ; non attribué (pas de t0 dans l'historique). Montée de la ligne répartie par cause sur la fenêtre (2 saut :
  `line_lag_s` ; 3 : depuis t0).
Seuils de mesure seulement (aucun effet) : 3 m, 1 m, 20 m, 12 s d'historique.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53c-entree.py 40 --processus 14 --json f.json"""
import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_hauteur_ligne as S  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as B  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.defense import BACKWARD_PASS_M, MARQUAGE, arrival_time_s  # noqa: E402
from v2engine.movement import accel_tau_s, reachable_speed_mps  # noqa: E402
from v2engine.trace import PASSE  # noqa: E402

RISE_M = 1.0
TRAIL_M = 1.0
FORWARD_M = 20.0
HISTORY_S = 12.0
JUMP_M = S.JUMP_M  # saut de ligne en un pas (L112), pour la garde de non-fuite (DEC-069)
PERCEPTION_SLACK = 1.5  # un pas de perception qui dépasse 1,5 fois la course possible : saut de perception
CAUSES = ("ballon", "pression", "plafond : s'applique ou cesse", "plafond (i) autre attaquant",
          "plafond (ii) autre ancre", "plafond (iii) nouvelle perception", "plafond (iv) mouvement continu")


def _anchor(team, players):
    own = [p for p in players if p.team == team and p.poste != "GK"]
    return min(own, key=lambda p: B._progress(team, p.position.x)) if own else None


def _last_line(team, players):
    own = [p for p in players if p.team == team and p.poste != "GK"]
    if not own:
        return []
    back = min(B._progress(team, p.home_target.x) for p in own)
    return [p for p in own if B._progress(team, p.home_target.x) <= back + 1.0]


class Entree(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.intentions = {}
        self.done_pass = -1
        self.prev = {}  # équipe -> (décomposition, ligne, ancre, position perçue de l'attaquant le plus avancé, t)
        self.flight = {}  # équipe -> vol en cours
        self.flights = []  # vols terminés
        self.causes = {}  # équipe -> deque (t, {cause: variation})
        self.seen = {}  # défenseur -> deque (t, progrès, ligne vue)
        self.gain_t = {}  # équipe -> instant où elle a pris le ballon
        self.prev_holder_team = None
        self.q2 = Counter()
        self.q2_m = Counter()  # (classe, cause) -> mètres de montée sur la fenêtre
        self.bonds_out = Counter()  # sauts de perception (i)-(iii) de plus de JUMP_M hors vol adverse : (cause, sens)

    def wrap_think(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            probe.intentions[player.name] = intention
            return intention
        return wrapped

    def _split(self, team, before, after, players, now_s, dt) -> dict:
        """Variation de la ligne entre deux pas, répartie par cause (mêmes termes que le moteur)."""
        (b, b_line, b_anchor, b_x, _), (a, a_line, a_anchor, a_x) = before, after
        b_base, b_press, b_cap, b_bind, b_name, _ = b
        a_base, a_press, a_cap, a_bind, a_name, _ = a
        if b_bind and a_bind:
            if a_name != b_name:
                return {CAUSES[3]: a_cap - b_cap}
            if a_anchor != b_anchor:
                return {CAUSES[4]: a_cap - b_cap}
            att = next((p for p in players if p.name == a_name), None)
            jump = att is not None and abs(a_x - b_x) > PERCEPTION_SLACK * reachable_speed_mps(att) * max(dt, 1e-9)
            return {CAUSES[5] if jump else CAUSES[6]: a_cap - b_cap}
        if not b_bind and not a_bind:
            return {CAUSES[0]: a_base - b_base, CAUSES[1]: a_press - b_press}
        return {CAUSES[2]: min(a_base + a_press, a_cap) - min(b_base + b_press, b_cap)}

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        bloc, memory = self.bloc, self.memory
        if bloc is None:
            return
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is not None:
            if holder.team != self.prev_holder_team:
                self.gain_t[holder.team] = now_s
            self.prev_holder_team = holder.team
        log = ball.log
        last = log.last_event() if log is not None else None
        for team in list(bloc.shapes):
            parts = S.components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            anchor = _anchor(team, players)
            if parts is None or line is None or anchor is None or not live:
                self.prev.pop(team, None)
                self._end_flight(team, ball, aborted=True)
                continue
            x = memory.perceived_position(anchor, parts[4], now_s).x if memory is not None else \
                next(p for p in players if p.name == parts[4]).position.x
            now = (parts, line, anchor.name, x)
            before = self.prev.get(team)
            self.prev[team] = (*now, now_s)
            hist = self.causes.setdefault(team, deque())
            split = {}
            if before is not None:
                split = self._split(team, before, now, players, now_s, now_s - before[4])
                hist.append((now_s, split))
                for k, v in split.items():  # garde de non-fuite : sauts de perception (i) à (iii)
                    if k in CAUSES[3:6] and abs(v) > JUMP_M:
                        f0 = self.flight.get(team)
                        if f0 is not None and parts[5] == "passe adverse":
                            f0["bonds"][(k, "montée" if v > 0 else "descente")] += 1
                        else:
                            self.bonds_out[(k, "montée" if v > 0 else "descente")] += 1
            while hist and hist[0][0] < now_s - HISTORY_S:
                hist.popleft()
            # défenseurs : progrès et ligne vue (Q2)
            for d in (p for p in players if p.team == team and p.poste != "GK"):
                seen = bloc._line_for(d, now_s)
                h = self.seen.setdefault(d.name, deque())
                h.append((now_s, B._progress(team, d.position.x), seen))
                while h and h[0][0] < now_s - HISTORY_S:
                    h.popleft()
            # Q1 : vol des passes adverses
            in_flight = parts[5] == "passe adverse"
            f = self.flight.get(team)
            if in_flight and f is None and before is not None and before[0][5] != "passe adverse":
                label = last.detail if (last is not None and last.kind == PASSE) else None
                self.flight[team] = {"t0": now_s, "ball0": B._progress(team, ball.position.x), "line0": line,
                                     "max": line, "up": Counter(), "down": Counter(), "label": label or "sans étiquette",
                                     "def0": self._mean_line(team, players), "defmax": self._mean_line(team, players),
                                     "bonds": Counter()}
            elif in_flight and f is not None:
                f["max"] = max(f["max"], line)
                f["defmax"] = max(f["defmax"], self._mean_line(team, players))
                for k, v in split.items():
                    if v > 0.0:
                        f["up"][k] += v
                    elif v < 0.0:
                        f["down"][k] += -v
            elif not in_flight and f is not None:
                self._end_flight(team, ball)
        # Q2 : départ d'une passe adverse en profondeur
        if live and holder is None and last is not None and last.kind == PASSE and last.id != self.done_pass:
            self.done_pass = last.id
            self._departure(last, players, ball, now_s, bloc)

    @staticmethod
    def _mean_line(team, players) -> float:
        last = _last_line(team, players)
        return sum(B._progress(team, p.position.x) for p in last) / len(last) if last else 0.0

    def _end_flight(self, team, ball, aborted=False) -> None:
        f = self.flight.pop(team, None)
        if f is None or aborted:
            return
        advance = f["ball0"] - B._progress(team, ball.position.x)  # > 0 : le ballon s'est approché du but défendu
        self.flights.append((round(advance, 2), round(f["max"] - f["line0"], 3), round(f["defmax"] - f["def0"], 3),
                             f["label"], {k: round(v, 3) for k, v in f["up"].items()},
                             {k: round(v, 3) for k, v in f["down"].items()},
                             {"|".join(k): v for k, v in f["bonds"].items()}))

    def _window(self, team, t_from, t_to) -> Counter:
        out = Counter()
        for t, split in self.causes.get(team, ()):
            if t_from < t <= t_to:
                for k, v in split.items():
                    if v > 0.0:
                        out[k] += v
        return out

    def _departure(self, event, players, ball, now_s, bloc) -> None:
        attack = event.team
        team = "away" if attack == "home" else "home"
        sign = 1.0 if attack == "home" else -1.0
        receiver = next((p for p in players if p.name == event.other), None)
        start = ball.pass_from if getattr(ball, "pass_from", None) is not None else ball.position
        deep = event.detail == match.PASSE_EN_PROFONDEUR or (
            receiver is not None and (receiver.position.x - start.x) * sign > FORWARD_M)
        line = bloc.lines.get(team)
        if not deep or line is None:
            return
        self.q2["passes en profondeur"] += 1
        att = [p for p in players if p.team == attack and p.poste != "GK"]
        for d in (p for p in players if p.team == team and p.poste != "GK"):
            pd = B._progress(team, d.position.x)
            if pd >= line - TRAIL_M or not any(pd <= B._progress(team, a.position.x) < line for a in att):
                continue
            it = self.intentions.get(d.name)
            if bloc.depth_cover.get(team) == d.name or it is None or it.role == MARQUAGE \
                    or B._progress(team, it.target.x) < line - TRAIL_M:
                continue  # même sélection que M2 du L53a : place à la ligne, défenseur derrière
            self.q2["cas"] += 1
            reach = reachable_speed_mps(d)
            gained = self.gain_t.get(attack)
            if gained is not None and now_s - gained < reaction_delay_s(d) + arrival_time_s(d, it.target):
                self.q2["(1) transition"] += 1
                continue
            seen = bloc._line_for(d, now_s)
            lag = B.line_lag_s(d)
            if seen is not None and pd >= seen - TRAIL_M:
                if line - seen > lag * reach:
                    key = "(2) retard Teamwork exact : saut"
                    for k, v in self._window(team, now_s - lag, now_s).items():
                        self.q2_m[(key, k)] += v
                else:
                    key = "(2) retard Teamwork exact"
                self.q2[key] += 1
                continue
            hist = self.seen.get(d.name, ())
            t0 = next((t for t, p, s in reversed(hist) if s is not None and p >= s - TRAIL_M), None)
            if t0 is None:
                self.q2["non attribué"] += 1
                continue
            s0 = next(s for t, p, s in hist if t == t0)
            rise = max(0.0, (seen if seen is not None else line) - s0)
            tau = accel_tau_s(effective_rating(d, "Acceleration"))
            if now_s - t0 < rise / reach + tau:
                key = "(3) poursuite"
                for k, v in self._window(team, t0, now_s).items():
                    self.q2_m[(key, k)] += v
            else:
                key = "(4) propre au joueur"
                self.q2[f"(4) intention : {it.role}"] += 1
            self.q2[key] += 1

    def result(self) -> dict:
        out = super().result()
        j = lambda c: {"|".join(map(str, k)) if isinstance(k, tuple) else k: v for k, v in c.items()}  # noqa: E731
        out.update({"vols": self.flights, "q2": dict(self.q2), "q2 (m)": j(self.q2_m), "sauts hors vol": j(self.bonds_out)})
        return out


def _wrap_update(probe, real):
    inner = probe.bloc_update(real)

    def wrapped(self, players, ball, now_s=0.0, memory=None):
        probe.memory = memory
        return inner(self, players, ball, now_s, memory)
    return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Entree()
    real_update, real_think = B.Bloc.update, match.think
    B.Bloc.update = _wrap_update(probe, real_update)
    match.think = probe.wrap_think(real_think)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe)
    finally:
        B.Bloc.update, match.think = real_update, real_think
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, "tirs": len(trace.shots),
            "hors-jeu": len(trace.offsides), **probe.result()}


def _boot(ms, f, n=2000):
    rng = random.Random(0)
    vals = sorted(f([ms[rng.randrange(len(ms))] for _ in ms]) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def _kind(advance, edge):
    return "vers l'avant" if advance >= edge else "en retrait" if advance <= -edge else "latérale"


def analyse(ms) -> None:
    n = len(ms)
    print(f"{n} matchs ; empreintes des matchs 0 à 2 : {[m['empreinte'] for m in ms[:3]]}")
    for edge in (BACKWARD_PASS_M, 0.0):
        print(f"\n=== classement à ± {edge:g} m ===")
        for kind in ("vers l'avant", "en retrait", "latérale"):
            fl = [f for m in ms for f in m["vols"] if _kind(f[0], edge) == kind]
            if not fl:
                continue
            rose = sum(1 for f in fl if f[1] >= RISE_M)
            share = lambda s, k=kind: (lambda v: sum(1 for f in v if f[1] >= RISE_M) / max(1, len(v)))(  # noqa: E731
                [f for m in s for f in m["vols"] if _kind(f[0], edge) == k])
            lo, hi = _boot(ms, share)
            up, down = Counter(), Counter()
            for f in fl:
                up.update(f[4])
                down.update(f[5])
            tu, td = sum(up.values()), sum(down.values())
            rises = sorted(f[1] for f in fl)
            defr = sum(1 for f in fl if f[2] >= RISE_M)
            print(f"{kind} : {len(fl)} vols ({len(fl) / n / 2:.1f} par équipe et par match) ; montée ≥ {RISE_M:g} m : "
                  f"{rose} ({rose / len(fl):.1%} [{lo:.1%} ; {hi:.1%}], {rose / n / 2:.2f} par équipe et par match) ; "
                  f"montée max médiane {rises[len(rises) // 2]:.2f} m, 90e centile {rises[int(0.9 * len(rises))]:.2f} m ; "
                  f"dernière ligne réelle montée ≥ 1 m : {defr / len(fl):.1%}")
            print(f"   (A) part des montées dans le mouvement en vol : {tu / max(1e-9, tu + td):.1%} ({tu:.0f} m / {td:.0f} m)")
            for k in CAUSES:
                if up[k] or down[k]:
                    print(f"   montée {k} : {up[k]:.1f} m ({up[k] / max(1e-9, tu):.1%}) ; descente {down[k]:.1f} m")
            if kind == "vers l'avant" and edge == BACKWARD_PASS_M:
                bonds = sum(up[k] for k in CAUSES[3:6])
                print(f"   >> contrôle ballon {up[CAUSES[0]] / max(1e-9, tu):.1%} (< 2 % attendu) ; "
                      f"(i)+(ii)+(iii) {bonds / max(1e-9, tu):.1%} ; (iv) {up[CAUSES[6]] / max(1e-9, tu):.1%} "
                      f"des mètres de montée ; borne haute {hi:.1%} contre 5 %")
                labels = Counter(f[3] for f in fl)
                lab_up = Counter(f[3] for f in fl if f[1] >= RISE_M)
                print("   par étiquette : " + " ; ".join(f"{k} {lab_up[k]}/{v}" for k, v in labels.most_common()))
    out_bonds = Counter()
    for m in ms:
        out_bonds.update(m.get("sauts hors vol", {}))
        for f in m["vols"]:
            if len(f) > 6 and _kind(f[0], BACKWARD_PASS_M) != "vers l'avant":
                out_bonds.update(f[6])
    print(f"\nGarde de non-fuite : sauts de perception (i)-(iii) de plus de {JUMP_M:g} m en un pas, hors vol des "
          f"passes vers l'avant : {sum(out_bonds.values())} ({sum(out_bonds.values()) / n:.1f} par match) ; "
          + " ; ".join(f"{k} {v}" for k, v in sorted(out_bonds.items())))
    q2, q2m = Counter(), Counter()
    for m in ms:
        q2.update(m["q2"])
        q2m.update(m["q2 (m)"])
    cas = q2["cas"]
    print(f"\n=== Q2 : {q2['passes en profondeur']} passes en profondeur, {cas} défenseurs à la place à la ligne mais "
          f"derrière ===")
    for k in sorted(q2):
        if k.startswith("(") or k == "non attribué":
            print(f"   {k} : {q2[k]} ({q2[k] / max(1, cas):.1%})")
    for key in ("(2) retard Teamwork exact : saut", "(3) poursuite"):
        tot = sum(v for k, v in q2m.items() if k.startswith(key + "|"))
        parts = " ; ".join(f"{k.split('|')[1]} {v / max(1e-9, tot):.0%}" for k, v in sorted(q2m.items())
                           if k.startswith(key + "|"))
        print(f"   montée de la ligne dans la fenêtre, {key} : {tot:.0f} m ; {parts}")


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=40)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse", nargs="+")
    parser.add_argument("--debut", type=int, default=0)
    args = parser.parse_args(argv)
    if args.analyse:
        analyse([m for f in args.analyse for m in json.load(open(f, encoding="utf-8"))])
        return
    started = time.time()
    with ProcessPoolExecutor(args.processus) as pool:
        ms = list(pool.map(play, range(args.debut, args.debut + args.matchs)))
    if args.json:
        json.dump(ms, open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
    analyse(ms)
    print(f"durée : {(time.time() - started) / 60:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
