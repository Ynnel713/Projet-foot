"""Relevé du L56 (28/12/2026), jeu INCHANGÉ : photos des contacts de la tête à 16 m ou moins du but adverse, tirs de la tête et leur
suite, exemples pour l'écran (D-79), gardien sorti de sa surface dans le jeu de tête (partie B). Le même relevé joue l'ancien et le nouveau
moteur.

Relais, sans aucun tirage, autour de `match._header_choice` (choix du geste), `match._head` (départ du ballon), `match.aerial_rival` et
`match.aerial_under` (qui dispute le ballon), `portee.player_band` (tranche touchée par un gardien).
- `photos` : tout ce que lit le choix du geste (joueurs, adversaires perçus, gardien au sol ou non, ballon reçu, hauteur du contact, part du
  cou, mode, disputé ou non) et le geste choisi ; un fichier par relevé, relu par `l56a_scene.py`.
- `têtes` : [minute, joueur, geste, hauteur du contact, vitesse horizontale, vitesse verticale, x, y, cible, hauteur du ballon au départ,
  force que le choc permet vers le but (tirs), issue du tir au départ].
- `tirs` : [minute, joueur, distance, issue, xG neutre, temps jusqu'au gardien], tirs de la tête seulement (même joueur, même instant).
- `gardien sorti` (hors de sa surface, il ne joue pas à la main) : ballons touchés dans la tranche de la tête (une fois par contact) ;
  duels où il était à portée (`DUEL_RADIUS_M`), adversaire et non écarté : à hauteur du ballon, ou dessous (l'autre a sauté, personne
  d'autre ne dispute). Hauteur jugée à son plafond, sans le tirage de son saut que le moteur ferait (approximation déclarée).
  Non comptés : les deux lectures de l'anticipation (`match._opponent_instant`, `match._head_instant`).

  python l56_sonde.py jouer DEBUT N DOSSIER [--processus 4]     python l56_sonde.py reunir DEBUT N DOSSIER SORTIE
"""
import base64
import copy
import hashlib
import json
import lzma
import math
import os
import pickle
import random
import sys
from collections import Counter
from dataclasses import replace

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import porte  # noqa: E402
from v2engine import decision, duel_aerien, match, portee, shooting, tete  # noqa: E402

AUDIT_SEED, MINUTES = 20260923, float(os.environ.get("L56_MINUTES", "90"))
RELAYS = ("_header_choice", "_head", "aerial_rival", "aerial_under", "player_band")


class Probe:
    def __init__(self):
        self.photos, self.heads, self.out, self.touched = [], [], Counter(), set()
        self.kept = {n: getattr(portee if n == "player_band" else match, n) for n in RELAYS}

    def install(self, on: bool) -> None:
        for name in RELAYS:
            setattr(portee if name == "player_band" else match, name, getattr(self, name.lstrip("_")) if on else self.kept[name])

    def header_choice(self, player, players, now_s, modes, memory, ball_velocity, cushion=True, down_until_s=None, neck=1.0, z_contact=0.0):
        near = player.position.distance_to(match._OPPONENT_GOAL[player.team]) <= decision.HEADER_SHOT_RANGE_M
        photo = None
        if near:
            keeper = match._goalkeeper("away" if player.team == "home" else "home", players)
            rivals = [p for p in players if p.team != player.team]
            seen = memory.perceived_opponents(player, rivals, now_s, keeper.name if keeper else None) if memory is not None else None
            photo = {"joueur": player.name, "joueurs": copy.deepcopy(players), "vus": copy.deepcopy(seen), "s": now_s,
                     "mode": (modes or {}).get(player.team), "ballon": ball_velocity, "amorti": cushion,
                     "au sol": dict(down_until_s or {}), "cou": neck, "z": z_contact}
        action = self.kept["_header_choice"](player, players, now_s, modes, memory, ball_velocity, cushion=cushion,
                                             down_until_s=down_until_s, neck=neck, z_contact=z_contact)
        if photo is not None:
            photo["geste"] = None if action is None else action.kind
            self.photos.append(photo)
        return action

    def head(self, ball, player, action, players, now_s, *rest):
        at, z, neck, before = player.position, rest[4], rest[5], len(rest[1])
        force = tete.header_max_speed_mps(ball.velocity, match._OPPONENT_GOAL[player.team] - at, replace(player, neck_share=neck)) \
            if action.kind == "shot" else None
        result = self.kept["_head"](ball, player, action, players, now_s, *rest)
        self.heads.append([now_s / 60.0, player.name, action.kind, round(z, 3), round(ball.velocity.length(), 3), round(ball.vz, 3),
                           round(at.x, 1), round(at.y, 1), action.target.name if action.target is not None else None, round(ball.z, 3),
                           None if force is None else round(force, 3), rest[1][-1].outcome if len(rest[1]) > before else None])
        return result

    def near_keeper(self, player, players, excluded):
        return next((p for p in players if p.team != player.team and p.poste == "GK" and not portee.uses_hands(p) and not excluded(p)
                     and p.position.distance_to(player.position) <= duel_aerien.DUEL_RADIUS_M), None)

    def aerial_rival(self, player, players, z, excluded, reaches):
        keeper = None if portee.uses_hands(player) else self.near_keeper(player, players, excluded)
        if keeper is not None and portee.player_ceiling_m(keeper) >= z:  # jamais `reaches` : il tirerait le saut du gardien
            self.out["au duel, à hauteur"] += 1
        return self.kept["aerial_rival"](player, players, z, excluded, reaches)

    def aerial_under(self, player, players, z, excluded, reaches):  # appelé si personne ne dispute le ballon
        keeper = None if portee.uses_hands(player) or not duel_aerien.jumped(player, z) else self.near_keeper(player, players, excluded)
        if keeper is not None and portee.player_ceiling_m(keeper) < z:
            self.out["au duel, dessous"] += 1
        return self.kept["aerial_under"](player, players, z, excluded, reaches)

    def player_band(self, player, z):
        band = self.kept["player_band"](player, z)
        if player.poste == "GK" and band == portee.TETE and not portee.uses_hands(player):
            key = (player.name, player.position, round(z, 9))  # la tranche est relue après un duel gagné : un seul contact
            self.out["touché de la tête"] += key not in self.touched
            self.touched.add(key)
        return band


