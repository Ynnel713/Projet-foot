"""D-82, porte 3 (`L106`, DEC-294) : part des pressings suivis d'une récupération dans les 5 s, moteur et vrais matchs, UNE seule
définition (`Windows`).

- Ouverture : un joueur de champ adverse passe à moins de 3 m du porteur, sans fenêtre déjà ouverte.
- Succès : l'équipe qui presse tient le ballon dans les 5 s, passes de l'adversaire permises entre-temps, sans arrêt de jeu avant.
- Une fenêtre coupée par un arrêt de jeu est un échec. Le tireur d'un coup de pied arrêté n'est pas un porteur pressé.
- « Tenir » : le moteur ne donne pas le ballon à celui qui le joue de la tête ; les possessions de la tête du réel sont donc écartées
  (variante « têtes comptées » rapportée).
La définition d'origine (banc, `v2_indicators._pressing`, sans arrêt de jeu) est relevée à côté, pour contrôler l'instrument.

Réel : SkillCorner (`player_possession`, touches successives d'un même joueur fusionnées ; citer SkillCorner, licence MIT), Metrica
en contrôle (porteur tiré des événements ; citer Metrica Sports). Totaux seulement, aucune donnée recopiée.

  python l106_pressings.py reel SORTIE.json [--processus 4]
  python l106_pressings.py cas-reel MATCH N        python l106_pressings.py cas-moteur GRAINE N     (fenêtres à relire à la main)
  python l106_pressings.py lire MOTEUR.json REEL.json          python l106_pressings.py banc MOTEUR-d82.json MOTEUR-banc.json
Moteur : `l106_releves.py jouer ... --sondes d82,banc`.
"""
from __future__ import annotations

import csv
import json
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), HERE]
import scripts.processus  # noqa: E402,F401
import numpy as np  # noqa: E402

RADIUS_M, WINDOW_S, CLOSE_M = 3.0, 5.0, 1.5  # DEC-294
THIRDS = ("à lui", "milieu", "adverse")  # tiers du terrain du point de vue de l'équipe du porteur
CELLS = [f"{t}|{d}" for t in THIRDS for d in ("moins de 1,5 m", "1,5 à 3 m")]
EPS = 1e-9


class Windows:
    """Fenêtres de pressing. `step` : un instant ; `holder` = (nom, équipe, avancée de 0 à 1 vers le but adverse, vu à l'image) ou None ;
    `rivals` = [(distance, nom, vu à l'image)], joueurs de champ adverses du porteur."""

    def __init__(self, stops: bool = True, margin: float = EPS) -> None:
        """`margin` : 5 s pile compte comme 5 s ; 0 pour le contrôle, car le banc compare les temps bruts, arrondis de calcul compris."""
        self.stops, self.limit, self.since, self.open, self.team, self.rows = stops, WINDOW_S + margin, 0.0, None, None, []

    def close(self, won: bool, why: str, t: float) -> None:
        self.open.update(gagne=won, fin=why, t1=round(t, 2))
        self.rows.append(self.open)
        self.open = None

    def stop(self, t: float) -> None:
        if self.open is not None and self.stops:
            self.close(False, "arrêt", t)

    def step(self, t: float, holder: tuple | None, rivals: list) -> None:
        if holder is not None:
            self.team = holder[1]
        if self.open is not None and self.team == self.open["equipe"]:
            self.close(t - self.since <= self.limit, "récupération", t)
        if self.open is not None and t - self.since > self.limit:
            self.close(False, "5 s", t)
        if holder is None or not rivals or self.open is not None:
            return
        d, name, seen = min(rivals)
        if d < RADIUS_M:
            third = THIRDS[min(2, max(0, int(holder[2] * 3.0)))]
            self.since = t
            self.open = {"t0": round(t, 2), "equipe": "away" if holder[1] == "home" else "home", "porteur": holder[0], "presseur": name,
                         "case": f"{third}|{'moins de 1,5 m' if d < CLOSE_M else '1,5 à 3 m'}", "d": round(d, 2), "vus": bool(holder[3] and seen)}

    def end(self, t: float) -> None:
        if self.open is not None:
            self.close(False, "fin", t)


def tally(rows: list[dict]) -> dict:
    out = {"cases": {c: [0, 0] for c in CELLS}, "vus": {c: [0, 0] for c in CELLS}, "fins": Counter(r["fin"] for r in rows)}
    for r in rows:
        for key in ("cases", "vus") if r["vus"] else ("cases",):
            out[key][r["case"]][0] += 1
            out[key][r["case"]][1] += r["gagne"]
    return out


