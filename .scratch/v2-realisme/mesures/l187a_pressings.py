r"""`L187a`, M2 (dette D-82, DEC-287) : par où passent les ballons récupérés dans les 5 s d'un pressing, dans deux moteurs ? Et combien
viennent d'un lecteur de passe que la loi du `L164c2` ne ferait plus partir ? Mesure seule, moteur du dossier courant inchangé.
Fenêtre du pressing : celle de l'indicateur (`v2_indicators.Collector._pressing`, 3 m, 5 s), lue et non recopiée.
Causes, lues au journal (`PERTE`) : lecteur (passe coupée par un joueur parti la couper), autre passe, tacle, contrôle raté, reste.
  cd C:\simulafoot-series\L164d-avant ; ...python.exe ...\l187a_pressings.py jouer 100 --processus 18 --sortie AVANT.json --empreintes E.json
  ...python.exe ...\l187a_pressings.py lire AVANT.json APRES.json"""
import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(1, os.path.join(os.getcwd(), "src"))
import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul)

import argparse  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import scripts.measure_v2 as banc  # noqa: E402
from scripts.mesure_valeur_conduites import fingerprint  # noqa: E402
from v2engine import anticipation, freinage, match  # noqa: E402

CAUSES = ("lecteur", "autre passe", "tacle", "contrôle raté", "reste")
NEW_LAW = r"C:\simulafoot-series\L164d-base\v2engine\movement.py"  # `6d52f4a0`, loi du `L164c2`
CONTACT_M = 1.0
LIMIT = 7.0  # récupérations par match (DEC-287 : la moitié de 14)


def new_law():
    spec = importlib.util.spec_from_file_location("movement_l164c2", NEW_LAW)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.time_to_reach_s


class Probe:
    def __init__(self):
        self.reach, self.flight, self.loss, self.count, self.cuts, self.last = new_law(), {}, None, Counter(), [], None

    def readers(self, real):
        def pass_readers(start, velocity, aim, opponents):
            out = real(start, velocity, aim, opponents)
            self.flight = {}
            by_name = {p.name: p for p in opponents}
            path = aim - start  # joueurs que la loi de lecture admettrait, avant le tirage : actuelle du moteur, `L164c2`, à portée de jambe
            length, speed = path.length(), velocity.length()
            for p in opponents if length >= 1e-9 and speed >= 1e-9 else ():
                u, rel = path * (1.0 / length), p.position - start
                along = min(length, max(0.0, rel.x * u.x + rel.y * u.y))
                point = start + u * along
                d = p.position.distance_to(point)
                if d > anticipation.READING_LANE_M:
                    continue
                ball_s = freinage.travel_time_s(along, speed)
                self.count["admis, loi du moteur"] += anticipation.reading_point(start, velocity, aim, p) is not None
                self.count["admis, loi du L164c2"] += ball_s is None or self.reach(p, point) <= ball_s
                self.count["admis, à portée de jambe"] += ball_s is None or d <= CONTACT_M or self.reach(
                    p, p.position + (point - p.position) * ((d - CONTACT_M) / d)) <= ball_s
            for name, point in out.items():
                p, along = by_name[name], (point - start).length()
                ball_s, d = freinage.travel_time_s(along, velocity.length()), p.position.distance_to(point)
                late = ball_s is not None and self.reach(p, point) > ball_s
                near = p.position + (point - p.position) * ((d - CONTACT_M) / d) if d > CONTACT_M else p.position
                late_near = d > CONTACT_M and ball_s is not None and self.reach(p, near) > ball_s
                self.flight[name] = (late, late_near)
                self.count["lecteurs"] += 1
                self.count["lecteurs refusés par la loi du L164c2"] += late
            return out
        return pass_readers

    def log(self, real):
        def _log(ball, now_s, kind, team, player, detail=None, other=None, *args, **kwargs):
            if kind == match.PERTE:
                read = detail == "passe interceptée" and other in ball.readers
                cause = "lecteur" if read else {"passe interceptée": "autre passe", "contrôle": "contrôle raté"}.get(
                    detail, "reste" if detail in ("conduite", "dégagement") else "tacle")
                gap = None
                if read and self.last is not None:  # distance du lecteur à la course du ballon pendant ce pas
                    was, spot = self.last[0], self.last[1].get(other)
                    if spot is not None:
                        path, rel = ball.position - was, spot - was
                        square = path.x ** 2 + path.y ** 2
                        share = min(1.0, max(0.0, (rel.x * path.x + rel.y * path.y) / square)) if square > 0.0 else 0.0
                        gap = (rel - path * share).length()
                self.loss = (team, cause, detail, self.flight.get(other, (False, False)) if read else (False, False), gap, now_s)
                self.count["pertes : " + cause] += 1
            return real(ball, now_s, kind, team, player, detail, other, *args, **kwargs)
        return _log

    def collector(self, real):
        probe = self

        class Watching(real):
            def _pressing(self, now_s, players, ball, by_name, dt):
                key = "pressings suivis d'une récupération en 5 s"
                before, (team, opened) = self.count[key], self.press_open or (None, 0.0)
                super()._pressing(now_s, players, ball, by_name, dt)
                probe.last = (ball.position, {p.name: p.position for p in players})
                if self.count[key] > before:
                    known = probe.loss is not None and probe.loss[0] != team and probe.loss[5] > opened  # perte de CE pressing
                    _, cause, _, (late, late_near), gap, _ = probe.loss if known else (None, "reste", None, (False, False), None, None)
                    probe.count["récupérations sans perte tracée"] += not known
                    probe.loss = None  # une perte n'explique qu'une récupération
                    probe.count["récupérations : " + cause] += 1
                    if cause == "lecteur":
                        probe.cuts.append([bool(late), bool(late_near), gap])
        return Watching


