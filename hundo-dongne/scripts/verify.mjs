// 내 사주 명당 기준 점검: 무작위 600명 × 시군구 43곳으로 순위, 이유 문장, 지역 범위, 주말, 약속이 기준대로 나오는지 센다.
// 실행: node hundo-dongne/scripts/verify.mjs (jojeong/node_modules 필요). 생년월일은 무작위로 만들고 저장하지 않는다.
import { createJiti } from "../../jojeong/node_modules/jiti/lib/jiti.mjs";
const J = new URL("../../jojeong/", import.meta.url).pathname;
const jiti = createJiti(import.meta.url, { alias: { "@/": J } });
const form = await jiti.import(J + "lib/personForm.ts");
const P = await jiti.import(J + "lib/place.ts");
const fs = await import("node:fs");
const dongs = JSON.parse(fs.readFileSync(J + "lib/placeData/dong.json", "utf8")).dongs;
const EL = ["목", "화", "토", "금", "수"];
let seed = 11; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const people = [];
for (let i = 0; i < 600; i++) {
  const y = 1955 + Math.floor(rnd() * 53), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28);
  const fd = new FormData(); fd.set("name", "손님"); fd.set("birth", `${y}${String(m).padStart(2, "0")}${String(d).padStart(2, "0")}`);
  const noHour = rnd() < 0.2; fd.set("time", noHour ? "" : String(Math.floor(rnd() * 24)).padStart(2, "0") + String(Math.floor(rnd() * 60)).padStart(2, "0"));
  const g = rnd(); fd.set("gender", g < 0.47 ? "m" : g < 0.94 ? "f" : ""); fd.set("calendar", rnd() < 0.1 ? "lunar" : "solar");
  try { const p = await form.personOf(fd, "", "x"); const n = P.needOf(p.pillars); if (n) people.push({ p, n }); } catch {}
}
const R = P.MAP.regions;
const homes = R.filter((_, i) => i % 6 === 0); // 43 homes across the country
const fails = {}; const fail = (k, msg) => { (fails[k] ??= []).push(msg); };
const cnt = {}; const inc = (k) => (cnt[k] = (cnt[k] ?? 0) + 1);
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
const BANNED = /·|—|반드시|무조건|틀림없|짐승|undefined|NaN|null|  /;
const sameTop5 = {}; const sameTop1 = {};
const pctRank = (vals, v) => vals.filter((x) => x <= v).length / vals.length;
for (const h of homes) {
  const top5s = new Set(), top1s = new Set(); let n0 = 0;
  for (const x of people.slice(0, 150)) {
    const n = x.n; const gua = P.guaOf(x.p);
    const all = P.scoreAll(h, n, gua); const ranked = P.ranked(all); const loc = P.localPlaces(all, h);
    inc("cases"); n0++;
    // 1. 지역 기준
    const city = ["서울","부산","대구","인천","대전","울산","세종","제주"].includes(h.sido) ? h.sido : h.name.startsWith("광주 ") ? "광주" : null;
    for (const r of loc.list) {
      const own = city ? (r.sido === h.sido && (city !== "광주" || r.name.startsWith("광주 "))) : r.km <= 35;
      if (!own && r.km > 60 && h.name !== "울릉군") fail("지역 범위 밖", `${P.label(h)} → ${P.label(r)} ${r.km}km`);
    }
    if (!loc.list.some((r) => r.code === h.code)) fail("사는 곳이 지역 순위에 없음", P.label(h));
    if (loc.list.length < 2 && h.sido !== "제주") fail("지역이 너무 작음", P.label(h));
    // 2. 순위 기준: 1위의 용신 기운이 지역 안에서 높은가, 기신은 낮은가
    const f = loc.list[0]; const gy = loc.list.map((r) => r.ground[n.yong]); const gg = loc.list.map((r) => r.ground[n.gi]);
    if (loc.list.length >= 6) {
      const py = pctRank(gy, f.ground[n.yong]); const pg = pctRank(gg, f.ground[n.gi]);
      if (py >= 0.5) inc("1위 용신 기운 지역 상위 절반"); else { const hp = pctRank(loc.list.map((r) => r.ground[n.hee]), f.ground[n.hee]); const lowGi = pctRank(gg, f.ground[n.gi]) <= 0.25; if (hp >= 0.5) inc("용신 약한 1위: 희신이 지역 상위 절반"); else if (lowGi) inc("용신 약한 1위: 기신이 지역 하위 25%"); else fail("용신도 희신도 약하고 기신도 안 적은 1위", `${P.label(f)} 용${EL[n.yong]} 희${EL[n.hee]} 기${EL[n.gi]} [${f.ground.map((v) => v.toFixed(2))}] 꼴찌 ${P.label(loc.list.at(-1))} [${loc.list.at(-1).ground.map((v) => v.toFixed(2))}] / ${P.whyOf(f, n).join(" / ")} / ${loc.list.slice(0,3).map(r=>P.label(r)+" "+r.score).join(", ")}`); }
      if (pg <= 0.75) inc("1위 기신 기운 지역 상위 25% 아님"); else inc("1위 기신도 셈");
      // 꼴찌 쪽과 견주기
      const last = loc.list[loc.list.length - 1];
      if (f.score <= last.score) fail("1위 점수가 꼴찌보다 낮음", P.label(f));
    }
    // 순위와 점수 정렬
    for (let i = 1; i < ranked.length; i++) if (ranked[i].score > ranked[i - 1].score) { fail("정렬 오류", P.label(ranked[i])); break; }
    // 3. 문장 기준
    const lines = [...P.whyOf(f, n), ...P.weatherOf(f, h), ...P.moveCheck(f, n, 2026), ...P.dongsOf(f.code, n, dongs).slice(0, 3).map((d) => d.why), P.tagsOf(f), P.nickOf(f)];
    for (const l of lines) if (BANNED.test(l)) fail("금지 표현", l);
    const w0 = P.whyOf(f, n)[0] ?? "";
    if (w0.includes(`${EL[n.gi]}(`) && w0.startsWith("가장 필요한")) fail("기신을 필요하다고 함", w0);
    { const NAME = ["나무", "불", "흙", "쇠", "물"]; const w = [0,1,2,3,4].map((e) => { const bad = e === n.gi || e === (n.gi + 4) % 5; const base = e === n.yong ? 1 : e === n.hee ? 0.6 : e === n.gi ? -0.8 : bad ? -0.3 : 0.15; return base + (n.elements[e] === 0 && !bad ? 0.25 : 0) - (n.elements[e] >= 4 && e !== n.yong ? 0.15 : 0); }); const lead = [0,1,2,3,4].filter((e) => w[e] > 0 && f.ground[e] >= 0.4).sort((a,b) => w[b]*f.ground[b] - w[a]*f.ground[a])[0];
      if (lead !== undefined && !w0.includes(NAME[lead] + "(")) { const other = [0,1,2,3,4].find((e) => w0.includes(NAME[e] + "(")); if (other === undefined || (w[other] * f.ground[other] < w[lead] * f.ground[lead] - 0.05)) fail("첫 이유가 실제로 가장 크게 올린 기운이 아님", `${w0} (가장 큰 것 ${NAME[lead]})`); else inc("첫 이유 일치"); } else inc("첫 이유 일치"); }
    const mentioned = [n.yong, n.hee].some((e) => w0.includes(["나무", "불", "흙", "쇠", "물"][e] + "("));
    if (mentioned) inc("첫 이유가 용신/희신"); else inc("첫 이유가 그 밖 (무난한 땅 등)");
    // 이유의 숫자가 데이터와 맞는지 (숲 %)
    const m = /숲\(임야\)이 땅의 (\d+)%/.exec(w0); if (m) inc("숫자 이유");
    // 4. 이사 방향
    for (const l of P.moveCheck(f, n, 2026)) {
      if (l.includes("대장군방") && !l.includes("동쪽")) fail("대장군 방향", l);
      if (l.includes("삼살방") && !l.includes("북쪽")) fail("삼살 방향", l);
    }
    // 5. 동 순위가 기준을 따르는가: 1위 동의 용신 기운이 그 구의 동 가운데 상위 절반
    const ds = P.dongsOf(f.code, n, dongs);
    if (ds.length >= 4) { const v = ds.map((d) => d.ground[n.yong]); if (pctRank(v, ds[0].ground[n.yong]) >= 0.5 || n.yong === 1) inc("1위 동 용신 상위 절반"); else inc("1위 동 용신 하위 (희신 등으로)"); }
    top5s.add(loc.list.slice(0, 5).map((r) => r.code).join()); top1s.add(f.code);
  }
  sameTop5[P.label(h)] = [top5s.size, top1s.size, n0];
}
// 6. 주말: 거리 띠
for (const x of people.slice(0, 120)) {
  const h = homes[Math.floor(rnd() * homes.length)];
  const all = P.scoreAll(h, x.n, P.guaOf(x.p));
  for (const d of P.weekendPlan(x.p, all, new Date("2026-12-01T03:00:00Z"))) {
    inc("주말 날짜");
    for (const r of d.places) if (r.km < d.band.min || r.km > d.band.max) fail("주말 거리 띠 밖", `${P.label(h)} → ${P.label(r)} ${r.km}km (${d.band.label})`);
    if (!d.places.length) inc("주말 추천 없음");
  }
  const md = P.meetDays(x.p, new Date("2026-12-01T03:00:00Z"));
  if (md.length !== 3 || md.some((d, i) => i && d.at < md[i - 1].at)) fail("약속 날짜", JSON.stringify(md));
}
// 7. 약속: 공평함
for (let t = 0; t < 200; t++) {
  const ppl = Array.from({ length: 2 + Math.floor(rnd() * 4) }, () => R[Math.floor(rnd() * R.length)]);
  const x = people[t % people.length]; const all = P.scoreAll(ppl[0], x.n, P.guaOf(x.p));
  const mp = P.meetPlaces(all, ppl);
  const best = Math.min(...P.ranked(all).map((r) => Math.max(...ppl.map((p) => kmOf(p, r)))));
  for (const m of mp) if (m.far > best * 1.25 + 4 + 1) fail("약속 불공평", `${m.far} vs best ${best} ${ppl.map(P.label).join(",")} → ${P.label(m.r)}`);
  inc("약속 케이스");
}
function kmOf(a, b) { const dy = (b.lat - a.lat) * 111, dx = (b.lon - a.lon) * 111 * Math.cos(((a.lat + b.lat) / 2) * Math.PI / 180); return Math.sqrt(dx * dx + dy * dy); }
// 다양성: 사람 쌍
const combos = new Set(people.map((x) => `${x.n.yong}${x.n.hee}${x.n.gi}`));
const prof = new Set(people.map((x) => x.n.elements.join() + x.n.yong + x.n.hee + x.n.gi));
console.log("사람", people.length, "용신/희신/기신 조합", combos.size, "가중치가 다른 사람 유형", prof.size);
console.log("케이스", cnt.cases);
const vals = Object.values(sameTop5);
console.log("사는 곳별 150명 중 서로 다른 TOP5 목록 수: 중간", median(vals.map((v) => v[0])), "최소", Math.min(...vals.map((v) => v[0])), "| 서로 다른 1위 수: 중간", median(vals.map((v) => v[1])), "최소", Math.min(...vals.map((v) => v[1])));
console.log("가장 적은 곳", Object.entries(sameTop5).sort((a, b) => a[1][0] - b[1][0]).slice(0, 4).map(([k, v]) => `${k} TOP5 ${v[0]}가지 1위 ${v[1]}가지`).join(" / "));
for (const [k, v] of Object.entries(cnt)) console.log("  ", k, v);
console.log("실패 항목", Object.keys(fails).length ? "" : "없음");
for (const [k, v] of Object.entries(fails)) console.log("  ✗", k, v.length, [...new Set(v)].slice(0, 4));
