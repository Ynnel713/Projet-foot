"""Relevé du L56b : gardien sorti de sa surface dans le jeu de tête, même relevé sur l'ancien et le nouveau moteur.

Reprend `l56_sonde.py` (relais sans tirage, empreintes, rejeu sans relais) et ajoute :
- `anticipation` : les deux lectures que le premier relevé ne voyait pas. `match._opponent_instant` : gardien adverse sorti, à portée du
  duel (`DUEL_RADIUS_M`) pendant le pas ou après. `match._head_instant` : gardien sorti qui juge quand prendre le ballon.
- `gardien, suites` : [minute, gardien, suite] de chaque ballon touché dans la tranche de la tête : geste joué, « laisse descendre »,
  « ballon joué par un autre » (duel perdu, faute) ou « contrôle, sans geste de la tête » (l'ancien moteur).
  `duel_aerien.rival` : gardien adverse sorti, tout près du premier toucheur, quelle que soit la hauteur (le moteur tire alors son saut).
- `duels du gardien` : [minute, gagnant, perdant, premier au ballon] des duels aériens de la trace où un gardien est engagé ;
  `fautes du gardien` : [minute, situation, fautif, victime, sifflée] des contacts jugés où il est engagé.

« Concerné » (critère B1) : un des cinq endroits changés a vu un gardien sorti. Tout autre match doit garder son empreinte.

  python l56b_sonde.py jouer DEBUT N DOSSIER [--processus 4]     python l56b_sonde.py reunir DEBUT N DOSSIER SORTIE
  python l56b_sonde.py comparer AVANT.json APRES.json [REFERENCE.json]   (REFERENCE : mêmes matchs, ancien moteur, série du L56a)
"""
import json
import os
import sys
from collections import Counter

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import l56_sonde  # noqa: E402
from v2engine import duel_aerien, match, portee  # noqa: E402

MORE = ("_opponent_instant", "_head_instant", "_step_ball", "simulate_match")


class Probe(l56_sonde.Probe):
    last = None

    def __init__(self):
        super().__init__()
        self.kept |= {n: getattr(match, n) for n in MORE}
        self.reads, self.keepers, self.names, self.trace = Counter(), [], set(), None
        Probe.last = self

    def install(self, on):
        super().install(on)
        for name in MORE:
            setattr(match, name, getattr(self, name.lstrip("_")) if on else self.kept[name])

    def opponent_instant(self, player, ball, players, start, end, dt, *rest):
        for p in players:
            if p.team != player.team and p.poste == "GK" and not portee.uses_hands(p) \
                    and match._reach_window(start, end, dt, p, duel_aerien.DUEL_RADIUS_M) is not None:
                self.reads["gardien adverse sorti, à portée du duel"] += 1
        return self.kept["_opponent_instant"](player, ball, players, start, end, dt, *rest)

    def head_instant(self, player, *rest):
        self.reads["gardien sorti qui juge l'instant"] += player.poste == "GK" and not portee.uses_hands(player)
        return self.kept["_head_instant"](player, *rest)

    def aerial_rival(self, player, players, z, excluded, reaches):
        if not portee.uses_hands(player) and self.near_keeper(player, players, excluded) is not None:
            self.reads["gardien adverse sorti, tout près au contact"] += 1  # sans condition de hauteur : `reaches` tire son saut
        return super().aerial_rival(player, players, z, excluded, reaches)

    def simulate_match(self, *args, **named):
        self.trace = self.kept["simulate_match"](*args, **named)
        return self.trace

    def step_ball(self, ball, dt, players, now_s, *rest, **named):
        self.names |= {p.name for p in players if p.poste == "GK"}
        before, seen, dropped = len(self.heads), self.out["touché de la tête"], set(ball.let_drop)
        result = self.kept["_step_ball"](ball, dt, players, now_s, *rest, **named)
        if self.out["touché de la tête"] > seen:
            for p in players:
                if p.poste == "GK" and any(k[0] == p.name for k in self.touched - self.told):
                    gesture = next((h[2] for h in self.heads[before:] if h[1] == p.name), None)
                    self.keepers.append([round(now_s / 60.0, 2), p.name, gesture or (
                        "laisse descendre" if p.name in ball.let_drop - dropped
                        else "ballon joué par un autre" if ball.last_toucher != p.name else "contrôle, sans geste de la tête")])
            self.told |= self.touched
        return result

    told: set = frozenset()


