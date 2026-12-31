import type { Person } from "@/lib/pairToken";
import { ANIMALS } from "@/lib/saju";
import { dayPillar, todayFor } from "@/lib/today";
import { monthsOf } from "@/lib/yeonun";

// 이달 (app/month): every day from today to the end of the calendar month, read with the daily
// card's own engine (lib/today.ts todayFor), so a day here says what the home's 오늘의 운세 says on that day.
// From it: the one day to keep clear (the lowest), the one day to use (the highest), and what the 띠 alone would have
// said (the day whose branch faces the year branch), the Threads chains' rule, so the reader sees that the same 띠
// gets different days by the eight characters (2026-12-01). Nothing is stored.
//
// The month shown: this one, or the next when under four days are left (with too few days there is nothing to choose
// between), so the page turns by itself. `last` is its last day; the 절기 month that starts in it is named under the days.
const MIN_LEFT = 4;
export function monthSpan(now = new Date()) {
  const kst = new Date(now.getTime() + 9 * 3600000);
  const start = Date.UTC(kst.getUTCFullYear(), kst.getUTCMonth(), kst.getUTCDate());
  const endOf = (k: number) => new Date(Date.UTC(kst.getUTCFullYear(), kst.getUTCMonth() + 1 + k, 0));
  const last = (endOf(0).getTime() - start) / 86400000 + 1 < MIN_LEFT ? endOf(1) : endOf(0);
  const y = last.getUTCFullYear();
  const m = last.getUTCMonth() + 1;
  const list = [y - 1, y].flatMap((yy) => monthsOf(yy).map((x, i) => {
    const [a, b] = x.from.split("/").map(Number);
    return { t: Date.UTC(a === 1 && i > 0 ? yy + 1 : yy, a - 1, b), branch: x.branch };
  }));
  const at = list.findIndex((x) => x.t >= Date.UTC(y, m - 1, 1));
  const until = list[at + 1] ? new Date(list[at + 1].t - 86400000) : null;
  const from = new Date(list[at].t);
  return { start, end: last.getTime(), y, m, d: last.getUTCDate(), season: { branch: list[at].branch, from, until } };
}

export type MonthDay = {
  key: string; // 2026-12-18
  m: number;
  d: number;
  wd: string; // 금
  score: number;
  mark: "◎" | "○" | "△";
  line: string; // the day in one sentence, for this chart
  best: string | null; // the strongest area that day
  avoid: string | null;
  prep: string | null;
};
export type MonthRead = {
  days: MonthDay[];
  worst: MonthDay;
  best: MonthDay;
  tti: { name: string; days: MonthDay[] };
};

const WD = "일월화수목금토";
// The daily card speaks of "오늘"; here every line is about a day on the calendar.
// The elements by their everyday names (수(水) reads 물(水)) for readers who come from a post, not from the home card.
const PLAIN_EL: Record<string, string> = { "목(木)": "나무(木)", "화(火)": "불(火)", "토(土)": "흙(土)", "금(金)": "쇠(金)", "수(水)": "물(水)" };
const asDay = (s: string) =>
  s
    .replace(/오늘의/g, "이날의")
    .replace(/오늘은/g, "이날은")
    .replace(/오늘/g, "이날")
    .replace(/[목화토금수]\([木火土金水]\)/g, (m) => PLAIN_EL[m] ?? m);

export function monthRead(me: Person, now = new Date()): MonthRead | null {
  const { start, end } = monthSpan(now);
  const days: MonthDay[] = [];
  for (let t = start; t <= end; t += 86400000) {
    const at = new Date(t);
    // Noon in Korea: the card's "today" for that date.
    const card = todayFor(me, new Date(t + 3 * 3600000));
    if (card.score === null || card.rating === null) return null;
    const m = at.getUTCMonth() + 1, d = at.getUTCDate();
    days.push({
      key: at.toISOString().slice(0, 10),
      m,
      d,
      wd: WD[at.getUTCDay()],
      score: card.score,
      mark: card.rating === 2 ? "◎" : card.rating === 1 ? "○" : "△",
      line: asDay(card.personal ?? card.advice),
      best: card.best?.label ?? null,
      avoid: card.watch ? asDay(card.watch.avoid) : null,
      prep: card.watch ? asDay(card.watch.prep) : null,
    });
  }
  if (days.length < 2) return null;
  // Ties go to the nearer day: it is the one the reader can still plan around.
  const worst = days.reduce((a, x) => (x.score < a.score ? x : a));
  const best = days.reduce((a, x) => (x.score > a.score ? x : a));
  const yb = me.pillars.yearBranch;
  const facing = (yb + 6) % 12;
  const ttiDays = days.filter((x) => {
    const [y, m, d] = x.key.split("-").map(Number);
    return dayPillar(y, m, d).branch === facing;
  });
  return {
    days,
    worst,
    best,
    tti: { name: `${ANIMALS[yb]}띠`, days: ttiDays },
  };
}
