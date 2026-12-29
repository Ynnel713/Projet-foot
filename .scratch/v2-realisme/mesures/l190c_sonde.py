"""`L190c`, étape 2 : le moteur changé contre celui d'avant, mêmes graines. Relevé des passes du `L190b` (`sonde_course_receveur`), des
contrôles du receveur visé et de ses rendez-vous. Lecture seule. Critères : fiche du ticket, écrits avant la série.

  l106_releves.py jouer|reunir ... --sondes ...,course190
  python l190c_sonde.py lire --avant COURSE --apres COURSE --reel REEL      (REEL : relevé local du suivi réel, jamais publié)"""
import argparse
import json
import random
import statistics
import sys
from pathlib import Path

# à la fin : sous `l106_releves.py`, les modules du moteur mesuré passent d'abord
sys.path += [str(Path(__file__).parent), str(Path(__file__).resolve().parents[3]), str(Path(__file__).resolve().parents[3] / "src")]
import numpy as np  # noqa: E402

from l203_lire import show, step  # noqa: E402
from l204_lire import rise  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_course_receveur as sc  # noqa: E402
from scripts import sonde_espace_receveur as se  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402

C1_M, C2_M, CLOSE_M = 0.67, 1.46, 3.0


class ReceiverProbe(sc.RunProbe):
    """Passes du `L190b`, plus les contrôles du joueur visé pendant la passe et la part de ses pas passés avec un rendez-vous."""

    def __init__(self, seed: int) -> None:
        super().__init__(seed)
        self.controls = {"tentés": 0, "ratés": 0, "vitesse": 0.0, "pas": 0, "rendez-vous": 0}

    def control(self, real):
        def wrapped(player, *args, **kwargs):
            controlled = real(player, *args, **kwargs)
            if self.open is not None and player.name == self.open[1]:
                self.controls["tentés"] += 1
                self.controls["ratés"] += not controlled
                self.controls["vitesse"] += player.velocity.length()
            return controlled
        return wrapped

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        if self.open is not None and ball.receiver == self.open[1] and now_s > self.open[3] + 1e-9:
            self.controls["pas"] += 1
            self.controls["rendez-vous"] += getattr(ball, "meeting", None) is not None
        super().__call__(now_s, players, ball, scoring_team)


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), ReceiverProbe(i)
    restore, real_control = probe.install(), match.attempt_control
    match.attempt_control = probe.control(real_control)
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=duration_minutes, observer=probe)
    finally:
        match.attempt_control = real_control
        restore()
    return {"match": i, "empreinte": fingerprint(trace), "comptes": probe.counts, "passes": {"base": probe.runs}, "lignes": probe.rows,
            "manquées": len(probe.missed), "contrôles": probe.controls}


# --- lecture ----------------------------------------------------------------------------------------------------------------

def to_passer(t: np.ndarray) -> np.ndarray:
    return t[:, sc.C["vers le passeur"]] - t[:, sc.C["élan vers le passeur"]]


def close(m: dict) -> float:
    return float(np.mean(se.table(m["lignes"])[:, se.C["d1"]] <= CLOSE_M))


def received(m: dict, tight: bool) -> float:
    """Réceptions serrées ou libres, par passe tentée : une passe serrée coupée ne fait pas monter les libres."""
    return float(np.sum((se.table(m["lignes"])[:, se.C["d1"]] <= CLOSE_M) == tight)) / m["comptes"]["passes"]


def lost(m: dict) -> float:
    return m["manquées"] / m["comptes"]["passes"]


def failed(m: dict) -> float:
    return m["contrôles"]["ratés"] / m["comptes"]["passes"]


def halved(cut: tuple[float, float, float]) -> str:
    """C1 : écart de correction réel − moteur ; au-delà de + C1_M, établi : le receveur en fait trop, propriétaire."""
    return "DÉPASSÉ" if cut[1] > C1_M else "TENU" if cut[1] >= -C1_M else "MANQUÉ"


def held(ok: bool) -> str:
    return "TENU" if ok else "MANQUÉ"


def read_if(covered: float, words: str) -> str:
    """C1 et C4 se lisent si 80 % de nos passes ont leur pareille au réel, des deux côtés (fiche)."""
    return words if covered >= sc.COVERED else "ILLISIBLE"


def gaps(before: list, after: list, real: list) -> tuple[dict, dict, tuple[float, float, float]]:
    """Écarts réel − moteur (`sc.split`) des deux moteurs, et ce dont l'écart entier se rapproche de 0, d'où qu'il vienne (mêmes tirages de graines)."""
    def closer(t):
        return t[:, [sc.C["rapprochement"]]]
    draws = [se.balanced(se.sums(ours, sc.by_pass, closer), se.sums(real, sc.by_pass, closer))[0][:, 0] for ours in (before, after)]
    return sc.split(before, real), sc.split(after, real), se.interval(np.abs(draws[0]) - np.abs(draws[1]))


