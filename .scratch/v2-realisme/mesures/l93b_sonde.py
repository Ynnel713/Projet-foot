"""L93b : sonde du L93a (inchangée), plus la difficulté du contrôle à chaque contact (mesure M2 demandée par Fred).

Chaque tentative de contrôle ajoute [catégorie, vitesse du ballon, difficulté, First Touch effectif, déséquilibre, contrôlé,
gardien, équipe]. Catégories : « non préparé » (ballon au sol, destiné à un autre, passe de l'équipe adverse : règle du
correctif), « visée » (receveur désigné), « autre ». Aucun tirage : calculs purs, lus avant l'appel réel."""
import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scripts.processus  # noqa: E402,F401
import l93a_sonde as S  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.possession import control_difficulty  # noqa: E402

LAST = {}
_Base, _play = S.Probe, S.play


class Probe(_Base):
    def __init__(self, dump=False):
        super().__init__(dump)
        self.essais, self.passe_de = [], None
        LAST["probe"] = self

    def contacts(self, real):
        inner = super().contacts(real)

        def wrapped(start, end, dt, players, ball):
            self.passe_de = ball.last_pass_team
            return inner(start, end, dt, players, ball)
        return wrapped

    def control(self, real):
        inner = super().control(real)

        def wrapped(player, ball_velocity=Vec2(0.0, 0.0), opponents=()):
            ctx = self.ctx
            cat = "autre"
            if ctx is not None and player.name in ctx["hits"] and not ctx["air"] and ctx["receiver"] is not None:
                if ctx["receiver"] == player.name:
                    cat = "visée"
                elif self.passe_de not in (None, player.team):
                    cat = "non préparé"
            row = [cat, round(ball_velocity.length(), 3), round(control_difficulty(player, ball_velocity, opponents), 3),
                   round(effective_rating(player, "First Touch"), 2), round(player.off_balance, 3)]
            ok = inner(player, ball_velocity, opponents)
            self.essais.append([*row, ok, player.poste == "GK", player.team])
            return ok
        return wrapped


def play(i, dump=False):
    out = _play(i, dump)
    out["essais"] = LAST["probe"].essais
    return out


S.Probe, S.play = Probe, play

if __name__ == "__main__":
    S.main(sys.argv[1:])
