"""Ticket acceleration-v2/01b2 : part des appels à `Bloc.reference` qui répètent, dans le même pas, un calcul déjà fait
(mêmes champs lus du joueur, même ballon, situation, instant). Usage, depuis la racine : PYTHONPATH=.:src:engine uv run python
.scratch/acceleration-v2/mesures/01b2-repetitions-reference.py"""
import random, collections
import v2engine.bloc as bloc
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
import v2engine.match as match
real_ref, real_upd = bloc.Bloc.reference, bloc.Bloc.update
seen=set(); calls=collections.Counter()
def upd(self,*a,**k):
    seen.clear(); return real_upd(self,*a,**k)
def ref(self, player, ball, situation, now_s=0.0):
    key=(id(self),player.name,player.team,player.poste,player.role,player.home_target,id(player.attributes),ball.x,ball.y,situation,now_s)
    calls["hit" if key in seen else "miss"]+=1; seen.add(key)
    return real_ref(self, player, ball, situation, now_s)
bloc.Bloc.reference=ref; bloc.Bloc.update=upd
clubs=load_clubs(CLUBS_PATH,"Ligue 1"); random.seed(20260923)
match.simulate_match(clubs[0],clubs[1],duration_minutes=10.0)
print(calls)
