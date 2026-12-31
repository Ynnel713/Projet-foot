"""Face-à-face au réel avec la définition du moteur (ticket v2-realisme/L208) : `shooting.one_on_one`, une possession compte une fois au plus, 20 vrais matchs
(SkillCorner). Mêmes catégories que `l207_origine.py`. Positions estimées comprises ; `vus` : seulement si le porteur et le défenseur le plus proche sont vus par la
caméra. Notes neutres (55) : la définition ne lit que des places.

  python l208_face_reel.py"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from v2engine import shooting
from v2engine.geometry import Vec2

sys.path[:0] = [__file__.rsplit("/", 1)[0]]
import l207_origine as lo  # noqa: E402

NOMS = ("face-à-face", "défenseur devant (couloir de 5 m)", "vraiment seul", "les mêmes, joueurs vus par la caméra", "possessions à 25 m ou moins du but")


def vrai(match_id):
    events = se.possessions(match_id)
    frames = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for f in sr.read_skillcorner(match_id)}
    out = np.zeros(len(NOMS))
    for a in events:
        who, near = a["player_id"], False
        for n in range(int(a["frame_start"]), int(a["frame_end"]) + 1):
            men = frames.get(n, {})
            if who not in men or men[who].keeper:
                continue
            me, foes = men[who], se.rivals(men, men[who].team)
            goal = Vec2(105.0 if me.team == "home" else 0.0, 34.0)
            holder = cp.runner(me.x, me.y, 0.0, 0.0)
            if len(foes) < 8 or holder.position.distance_to(goal) > shooting.ONE_ON_ONE_RANGE_M:
                continue
            near = True
            men_ = [cp.runner(f.x, f.y, 0.0, 0.0) for f in foes.values()]
            if shooting.one_on_one(holder, goal, men_):
                corridor = lo.situation(holder, men_, goal)[1]
                out[:3] += (1, corridor > 0, corridor == 0)
                out[3] += me.seen and foes[se.nearest(me, foes)].seen
                break
        out[4] += near
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        t = np.array(list(pool.map(vrai, sr.skillcorner_ids())))
    rng = np.random.default_rng(208)
    draws = np.array([t[rng.integers(0, len(t), len(t))].mean(0) for _ in range(4000)])
    print(f"{len(t)} vrais matchs, par match, deux équipes ; intervalle à 95 % par matchs entiers")
    for k, name in enumerate(NOMS):
        print(f"  {name:42s} {t[:, k].mean():6.2f} [{np.percentile(draws[:, k], 2.5):.2f} ; {np.percentile(draws[:, k], 97.5):.2f}]")
