// Builds lib/byeoseulPop.json for 벼슬길 (lib/byeoseulSim.ts): over real births (every 3rd day 1950–2008, every
// hour), the spread of each road's fit (101 quantiles), the spread of each chart's best fit (1001 quantiles, its
// standing among all charts), each door's score (the thirds that make 잘 풀림 / 그럭저럭 / 역풍) and, from those, the
// share of charts whose highest end reaches each rank ("100명 중 n명"). Run: npx tsx scripts/byeoseulPop.mts
import { writeFileSync } from "node:fs";
import { factsOf } from "../lib/byeoseul";
import { TRACKS } from "../lib/byeoseulRanks";
import { ALL_DOORS, ceilingOf, standing, trackRaw, traitOf, type Tables } from "../lib/byeoseulSim";
import { TRACK } from "../lib/byeoseulRanks";
import type { Facts } from "../lib/byeoseul";
import { computePillars } from "../lib/saju";

const tr: Record<string, number[]> = Object.fromEntries(TRACKS.map((t) => [t, []]));
const dr: Record<string, number[]> = Object.fromEntries(ALL_DOORS.map((d) => [d.id, []]));
let n = 0;
const all: Facts[] = [];
for (let t = Date.UTC(1950, 0, 1); t < Date.UTC(2009, 0, 1); t += 3 * 86400000) {
  const d = new Date(t);
  for (let h = 0; h < 12; h++) {
    const f = factsOf(computePillars({ year: d.getUTCFullYear(), month: d.getUTCMonth() + 1, day: d.getUTCDate(), calendar: "solar", hourBranch: h }));
    if (!f) continue;
    n++;
    all.push(f);
    for (const k of TRACKS) tr[k].push(trackRaw(f, k));
    for (const door of ALL_DOORS) dr[door.id].push(door.trait.reduce((s, [k, w]) => s + traitOf(f, k) * w, 0));
  }
}
const q = (a: number[], p: number) => a[Math.min(a.length - 1, Math.floor(p * a.length))];
const r4 = (x: number) => Math.round(x * 1e4) / 1e4;
const track = Object.fromEntries(TRACKS.map((k) => { const a = tr[k].sort((x, y) => x - y); return [k, Array.from({ length: 101 }, (_, i) => r4(q(a, i / 100)))]; }));
const door = Object.fromEntries(ALL_DOORS.map((d) => { const a = dr[d.id].sort((x, y) => x - y); return [d.id, [r4(q(a, 1 / 3)), r4(q(a, 2 / 3))]]; }));
// Each chart's standing (its best road among all births), then the highest end each chart reaches on any road.
const tables: Tables = { track };
const bests = all.map((f) => standing(f, tables).g).sort((x, y) => x - y); // no `best` yet: g is the raw score
tables.best = Array.from({ length: 1001 }, (_, i) => r4(q(bests, i / 1000)));
const reach = new Array(18).fill(0);
for (const f of all) {
  const s = standing(f, tables);
  reach[Math.max(...TRACKS.map((t) => TRACK[t].ladder[ceilingOf(f, t, s)].rank))]++;
}
const atLeast = reach.map((_, i) => Math.round((reach.slice(i).reduce((a, b) => a + b, 0) / n) * 1000) / 10);
writeFileSync(new URL("../lib/byeoseulPop.json", import.meta.url), JSON.stringify({ n, track, best: tables.best, door, atLeast }));
console.log("charts", n, "atLeast", atLeast.join(" "));
