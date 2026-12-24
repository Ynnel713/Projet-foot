r"""Contrôle de puissance de C1 du `L20b2` avant la série (décision du propriétaire du 20/12/2026, DEC-193 : « Vérifie
avant la série que la puissance de C1 reste suffisante avec l'attente réduite »). Mesure seule, lancée depuis la copie
du moteur de base (`C:\simulafoot-series\L20b2-base`) : le match est joué par le moteur de base ; à l'ouverture de
chaque épisode H2, la phase d'approche est rejouée hors du match, sur l'état réel (presseur, porteur, partenaires), deux
fois : course de base (point de contact à la vitesse du porteur) et course de la loi A (fonctions du candidat,
`presser_course`, chargées depuis le fichier `defense.py` du candidat, sans les copier). Rejeu : pas de 0,1 s,
`movement.step` avec l'intensité du presseur, porteur à vitesse constante, partenaires immobiles, sans couloir de tir ni
de passe (closed = aim = None), même indicateur que la sonde (moyenne de la vitesse vers le porteur, ouverture comprise,
jusqu'au premier pas à 1,5 m ou moins, coupée à 1 s). Limites déclarées : aucune réaction des autres joueurs ni du
porteur, ni évitement, ni relais de rôle ; prédiction, jamais un verdict.

Règle écrite avant le lancement (ticket, section « Contrôle de puissance de C1 ») : validation du rejeu (rejeu de base
contre indicateur réel : contraste à ± 3 points et accord épisode par épisode ≥ 85 %) ; si validé, contraste prédit de
la loi A ≤ - 6,7 points : puissance suffisante, série ; entre - 6,7 et - 5 : puissance insuffisante, propriétaire ;
au-dessus de - 5 : C1 prédit en échec, propriétaire ; rejeu non validé : contrôle non concluant, propriétaire.

Usage (PC, depuis la copie de base) : C:\simulafoot\.venv\Scripts\python.exe \
    C:\simulafoot-series\L20b2-base\.scratch\v2-realisme\mesures\l20b2_puissance.py 100 --processus 18 \
    --candidat C:\simulafoot\v2engine\defense.py --json f.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, HERE)

import scripts.processus  # noqa: E402,F401  (en premier, L159)

import argparse  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

import l20b2_sonde_temporiser as s2  # noqa: E402
from v2engine.defense import PRESSEUR, own_goal, press_intensity  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.movement import step  # noqa: E402

DT = 0.1
CAND = os.environ.get("L20B2_CANDIDAT", "")
VALID_PTS = 0.03      # validation : contraste du rejeu de base à ± 3 points du réel
VALID_AGREE = 0.85    # validation : accord épisode par épisode
MDE = -0.067          # effet minimal détectable de C1 (contrat, DEC-192)
_cand = None


def candidate():
    global _cand
    if _cand is None:
        spec = importlib.util.spec_from_file_location("l20b2_candidat_defense", CAND)
        _cand = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = _cand  # les dataclasses du module le cherchent là
        spec.loader.exec_module(_cand)
    return _cand


def replay(presser, holder, partners, minute: float, hold_off: bool):
    """Moyenne de la vitesse du presseur vers le porteur sur la phase d'approche rejouée (même règle que la sonde)."""
    cand = candidate()
    goal = own_goal(presser.team)
    out = [s2.closing(presser.velocity, presser.position, holder.position)]
    if presser.position.distance_to(holder.position) <= TACKLE_RADIUS_M:
        return out[0]
    t = 0.0
    while t < s2.ENGAGE_S - 1e-9:
        if hold_off:
            target, tv = cand.presser_course(presser, holder, None, None, goal, partners)
        else:
            target, tv = cand.press_point(presser, holder, None), holder.velocity
        presser = step(presser, DT, target, minute, press_intensity(presser), target_velocity=tv)
        holder = replace(holder, position=holder.position + holder.velocity * DT)
        t += DT
        out.append(s2.closing(presser.velocity, presser.position, holder.position))
        if presser.position.distance_to(holder.position) <= TACKLE_RADIUS_M:
            break
    return sum(out) / len(out)


class PowerProbe(s2.Probe):
    last = None

    def __init__(self, geo: bool = False) -> None:
        super().__init__(geo)
        self.pw: list = []
        PowerProbe.last = self

    def _watch(self, roles, players, ball, now_s) -> None:
        super()._watch(roles, players, ball, now_s)
        e = self.ep
        if e is None or "d0" not in e or "pw" in e:
            return
        by_name = {p.name: p for p in players}
        presser = by_name.get(e["key"][0])
        holder = by_name.get(ball.holder) if ball.holder else None
        if presser is None or holder is None:
            e["pw"] = None
            return
        partners = [p for p in players if p.team == presser.team and p.poste != "GK" and p.name != presser.name]
        e["pw"] = (round(replay(presser, holder, partners, now_s / 60.0, False), 4),
                   round(replay(presser, holder, partners, now_s / 60.0, True), 4))

    def _close_ep(self) -> None:
        if self.ep is not None:
            self.pw.append(self.ep.get("pw"))
        super()._close_ep()


