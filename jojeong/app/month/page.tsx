import type { Metadata } from "next";
import FreeSeen from "@/components/FreeSeen";
import MeForm from "@/components/MeForm";
import NextStep from "@/components/NextStep";
import AdSlot from "@/components/AdSlot";
import { josa } from "@/lib/josa";
import { readMe } from "@/lib/me";
import { monthRead, monthSpan, type MonthDay } from "@/lib/monthDays";
import { STEPS } from "@/lib/nextStep";
import { ANIMALS, BRANCHES } from "@/lib/saju";
import { thisYear } from "@/lib/yeonun";

export const dynamic = "force-dynamic";

export function generateMetadata(): Metadata {
  const { m } = monthSpan();
  return {
    title: `내 생일로 보는 ${m}월, 피할 하루와 잡을 하루`,
    description: `띠로만 보면 같은 날이어도, 생일로 보면 피할 날이 달라요. 생일만 넣으면 ${m}월에 피할 하루와 잡을 하루를 내 사주로 날짜까지 알려 드려요. 무료.`,
    alternates: { canonical: "/month" },
  };
}

const MARK_CLS: Record<MonthDay["mark"], string> = {
  "◎": "bg-seal text-hanji",
  "○": "bg-ink/5 text-ink",
  "△": "bg-ink/25 text-ink",
};
const markWord = (x: MonthDay) => (x.mark === "△" ? "조심할 날" : x.mark === "◎" ? "오히려 좋은 날" : "무난한 날");
// "12월 12일, 24일, 1월 5일은 모두 무난한 날이고" when they agree; each its own word when they do not.
function ttiSaid(days: MonthDay[]) {
  const short = days.map((x, i) => (i > 0 && days[i - 1].m === x.m ? `${x.d}일` : `${x.m}월 ${x.d}일`));
  const words = [...new Set(days.map(markWord))];
  if (words.length === 1) return `${short.join(", ")}은 ${days.length > 1 ? "모두 " : ""}${words[0]}이고`;
  return days.map((x, i) => `${short[i]}은 ${markWord(x)}`).join(", ") + "이고";
}
const dateOf = (x: MonthDay) => `${x.m}월 ${x.d}일 ${x.wd}요일`;

