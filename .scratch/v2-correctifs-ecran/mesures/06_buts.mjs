import fs from "node:fs";
const ui = new URL("../../../ui/src/", import.meta.url).href;
const {interpolatedTick}=await import(ui+"components/match/trace.js"); const {ballFromTrack}=await import(ui+"utils/v2Spline.js");
let shown=0,all=[],jumps=[];
for(const m of [9500,9501,9502,9503]){const t=JSON.parse(fs.readFileSync(`${process.argv[2]}/${m}.json`));
 for(const g of t.goals){let mx=0,at=0,jump=0,relay=0,prev=null;const e=g.minute*60;const rows=[];
  for(let q=e-.6;q<e+.1;q+=.02){const d=interpolatedTick(t,q).ball,k=ballFromTrack(t.ball_track,q/60,t.second_half_start_minute??45);
   const err=k.point.dead||k.point.holder?0:Math.hypot(d.x-k.x,d.y-k.y); if(q<e-.1&&err>mx){mx=err;at=q-e} if(prev){const j=Math.hypot(d.x-prev.x,d.y-prev.y);jump=Math.max(jump,j);if(q>e-.13)relay=Math.max(relay,j);} prev=d;
   if(!shown&&Math.round((q-e)*100)%6==0)rows.push([(q-e).toFixed(2),d.x.toFixed(1),d.y.toFixed(1),k.x.toFixed(1),k.y.toFixed(1),k.point.holder??""].join("  "));}
  all.push(mx);jumps.push(jump); if(!shown&&mx>1.5){shown=1;console.log("s avant but | écran x y | moteur x y\n"+rows.join("\n"));}
  console.log(m,g.minute.toFixed(2),g.scorer,"écart max",mx.toFixed(2),"m à",at.toFixed(2),"s ; plus grand saut en 0,02 s",jump.toFixed(2),"m ; du relais (0,1 s avant la ligne) à la suite",relay.toFixed(2),"m");}}
all.sort((a,b)=>a-b);console.log(all.length,"buts ; médiane",all[all.length>>1].toFixed(2),"; > 0,5 m :",all.filter(x=>x>.5).length);
