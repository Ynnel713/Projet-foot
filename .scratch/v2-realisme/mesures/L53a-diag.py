r"""Diagnostic du ticket v2-realisme/L53a (mesure seule, moteur inchangé ; contrat DEC-064) : posture du défenseur
(ancien `08g`) et montée de la dernière ligne au signal (ancien `09k`).

Enveloppes en lecture seule : `Bloc.update` (via `scripts.sonde_hauteur_ligne.Probe`, mêmes termes de la hauteur de
ligne : ballon, pression, plafond) et `match.think` (rôle de chaque joueur) ; l'observateur du match lit l'état après
chaque pas. Aucun tirage : les empreintes du match restent celles du banc.

- Q1, posture : au départ de chaque passe adverse en profondeur (étiquette « passe en profondeur » du moteur, ou receveur
  visé plus de 20 m en avant du passeur, comme au `L51a`), pour chaque défenseur de la dernière ligne (bande la plus basse
  de la forme de départ, comme `sonde_hauteur_ligne`) et son attaquant direct (adversaire de champ le plus proche, passeur
  exclu) : (a) attaquant hors du cône (`vision.sees`) ; (b) parmi (a), écart angulaire ballon-attaquant au plus deux fois
  `FIELD_OF_VIEW_HALF_DEG` (un cap de trois-quarts les mettrait tous deux dans le cône) ; (c) attaquant non perçu (pas vu
  à cet instant et position perçue fausse de plus de 2 m).
- Q2, montées : avec un porteur adverse, hausse de la ligne de plus de 0,05 m en un pas, cumulée en une montée ; montée
  retenue si au moins 1 m ; terme responsable (ballon, pression, plafond) et contexte du porteur au début : passe en retrait
  reçue, dos au but, pressé (écart sous `PRESSED_M`), libre face au jeu avec appel (écart au moins `FREE_M`, de face, un
  coéquipier de champ à plus de 4 m/s vers le but adverse), libre face au jeu sans appel, autre. Situations de signal
  (réception d'une passe en retrait, porteur qui passe dos au but) : montée d'au moins 1 m dans le plus grand `line_lag_s`
  des défenseurs de la dernière ligne ? Avec, au signal, plafond appliqué et pression déjà au maximum.
- Q3 : variation de la hauteur pendant le vol des passes adverses, par terme ; au départ des passes adverses (en
  profondeur, et toutes), défenseurs de champ à plus de 1 m sous la ligne avec un attaquant entre eux et la ligne, par
  cause : couverture de la profondeur, marquage, place à la ligne mais défenseur derrière (retard), autre (rôle) ;
  hors-jeu sifflés.
Seuils de mesure seulement (aucun effet) : 0,05 m par pas, 1 m, 4 m/s, 2 m, 20 m.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53a-diag.py 40 --processus 14 --json f.json"""
import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_hauteur_ligne as S  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import bloc as B  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import MARQUAGE  # noqa: E402
from v2engine.movement import reachable_speed_mps  # noqa: E402
from v2engine.reception import DE_FACE, DOS_AU_JEU, reception_type  # noqa: E402
from v2engine.trace import PASSE  # noqa: E402
from v2engine.vision import FIELD_OF_VIEW_HALF_DEG, sees  # noqa: E402

RISE_STEP_M, RISE_MIN_M = 0.05, 1.0
CALL_MPS = 4.0
PERCEIVED_ERR_M = 2.0
FORWARD_M = 20.0
TRAIL_M = 1.0
CONTEXTS = ("passe en retrait reçue", "dos au but", "pressé", "libre face au jeu avec appel",
            "libre face au jeu sans appel", "autre")


def _angle(a, b) -> float:
    return abs(math.degrees(math.atan2(a.x * b.y - a.y * b.x, a.x * b.x + a.y * b.y)))


def _last_line(team, players):
    own = [p for p in players if p.team == team and p.poste != "GK"]
    if not own:
        return []
    back = min(B._progress(team, p.home_target.x) for p in own)
    return [p for p in own if B._progress(team, p.home_target.x) <= back + 1.0]