# --- moteur ---------------------------------------------------------------------------------------------------------------


class Probe:
    def __init__(self) -> None:
        self.new, self.old, self.now = Windows(), Windows(stops=False, margin=0.0), 0.0

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        from v2engine.geometry import PITCH_LENGTH_M
        self.now = now_s
        if scoring_team is not None:
            self.old.team = None  # le banc clôt la possession sur un but
        dead = scoring_team is not None or getattr(ball, "restart", None) is not None
        if dead:
            self.new.stop(now_s)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        seat, rivals = None, []
        if holder is not None:
            x = holder.position.x / PITCH_LENGTH_M
            seat = (holder.name, holder.team, x if holder.team == "home" else 1.0 - x, True)
            rivals = [(p.position.distance_to(holder.position), p.name, True) for p in players if p.team != holder.team and p.poste != "GK"]
        self.old.step(now_s, seat, rivals)
        taker = ball.set_piece is not None and seat is not None and ball.set_piece.taker == seat[0]
        self.new.step(now_s, None if dead or taker else seat, rivals)


def play(i: int) -> dict:
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
    from v2engine import match
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    random.seed(AUDIT_SEED + i)
    trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0, observer=probe)
    won, count = sum(r["gagne"] for r in probe.old.rows), len(probe.old.rows) + (probe.old.open is not None)
    probe.new.end(probe.now)
    return {"match": i, "empreinte": fingerprint(trace), "origine": [count, won], **tally(probe.new.rows), "fenêtres": probe.new.rows}


# --- réel -----------------------------------------------------------------------------------------------------------------


def skill_touches(match_id: str, heads: bool = False) -> list[dict]:
    """Possessions de joueur, dans l'ordre, touches successives d'un même joueur fusionnées ; `arrêt` : arrêt de jeu juste avant."""
    from scripts import suivi_reel as sr
    folder = sr.DATA_DIR / "skillcorner" / match_id
    with (folder / f"{match_id}_dynamic_events.csv").open(encoding="utf-8", newline="") as f:
        rows = sorted((r for r in csv.DictReader(f) if r["event_type"] == "player_possession"), key=lambda r: (int(r["frame_start"]), int(r["frame_end"])))
    out, stopped, period = [], True, None
    for r in rows:
        stopped = stopped or bool(r["game_interruption_before"]) or r["period"] != period
        period = r["period"]
        if heads or r["is_header"] != "True":  # une tête ne tient pas le ballon, mais un arrêt qui l'entoure compte
            a, b = int(r["frame_start"]), int(r["frame_end"])
            if out and out[-1]["joueur"] == r["player_id"] and not stopped:
                out[-1]["b"] = max(out[-1]["b"], b)
            else:
                out.append({"a": a, "b": b, "joueur": r["player_id"], "arrêt": stopped})
            stopped = False
        stopped = stopped or bool(r["game_interruption_after"])
    return out


def follow(touches: list[dict], frames, windows: Windows) -> list[dict]:
    """`frames` : (image, instant, {joueur: (équipe, x, y, gardien, vu)}, longueur). Arrêt de jeu lu dès la fin de la touche d'avant."""
    k, t = 0, 0.0
    for number, t, men, length in frames:
        while k < len(touches) and touches[k]["b"] < number:
            k += 1
        touch = touches[k] if k < len(touches) else None
        if touch is None or touch["arrêt"] and number < touch["a"]:
            windows.stop(t)
        seat, rivals = None, []
        if touch is not None and touch["a"] <= number and touch["joueur"] in men:
            team, x, y, _, seen = men[touch["joueur"]]
            seat = (touch["joueur"], team, x / length if team == "home" else 1.0 - x / length, seen)
            rivals = [(math.hypot(q[1] - x, q[2] - y), n, q[4]) for n, q in men.items() if q[0] != team and not q[3]]
        windows.step(t, seat, rivals)
    windows.end(t)
    return windows.rows


def skill_frames(match_id: str):
    """Instant : numéro d'image / 10, continu d'une période à l'autre."""
    from scripts import rapport_defensif as rd
    from scripts import suivi_reel as sr
    length = sr.skillcorner_match(match_id).length_m
    for number, frame in zip(rd._skillcorner_passes(match_id)[0], sr.read_skillcorner(match_id), strict=True):
        yield number, number / 10.0, {p.id: (p.team, p.x, p.y, p.role == "GK", p.detected) for p in frame.players}, length


def skillcorner(job: tuple[str, bool]) -> dict:
    match_id, heads = job
    touches = skill_touches(match_id, heads)
    rows = follow(touches, skill_frames(match_id), Windows())
    return {"match": match_id, "touches": len(touches), **tally(rows), "fenêtres": rows}