def play(i: int) -> dict:
    probe, prints = Probe(), []
    saved = [(match, "pass_readers", match.pass_readers), (match, "_log", match._log), (banc, "Collector", banc.Collector),
             (match, "simulate_match", match.simulate_match)]
    real_match = match.simulate_match

    def simulate_match(*args, **kwargs):
        trace = real_match(*args, **kwargs)
        prints.append(fingerprint(trace))
        return trace
    match.pass_readers, match._log = probe.readers(match.pass_readers), probe.log(match._log)
    match.simulate_match = simulate_match
    banc.Collector = probe.collector(banc.Collector)
    try:
        k = banc.run(1, start=i).count
    finally:
        for where, name, real in saved:
            setattr(where, name, real)
    return {"match": i, "empreinte": prints[0], "pressings": k["pressings"],
            "récupérations": int(k["pressings suivis d'une récupération en 5 s"]), "comptes": dict(probe.count), "coupes": probe.cuts}


def read(before: str, after: str) -> None:
    a, b = ([json.load(open(path, encoding="utf-8")) for path in (before, after)])
    assert [m["match"] for m in a] == [m["match"] for m in b]
    n = len(a)

    def line(label, value, digits=1):
        x, y = [value(m) for m in a], [value(m) for m in b]
        gaps = [v - u for u, v in zip(x, y)]
        mean = sum(gaps) / n
        half = 1.96 * math.sqrt(sum((g - mean) ** 2 for g in gaps) / (n - 1) / n) if n > 1 else math.nan
        print(f"  {label:52s} {sum(x) / n:8.{digits}f} -> {sum(y) / n:8.{digits}f}  ({mean:+.{digits}f} ± {half:.{digits}f})")
        return mean, half
    print(f"par match, {n} matchs appariés")
    line("pressings", lambda m: m["pressings"])
    line("récupérations en 5 s", lambda m: m["récupérations"])
    print(f"  part : {sum(m['récupérations'] for m in a) / sum(m['pressings'] for m in a):.4f} -> "
          f"{sum(m['récupérations'] for m in b) / sum(m['pressings'] for m in b):.4f}")
    found = {c: line("  par " + c, lambda m: m["comptes"].get("récupérations : " + c, 0)) for c in CAUSES}
    line("  sans perte tracée (comptées au reste)", lambda m: m["comptes"].get("récupérations sans perte tracée", 0))
    for m in a + b:  # une cause ne peut pas récupérer plus de ballons qu'elle n'en fait perdre
        for c in CAUSES[:-1]:
            assert m["comptes"].get("récupérations : " + c, 0) <= m["comptes"].get("pertes : " + c, 0), (m["match"], c)
    for c in CAUSES:
        line("pertes de balle, tout le match : " + c, lambda m: m["comptes"].get("pertes : " + c, 0))
    line("lecteurs partis", lambda m: m["comptes"].get("lecteurs", 0))
    line("  que la loi du L164c2 refuse", lambda m: m["comptes"].get("lecteurs refusés par la loi du L164c2", 0))
    for law in ("loi du moteur", "loi du L164c2", "à portée de jambe"):
        line("joueurs admis à la lecture, avant tirage : " + law, lambda m: m["comptes"].get("admis, " + law, 0))
    late = [sum(c[0] for c in m["coupes"]) for m in a]
    mean = sum(late) / n
    half = 1.96 * math.sqrt(sum((v - mean) ** 2 for v in late) / (n - 1) / n) if n > 1 else math.nan
    refused = [c for m in a for c in m["coupes"] if c[0]]
    gaps = sorted(c[2] for c in refused if c[2] is not None)
    print(f"corroboration, moteur d'avant : récupérations par un lecteur que la loi du L164c2 refuse {mean:.1f} ± {half:.1f} par match")
    if refused:
        print(f"  distance à la course du ballon : médiane {gaps[len(gaps) // 2]:.2f} m, p90 {gaps[int(0.9 * len(gaps))]:.2f} m ; admis s'il "
              f"suffisait d'être à {CONTACT_M:.0f} m du ballon : {sum(not c[1] for c in refused) / len(refused):.0%}")
    drop, width = -found["lecteur"][0], found["lecteur"][1]
    if drop - width >= LIMIT and mean - half >= LIMIT:
        word = "POSITIVE : cause établie"
    elif drop + width < LIMIT or mean + half < LIMIT:
        word = "NÉGATIVE : cause non établie"
    else:
        word = "AMBIGUË"
    print(f"M2 : récupérations par lecteur en moins {drop:.1f} ± {width:.1f} par match, corroboration {mean:.1f} ; seuil {LIMIT:.0f} : {word}")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("jouer")
    p.add_argument("matchs", type=int)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--processus", type=int, default=18)
    p.add_argument("--sortie", required=True)
    p.add_argument("--empreintes")
    p = sub.add_parser("lire")
    p.add_argument("avant")
    p.add_argument("apres")
    args = parser.parse_args()
    if args.action == "lire":
        read(args.avant, args.apres)
        return 0
    assert os.path.abspath(match.__file__).startswith(os.getcwd()), "moteur du dossier courant"
    t0 = time.time()
    with ProcessPoolExecutor(min(args.processus, args.matchs)) as pool:
        games = list(pool.map(play, range(args.debut, args.debut + args.matchs)))
    with open(args.sortie, "w", encoding="utf-8") as f:
        json.dump(games, f, ensure_ascii=False)
    print(f"{len(games)} matchs en {time.time() - t0:.0f} s, moteur {os.getcwd()} ; récupérations expliquées "
          f"{sum(sum(v for k, v in g['comptes'].items() if k.startswith('récupérations :')) for g in games)} sur {sum(g['récupérations'] for g in games)}")
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            known = {m["match"]: m["empreinte"] for m in json.load(f)}
        same = sum(known.get(g["match"]) == g["empreinte"] for g in games)
        print(f"empreintes identiques {same} sur {len(games)}")
        return 0 if same == len(games) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
