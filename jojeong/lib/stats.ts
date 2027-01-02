import "server-only";
import { bumpCounters, readCounters } from "./store";

// Counts for the owner's dashboard (/admin): visits and the 왕이 될 사주 → 훈도사주 funnel, per Korean calendar
// day, plus a running total. Only numbers are kept, nothing about who did what.

// Events a page may report itself (app/api/stat); the rest are counted on the server where they happen.
export const CLIENT_EVENTS = ["share_court", "share_result", "save_image", "own_court", "to_saju", "ask_pop", "to_ask", "to_channel", "sinsal_pop", "king_pop", "sinsal_open", "sinsal_view", "sinsal_friend_open", "sinsal_friend_view", "askflow_join", "askflow_sent", "askflow_buy", "past_yes", "past_no", "star_search", "dd_pop", "dd_open", "dd_bar", "dd_card", "dd_ilju", "dd_share", "dd_line", "dd_land", "dd_friend_card", "dd_yeonun"] as const;
// Where a step into 정 훈도에게 묻기 was taken: the opening note, the header, the home tile, the end of the free
// reading, the end of a bought report.
export const ASK_FROM = ["pop", "header", "home", "free", "report", "chapter"] as const;
export type AskFrom = (typeof ASK_FROM)[number];
export const ASK_FROM_LABEL: Record<AskFrom, string> = { pop: "오픈 안내 팝업", header: "상단 묻기 버튼", home: "홈 타일", free: "무료 사주 끝", report: "보고서 끝", chapter: "보고서 장마다" };
// Where the KakaoTalk channel was added from (components/ChannelCard.tsx).
export const CH_FROM = ["free", "report"] as const;
export type ChFrom = (typeof CH_FROM)[number];
export const CH_FROM_LABEL: Record<ChFrom, string> = { free: "무료 사주 끝", report: "보고서 끝" };
export type ClientEvent = (typeof CLIENT_EVENTS)[number];
// The free pages whose result is counted once a day per browser (components/FreeSeen.tsx, `fv:<page>`), and where a
// birth date was first entered (`fe:<page>`, app/actions.ts saveMeAction): the form is one and the same everywhere.
export const FREE_VIEW = ["gukjeong", "sinbun", "sinsal", "minister", "court", "dwitjosa", "gwangye", "insa", "samjae", "ranking", "ilju", "byeoseul", "december", "month", "star", "deokdam"] as const;
export type FreeView = (typeof FREE_VIEW)[number];
export const FREE_VIEW_LABEL: Record<FreeView, string> = {
  gukjeong: "내 사주 무료 풀이",
  sinbun: "조선 신분 감정 (호패)",
  sinsal: "신살 유형 테스트",
  minister: "신하 결과",
  court: "조정 화면",
  dwitjosa: "뒷조사",
  gwangye: "관계도",
  insa: "인사기록",
  samjae: "삼재",
  ranking: "일주 랭킹",
  ilju: "60일주 사전",
  byeoseul: "벼슬길",
  december: "내 12월 피할 날, 잡을 날 (2026)",
  month: "이달의 피할 날, 잡을 날",
  star: "나와 같은 일주 유명인",
  deokdam: "새해 덕담 카드 (2027-01)",
};
export const isFreeView = (v: unknown): v is FreeView => FREE_VIEW.includes(v as FreeView);
// The page a birth-date form was sent from, by where it leads (MeForm's `next`).
export function freeOfNext(next: string): string {
  if (next.startsWith("/s/")) return "friend";
  if (next.startsWith("/sinsal")) return "sinsal";
  if (next === "/byeoseul") return "byeoseul";
  if (next === "/star") return "star";
  if (next === "/month") return "month";
  const m = /^\/reports\/([a-z]+)/.exec(next);
  if (m) return isFreeView(m[1]) ? m[1] : "paid";
  return next.startsWith("/#today") ? "today" : "home";
}
// me_try: the free reading form sent; me_err: it came back with an input error; me_same: the chart already
// saved in this browser was sent again (not a new reading).
export type StatEvent = ClientEvent | "pv" | "king" | "join" | "appoint" | "reading" | "me_try" | "me_err" | "me_same";

const KST = 9 * 3600000;
export const kstDay = (t = Date.now()) => new Date(t + KST).toISOString().slice(0, 10);
// The Monday a Korean day's week starts on, which names that week.
export function kstWeek(t = Date.now()) {
  const d = new Date(t + KST);
  d.setUTCDate(d.getUTCDate() - ((d.getUTCDay() + 6) % 7));
  return d.toISOString().slice(0, 10);
}
export const kstMonth = (t = Date.now()) => kstDay(t).slice(0, 7);

const dayKey = (e: string, day: string) => `st:${e}:d:${day}`;
const allKey = (e: string) => `st:${e}:all`;