class Diag(S.Probe):
    def __init__(self) -> None:
        super().__init__()
        self.intentions = {}
        self.done_pass = -1
        self.q1 = Counter()
        self.q3 = Counter()
        self.trail_dist = []
        self.m2 = Counter()
        self.flight = Counter()  # variation absolue (m) par terme pendant le vol, et pas de vol
        self.prev_parts = {}  # équipe -> décomposition au pas précédent (tous les pas)
        self.prev_line = {}
        self.rise = {}  # équipe -> [cumul, contexte, contributions Counter]
        self.rises = Counter()  # (contexte, terme) -> nombre ; montées retenues
        self.rise_m = Counter()  # contexte -> mètres
        self.ctx_time = Counter()  # contexte -> pas de porteur adverse
        self.retrait_holder = None
        self.prev_holder = None
        self.prev_back = {}  # porteur -> dos au jeu au pas précédent
        self.signals = []  # en attente : [équipe, t0, ligne0, échéance, sorte, plafond, pression max, max]
        self.signal_out = Counter()

    def wrap_think(self, real):
        probe = self

        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            probe.intentions[player.name] = intention
            return intention
        return wrapped

    # --- contexte du porteur ----------------------------------------------------------------------------------------
    def _context(self, holder, players) -> str:
        if holder.name == self.retrait_holder:
            return CONTEXTS[0]
        kind = reception_type(holder.facing, holder.position, holder.team)
        if kind == DOS_AU_JEU:
            return CONTEXTS[1]
        gap = min(p.position.distance_to(holder.position) for p in players if p.team != holder.team and p.poste != "GK")
        if gap < B.PRESSED_M:
            return CONTEXTS[2]
        if gap >= B.FREE_M and kind == DE_FACE:
            sign = 1.0 if holder.team == "home" else -1.0
            call = any(p.velocity.x * sign > CALL_MPS for p in players
                       if p.team == holder.team and p.poste != "GK" and p.name != holder.name)
            return CONTEXTS[3] if call else CONTEXTS[4]
        return CONTEXTS[5]

    @staticmethod
    def _terms(b, a) -> dict:
        """Contribution de chaque terme au changement de hauteur entre deux décompositions."""
        b_base, b_press, b_cap, b_bind = b[0], b[1], b[2], b[3]
        a_base, a_press, a_cap, a_bind = a[0], a[1], a[2], a[3]
        if b_bind and a_bind:
            return {"plafond": a_cap - b_cap}
        if not b_bind and not a_bind:
            return {"ballon": a_base - b_base, "pression": a_press - b_press}
        return {"plafond : s'applique ou cesse": min(a_base + a_press, a_cap) - min(b_base + b_press, b_cap)}

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        bloc, memory = self.bloc, self.memory
        if bloc is None:
            return
        live = ball.restart is None and ball.set_piece is None
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        log = ball.log
        last = log.last_event() if log is not None else None
        # porteur qui reçoit une passe en retrait
        if holder is not None and holder.name != self.prev_holder:
            self.retrait_holder = holder.name if (last is not None and last.kind == PASSE and last.other == holder.name
                                                  and last.detail == match.PASSE_EN_RETRAIT) else None
            if self.retrait_holder is not None and live:
                self._signal(holder, players, now_s, "réception d'une passe en retrait")
        if holder is None:
            self.retrait_holder = None
        # porteur qui passe dos au but
        if holder is not None and live:
            back = reception_type(holder.facing, holder.position, holder.team) == DOS_AU_JEU
            if back and holder.name == self.prev_holder and not self.prev_back.get(holder.name, True):
                self._signal(holder, players, now_s, "porteur qui passe dos au but")
            self.prev_back = {holder.name: back}
        else:
            self.prev_back = {}
        # départ d'une passe adverse
        if live and holder is None and last is not None and last.kind == PASSE and last.id != self.done_pass:
            self.done_pass = last.id
            self._departure(last, players, ball, now_s, bloc, memory)
        # hauteur de ligne : montées, vol
        for team in list(bloc.shapes):
            parts = S.components(bloc, team, players, ball, now_s, memory)
            line = bloc.lines.get(team)
            prev, prev_line = self.prev_parts.get(team), self.prev_line.get(team)
            self.prev_parts[team], self.prev_line[team] = parts, line
            if parts is None or line is None or prev is None or prev_line is None or not live:
                self.rise.pop(team, None)
                continue
            for s in self.signals:
                if s[0] == team:
                    s[7] = max(s[7], line)
            if parts[5] == "passe adverse" and prev[5] == "passe adverse":
                self.flight["pas"] += 1
                for k, v in self._terms(prev, parts).items():
                    self.flight[k] += abs(v)
                    if v != 0.0:  # M1 : montée ou descente, par terme
                        self.flight[f"{'montée' if v > 0.0 else 'descente'} : {k}"] += abs(v)
                self.flight["hauteur"] += abs(line - prev_line)
                if line != prev_line:
                    self.flight["montée" if line > prev_line else "descente"] += abs(line - prev_line)
            opposing = holder is not None and holder.team != team
            if not opposing:
                self._close(team)
                continue
            ctx = self._context(holder, players)
            self.ctx_time[ctx] += 1
            delta = line - prev_line
            if delta > RISE_STEP_M:
                r = self.rise.get(team)
                if r is None:
                    r = self.rise[team] = [0.0, ctx, Counter()]
                r[0] += delta
                for k, v in self._terms(prev, parts).items():
                    r[2][k] += v
            else:
                self._close(team)
        for s in [s for s in self.signals if now_s >= s[3]]:
            self.signals.remove(s)
            rose = s[7] - s[2] >= RISE_MIN_M
            self.signal_out[(s[4], "montée" if rose else "sans montée", s[5], s[6])] += 1
        self.prev_holder = holder.name if holder is not None else None

    def _close(self, team) -> None:
        r = self.rise.pop(team, None)
        if r is not None and r[0] >= RISE_MIN_M:
            term = max(r[2], key=lambda k: r[2][k])
            self.rises[(r[1], term)] += 1
            self.rise_m[r[1]] += r[0]

    def _signal(self, holder, players, now_s, kind) -> None:
        team = "away" if holder.team == "home" else "home"
        line = self.bloc.lines.get(team)
        parts = self.prev_parts.get(team)
        if line is None or parts is None:
            return
        lag = max((B.line_lag_s(p) for p in _last_line(team, players)), default=0.0)
        capped = "plafond appliqué" if parts[3] else "plafond libre"
        gap = min(p.position.distance_to(holder.position) for p in players if p.team == team and p.poste != "GK")
        top = "pression déjà au maximum" if gap <= B.PRESSED_M else "pression sous le maximum"
        self.signals.append([team, now_s, line, now_s + lag + 1e-6, kind, capped, top, line])

    def _departure(self, event, players, ball, now_s, bloc, memory) -> None:
        attack = event.team
        team = "away" if attack == "home" else "home"
        sign = 1.0 if attack == "home" else -1.0
        receiver = next((p for p in players if p.name == event.other), None)
        start = ball.pass_from if getattr(ball, "pass_from", None) is not None else ball.position
        deep = event.detail == match.PASSE_EN_PROFONDEUR or (
            receiver is not None and (receiver.position.x - start.x) * sign > FORWARD_M)
        kinds = ("toutes", "en profondeur") if deep else ("toutes",)
        rivals = [p for p in players if p.team == attack and p.poste != "GK" and p.name != event.player]
        if deep and rivals:
            for d in _last_line(team, players):
                a = min(rivals, key=lambda p: p.position.distance_to(d.position))
                behind = B._progress(team, a.position.x) < B._progress(team, d.position.x)
                key = "dans le dos" if behind else "devant"
                self.q1[("défenseurs", key)] += 1
                if not sees(d, a.position):
                    self.q1[("(a) hors du cône", key)] += 1
                    sep = _angle(ball.position - d.position, a.position - d.position)
                    if sep <= 2.0 * FIELD_OF_VIEW_HALF_DEG:
                        self.q1[("(b) trois-quarts possible", key)] += 1
                if memory is not None and not memory.is_seen(d.name, a.name, now_s):
                    err = memory.perceived_position(d, a.name, now_s).distance_to(a.position)
                    if err > PERCEIVED_ERR_M:
                        self.q1[("(c) non perçu", key)] += 1
        line = bloc.lines.get(team)
        if line is None:
            return
        own = [p for p in players if p.team == team and p.poste != "GK"]
        att = [p for p in players if p.team == attack and p.poste != "GK"]
        for kind in kinds:
            self.q3[(kind, "passes")] += 1
        for d in own:
            pd = B._progress(team, d.position.x)
            if pd >= line - TRAIL_M:
                continue
            if not any(pd <= B._progress(team, a.position.x) < line for a in att):
                continue
            it = self.intentions.get(d.name)
            if bloc.depth_cover.get(team) == d.name:
                why = "couverture de la profondeur"
            elif it is not None and it.role == MARQUAGE:
                why = "marquage"
            elif it is not None and B._progress(team, it.target.x) >= line - TRAIL_M:
                why = "place à la ligne, défenseur derrière (retard)"
            else:
                why = f"autre : {it.role if it is not None else '?'}"
            for kind in kinds:
                self.q3[(kind, why)] += 1
            if deep:
                self.trail_dist.append(round(line - pd, 2))
                # M2 : retard dans ce que `line_lag_s` explique ; place sous la ligne par la forme ou par l'écart propre
                if why.startswith("place à la ligne"):
                    reach = B.line_lag_s(d) * reachable_speed_mps(d)
                    self.m2[("retard", "dans le retard" if line - pd <= reach else "au-delà du retard")] += 1
                elif why == "autre : replacement" and it.situation is not None:
                    ref = bloc.reference(d, ball.position, it.situation, now_s)
                    self.m2[("place sous la ligne", "forme (place du bloc sous la ligne)"
                             if B._progress(team, ref.x) < line - TRAIL_M else "écart propre au joueur")] += 1

    def result(self) -> dict:
        out = super().result()
        j = lambda c: {"|".join(map(str, k)) if isinstance(k, tuple) else k: v for k, v in c.items()}  # noqa: E731
        out.update({"q1": j(self.q1), "q3": j(self.q3), "m2": j(self.m2), "écarts des couvreurs (m)": self.trail_dist,
                    "vol": dict(self.flight), "montées": j(self.rises), "montées (m)": dict(self.rise_m),
                    "contexte (pas)": dict(self.ctx_time), "signaux": j(self.signal_out)})
        return out


