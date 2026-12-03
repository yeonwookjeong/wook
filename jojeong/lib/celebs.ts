import RAW from "./celebs.json";
import FIX from "./celebFix.json";
import KEEP_LIST from "./celebKeep.json";
import POP from "./celebPop.json";
import SPORT from "./celebSport.json";
import { gunghapScore } from "./couple";
import type { Person } from "./pairToken";
import { halfCombine } from "./rels";
import { EXTRA_ROWS, extraPillars } from "./celebsExtra";
import { matchPillars, type Pillars } from "./saju";

// 나와 같은 일주 유명인 (2026-11-17 대표님): public figures' six letters (scripts/celebs.mts, Wikidata), matched with
// the guest's chart three ways: the same day pillar, how many of the six letters are the same, and the 궁합 score
// (lib/couple.ts, as friends: no hour, no spouse star) placed among real pairs as 상위 n%, with a title.
// No photos: a name with a birth year and a field, nothing more.

export const CELEB_TAGS = ["아이돌", "배우", "가수", "운동선수", "역사 인물", "방송·유튜버"] as const;
export type CelebTag = (typeof CELEB_TAGS)[number];

export type Celeb = { name: string; tags: CelebTag[]; note: string; year: number; p: Pillars; fame: number; key: string };

// Left out (대표님 12/02): anyone with a criminal conviction or fine (drugs, drunk driving, sex crimes, gambling, fraud
// and the like; MC몽 for 공무집행방해). Controversy without a conviction stays in. "Same 일주 as" is a light game.
const EXCLUDE = new Set([
  "승리/1990", "정준영/1989", "최종훈/1990", "태일/1994", "유아인/1986", "김호중/1991", "박유천/1986", "강인/1985", "남태현/1994",
  "버벌진트/1980", "오재원/1985", "신정환/1975", "이서원/1997", "길/1977", "호란/1979", "비아이/1996", "T.O.P/1987", "곽도원/1974",
  "신혜성/1979", "이루/1983", "안재욱/1971", "장미인애/1984", "양현석/1970", "강정호/1987", "황의조/1992", "전인권/1954",
  "이경영/1960", "최민수/1962", "엄태웅/1974", "MC몽/1979",
  // Politics stays out entirely: a president's spouse, and office or party found in Wikidata.
  "김정숙/1954", "이용/1978", "진종오/1979", "정은경/1965", "김응용/1941",
  // A little-known namesake kept only because a famous person shares the name (12/03 점검): the president or the
  // comedian is not this athlete.
  "박정희/1975", "김영삼/1982", "이영자/1964",
]);
// Two Wikidata rows under one name and year: the one people know stays, the namesake goes (12/03 점검; 배우 이준기
// was shown twice, once as 운동선수). By name/year/tag bits; an exact repeat of a row goes too.
const NAMESAKE = new Set(["이준기/1982/8", "김정현/1990/8", "김재환/1996/8", "이완/1984/8", "김지웅/1998/8", "김신영/1983/8", "현진/2000/1", "유주/1997/3"]);
// The name people know (Wikidata gives the legal or English-order label) and the group they are known for
// (Wikidata's first membership is sometimes a sub-unit or a one-off project).
const NAME: Record<string, string> = { "박성훈/2002": "성훈", "제니 김/1996": "제니", "티파니 영/1989": "티파니", "김남준/1994": "RM", "박산다라/1984": "산다라박" };
const NOTE: Record<string, string> = {
  "보아/1986": "", "모모/1996": "트와이스", "티파니 영/1989": "소녀시대", "전소미/2001": "아이오아이", "공민지/1994": "2NE1",
  "이하이/1996": "", "조미연/1997": "아이들", "김희철/1983": "슈퍼주니어", "방찬/1997": "스트레이 키즈", "소연/1987": "티아라",
  "엄정화/1969": "", "아이유/1993": "가수", "박성훈/2002": "ENHYPEN", "에반/2001": "", "지석진/1966": "", "김정민/1968": "", "박준형/1969": "god", "허가윤/1990": "포미닛", "오연서/1987": "", "제시/1988": "", "박재범/1987": "",
};
const ROWS = RAW as unknown as [string, number, string, number, number, number, number, number, number, number][];
// Only names people know (대표님 12/02: 안 유명한 사람들을 없애고 온전한 순위), lib/celebKeep.json, built 2026-12-02: the
// first 1,200 of the Wikidata list (250 for a name known only as an athlete or mostly abroad), anyone with a 한국어
// 위키백과 article of 40,000 bytes or more, the hand-picked 방송·유튜버 rows, and the kings. Ranked lists are by score alone.
const KEEP = new Set(KEEP_LIST as string[]);
const EXTRA = new Set(EXTRA_ROWS.map(([name, year]) => `${name}/${year}`));
const SEEN = new Set<string>();
const CELEBS: Celeb[] = [
  ...ROWS.flatMap(([name, bits, note, year, ys, yb, ms, mb, ds, db], fame) => {
    const id = `${name}/${year}/${bits}`;
    if (NAMESAKE.has(id) || SEEN.has(id + note)) return [];
    SEEN.add(id + note);
    // The 한국어 위키백과 birthday where Wikidata's differs (a lunar date taken as solar, or another person's year):
    // lib/celebFix.json, checked 2026-12-02 for everyone kept. The key stays the Wikidata one.
    const fix = (FIX as unknown as Record<string, [number, number, number]>)[`${name}/${year}`];
    return {
      name: NAME[`${name}/${year}`] ?? name,
      tags: CELEB_TAGS.filter((_, i) => bits & (1 << i)),
      // An athlete's sport (lib/celebSport.json, Wikidata 종목 2026-12-03) where no team or group is given, so 손흥민 reads 축구, not 운동선수.
      note: NOTE[`${name}/${year}`] ?? (note.replace(/\s+\(.*\)$/, "") || (bits & 8 ? ((SPORT as Record<string, string>)[`${name}/${year}`] ?? "") : "")),
      year: fix ? fix[0] : year,
      p: fix ? extraPillars(fix[0], fix[1], fix[2]) : { yearStem: ys, yearBranch: yb, monthStem: ms, monthBranch: mb, dayStem: ds, dayBranch: db, hourBranch: null },
      fame,
      key: `${name}/${year}`,
    };
  }),
  // Just ahead of the row already at their rank.
  ...EXTRA_ROWS.map(([name, year, month, day, bits, note, rank]) => ({
    name,
    tags: CELEB_TAGS.filter((_, i) => bits & (1 << i)),
    note,
    year,
    p: extraPillars(year, month, day),
    fame: rank - 0.5,
    key: `${name}/${year}/extra`,
  })),
]
  .filter((c) => !EXCLUDE.has(c.key) && !EXTRA.has(c.key) && KEEP.has(c.key.replace(/\/extra$/, "")))
  .sort((a, b) => a.fame - b.fame);
