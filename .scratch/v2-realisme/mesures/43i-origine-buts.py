"""Diagnostic 43i : origine des buts (perte de l'équipe qui encaisse dans les 15 s avant le but). Lecture seule.

Usage : python origine_buts.py <racine du dépôt> <nombre de matchs> <processus> <sortie.json>"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

ROOT = sys.argv[1]
sys.path.insert(0, ROOT)

WINDOW_S = 15.0  # comme « buts en transition » du banc
AXIS_HALF_WIDTH_M = 10.0  # dégagement « dans l'axe » : parti à 10 m ou moins de l'axe du terrain (mesure)


def one(i: int) -> dict:
    sys.path.insert(0, ROOT)
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    drops: list[tuple[float, str]] = []
    real = getattr(match, "_header_choice", None)

    def header_choice(player, *args, **kwargs):  # « laisser descendre » : choix rendu None (43i)
        action = real(player, *args, **kwargs)
        if action is None:
            drops.append((args[1] if len(args) > 1 else 0.0, player.team))
        return action
    match._header_choice = header_choice
    random.seed(20260923 + i)
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    trace = match.simulate_match(home, away, duration_minutes=90.0)
    match._header_choice = real
    events = trace.events
    head_pass = {(h.player, round(h.minute * 60.0, 2)): h.x for h in trace.headers if h.gesture == "remise"}
    clear_at = {(h.player, round(h.minute * 60.0, 2)): abs(h.y - 34.0) for h in trace.headers if h.gesture == "dégagement"}
    count: Counter = Counter()
    for e in events:
        if e.kind != "but":
            continue
        count["buts"] += 1
        t_goal = e.minute * 60.0
        scorer_team = e.team
        losses = [p for p in events if p.kind == "perte" and p.team != scorer_team
                  and 0.0 <= t_goal - p.minute * 60.0 <= WINDOW_S]
        if not losses:
            count["sans perte de l'équipe qui encaisse dans les 15 s"] += 1
            continue
        loss = losses[-1]
        t_loss = loss.minute * 60.0
        cause = events[loss.cause] if loss.cause is not None else None
        if loss.detail == "dégagement":
            gap = clear_at.get((loss.player, round(t_loss, 2)))
            if gap is None and cause is not None:
                gap = clear_at.get((cause.player, round(cause.minute * 60.0, 2)))
            side = "inconnu" if gap is None else "dans l'axe" if gap <= AXIS_HALF_WIDTH_M else "sur le côté"
            kind = f"dégagement de la tête perdu ({side})"
        elif any(team == loss.team and 0.0 <= t_loss - t <= 4.0 for t, team in drops):
            kind = "ballon perdu après « laisser descendre »"
        elif cause is not None and cause.kind == "passe" and cause.detail == "centre":
            kind = "centre perdu"
        elif cause is not None and cause.kind == "passe" and (cause.player, round(cause.minute * 60.0, 2)) in head_pass:
            x = head_pass[(cause.player, round(cause.minute * 60.0, 2))]
            own = (x < 52.5) if loss.team == "home" else (x > 52.5)
            kind = f"remise de la tête interceptée ({'dans sa moitié' if own else 'moitié adverse'})"
        elif cause is not None and cause.kind == "passe":
            kind = f"passe au pied interceptée ({cause.detail or 'ordinaire'})"
        else:
            kind = f"autre perte : {loss.detail} (cause : {cause.kind if cause else None}, {cause.detail if cause else None})"
        count[f"transition : {kind}"] += 1
    count["laisser descendre"] += len(drops)
    count["remises de la tête"] += len(head_pass)
    count["dégagements de la tête"] += sum(1 for h in trace.headers if h.gesture == "dégagement")
    count["dégagements de la tête dans l'axe"] += sum(1 for h in trace.headers
                                                     if h.gesture == "dégagement" and abs(h.y - 34.0) <= AXIS_HALF_WIDTH_M)
    return dict(count)


if __name__ == "__main__":
    n, workers, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    total: Counter = Counter()
    with ProcessPoolExecutor(workers) as pool:
        for c in pool.map(one, range(n)):
            total.update(c)
    json.dump(dict(total), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in sorted(total.items()):
        print(f"{k} : {v} ({v / n:.2f} par match)")
