import sys,json,random,dataclasses
sys.path[:0]=['.','src']
from pathlib import Path
from api.routers import v2
from ligue1sim.clubs import load_clubs
import importlib.util
i=int(sys.argv[1])
sp=importlib.util.spec_from_file_location('s','.scratch/v2-realisme/mesures/l100c_sonde.py'); s=importlib.util.module_from_spec(sp); sp.loader.exec_module(s)
c=load_clubs(s.CLUBS_PATH,"Ligue 1"); random.seed(i)
t=v2.simulate_match(c[(2*i)%len(c)],c[(2*i+1)%len(c)],duration_minutes=90.0,tick_seconds=v2._TICK_SECONDS,record_every=v2._RECORD_EVERY)
json.dump(dict(tick_seconds=t.tick_seconds,second_half_start_minute=t.second_half_start_minute,goals=[g.model_dump() for g in v2._goals_out(t)],
 ticks=[k.model_dump() for k in map(v2._tick_out,t.ticks)],ball_track=[b.model_dump() for b in v2._ball_track_out(t.ball_track)],
 shots=[dataclasses.asdict(x) for x in t.shots]),open(f'{sys.argv[2]}/{i}.json','w'),default=str)