def metrica_touches(game: int) -> list[dict]:
    """Porteur tiré des événements : du ballon reçu (fin de la passe qui lui est donnée, ou sa récupération) à son geste suivant."""
    from scripts import suivi_reel as sr
    path = sr.DATA_DIR / "metrica" / f"Sample_Game_{game}" / f"Sample_Game_{game}_RawEventsData.csv"
    out, have, stopped, period = [], None, True, None

    def hold(a: int, b: int, name: str) -> None:
        nonlocal stopped
        if out and out[-1]["joueur"] == name and not stopped:
            out[-1]["b"] = max(out[-1]["b"], b)
        else:
            out.append({"a": a, "b": max(a, b), "joueur": name, "arrêt": stopped})
        stopped = False
    with path.open(encoding="utf-8-sig", newline="") as f:
        for e in csv.DictReader(f):
            kind, a, b = e["Type"], int(e["Start Frame"]), int(e["End Frame"])
            who, to = (f"{e['Team'].lower()}-{e[side]}" if e[side] else None for side in ("From", "To"))
            if e["Period"] != period:
                period, have, stopped = e["Period"], None, True
            if kind == "SET PIECE":
                have, stopped = None, True
            elif kind == "BALL OUT":
                if have is not None and have[0] == who:
                    hold(have[1], a, who)
                have, stopped = None, True
            elif kind in ("PASS", "SHOT", "BALL LOST"):
                if "HEAD" not in e["Subtype"]:
                    hold(have[1] if have is not None and have[0] == who else a, a, who)
                have = (to, b) if kind == "PASS" and to is not None else None
                stopped = stopped or "OFFSIDE" in e["Subtype"] or "GOAL" in e["Subtype"] and kind == "SHOT" or "OUT" in e["Subtype"]
            elif kind == "RECOVERY":
                have = (who, a)
            elif kind in ("FAULT RECEIVED", "CARD"):
                have, stopped = None, True
    return out


def metrica(game: int) -> dict:
    from scripts import suivi_reel as sr

    def frames():
        keepers, period = set(), None
        for n, frame in enumerate(sr.read_metrica(game), start=1):
            if frame.period != period:
                period = frame.period
                keepers = {side((p for p in frame.players if p.team == team), key=lambda p: p.x).id for team, side in ((sr.HOME, min), (sr.AWAY, max))}
            yield n, n / sr.METRICA_FPS, {p.id: (p.team, p.x, p.y, p.id in keepers, True) for p in frame.players}, sr.METRICA_LENGTH_M
    touches = [{**t, "joueur": t["joueur"]} for t in metrica_touches(game)]
    rows = follow(touches, frames(), Windows())
    return {"match": f"metrica {game}", "touches": len(touches), **tally(rows), "fenêtres": rows}


# --- lecture --------------------------------------------------------------------------------------------------------------


def table(games: list[dict], key: str = "cases") -> np.ndarray:
    """(match, case, [ouvertures, succès])"""
    return np.array([[g[key][c] for c in CELLS] for g in games], dtype=float)


def share(engine: np.ndarray, real: np.ndarray) -> tuple[float, float]:
    """Part standardisée sur les six cases, poids du réel : (moteur, réel). Une case vide d'un côté est écartée des deux."""
    ok = (engine[:, 0] > 0) & (real[:, 0] > 0)
    w = real[ok, 0] / real[ok, 0].sum()
    return float((w * engine[ok, 1] / engine[ok, 0]).sum()), float((w * real[ok, 1] / real[ok, 0]).sum())


def gap(engine: np.ndarray, real: np.ndarray, n: int = 4000) -> dict:
    """E = (moteur - réel) / réel, intervalle à 95 % par tirage des matchs des deux côtés."""
    rng = np.random.default_rng(1)
    a, b = share(engine.sum(0), real.sum(0))
    draws = []
    for _ in range(n):
        x, y = share(engine[rng.integers(0, len(engine), len(engine))].sum(0), real[rng.integers(0, len(real), len(real))].sum(0))
        draws.append(x / y - 1.0)
    low, high = np.quantile(draws, (0.025, 0.975))
    return {"moteur": a, "réel": b, "E": a / b - 1.0, "bas": float(low), "haut": float(high)}


