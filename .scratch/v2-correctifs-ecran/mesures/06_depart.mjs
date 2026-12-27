// Second défaut vu au ticket 06 : saut du ballon affiché quand il quitte le pied du porteur (piste : tenu -> libre).
// node --import ./06_chargeur.mjs 06_depart.mjs DOSSIER
import fs from "node:fs";
const ui = new URL("../../../ui/src/", import.meta.url).href;
const { interpolatedTick } = await import(ui + "components/match/trace.js");
const jumps = [];
const top = [];
for (const m of [9500, 9501, 9502, 9503]) {
  const t = JSON.parse(fs.readFileSync(`${process.argv[2]}/${m}.json`));
  t.ball_track.forEach((p, k) => {
    const q = t.ball_track[k + 1];
    if (!q || !p.holder || q.holder || p.dead || q.dead) return;
    const at = (s) => interpolatedTick(t, q.minute * 60 + s).ball;
    const [u, v] = [at(-0.001), at(0.001)]; // 2 ms : 0,06 m au plus pour un ballon à 30 m/s
    const j = Math.hypot(v.x - u.x, v.y - u.y);
    jumps.push(j);
    top.push([j, m, q.minute, t.second_half_start_minute]);
  });
}
jumps.sort((a, b) => a - b);
const part = (x) => ((100 * jumps.filter((j) => j > x).length) / jumps.length).toFixed(1);
console.log(jumps.length, "départs du ballon en 4 matchs ; saut médian", jumps[jumps.length >> 1].toFixed(2), "m ; plus grand",
  jumps.at(-1).toFixed(2), "m ; > 0,5 m :", part(0.5), "% ; > 1 m :", part(1), "%");
console.log("Plus grands sauts : m | graine | minute du départ | début de la 2e période");
top.sort((a, b) => b[0] - a[0]);
for (const [j, m, minute, half] of top.slice(0, 6)) console.log(j.toFixed(2), m, minute.toFixed(3), half.toFixed(3));