def play(i: int, bare: bool = False) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
    probe.install(not bare)
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(home, away, duration_minutes=MINUTES)
    finally:
        probe.install(False)
    goals = {"home": match._OPPONENT_GOAL["home"], "away": match._OPPONENT_GOAL["away"]}
    headed = {(round(h[0], 6), h[1]) for h in probe.heads if h[2] == "shot"}
    shots = [[round(s.minute, 2), s.player, round(goals[s.team].distance_to(match.Vec2(s.x, s.y)), 2), s.outcome, s.xg, s.keeper_time_s]
             for s in trace.shots if (round(s.minute, 6), s.player) in headed]
    return {"graine": i, "empreinte": hashlib.sha256(repr(trace).encode()).hexdigest()[:16], "clubs": [home.name, away.name],
            "tirs": len(trace.shots), "buts": len(trace.goals), "gestes": dict(Counter(h.gesture for h in trace.headers)),
            "têtes": [[round(h[0], 2), *h[1:]] for h in probe.heads], "tirs de la tête": shots, "gardien sorti": dict(probe.out),
            "photos": base64.b64encode(lzma.compress(pickle.dumps(probe.photos, 5))).decode()}


def bare(i: int) -> str:
    return play(i, True)["empreinte"]


def photos(row: dict) -> list[dict]:
    return pickle.loads(lzma.decompress(base64.b64decode(row["photos"])))


def read(rows: list[dict]) -> None:
    n = len(rows)
    shots = [s for r in rows for s in r["tirs de la tête"]]
    taken = [h for r in rows for h in r["têtes"] if h[2] == "shot"]
    found = [p for r in rows for p in photos(r)]
    print(f"{n} matchs, moteur {rows[0]['moteur'][:16]}")
    print(f"  tirs {sum(r['tirs'] for r in rows) / n:.2f} par match, buts {sum(r['buts'] for r in rows) / n:.2f}")
    gestures = sum((Counter(r["gestes"]) for r in rows), Counter())
    print("  gestes de la tête par match :", ", ".join(f"{k} {v / n:.2f}" for k, v in sorted(gestures.items())))
    print(f"  contacts à 16 m ou moins : {len(found)} ({len(found) / n:.2f} par match) ; gestes choisis",
          dict(Counter(str(p["geste"]) for p in found)))
    print(f"  tirs de la tête : {len(taken)} joués, {len(shots)} retrouvés dans la trace ({len(shots) / n:.2f} par match) ; issues",
          dict(Counter(s[3] for s in shots)))
    if taken:
        speeds = sorted(h[4] for h in taken)
        print(f"  vitesse horizontale au départ : min {speeds[0]:.1f}, médiane {speeds[len(speeds) // 2]:.1f}, max {speeds[-1]:.1f} m/s")
        flown = [h for h in taken if h[11] != shooting.SHANKED]
        total = [math.hypot(h[4], h[5]) for h in flown]
        print(f"  A6, tirs non dévissés {len(flown)} : partis du sol {sum(h[9] <= 0.0 for h in flown)}, au-dessus de la force du choc "
              f"(1 % de tolérance) {sum(t > 1.01 * h[10] for t, h in zip(total, flown))} ; dévissés {len(taken) - len(flown)}")
    out = sum((Counter(r["gardien sorti"]) for r in rows), Counter())
    print("  gardien hors de sa surface, sur tous les matchs :", dict(out) or "aucun cas",
          "; matchs concernés :", sum(bool(r["gardien sorti"]) for r in rows))
    assert len(taken) == len(shots), "tir de la tête sans trace"


def main() -> None:
    mode, start, count, folder = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    seeds = range(start, start + count)
    if mode == "jouer":
        os.makedirs(folder, exist_ok=True)
        workers = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 4
        engine = porte.engine_fingerprint(".")
        with ProcessPoolExecutor(workers) as pool:
            check = {}  # rejoués sans relais, même empreinte exigée : premier match de chaque centaine, matchs à gardien sorti
            for row in pool.map(play, seeds):
                with open(os.path.join(folder, f"l56-{row['graine']}.json"), "w", encoding="utf-8") as f:
                    json.dump({**row, "moteur": engine}, f, ensure_ascii=False)
                if row["graine"] % 100 == 0 or row["gardien sorti"] or row.get("anticipation"):  # `anticipation` : relevé du L56b
                    check[row["graine"]] = row["empreinte"]
            assert dict(zip(check, pool.map(bare, check))) == check, "le relevé change le match"
            print("rejoués sans relais, identiques :", list(check))
        return
    rows = []
    for i in seeds:
        with open(os.path.join(folder, f"l56-{i}.json"), encoding="utf-8") as f:
            rows.append(json.load(f))
    assert len({r["moteur"] for r in rows}) == 1, "moteurs mélangés"
    with open(sys.argv[5] + ".json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
    with open(sys.argv[5] + ".log", "w", encoding="utf-8") as f:
        sys.stdout = f
        read(rows)
        sys.stdout = sys.__stdout__


if __name__ == "__main__":
    main()