export const CELEB_COUNT = CELEBS.length;

const asPerson = (pillars: Pillars) => ({ name: "", pillars, gender: null, birthYear: null, daeun: [] }) as unknown as Person;
const atLeast = (POP as { atLeast: number[] }).atLeast;

// The title for a score, with how many in 100 real pairs reach it.
const TITLES: readonly (readonly [number, string])[] = [
  [95, "천생연분"],
  [90, "하늘이 맺은 인연"],
  [85, "백년지기"],
  [80, "찰떡 궁합"],
  [0, "좋은 인연"],
] as const;
export const titleOf = (score: number) => (TITLES.find(([s]) => score >= s) ?? TITLES[TITLES.length - 1])[1];
export const topPct = (score: number) => Math.max(0.1, atLeast[Math.min(99, score)] ?? 100);

// The other end (대표님 11/17: 궁합이니 안 맞는 사이도 보여 준다). The words are about the pair, never the person.
const FOES: readonly (readonly [number, string])[] = [
  [51, "견원지간"],
  [57, "앙숙"],
  [63, "티격태격"],
];
export const foeOf = (score: number) => FOES.find(([s]) => score <= s)?.[1] ?? null;
export const bottomPct = (score: number) => Math.max(0.1, Math.round((100 - (atLeast[score + 1] ?? 0)) * 10) / 10);

function clashes(me: Pillars, c: Pillars): string[] {
  const f = matchPillars(me, c).facts;
  const out: string[] = [];
  if (f.dayClash) out.push("생활의 자리끼리 정면으로 부딪히는 충");
  if (f.dayWonjin) out.push("이유 없이 서운함이 쌓이는 원진");
  if (f.yearClash) out.push("띠끼리 부딪히는 충");
  if (f.group === "관성") out.push("상대가 그대를 다잡으려 드는 기운");
  if (f.group === "식상" && out.length < 2) out.push("그대가 내어 주기만 하는 기운");
  return out.slice(0, 2);
}

