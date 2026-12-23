"""Contrôle hors de la sonde (L192, DEC-185) : positions brutes de deux matchs, réceptions, tirs suivis et distances
marqueur-attaquant recalculés par un autre chemin, comparés au relevé de `scripts.diagnostic_attaquants_libres`."""
import math, random, sys
import scripts.processus  # noqa: F401
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import diagnostic_attaquants_libres as d
from scripts.mesure_valeur_conduites import AUDIT_SEED
from v2engine import match

for i in (0, 1):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    raw, box, probe = [], {}, d.Probe()

    def both(now, players, ball, scoring):
        raw.append((round(now, 1), ball.holder, ball.restart is not None or ball.set_piece is not None,
                    {p.name: (p.team, p.poste, p.position.x, p.position.y) for p in players},
                    {a.mate: n for n, a in probe.defense.assignments.items() if a.role == "marquage"},
                    probe.defense.pressed_holder))
        probe(now, players, ball, scoring)
    restore = probe.install()
    random.seed(AUDIT_SEED + i)
    match.simulate_match(clubs[2 * i], clubs[2 * i + 1], duration_minutes=45.0, observer=both,
                         on_start=lambda t: (setattr(probe, "trace", t), box.update(t=t)))
    restore()
    out, trace = probe.result(), box["t"]
    # 1. réceptions : distance au but, écart, durée, à partir des positions brutes
    at = {r[0]: k for k, r in enumerate(raw)}
    bad = shots = 0
    for r in out["receptions"]:
        k = at[r["t"]]
        _, holder, dead, pos, _, _ = raw[k]
        team, _, x, y = pos[holder]
        gx = 105.0 if team == "home" else 0.0
        gap = min(math.dist((x, y), v[2:]) for v in pos.values() if v[0] != team and v[1] != "GK")
        n = k
        while n < len(raw) and raw[n][1] == holder and not raw[n][2]:
            n += 1
        j = k - 1
        while raw[j][1] is None and not raw[j][2]:
            j -= 1
        giver_ok = raw[j][2] or (raw[j][3][raw[j][1]][0] == team and raw[j][1] != holder)
        ok = (holder == r["joueur"] and abs(gap - r["ecart"]) < 0.011 and n - k == r["images"] and giver_ok
              and abs(math.dist((x, y), (gx, 34.0)) - r["d"]) < 0.011)
        bad += not ok
        for delay, q in r["tirs"]:  # chaque tir suivi existe, même équipe, sans porteur adverse entre-temps
            when = round(r["t"] + delay, 1)
            found = any(s.team == team and abs(s.minute * 60 - when) < 0.06 and abs(s.quality - q) < 1e-4 for s in trace.shots)
            lost = any(raw[m][1] and raw[m][3][raw[m][1]][0] != team for m in range(k, at[when]))
            shots += 1
            bad += not found or lost
    # 2. marqueurs : instants marqués et en retard
    marked = late = 0
    for t, holder, dead, pos, marks, pressed in raw:
        if dead or pressed is None or round(t * 10) % 5:
            continue
        for mate, marker in marks.items():
            if mate not in pos or mate == pressed.name:
                continue
            team, _, x, y = pos[mate]
            if math.dist((x, y), (105.0 if team == "home" else 0.0, 34.0)) > 25.0:
                continue
            marked += 1
            late += math.dist((x, y), pos[marker][2:]) >= 5.0
    print(f"match {i} : receptions {len(out['receptions'])}, tirs suivis {shots}, ecarts {bad} ; "
          f"instants marques {marked} / {out['marques']}, en retard {late} / {len(out['retards'])}")