def report(before: dict, after: dict, real: list[dict]) -> str:
    """`before`, `after` : graine -> relevé."""
    assert set(before) == set(after) and len(before) > 1, "graines différentes : refusé"
    seeds = sorted(before)
    ours = [sc.variant([d[i] for i in seeds], "base") for d in (before, after)]
    was, now, change = gaps(*ours, sc.variant(real, "base"))
    covered = min(was["couverture"], now["couverture"])
    toward = [se.mean(t, to_passer) for t in ours]
    out = [f"{len(seeds)} matchs par moteur, {len(real)} réels ; couverture {was['couverture']:.2f} et {now['couverture']:.2f}",
           f"C1, correction (réel - moteur, m) : {sc.shown(was['correction'])} -> {sc.shown(now['correction'])}, à {C1_M} m de 0 au plus, borne comprise : {read_if(covered, halved(now['correction']))}",
           f"C2, correction vers le passeur (m) : {sc.shown(toward[0])} -> {sc.shown(toward[1])}, borne haute à {C2_M} m au plus : {held(toward[1][2] <= C2_M)}"]
    share = [{i: close(d[i]) for i in seeds} for d in (before, after)]
    moved = step(*share, statistics.fmean(share[0].values()))
    out.append(f"C3, adversaire à {CLOSE_M:.0f} m ou moins à la réception : {_mean(share[0]):.3f} -> {_mean(share[1]):.3f}, {show(moved)}, baisse établie : {held(moved[2] < 0.0)}")
    out.append(f"C4, écart entier (réel - moteur, m) : {sc.shown(was['R'])} -> {sc.shown(now['R'])}, rapproché de 0 de {sc.shown(change)}, établi : {read_if(covered, held(change[1] > 0.0))}")
    for name, value in (("G1, passes perdues, par passe", lost), ("G2, contrôles ratés du receveur visé, par passe", failed)):
        a, b = ({i: value(d[i]) for i in seeds} for d in (before, after))
        moved, band, bad = rise(a, b)
        out.append(f"{name} : {_mean(a):.4f} -> {_mean(b):.4f}, {show(moved)}, bande {100 * band:.1f} % : {held(not bad)}")
    out.append("sans vote, avant -> après :")
    out.append(f"  élan (réel - moteur, m) {sc.shown(was['élan'])} -> {sc.shown(now['élan'])}")
    for label, column in (("rapprochement (m)", "rapprochement"), ("vers le passeur (m)", "vers le passeur"), ("durée du vol (s)", "durée")):
        out.append(f"  {label} " + " -> ".join(sc.shown(se.mean(t, lambda t: t[:, sc.C[column]])) for t in ours)
                   + f" ; réel {sc.shown(se.mean(sc.variant(real, 'base'), lambda t: t[:, sc.C[column]]))}")
    space = [[se.table(d[i]["lignes"]) for i in seeds] for d in (before, after)]
    for label, value in (("réceptions libres (plus de 3 m) par passe tentée", lambda m: received(m, False)), ("réceptions serrées par passe tentée", lambda m: received(m, True))):
        a, b = ({i: value(d[i]) for i in seeds} for d in (before, after))
        out.append(f"  {label} {_mean(a):.4f} -> {_mean(b):.4f}, {show(step(a, b, _mean(a)))}")
    for column, label in (("d0", "au départ"), ("d1", "à la réception")):
        out.append(f"  adversaire {label} (m) " + " -> ".join(sc.shown(se.mean(t, lambda t: t[:, se.C[column]])) for t in space))
    for label, value in (("passes par match", lambda m: m["comptes"]["passes"]), ("vitesse du receveur au contrôle (m/s)", lambda m: m["contrôles"]["vitesse"] / m["contrôles"]["tentés"]),
                         ("contrôles tentés par passe", lambda m: m["contrôles"]["tentés"] / m["comptes"]["passes"]),
                         ("part des pas avec un rendez-vous", lambda m: m["contrôles"]["rendez-vous"] / m["contrôles"]["pas"])):
        out.append(f"  {label} " + " -> ".join(f"{statistics.fmean(value(d[i]) for i in seeds):.3f}" for d in (before, after)))
    return "\n".join(out)


def _mean(d: dict) -> float:
    return statistics.fmean(d.values())


def read(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return {m["match"]: m for m in json.load(f)["matchs"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("quoi", choices=["lire"])
    for option in ("--avant", "--apres", "--reel"):
        parser.add_argument(option, required=True)
    args = parser.parse_args()
    print(report(read(args.avant), read(args.apres), se.load([args.reel])))