// What ties the two, strongest first.
// Each tie said a few ways, same meaning (대표님 12/02: 설명이 다 똑같다). A list picks a tie the line above did not use,
// and the next wording of a tie already used, so ten lines never read as one line ten times.
const TIES: Record<string, string[]> = {
  stem: ["두 분의 날 글자가 서로 끌어당기는 합", "타고난 성정끼리 서로를 부르는 합", "날 글자끼리 손을 맞잡는 합"],
  daySix: ["생활의 자리끼리 짝을 이루는 육합", "함께 지내면 손발이 맞는 육합", "일상의 자리가 서로 짝이 되는 육합"],
  dayThree: ["생활의 자리가 한 방향으로 모이는 삼합", "하루를 사는 방향이 같은 삼합", "일상의 자리가 한데 모이는 삼합"],
  yearSix: ["띠끼리 짝을 이루는 육합", "두 분의 띠가 서로 짝이 되는 육합", "띠끼리 손이 맞는 육합"],
  yearThree: ["띠끼리 한 방향으로 모이는 삼합", "같은 무리로 어울리는 띠의 삼합", "띠끼리 한데 모이는 삼합"],
  인성: ["상대가 그대를 받쳐 주는 기운", "곁에 있으면 그대가 기대게 되는 기운", "상대가 그대를 키워 주는 기운"],
  비겁: ["같은 편에 서는 어깨동무 기운", "나란히 걷는 동무의 기운", "뜻이 맞는 같은 편의 기운"],
  재성: ["그대가 이끌고 상대가 따르는 기운", "그대가 앞서면 잘 풀리는 기운", "그대 손에서 일이 되는 기운"],
  식상: ["그대가 아낌없이 내어 주는 기운", "그대가 챙길수록 빛나는 기운", "그대의 재주가 상대에게 닿는 기운"],
};
function tieKeys(me: Pillars, c: Pillars): string[] {
  const f = matchPillars(me, c).facts;
  const out: string[] = [];
  if (f.stemCombine) out.push("stem");
  if (f.daySix) out.push("daySix");
  if (f.dayThree && halfCombine(me.dayBranch, c.dayBranch)) out.push("dayThree");
  if (f.yearSix) out.push("yearSix");
  if (f.yearThree && halfCombine(me.yearBranch, c.yearBranch)) out.push("yearThree");
  if (f.group && TIES[f.group]) out.push(f.group);
  return out;
}
// What ties the two, strongest first, in the first wording (the name search: one person at a time).
function reasons(me: Pillars, c: Pillars): string[] {
  return tieKeys(me, c)
    .slice(0, 2)
    .map((k) => TIES[k][0]);
}
// One tie per line down a ranked list: not the one the line above used when there is another, worded afresh each time.
function varied<T extends { c: Celeb }>(me: Pillars, rows: T[]): (T & { why: string[] })[] {
  const used: Record<string, number> = {};
  let prev = "";
  return rows.map((x) => {
    const keys = tieKeys(me, x.c.p);
    const k = keys.find((key) => key !== prev && !used[key]) ?? keys.find((key) => key !== prev) ?? keys[0];
    prev = k ?? "";
    if (!k) return { ...x, why: [] };
    const n = (used[k] = (used[k] ?? 0) + 1);
    return { ...x, why: [TIES[k][(n - 1) % TIES[k].length]] };
  });
}

const LETTERS = (p: Pillars) => [p.yearStem, p.yearBranch, p.monthStem, p.monthBranch, p.dayStem, p.dayBranch];
export const sameLetters = (a: Pillars, b: Pillars) => {
  const x = LETTERS(a);
  const y = LETTERS(b);
  return x.reduce((n: number, v, i) => n + (v === y[i] ? 1 : 0), 0);
};

export type Hit = { name: string; tags: CelebTag[]; note: string; year: number; score?: number; title?: string; pct?: number; why?: string[]; same?: number; low?: boolean; mid?: boolean };
const hit = (c: Celeb): Hit => ({ name: c.name, tags: c.tags, note: c.note, year: c.year });

