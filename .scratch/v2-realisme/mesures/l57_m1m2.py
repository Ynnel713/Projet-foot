"""L57, mesures M1 et M2 demandées par Fred avant tout code ; lecture seule, aucun tirage, empreintes vérifiées.

M1 : au « laisser descendre », le ballon passe-t-il sous la poitrine du joueur avant de sortir de sa portée, à partir de
l'instant du contact (`contact_s`, lu dans l'appelant) ? Croisé avec la reprise, l'équipe du ballon, le receveur visé.
M2 : photo des 22 joueurs à chaque dégagement (tête : ballon reçu, hauteur, part du cou), gardée en pickle pour rejouer
hors match le choix de direction (`l57_m2_directions.py`).
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l57_m1m2.py 100 F.pkl
"""
import copy
import os
import sys

import l57_sonde as s
import json
import pickle
import time
from concurrent.futures import ProcessPoolExecutor
from v2engine import match, portee


class P(s.Probe):
    head = None

    def step(self, real):
        inner = super().step(real)

        def wrapped(ball, dt, players, *a, **k):
            self.before = (ball.position, ball.z, ball.vz, dt)
            return inner(ball, dt, players, *a, **k)
        return wrapped

    def choice(self, real):
        inner = super().choice(real)

        def wrapped(player, *a, **k):
            n, contact_s = len(self.drops), sys._getframe(1).f_locals["contact_s"]
            start, z0, vz0, dt = self.before
            w = match._reach_window(start, self.ball.position, dt, player, match._reach_radius(player, self.ball))
            chest = portee.player_body_ceiling_m(player)
            ok = w is not None and contact_s <= w[1] and \
                portee.first_reachable_s(z0, vz0, chest, contact_s, w[1]) is not None
            out = inner(player, *a, **k)
            if len(self.drops) > n:
                self.drops[-1]["possible"] = ok
            return out
        return wrapped

    def launch(self, real):
        inner = super().launch(real)

        def wrapped(ball, player, point, players, now_s, fouls, detail, origin):
            photo = {"joueur": player.name, "joueurs": copy.deepcopy(players), "tete": detail == "tête"}
            if photo["tete"]:
                f = sys._getframe(1).f_locals  # `_head` : ballon reçu, hauteur du contact, part du cou
                photo.update(recu=f["incoming"], z=f["z_contact"], cou=f["neck"])
            out = inner(ball, player, point, players, now_s, fouls, detail, origin)
            self.clear[-1]["photo"] = photo
            return out
        return wrapped


s.Probe = P


def main():
    n, path = int(sys.argv[1]), sys.argv[2]
    t0 = time.time()
    with ProcessPoolExecutor(min(18, n)) as pool:
        ms = list(pool.map(s.play, range(n)))
    with open(path, "wb") as f:
        pickle.dump(ms, f)
    with open(os.path.join(s.HERE, "L57-base-100.json"), encoding="utf-8") as f:
        ref = {r["match"]: r["empreinte"] for r in json.load(f)["matchs"]}
    print(f"durée {(time.time() - t0) / 60:.1f} min ; empreintes", sum(ref[m["match"]] == m["empreinte"] for m in ms), "sur", n)
    lui = lambda r: r["fin"]["q"] == "lui"  # noqa: E731
    groups = [("tous", lambda r: True), ("nés d'une attente", lambda r: r["attente"]), ("autres", lambda r: not r["attente"]),
              ("ballon de son équipe", lambda r: r["notre"]), ("ballon adverse", lambda r: not r["notre"]),
              ("receveur visé", lambda r: r["receveur"]), ("pas receveur", lambda r: not r["receveur"]),
              ("de son équipe, pas receveur", lambda r: r["notre"] and not r["receveur"])]
    for label, g in groups:
        for ok in (True, False):
            k = lambda r, g=g, ok=ok: r["possible"] == ok and g(r)  # noqa: E731
            print(f"M1 {label}, possible {ok} : repris par lui", s.ci(ms, "drops", lui, k), "; en 0,5 s",
                  s.ci(ms, "drops", lambda r: lui(r) and r["fin"]["dt"] <= 0.5, k), "; adversaire",
                  s.ci(ms, "drops", lambda r: r["fin"]["q"] == "eux", k))


if __name__ == "__main__":
    main()