def play(i: int) -> dict:
    s2.Probe = PowerProbe
    out = s2.play(i)
    pw = PowerProbe.last.pw
    assert len(pw) == len(out["h2"])
    for r, p in zip(out["h2"], pw):
        r.append(p)
    return out


def _sub(results, k):
    """Copie des matchs où l'indicateur d'approche est remplacé par le rejeu k (0 : base, 1 : loi A)."""
    res = []
    for m in results:
        rows = []
        for r in m["h2"]:
            r2 = list(r[:s2.GEO])
            r2[s2.APPROACH] = None if r[-1] is None else r[-1][k]
            rows.append(r2)
        res.append({"match": m["match"], "h2": rows})
    return res


def analyse(results) -> None:
    base_rows = [{"match": m["match"], "h2": [list(r[:s2.GEO]) for r in m["h2"]]} for m in results]
    real = s2.standardized(base_rows, lambda r: s2.monte(r[s2.APPROACH]))
    rep0, rep1 = _sub(results, 0), _sub(results, 1)
    cond = lambda r: s2.monte(r[s2.APPROACH])  # noqa: E731
    e0 = s2.standardized(rep0, cond)
    e1 = s2.standardized(rep1, cond)
    lo1, hi1 = s2.boot_ci(rep1, cond)
    strat = [(r, r[-1]) for m in results for r in m["h2"] if s2.cell(r[s2.D0], r[s2.V0]) is not None
             and r[-1] is not None and r[s2.APPROACH] is not None]
    agree = sum(1 for r, p in strat if s2.monte(r[s2.APPROACH]) == s2.monte(p[0])) / max(1, len(strat))
    print(f"matchs : {len(results)} ; épisodes stratifiés rejoués : {len(strat)}")
    print(f"réel (moteur de base) : contraste {100 * real[0]:+.1f} points ({real[3]} seuls retenus)")
    print(f"rejeu de base : contraste {100 * e0[0]:+.1f} points ; accord épisode par épisode {100 * agree:.1f} %")
    for g, lab in ((True, "seul"), (False, "soutenu")):
        for data, name in ((rep0, "de base"), (rep1, "loi A")):
            sub = [r for m in data for r in m["h2"] if r[s2.ALONE] == g and s2.cell(r[s2.D0], r[s2.V0]) is not None
                   and r[s2.APPROACH] is not None]
            print(f"   {lab}, rejeu {name} : part qui monte {100 * sum(cond(r) for r in sub) / max(1, len(sub)):.1f} %"
                  f" ({len(sub)})")
    print(f"loi A prédite : contraste {100 * e1[0]:+.1f} [{100 * lo1:+.1f} ; {100 * hi1:+.1f}] points")
    valid = abs(e0[0] - real[0]) <= VALID_PTS and agree >= VALID_AGREE
    if not valid:
        verdict = "rejeu non validé : contrôle non concluant -> propriétaire"
    elif e1[0] <= MDE:
        verdict = "puissance suffisante -> série"
    elif e1[0] <= s2.THR:
        verdict = "puissance insuffisante -> propriétaire"
    else:
        verdict = "C1 prédit en échec -> propriétaire"
    print(f"validation du rejeu : {'tenue' if valid else 'en échec'} ; règle : {verdict}")


def main(argv) -> None:
    global CAND
    pa = argparse.ArgumentParser()
    pa.add_argument("matchs", type=int, nargs="?", default=2)
    pa.add_argument("--processus", type=int, default=1)
    pa.add_argument("--candidat", default=CAND)
    pa.add_argument("--json")
    pa.add_argument("--analyse", nargs="+")
    a = pa.parse_args(argv)
    if a.analyse:
        res = []
        for f in a.analyse:
            with open(f, encoding="utf-8") as fh:
                res += json.load(fh)
        analyse(res)
        return
    os.environ["L20B2_CANDIDAT"] = CAND = a.candidat
    t0 = time.perf_counter()
    idx = list(range(a.matchs))
    w = max(1, min(a.processus, a.matchs))
    if w == 1:
        res = [play(i) for i in idx]
    else:
        with ProcessPoolExecutor(w) as pool:
            res = list(pool.map(play, idx))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
    analyse(res)
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
