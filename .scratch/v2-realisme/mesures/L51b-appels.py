r"""Option 3 du ticket v2-realisme/L51b (décision du propriétaire du 16/12/2026 : « Oui ») : pourquoi le compteur
« appels dans le dos par match » monte de 15 % (mesure seule, aucun code moteur ; demande de mesure de Fred).

Enveloppe du banc (`scripts.measure_v2.run`, un match par appel, graine `AUDIT_SEED + i`) : le collecteur compte un
« appel dans le dos » quand une course qui crée une option finit à `ON_THE_LINE_M` ou moins de la ligne du hors-jeu
(`v2_indicators.Collector._deep_run`). Pour chacune de ces courses comptées :
- (a) décidée dans le dos : pendant la course, l'appel du joueur dans le cerveau (`runs`, argument de `match.think`)
  avait son 3e terme (appel dans le dos tenu, `cerveau.decide`) au moins une fois ; sinon « vers un espace libre » ;
- (b) une passe de son équipe en vol pendant la course (`ball.holder` vide, `ball.receiver` de son équipe), et le
  passeur pressé au départ (défenseur le plus proche à moins de (PRESSED_M + FREE_M) / 2 : terme de pression tenu > 0) ;
- (c) ligne du hors-jeu (`offside_line` : distance au but de l'attaquant ; plus petite = défense plus haute) au début et à la fin ;
- (d) course conclue par la réception du ballon.
Aussi : appels dans le dos décidés (passage d'un joueur à un appel à 3 termes) et appels en arc par motif.
Lecture déclarée (Fred, avant la mesure) : si au moins 70 % de la hausse vient de courses non décidées dans le dos,
avec une ligne qui finit plus haute, et si les appels décidés restent dans ± 5 % -> effet de la mesure et du modèle
(option 1) ; si ce sont les appels décidés qui montent, ou si hors-jeu ou face-à-face montent nettement par appel ->
vraie dérive (retour au propriétaire, option 2 ou ticket rangé dans sa phase).

  relevé : (racine du moteur mesuré) python <chemin>\L51b-appels.py 20 --processus 14 --json f.json
  lecture : python L51b-appels.py --comparer avant.json apres.json"""
import argparse
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())

ARC_NOT_READY = "appel en arc : il longe la ligne, le porteur n'est pas prêt"
ARC_ELSEWHERE = "appel en arc : il longe la ligne, la passe va à un autre"


def play(i: int) -> dict:
    from scripts import measure_v2, v2_indicators as V
    from v2engine import match
    from v2engine.bloc import FREE_M, PRESSED_M
    from v2engine.offside import offside_line

    state = {"now": 0.0}
    info: dict[str, dict] = {}  # course en cours (au sens du collecteur) -> relevés
    deep_state: dict[str, bool] = {}
    out = Counter()
    rows = []
    pressed_by_team: dict[str, bool] = {}
    flight = {"team": None, "pressed": False}

    real_think = match.think

    def think(player, *args, **kwargs):
        intention = real_think(player, *args, **kwargs)
        runs = args[3] if len(args) > 3 else kwargs.get("runs")
        deep = bool(runs) and len(runs.get(player.name, ())) >= 3
        if deep and not deep_state.get(player.name):
            out["appels dans le dos décidés"] += 1
        deep_state[player.name] = deep
        if deep and player.name in info:
            info[player.name]["décidé"] = True
        return intention

    real_runs, real_deep, real_target = V.Collector._runs, V.Collector._deep_run, V.Collector.on_target

    def line_progress(team, ball, players):
        line = offside_line(team, ball.position, [p for p in players if p.team != team])
        return line

    def runs_hook(self, now_s, players, ball):
        state["now"] = now_s
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is not None:
            gap = min((p.position.distance_to(holder.position) for p in players if p.team != holder.team
                       and p.poste != "GK"), default=99.0)
            pressed_by_team[holder.team] = gap < (PRESSED_M + FREE_M) / 2.0
            flight["team"] = None
        else:
            receiver = next((p for p in players if p.name == ball.receiver), None) if ball.receiver else None
            if receiver is not None and ball.last_pass_team == receiver.team:
                if flight["team"] != receiver.team:
                    flight["team"], flight["pressed"] = receiver.team, pressed_by_team.get(receiver.team, False)
            else:
                flight["team"] = None
        before = set(self.runs)
        real_runs(self, now_s, players, ball)
        team_of = {p.name: p.team for p in players}
        for name in set(self.runs) - before:
            info[name] = {"décidé": deep_state.get(name, False), "vol": False, "pressé": False,
                          "ligne début": line_progress(team_of[name], ball, players)}
        for name in list(info):
            if name not in self.runs and name not in before:
                info.pop(name, None)
        for name in self.runs:
            if name in info and flight["team"] == team_of.get(name):
                info[name]["vol"] = True
                info[name]["pressé"] = info[name]["pressé"] or flight["pressed"]

    def deep_hook(self, name, team, end, players, ball):
        line = offside_line(team, ball.position, [p for p in players if p.team != team])
        counted = line is not None and V.progress(team, end.x) >= line - V.ON_THE_LINE_M
        real_deep(self, name, team, end, players, ball)
        run = info.pop(name, None)
        if counted and run is not None:
            rows.append({"décidé": run["décidé"], "vol": run["vol"], "pressé": run["pressé"],
                         "ligne début": run["ligne début"], "ligne fin": line, "reçu": ball.holder == name})

    def target_hook(self, name, target, action="", reason=""):
        previous = self.actions.get(name, ("", ""))[1]
        if reason.startswith(V.ARC_WAIT) and not previous.startswith(V.ARC_WAIT):
            out["arc : " + ("porteur pas prêt" if reason.startswith(ARC_NOT_READY) else
                            "passe à un autre" if reason.startswith(ARC_ELSEWHERE) else "autre")] += 1
        real_target(self, name, target, action, reason)

    match.think = think
    V.Collector._runs, V.Collector._deep_run, V.Collector.on_target = runs_hook, deep_hook, target_hook
    try:
        collector = measure_v2.run(1, start=i)
    finally:
        match.think = real_think
        V.Collector._runs, V.Collector._deep_run, V.Collector.on_target = real_runs, real_deep, real_target
    return {"match": i, "appels dans le dos (collecteur)": collector.count.get("appels dans le dos", 0) or sum(collector.deep_runs.values()),
            "hors-jeu": collector.count.get("hors-jeu", 0), "compteurs": dict(out), "courses": rows}