// Also `view:<sale>` (a paid report's page seen by a shopper) and `co:<sale>` (its payment window opened), per
// line of the sales table (lib/sales.ts), and `cv:<slug>` (a column of 훈도의 사주 이야기 read, lib/columns.ts).
export async function track(
  event:
    | StatEvent
    | `view:${string}`
    | `co:${string}`
    | `to:${string}`
    | `tp:${string}`
    | `src:${string}`
    | `dx:${string}`
    | `dl:${string}`
    | `sh:${string}`
    | `sv:${string}`
    | `sl:${string}`
    | `cv:${string}`
    | `ask:${string}`
    | `ch:${string}`
    | `fv:${string}`
    | `fe:${string}`,
) {
  await bumpCounters([dayKey(event, kstDay()), allKey(event)]);
}

// A page view, and whether this browser is new today, this week, this month, or at all (it keeps the dates it
// was last counted in its own storage), so the visitor counts are distinct browsers per period.
export async function trackVisit(fresh: { day: boolean; week: boolean; month: boolean; ever: boolean }) {
  const keys = [dayKey("pv", kstDay()), allKey("pv")];
  if (fresh.day) keys.push(dayKey("uv", kstDay()));
  if (fresh.week) keys.push(`st:uv:w:${kstWeek()}`);
  if (fresh.month) keys.push(`st:uv:m:${kstMonth()}`);
  if (fresh.ever) keys.push(allKey("uv"));
  await bumpCounters(keys);
}

export type Period = "today" | "yesterday" | "week" | "month" | "all";
export const PERIODS: { key: Period; label: string }[] = [
  { key: "today", label: "오늘" },
  { key: "yesterday", label: "어제" },
  { key: "week", label: "이번 주" },
  { key: "month", label: "이번 달" },
  { key: "all", label: "전체" },
];

// The days (Korean calendar) each period covers, up to today.
function periodDays(now = Date.now()) {
  const today = kstDay(now);
  const days = (from: string) => {
    const out: string[] = [];
    for (let t = Date.parse(from); ; t += 86400000) {
      const d = new Date(t).toISOString().slice(0, 10);
      out.push(d);
      if (d >= today) return out;
    }
  };
  return { today: [today], yesterday: [kstDay(now - 86400000)], week: days(kstWeek(now)), month: days(`${kstMonth(now)}-01`) };
}

// Each event's count for each period, read in one round trip.
export async function readStats(events: string[]): Promise<Record<string, Record<Period, number>>> {
  const spans = periodDays();
  const keys: string[] = [];
  const at: Record<string, Partial<Record<Period, number[]>>> = {};
  const add = (e: string, p: Period, k: string[]) => {
    (at[e] ??= {})[p] = k.map((key) => keys.push(key) - 1);
  };
  for (const e of events) {
    add(e, "today", spans.today.map((d) => dayKey(e, d)));
    add(e, "yesterday", spans.yesterday.map((d) => dayKey(e, d)));
    add(e, "all", [allKey(e)]);
    // Distinct visitors are counted per week and month directly; everything else is the sum of its days.
    if (e === "uv") {
      add(e, "week", [`st:uv:w:${kstWeek()}`]);
      add(e, "month", [`st:uv:m:${kstMonth()}`]);
    } else {
      add(e, "week", spans.week.map((d) => dayKey(e, d)));
      add(e, "month", spans.month.map((d) => dayKey(e, d)));
    }
  }
  const values = await readCounters(keys);
  const out: Record<string, Record<Period, number>> = {};
  for (const e of events) {
    out[e] = Object.fromEntries(PERIODS.map(({ key }) => [key, (at[e][key] ?? []).reduce((a, i) => a + values[i], 0)])) as Record<Period, number>;
  }
  return out;
}

// Which period a moment falls in, for counting orders the same way.
export function inPeriods(t: number): Period[] {
  const s = periodDays();
  const d = kstDay(t);
  const out: Period[] = ["all"];
  if (d === s.today[0]) out.push("today");
  if (d === s.yesterday[0]) out.push("yesterday");
  if (d >= s.week[0]) out.push("week");
  if (d >= s.month[0]) out.push("month");
  return out;
}

// The Korean days from one to another (both included), at most a year.
export function daysBetween(from: string, to: string): string[] {
  const out: string[] = [];
  for (let t = Date.parse(from); t <= Date.parse(to) && out.length < 366; t += 86400000) out.push(new Date(t).toISOString().slice(0, 10));
  return out;
}

// Each event's count on each of the given days, in one round trip. Visitors here are per day (a browser that
// came on two days counts twice), unlike the week and month columns above.
export async function readDays(events: string[], days: string[]): Promise<Record<string, number[]>> {
  const values = await readCounters(events.flatMap((e) => days.map((d) => dayKey(e, d))));
  return Object.fromEntries(events.map((e, i) => [e, values.slice(i * days.length, (i + 1) * days.length)]));
}