def keeper_duels(duels, challenges, names):
    return {"duels du gardien": [[round(d.minute, 2), d.winner, d.loser, d.first] for d in duels if names & {d.winner, d.loser}],
            "fautes du gardien": [[round(c.minute, 2), c.situation, c.fouler, c.victim, c.foul] for c in challenges
                                  if names & {c.fouler, c.victim}]}


def play(i, bare=False):
    row = l56_sonde_play(i, bare)
    if not bare:
        probe = Probe.last
        row |= {"anticipation": dict(+probe.reads), "gardien, suites": probe.keepers}
        row |= keeper_duels(probe.trace.aerial_duels, probe.trace.aerial_challenges, probe.names)
        del row["photos"], row["têtes"]
    return row


l56_sonde_play = l56_sonde.play


def concerned(row):
    return bool(row["gardien sorti"] or row["anticipation"])


def read(rows):
    n = len(rows)
    print(f"{n} matchs, moteur {rows[0]['moteur'][:16]} ; tirs {sum(r['tirs'] for r in rows) / n:.2f}, buts {sum(r['buts'] for r in rows) / n:.2f}")
    print("  matchs concernés :", sum(map(concerned, rows)))
    for key in ("gardien sorti", "anticipation"):
        print(f"  {key} :", dict(sum((Counter(r[key]) for r in rows), Counter())))
    print("  suites des ballons touchés de la tête par le gardien sorti :",
          dict(Counter(s[2] for r in rows for s in r["gardien, suites"])))
    print("  duels où un gardien est engagé :", sum(len(r["duels du gardien"]) for r in rows), "; contacts jugés par l'arbitre :",
          sum(len(r["fautes du gardien"]) for r in rows), ", dont fautes :", sum(c[4] for r in rows for c in r["fautes du gardien"]))


def compare(before, after, reference=None):
    a, b = ({r["graine"]: r for r in json.load(open(p, encoding="utf-8"))} for p in (before, after))
    assert a.keys() == b.keys()
    if reference:
        known = {r["graine"]: r["empreinte"] for r in json.load(open(reference, encoding="utf-8"))}
        wrong = [g for g in known if known[g] != a[g]["empreinte"]]
        print(f"Égalité avec la série du L56a (même ancien moteur) : {len(known)} matchs, différents {wrong}")
        assert known.keys() == a.keys() and not wrong, "série d'avant non reproduite"
    read(list(a.values())), read(list(b.values()))
    # le match d'après suffit : jusqu'au premier endroit changé où un gardien sorti compte, les deux matchs sont le même, et le relevé
    # d'après le voit ; l'ancien moteur le voit aussi, contrôle croisé
    free = [g for g in b if not concerned(b[g])]
    changed = [g for g in free if a[g]["empreinte"] != b[g]["empreinte"]]
    print(f"B1 : matchs non concernés {len(free)}, empreintes différentes {len(changed)} {changed}  =>", "TENU" if not changed else "MANQUÉ")
    print("  contrôle croisé, matchs changés que l'ancien moteur dit non concernés :",
          [g for g in a if not concerned(a[g]) and a[g]["empreinte"] != b[g]["empreinte"]])
    for name, rows in (("avant", a), ("après", b)):
        for key in ("gardien, suites", "duels du gardien", "fautes du gardien"):
            print(f"  {key}, {name} :", [[g, *s] for g in rows for s in rows[g][key]])
    print("  matchs concernés dont l'empreinte change :", sum(a[g]["empreinte"] != b[g]["empreinte"] for g in b if concerned(b[g])))


if __name__ == "__main__":
    if sys.argv[1] == "comparer":
        compare(*sys.argv[2:5])
    else:
        l56_sonde.Probe, l56_sonde.play, l56_sonde.read = Probe, play, read
        l56_sonde.main()