// The Threads 띠 chains (1월에 딱 하루) promise the month by the reader's own eight characters: this is where that lands. The birth date
// once (remembered in this browser as on every free page), then the days. Rule-based (lib/monthDays.ts), no writer.
export default async function MonthPage({ searchParams }: { searchParams: Promise<{ new?: string }> }) {
  const me = (await searchParams).new ? null : await readMe();
  const r = me ? monthRead(me.person) : null;
  const { m, d, season } = monthSpan();
  const md = (t: Date) => `${t.getUTCMonth() + 1}월 ${t.getUTCDate()}일`;
  return (
    <>
      <header className="pt-6 text-center">
        <p className="font-myeongjo text-[12px] font-extrabold tracking-[0.4em] text-seal">{BRANCHES[m % 12]} 月</p>
        <h1 className="mt-1 font-myeongjo text-3xl font-extrabold leading-tight">
          내 생일로 보는 {m}월
        </h1>
        <p className="mt-2 text-[15px] leading-relaxed">피할 하루와 잡을 하루, 날짜로 알려 드려요</p>
        <p className="mt-1 text-xs text-ink-soft">무료, 생년월일은 저장하지 않아요</p>
      </header>

      {me && r ? (
        <>
          <FreeSeen k="month" />
          <section className="doc-paper mt-5 px-5 py-5">
            <p className="text-center text-[12px] font-extrabold tracking-[0.2em] text-ink-soft">{me.person.name}님이 피할 하루</p>
            <p className="mt-1 text-center font-myeongjo text-[28px] font-extrabold text-ink">{dateOf(r.worst)}</p>
            <p className="mt-3 text-[15px] leading-relaxed">{r.worst.line}</p>
            {r.worst.avoid && (
              <p className="mt-3 rounded-xl bg-ink/5 px-3 py-2 text-[14px] leading-relaxed">
                <b>이날 피할 것</b> {r.worst.avoid}
                {r.worst.prep && (
                  <>
                    <br />
                    <b>대신</b> {r.worst.prep}
                  </>
                )}
              </p>
            )}
          </section>

          <section className="doc-paper mt-4 px-5 py-5">
            <p className="text-center text-[12px] font-extrabold tracking-[0.2em] text-seal">{me.person.name}님이 잡을 하루</p>
            <p className="mt-1 text-center font-myeongjo text-[28px] font-extrabold text-seal">{dateOf(r.best)}</p>
            <p className="mt-3 text-[15px] leading-relaxed">{r.best.line}</p>
            {r.best.best && (
              <p className="mt-2 text-[14px] text-ink-soft">
                이날 가장 잘 풀리는 쪽은 <b className="text-ink">{josa(r.best.best, "이에요/예요")}</b>. 미뤄 둔 부탁이나 약속은 이날로 잡으세요.
              </p>
            )}
          </section>

          {r.tti.days.length > 0 && (
            <section className="card mt-4 px-5 py-4 text-[14px] leading-relaxed">
              <p className="font-bold">띠로만 봤다면</p>
              <p className="mt-1">
                {r.tti.name}와 정면으로 마주 보는 날은 {r.tti.days.map((x) => `${x.m}월 ${x.d}일`).join(", ")}이에요.
                {r.tti.days.some((x) => x.key === r.worst.key) ? (
                  <> 생일로 봐도 그중 {r.worst.m}월 {r.worst.d}일이 가장 조심할 날이에요.</>
                ) : (
                  <>
                    {" "}그런데 {me.person.name}님 생일로 보면{" "}
                    {ttiSaid(r.tti.days)},
                    정말 조심할 날은 <b className="text-seal">{r.worst.m}월 {r.worst.d}일</b>이에요.
                  </>
                )}
              </p>
              <p className="mt-1 text-[12px] text-ink-soft">같은 띠라도 태어난 날 기둥이 다르면 피할 날이 달라져요.</p>
            </section>
          )}

          <section className="doc-paper mt-4 px-4 py-5">
            <h2 className="text-center font-myeongjo text-lg font-extrabold">{m}월 {d}일까지 하루하루</h2>
            <Calendar days={r.days} worst={r.worst.key} best={r.best.key} />
            <p className="mt-3 flex flex-wrap justify-center gap-x-4 gap-y-1 text-[12px] text-ink-soft">
              <span><b className="text-seal">◎</b> 잘 맞물리는 날</span>
              <span><b>○</b> 무난한 날</span>
              <span><b>△</b> 조심할 날</span>
            </p>
            <p className="mt-2 text-center text-[12px] text-ink-soft">홈의 오늘의 운세와 같은 계산이에요.{season.until && ` ${md(season.from)}부터 ${md(season.until)}까지는 ${ANIMALS[season.branch]}의 달이에요.`}</p>
          </section>

          <details className="card mt-4 px-5 py-4">
            <summary className="cursor-pointer text-center text-[14px] font-bold text-seal">다른 생일로 보기</summary>
            <div className="mt-4">
              <MeForm next="/month" submit={`이 생일로 ${m}월 보기`} />
            </div>
          </details>
        </>
      ) : (
        <>
          <section className="card mt-5 px-5 py-5 text-[14px] leading-relaxed">
            <p>띠로만 보면 같은 띠는 모두 같은 날을 피해요. 하지만 같은 띠라도 태어난 날 기둥이 다르면 피할 날이 달라져요.</p>
            <p className="mt-2">생일을 넣으면 {m}월 {d}일까지, 내 사주로 본 피할 하루와 잡을 하루를 날짜로 알려 드려요.</p>
          </section>
          <section className="card mt-4 px-5 pt-5 pb-6">
            <MeForm next="/month" submit={`내 ${m}월 보기`} />
          </section>
        </>
      )}
      <NextStep from="month" steps={STEPS.month(thisYear())} />
      <AdSlot />
    </>
  );
}

// Monday-first weeks from this week to the end; the day to keep clear ringed in ink, the day to use in red.
function Calendar({ days, worst, best }: { days: MonthDay[]; worst: string; best: string }) {
  const first = new Date(`${days[0].key}T00:00:00Z`);
  const lead = (first.getUTCDay() + 6) % 7;
  const cells: (MonthDay | null)[] = [...Array(lead).fill(null), ...days];
  while (cells.length % 7) cells.push(null);
  return (
    <div className="mt-3">
      <div className="grid grid-cols-7 gap-1 text-center text-[11px] text-ink-soft">
        {"월화수목금토일".split("").map((w) => (
          <span key={w}>{w}</span>
        ))}
      </div>
      <ol className="mt-1 grid grid-cols-7 gap-1">
        {cells.map((x, i) =>
          x ? (
            <li
              key={x.key}
              className={`flex aspect-square flex-col items-center justify-center rounded-lg text-[12px] leading-tight ${MARK_CLS[x.mark]} ${
                x.key === worst ? "ring-2 ring-ink ring-offset-1" : x.key === best ? "ring-2 ring-seal ring-offset-1" : ""
              }`}
              aria-label={`${x.m}월 ${x.d}일 ${x.mark === "◎" ? "잘 맞물리는 날" : x.mark === "○" ? "무난한 날" : "조심할 날"}`}
            >
              <span className="font-bold">{x.d === 1 || i === lead ? `${x.m}/${x.d}` : x.d}</span>
              <span aria-hidden="true">{x.mark}</span>
            </li>
          ) : (
            <li key={`e${i}`} aria-hidden="true" />
          ),
        )}
      </ol>
    </div>
  );
}