def summary(ms: list[dict]) -> dict:
    n = len(ms)
    rows = [r for m in ms for r in m["courses"]]
    c = Counter()
    for m in ms:
        c.update(m["compteurs"])
    out = {"matchs": n, "appels dans le dos comptés par match": len(rows) / n,
           "contrôle (collecteur) par match": sum(m["appels dans le dos (collecteur)"] for m in ms) / n}
    for key, f in (("décidés dans le dos", lambda r: r["décidé"]), ("vers un espace libre", lambda r: not r["décidé"]),
                   ("avec une passe de l'équipe en vol", lambda r: r["vol"]),
                   ("passe en vol, passeur pressé", lambda r: r["vol"] and r["pressé"]),
                   ("vers un espace libre, passe en vol", lambda r: not r["décidé"] and r["vol"]),
                   ("conclus par la réception", lambda r: r["reçu"])):
        out[f"comptés {key}, par match"] = sum(map(f, rows)) / n
    ok = [r for r in rows if r["ligne début"] is not None and r["ligne fin"] is not None]
    for key, f in (("décidés", lambda r: r["décidé"]), ("espace libre", lambda r: not r["décidé"])):
        sel = [r for r in ok if f(r)]
        if sel:
            out[f"ligne du hors-jeu au début, {key} (m depuis le but de l'attaquant ; plus petit = défense plus haute)"] = sum(r["ligne début"] for r in sel) / len(sel)
            out[f"ligne du hors-jeu à la fin, {key} (m depuis le but de l'attaquant ; plus petit = défense plus haute)"] = sum(r["ligne fin"] for r in sel) / len(sel)
    for k, v in sorted(c.items()):
        out[f"{k}, par match"] = v / n
    return out


def compare(a: list[dict], b: list[dict]) -> None:
    sa, sb = summary(a), summary(b)
    for k in sa:
        va, vb = sa[k], sb.get(k)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and k != "matchs":
            rel = f" ({vb / va - 1:+.1%})" if va else ""
            print(f"{k} : {va:.3f} -> {vb:.3f}{rel}")
    rise = sb["appels dans le dos comptés par match"] - sa["appels dans le dos comptés par match"]
    free = sb["comptés vers un espace libre, par match"] - sa["comptés vers un espace libre, par match"]
    decided = sb["appels dans le dos décidés, par match"] / sa["appels dans le dos décidés, par match"] - 1 \
        if sa.get("appels dans le dos décidés, par match") else float("nan")
    share = free / rise if rise else float("nan")
    print(f"\nhausse des comptés : {rise:+.2f} par match, dont vers un espace libre {free:+.2f} ({share:.0%}) ; "
          f"appels dans le dos décidés {decided:+.1%}")
    verdict = share >= 0.7 and abs(decided) <= 0.05
    print("lecture déclarée : " + ("effet de la mesure et du modèle (option 1)" if verdict
                                   else "pas d'effet de mesure établi : retour au propriétaire"))


def main(argv) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int, nargs="?", default=20)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args(argv)
    if args.comparer:
        a, b = (json.load(open(p, encoding="utf-8"))["matchs"] for p in args.comparer)
        compare(a, b)
        return
    with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
        ms = list(pool.map(play, range(args.matchs)))
    with open(args.json, "w", encoding="utf-8") as fh:
        json.dump({"matchs": ms}, fh, ensure_ascii=False)
    for k, v in summary(ms).items():
        print(f"{k} : {v}")


if __name__ == "__main__":
    main(sys.argv[1:])