// 이름으로 찾아 나와 얼마나 잘 맞는지 (대표님 12/02): the names that start with or hold what was typed, the better known
// first, each with its title and where it stands among real pairs (상위 n%, or 하위 n% for a pair that grinds).
export function searchMatch(me: Pillars, q: string, n = 5): Hit[] {
  const t = q.replace(/\s+/g, "").toLowerCase();
  if (!t) return [];
  const norm = (c: Celeb) => c.name.replace(/\s+/g, "").toLowerCase();
  return CELEBS.filter((c) => norm(c).includes(t))
    // The exact name first ("승리" is not 하승리), then names that start with it, the better known first.
    .sort((a, b) => Number(norm(a) !== t) - Number(norm(b) !== t) || Number(!norm(a).startsWith(t)) - Number(!norm(b).startsWith(t)) || known(a) - known(b))
    .slice(0, n)
    .map((c) => {
      const score = gunghapScore(asPerson(me), asPerson(c.p), "친구");
      const foe = foeOf(score);
      // Past the middle of real pairs it is no longer a 좋은 인연 (대표님 12/02: 상위 80%대가 왜 좋은데): 무난한 사이. Counted
      // from the top all the same (대표님 12/03: "하위 41%"에 좋은 이유가 붙으면 앞뒤가 안 맞고 아무도 저장하지 않는다), so 하위 n% is only
      // for the pairs that truly grind (티격태격 and below), with what grinds as the reason.
      const mid = !foe && topPct(score) > 50;
      const low = Boolean(foe);
      const title = foe ?? (mid ? "무난한 사이" : titleOf(score));
      const pct = low ? bottomPct(score) : topPct(score);
      return { ...hit(c), score, title, pct, low, mid, why: foe ? clashes(me, c.p) : reasons(me, c.p) };
    });
}

export type StarBoard = {
  sameIlju: Hit[]; // same day pillar, most known first
  twins: Hit[]; // four or more of the six letters the same
  best: Hit[]; // highest 궁합, most known first among equals
  worst: Hit[]; // 티격태격 and below, most known first
};

// How well known, for ordering: the list comes in Wikidata's order (how many language editions have the page), which
// lifts footballers well past where Korean readers would put them (기유일주 opened with 윤석영). Outside the very top,
// a name that is only an athlete (or mostly known abroad) counts as four times further down (대표님 11/21, 공개 전 손보기).
const ATHLETE_ONLY = (c: Celeb) => c.tags.length === 1 && c.tags[0] === "운동선수";
// A spaced name with no group (제나 우슈코비츠, 스티븐 연) is mostly known abroad: pushed down the same way.
const ABROAD = (c: Celeb) => c.name.includes(" ") && !c.note;
const known = (c: Celeb) => ((ATHLETE_ONLY(c) || ABROAD(c)) && c.fame >= 40 ? c.fame * 4 : c.fame);
const byKnown = (a: { c: Celeb }, b: { c: Celeb }) => known(a.c) - known(b.c);

export function starBoard(me: Pillars): StarBoard {
  const sameIlju = CELEBS.filter((c) => c.p.dayStem === me.dayStem && c.p.dayBranch === me.dayBranch)
    .sort((a, b) => known(a) - known(b))
    .map(hit);
  const twins = CELEBS.map((c) => ({ c, same: sameLetters(me, c.p) }))
    .filter((x) => x.same >= 4)
    .sort((a, b) => b.same - a.same || byKnown(a, b))
    .map(({ c, same }) => ({ ...hit(c), same }));
  const scored = CELEBS.map((c) => ({ c, score: gunghapScore(asPerson(me), asPerson(c.p), "친구") }));
  // 백년지기 and above, the best-known first: 차은우 as a 백년지기 says more than an unknown name as 천생연분.
  // 백년지기 and above by score alone (대표님 12/02: 1위가 가장 잘 맞는 사람이어야), the better known first among equal
  // scores; one varied tie per line.
  const best = varied(
    me,
    scored
      // The kings stay in the 같은 일주 list but not in a ranking of people to get along with today.
      .filter((x) => x.score >= 85 && !x.c.tags.includes("역사 인물"))
      .sort((a, b) => b.score - a.score || byKnown(a, b))
      .slice(0, 30),
  ).map(({ c, score, why }) => ({ ...hit(c), score, title: titleOf(score), pct: topPct(score), why }));
  const worst = scored
    .filter((x) => x.score <= 63)
    .sort(byKnown)
    .slice(0, 300)
    .map(({ c, score }) => ({ ...hit(c), score, title: foeOf(score)!, pct: bottomPct(score), why: clashes(me, c.p) }));
  return { sameIlju, twins, best, worst };
}