def _wrap_update(probe, real):
    inner = probe.bloc_update(real)

    def wrapped(self, players, ball, now_s=0.0, memory=None):
        probe.memory = memory
        return inner(self, players, ball, now_s, memory)
    return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Diag()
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


def _sum(ms, key) -> Counter:
    c = Counter()
    for m in ms:
        c.update(m[key])
    return c


def _boot(ms, f, n=2000):
    rng = random.Random(0)
    vals = sorted(f([ms[rng.randrange(len(ms))] for _ in ms]) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def analyse(ms) -> None:
    for m in ms[:3]:
        print(m["match"], m["affiche"], m["empreinte"])
    n = len(ms)
    print(f"matchs : {n} ; écarts de décomposition : {sum(m['écarts de décomposition'] for m in ms)} ; "
          f"buts {sum(m['buts'] for m in ms) / n:.2f}, tirs {sum(m['tirs'] for m in ms) / n:.2f}, "
          f"hors-jeu sifflés {sum(m['hors-jeu'] for m in ms) / n:.2f} par match")
    line_min = sum(m["temps dernière ligne (s)"] for m in ms) / 60.0
    print(f"retournements de la dernière ligne : {sum(m['retournements'] for m in ms) / line_min:.3f} par joueur et par minute")
    # Q1
    q1 = _sum(ms, "q1")
    print("Q1, posture (départ des passes adverses en profondeur, défenseurs de la dernière ligne) :")
    for where in ("dans le dos", "devant", "tous"):
        g = (lambda k: q1[f"{k}|{where}"]) if where != "tous" else (lambda k: q1[f"{k}|dans le dos"] + q1[f"{k}|devant"])
        tot, a, b, c = g("défenseurs"), g("(a) hors du cône"), g("(b) trois-quarts possible"), g("(c) non perçu")
        if tot:
            print(f"    attaquant {where} : {tot} cas ; (a) hors du cône {a} ({a / tot:.1%}) ; (b) parmi (a) "
                  f"{b} ({b / max(1, a):.1%}) ; (c) non perçu {c} ({c / tot:.1%})")
    share_a = lambda s: sum(m["q1"].get("(a) hors du cône|dans le dos", 0) for m in s) / max(1, sum(m["q1"].get("défenseurs|dans le dos", 0) for m in s))  # noqa: E731
    print(f"    IC 95 % de (a), attaquant dans le dos : [{_boot(ms, share_a)[0]:.1%} ; {_boot(ms, share_a)[1]:.1%}]")
    # Q2
    ctx = _sum(ms, "contexte (pas)")
    rises = _sum(ms, "montées")
    total = sum(rises.values())
    minutes = sum(ctx.values()) * 0.1 / 60.0
    print(f"Q2, montées d'au moins {RISE_MIN_M} m avec porteur adverse : {total} ({total / max(minutes, 1e-9):.2f} par minute "
          f"d'équipe face à un porteur)")
    for cx in CONTEXTS:
        k = sum(v for key, v in rises.items() if key.split("|")[0] == cx)
        terms = {key.split("|")[1]: v for key, v in rises.items() if key.split("|")[0] == cx}
        t = ctx[cx] * 0.1 / 60.0
        print(f"    {cx} : {k} ({k / max(1, total):.1%} des montées ; temps {ctx[cx] / max(1, sum(ctx.values())):.1%} ; "
              f"{k / max(t, 1e-9):.2f} par minute de ce contexte) ; termes {terms}")
    sig = _sum(ms, "signaux")
    print("    situations de signal (montée d'au moins 1 m dans le plus grand retard de ligne) :")
    for kind in ("réception d'une passe en retrait", "porteur qui passe dos au but"):
        sub = {k: v for k, v in sig.items() if k.split("|")[0] == kind}
        tot = sum(sub.values())
        no = sum(v for k, v in sub.items() if k.split("|")[1] == "sans montée")
        print(f"      {kind} : {tot}, sans montée {no} ({no / max(1, tot):.1%})")
        detail = Counter()
        for k, v in sub.items():
            parts = k.split("|")
            if parts[1] == "sans montée":
                detail[(parts[2], parts[3])] += v
        for k, v in detail.most_common():
            print(f"          sans montée, {k[0]}, {k[1]} : {v} ({v / max(1, no):.1%})")
    # Q3
    fl = _sum(ms, "vol")
    secs = fl["pas"] * 0.1
    print(f"Q3, vol des passes adverses ({secs / n:.0f} s par match) : variation absolue de la hauteur "
          f"{fl['hauteur'] / max(secs, 1e-9):.2f} m/s ; par terme (m/s) : "
          + ", ".join(f"{k} {v / max(secs, 1e-9):.2f}" for k, v in fl.items() if k not in ("pas", "hauteur") and not k.startswith(("montée", "descente"))))
    q3 = _sum(ms, "q3")
    for kind in ("en profondeur", "toutes"):
        passes = q3[f"{kind}|passes"]
        sub = {k.split("|")[1]: v for k, v in q3.items() if k.split("|")[0] == kind and not k.endswith("|passes")}
        tot = sum(sub.values())
        print(f"    passes {kind} : {passes} ({passes / n:.1f} par match) ; défenseurs qui couvrent l'attaquant : {tot} "
              f"({tot / max(1, passes):.2f} par passe)")
        for k, v in sorted(sub.items(), key=lambda kv: -kv[1]):
            print(f"        {k} : {v} ({v / max(1, tot):.1%})")
    up, down = fl["montée"], fl["descente"]
    print(f"M1, vol : montée {up / max(secs, 1e-9):.2f} m/s, descente {down / max(secs, 1e-9):.2f} m/s ; part des montées "
          f"{up / max(up + down, 1e-9):.1%} du mouvement de la ligne en vol")
    for k, v in sorted(fl.items()):
        if k.startswith(("montée :", "descente :")):
            print(f"    {k} : {v / max(secs, 1e-9):.2f} m/s")
    share_up = lambda s: sum(m["vol"].get("montée", 0) for m in s) / max(1e-9, sum(m["vol"].get("montée", 0) + m["vol"].get("descente", 0) for m in s))  # noqa: E731
    lo, hi = _boot(ms, share_up)
    print(f"    IC 95 % de la part des montées : [{lo:.1%} ; {hi:.1%}]")
    m2 = _sum(ms, "m2") if all("m2" in m for m in ms) else Counter()
    for cause in ("retard", "place sous la ligne"):
        sub = {k.split("|")[1]: v for k, v in m2.items() if k.split("|")[0] == cause}
        tot = sum(sub.values())
        print(f"M2, {cause} : {tot} cas ; " + ", ".join(f"{k} {v} ({v / max(1, tot):.1%})" for k, v in sub.items()))
    d = sorted(x for m in ms for x in m["écarts des couvreurs (m)"])
    if d:
        print(f"    écart sous la ligne (passes en profondeur) : médiane {d[len(d) // 2]:.1f} m, quartile haut {d[3 * len(d) // 4]:.1f} m")


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=40)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        analyse(json.load(open(args.analyse, encoding="utf-8"))["matchs"])
        return
    started = time.perf_counter()
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        ms = list(pool.map(play, range(args.matchs)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"matchs": ms}, fh, ensure_ascii=False)
    analyse(ms)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