def verdict(g: dict) -> str:
    """Règle de la fiche `L106` (DEC-294), écrite avant toute mesure."""
    if (g["haut"] - g["bas"]) / 2.0 > 0.12:
        return "INSTRUMENT REFUSÉ (demi-intervalle au-dessus de 12 %) : porte 1 gardée, propriétaire"
    if g["E"] < -0.05 and g["haut"] < 0.0:
        return "VRAI DÉFAUT : bloquante, propriétaire"
    return "NON INFÉRIEUR : déplacement de la référence proposé au propriétaire" if g["bas"] >= -0.05 else "AMBIGU : porte 1 gardée, propriétaire"


def load(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read(engine_path: str, real_path: str) -> str:
    engine, real = load(engine_path)["matchs"], load(real_path)
    out = [f"{len(engine)} matchs du moteur, {len(real['skillcorner'])} SkillCorner"]
    rows = (("QUI DÉCIDE", table(engine), table(real["skillcorner"])),
            ("porteur et presseur à l'image", table(engine), table(real["skillcorner"], "vus")),
            ("têtes du réel comptées", table(engine), table(real["têtes comptées"])),
            ("Metrica (contrôle, 2 matchs)", table(engine), table(real["metrica"])))
    for name, e, r in rows:
        g = gap(e, r)
        raw_e, raw_r = (t.sum((0, 1))[1] / t.sum((0, 1))[0] for t in (e, r))
        out.append(f"{name} : moteur {g['moteur']:.4f}, réel {g['réel']:.4f}, E {g['E']:+.1%} [{g['bas']:+.1%} ; {g['haut']:+.1%}] ; part brute "
                   f"{raw_e:.4f} contre {raw_r:.4f} ; pressings par match {e[..., 0].sum() / len(e):.0f} contre {r[..., 0].sum() / len(r):.0f}"
                   + (f"\n  → {verdict(g)}" if name == "QUI DÉCIDE" else ""))
    e, r = table(engine).sum(0), table(real["skillcorner"]).sum(0)
    for k, c in enumerate(CELLS):
        out.append(f"  {c} : moteur {e[k, 1] / max(1, e[k, 0]):.3f} ({e[k, 0]:.0f}), réel {r[k, 1] / max(1, r[k, 0]):.3f} ({r[k, 0]:.0f})")
    for name, games in (("moteur", engine), ("réel", real["skillcorner"])):
        ends = sum((Counter(g["fins"]) for g in games), Counter())
        out.append(f"  fins, {name} : " + ", ".join(f"{k} {v / sum(ends.values()):.1%}" for k, v in ends.most_common()))
    return "\n".join(out)


def against_bench(mine: str, bench: str) -> str:
    """Définition d'origine contre la ligne du banc, match par match (même match)."""
    data, key = load(bench), "pressings suivis d'une récupération en 5 s (part)"
    line = dict(zip(data["matchs"], data["par match"][key]))
    wrong = [(g["match"], g["origine"], line[g["match"]]) for g in load(mine)["matchs"] if abs(g["origine"][1] / g["origine"][0] - line[g["match"]]) > 1e-6]
    return f"{len(line)} matchs, {len(wrong)} écart(s) entre la définition d'origine et le banc {wrong[:3]}"


def show_cases(rows: list[dict], n: int) -> None:
    for r in random.Random(7).sample(rows, min(n, len(rows))):
        print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    action, *args = sys.argv[1:]
    if action == "reel":
        from scripts import suivi_reel as sr
        workers = int(args[args.index("--processus") + 1]) if "--processus" in args else 4
        ids = sr.skillcorner_ids()
        with ProcessPoolExecutor(workers) as pool:
            jobs = pool.map(skillcorner, [(m, h) for h in (False, True) for m in ids])
            other = pool.map(metrica, sr.METRICA_GAMES)
            got = [{k: v for k, v in g.items() if k != "fenêtres"} for g in jobs]
            data = {"skillcorner": got[:len(ids)], "têtes comptées": got[len(ids):], "metrica": [{k: v for k, v in g.items() if k != "fenêtres"} for g in other]}
        if "--aveugle" in args:  # puissance : volumes et cases seulement, les succès ne sont ni affichés ni écrits
            for name, games in data.items():
                t = table(games)[..., 0]
                print(name, len(games), "matchs ; ouvertures par match", t.sum(1).astype(int).tolist(), "; cases", dict(zip(CELLS, t.sum(0).astype(int).tolist())))
        else:
            with open(args[0], "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
    elif action == "cas-reel":
        show_cases(skillcorner((args[0], False))["fenêtres"], int(args[1]))
    elif action == "cas-moteur":
        show_cases(play(int(args[0]))["fenêtres"], int(args[1]))
    elif action == "lire":
        print(read(*args))
    elif action == "banc":
        print(against_bench(*args))
