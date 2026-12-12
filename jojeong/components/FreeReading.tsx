import Link from "next/link";
import type { Domain } from "@/lib/domains";
import { MOODS, type FreeReading as Reading } from "@/lib/freeReading";
import { salHanja } from "@/lib/freePreview";
import { perHundred } from "@/lib/rarity";
import LockedLine from "./LockedLine";
import type { figuresFor } from "@/lib/iljuFigures";

const TOPIC: Record<Domain, string> = { jaemul: "돈", yeonae: "사랑", jikup: "일" };
// The five grades of a decade, with the colour its bar is drawn in (lib/freeReading.ts moodOf).
const MOOD = {
  활짝: { mark: "◎◎ 활짝", cls: "bg-seal text-hanji", bar: "#b3261e", w: 100 },
  기회: { mark: "◎ 기회", cls: "bg-seal/80 text-hanji", bar: "#c9645a", w: 80 },
  무난: { mark: "○ 무난", cls: "bg-gold/25 text-ink", bar: "#c9a13b", w: 60 },
  다지기: { mark: "△ 다지기", cls: "bg-ink/10 text-ink", bar: "#8b95a1", w: 40 },
  버티기: { mark: "▽ 버티기", cls: "bg-ink/20 text-ink", bar: "#4d5966", w: 20 },
} as const;

// One colour per power, the same for everyone, so two people's maps can be set side by side.
const POWER_COLOR: Record<Reading["powers"][number]["group"], string> = {
  인성: "#b3261e",
  비겁: "#a87a22",
  관성: "#222d3b",
  재성: "#6b7f5a",
  식상: "#8a6e9e",
};

// The five powers as one circle: the whole ring is the chart, so the shares plainly add up to 100.
function PowerDonut({ powers }: { powers: Reading["powers"] }) {
  const R = 70;
  const C = 2 * Math.PI * R;
  const shown = [...powers].filter((x) => x.pct > 0).sort((a, b) => b.pct - a.pct);
  const top = shown[0];
  const starts = shown.map((_, i) => shown.slice(0, i).reduce((a, x) => a + x.pct, 0));
  return (
    <svg viewBox="0 0 180 180" className="mx-auto mt-3 block size-44" role="img" aria-label={shown.map((x) => `${x.name} ${x.pct}%`).join(", ")}>
      {shown.map((x, i) => (
        <circle
          key={x.group}
          r={R}
          cx="90"
          cy="90"
          fill="none"
          stroke={POWER_COLOR[x.group]}
          strokeWidth="28"
          strokeDasharray={`${Math.max(0, (C * x.pct) / 100 - (shown.length > 1 ? 1.5 : 0))} ${C}`}
          strokeDashoffset={(-C * starts[i]) / 100}
          transform="rotate(-90 90 90)"
        />
      ))}
      <text x="90" y="80" textAnchor="middle" fontSize="11" fill="#62564c">
        가장 큰 힘
      </text>
      <text x="90" y="97" textAnchor="middle" fontSize="12.5" fontWeight="800" fill="#211b17">
        {top.name}
      </text>
      <text x="90" y="118" textAnchor="middle" fontSize="19" fontWeight="800" fill={POWER_COLOR[top.group]}>
        {top.pct}%
      </text>
    </svg>
  );
}

function Card({ hanja, title, children }: { hanja: string; title: string; children: React.ReactNode }) {
  return (
    <section className="doc-paper mt-4 px-5 pt-5 pb-5">
      <p className="text-center font-myeongjo text-xs font-extrabold tracking-[0.4em] text-seal">{hanja}</p>
      <h2 className="mt-1 text-center font-myeongjo text-lg font-extrabold">{title}</h2>
      {children}
    </section>
  );
}

// The free reading's four computed blocks (lib/freeReading.ts): the five powers, the 신살, one line each on
// money, love and work, and the ten-year flow of life. Each ends where a paid report goes further.
// `onLifeReport`: this card sits on the 평생 사주 page itself, so the link to that report goes down to its payment
// (a link to the page one is on goes nowhere); it is the Paywall when locked, the written report once bought.
// `seats`, `tags` and `ask` (only the free screen tried on /admin/free-preview passes them; nothing changes without
// them): where each 신살 sits in the chart with its hanja name, the decade's characters against the chart as tags (by
// the decade's first year), and "훈도에게 묻기" closing each block.
// `locked`: the reader does not own the life report yet, so the reasons and the timing stay for it: a verdict
// each, one line of the stars and of the strengths, and the decades as bars with only the present one in words.
// A decade's tags come from the engine as bare terms (子午 충, 甲己 합, 午 공망: lib/freePreview.ts decadeTags).
// On the reader's screen they are said in plain words, each said once; the terms stay the paid report's.
// Two at most a decade, in this order, so a row says its strongest point and the screen stays quiet.
const PLAIN_TAG: [RegExp, string][] = [
  [/충$/, "부딪히는 변화"],
  [/합$/, "끌어 주는 인연"],
  [/(형|파|해)$/, "삐걱이는 일"],
  [/원진$/, "서먹해지는 관계"],
  [/공망$/, "비어 보이는 자리"],
];
function plainTags(tags: string[] | undefined): string[] {
  const out: string[] = [];
  for (const [re, word] of PLAIN_TAG) if ((tags ?? []).some((t) => re.test(t))) out.push(word);
  return out.slice(0, 2);
}

export default function FreeReading({
  name,
  r,
  query,
  addGender,
  onLifeReport = false,
  seats,
  tags,
  ask,
  locked = false,
  near = false,
  figures,
}: {
  near?: boolean;
  // 같은 일주로 태어난 인물 (lib/iljuFigures.ts): shown only where it is passed (the admin preview for now).
  figures?: ReturnType<typeof figuresFor>;
  name: string;
  r: Reading;
  query: string;
  addGender: string;
  onLifeReport?: boolean;
  seats?: Record<string, string>;
  tags?: Record<number, string[]>;
  ask?: (topic: string) => React.ReactNode;
  locked?: boolean;
}) {
  const q = query ? `?${query}` : "";
  const lifeHref = onLifeReport ? "#report-start" : `/reports/pyeongsaeng${q}`;
  // The first sentence of a strength (what it is); the second (its cost) is the paid report's.
  const first = (line: string) => (locked ? line.split(/(?<=[.!?])\s+/)[0] : line);
  // What the bars already show, said with the reader's own years: the next decade that lifts, the next to go easy in.
  const ahead = locked && r.flow ? r.flow.filter((f) => !f.past && !f.now && !f.young) : [];
  // The nearest ones, and the hard one only within thirty years (no one needs to hear about their eighties now).
  // `near` (lib/open.ts RENEW2): only a decade within thirty years is named, so no one is told of 2084.
  const lift = ahead.find((f) => f.level >= 4 && (!near || f.from <= new Date().getFullYear() + 30));
  const ease = ahead.find((f) => f.level <= 2 && f.from <= new Date().getFullYear() + 30);
  return (
    <>
      <Card hanja="性 向" title={`${name}님의 성향 지도`}>
        <p className="mt-1 text-center text-[12px] text-ink-soft">내 사주를 한 판으로 나누면, 다섯 가지 힘이 이만큼씩이에요</p>
        <PowerDonut powers={r.powers} />
        <ul className="mt-4 flex flex-col gap-1.5">
          {[...r.powers]
            .sort((a, b) => b.pct - a.pct)
            .map((x) => (
              <li key={x.group} className={`flex items-center gap-2 text-[13px] ${x.pct ? "" : "text-ink-soft"}`}>
                <span
                  className="size-3 shrink-0 rounded-[3px]"
                  style={x.pct ? { background: POWER_COLOR[x.group] } : { border: `1.5px dashed ${POWER_COLOR[x.group]}` }}
                />
                <span className={x.pct ? "font-bold" : ""}>{x.name}</span>
                <span className={`ml-auto tabular-nums ${x.pct ? "font-extrabold" : ""}`}>{x.pct ? `${x.pct}%` : "없음"}</span>
                <span className="w-16 shrink-0 text-right text-[11px] font-bold text-seal">{x.rank ?? ""}</span>
              </li>
            ))}
        </ul>
        <div className="mt-4 grid gap-2 text-[14px] leading-relaxed">
          <p className="rounded-xl bg-seal/5 px-3 py-2">
            <b className="text-seal">가장 강한 힘, {r.strong.name}</b>
            <br />
            {first(r.strong.line)}
          </p>
          <p className="rounded-xl bg-ink/5 px-3 py-2">
            <b>가장 약한 힘, {r.weak.name}</b>
            <br />
            {first(r.weak.line)}
          </p>
        </div>
        <p className="mt-2 text-[11px] text-ink-soft">상위, 하위는 다른 모든 사주와 비교했어요.</p>
        {ask?.("성향 지도")}
      </Card>

      {figures && figures.list.length > 0 && (
        <Card hanja="同 日 生" title={figures.same === "ilju" ? `${name}님과 같은 일주로 태어난 인물` : `${name}님과 같은 일간으로 태어난 인물`}>
          <p className="mt-1 text-center text-[12px] text-ink-soft">
            {figures.label}
            {figures.same === "ilju" ? ", 태어난 날의 두 글자가 같아요" : ", 태어난 날의 윗글자가 같아요"}
          </p>
          <ul className="mt-3 flex flex-col divide-y divide-seal/10">
            {figures.list.map((f) => (
              <li key={f.name} className="flex items-baseline gap-3 py-2.5">
                <b className="shrink-0 font-myeongjo text-[16px]">{f.name}</b>
                <span className="text-[13px] leading-snug text-ink/85">{f.line}</span>
              </li>
            ))}
          </ul>
          <p className="mt-2 text-[11px] leading-relaxed text-ink-soft">
            태어난 시가 전하지 않는 분이 많아 태어난 날로만 맞췄어요. 같은 일주라도 나머지 글자에 따라 삶의 모양은 달라요.
          </p>
        </Card>
      )}

      <Card hanja="神 殺" title={`${name}님 사주 속 별`}>
        {r.sals.length ? (
          <ul className="mt-3 flex flex-col divide-y divide-seal/10">
            {r.sals.map((s) => (
              <li key={s.name} className="py-2.5">
                <p className="flex items-baseline gap-2">
                  <b className="font-myeongjo">{s.plain}</b>
                  <span className="text-[11px] text-ink-soft">
                    {s.name}
                    {seats && <span className="ml-1 font-myeongjo">{salHanja(s.name)}</span>}
                  </span>
                  {s.rate !== null && (
                    <span className="ml-auto shrink-0 rounded-full bg-seal/10 px-2 py-0.5 text-[11px] font-bold text-seal">{perHundred(s.rate)}</span>
                  )}
                </p>
                <p className="mt-0.5 text-[13px] leading-relaxed text-ink/85">{s.line}</p>
                {seats?.[s.name] && <p className="mt-0.5 text-[11px] font-bold text-ink-soft">사주표, {seats[s.name]}</p>}
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 text-center text-[14px] leading-relaxed">
            특별한 별이 드러나지 않는 담백한 사주예요. 그만큼 흔들림이 적고, 스스로 만든 것이 오래가요.
          </p>
        )}
        {locked && r.sals.length > 1 && <LockedLine href={lifeHref} chapter="people" className="mt-2" />}
        {ask?.("사주 속 별")}
      </Card>

      {r.domains.length > 0 && (
        <Card hanja="三 事" title="돈, 사랑, 일, 한 줄 판정">
          <ul className="mt-3 flex flex-col gap-2">
            {r.domains.map(({ domain, card }) => (
              <li key={domain}>
                <Link href={`/reports/${domain}${q}`} className="flex items-start gap-3 rounded-2xl border border-seal/20 bg-white/50 px-4 py-3">
                  <span className="w-10 shrink-0 font-myeongjo text-lg font-extrabold whitespace-nowrap text-seal">{TOPIC[domain]}</span>
                  <span className="min-w-0 flex-1">
                    <b className="block font-myeongjo">{card.type}</b>
                    <span className="block text-[12px] leading-snug text-ink-soft">{card.line}</span>
                    <span className="mt-1 block text-right text-[12px] font-bold text-seal">왜 그런지, 언제인지 →</span>
                  </span>
                </Link>
              </li>
            ))}
          </ul>
          {ask?.("돈, 사랑, 일")}
        </Card>
      )}

      <Card hanja="運 路" title={`${name}님의 인생 흐름`}>
        {r.flow ? (
          <>
            <p className="mt-1 text-center text-[12px] text-ink-soft">
              10년마다 바뀌는 큰 흐름(대운)이에요. 막대가 길수록 힘이 붙는 시기{locked ? "예요" : ", 누르면 이유가 펼쳐져요"}
            </p>
            <ol className="mt-4 flex flex-col gap-1.5">
              {r.flow.map((f) => (
                <li key={f.from} className={`rounded-xl ${f.now ? "border-2 border-seal bg-seal/5" : "border border-transparent"} ${f.past ? "opacity-75" : ""}`}>
                  <details className="group">
                    <summary className="flex cursor-pointer list-none items-start gap-3 px-3 py-2 [&::-webkit-details-marker]:hidden">
                      <span className="w-[4.6rem] shrink-0 text-[12px] leading-tight">
                        <b className="block">{f.age || `${f.from}년~`}</b>
                        <span className="text-[11px] text-ink-soft">
                          {f.from}~{f.to}
                        </span>
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="flex items-center gap-2">
                          {f.young ? (
                            <span className="w-[4.5rem] shrink-0 rounded-md bg-ink/5 py-0.5 text-center text-[11px] font-bold text-ink-soft">성장기</span>
                          ) : (
                            <span className={`w-[4.5rem] shrink-0 rounded-md py-0.5 text-center text-[11px] font-bold ${MOOD[f.mood].cls}`}>{MOOD[f.mood].mark}</span>
                          )}
                          <span className="h-2 flex-1 overflow-hidden rounded-full bg-ink/5" aria-hidden="true">
                            <span className="block h-full rounded-full" style={{ width: f.young ? "0%" : `${MOOD[f.mood].w}%`, background: MOOD[f.mood].bar }} />
                          </span>
                          {f.now && <span className="shrink-0 text-[11px] font-extrabold text-seal">지금</span>}
                        </span>
                        {/* Locked: the bar and the grade tell each decade; the words are only for the present one. */}
                        {(!locked || f.now) && <span className="mt-1 block text-[13px] leading-snug">{f.line}</span>}
                        {plainTags(tags?.[f.from]).length > 0 && (
                          <span className="mt-1 flex flex-wrap gap-1">
                            {plainTags(tags?.[f.from]).map((t) => (
                              <span key={t} className="rounded-full border border-seal/25 px-1.5 py-px text-[10.5px] text-ink-soft">
                                {t}
                              </span>
                            ))}
                          </span>
                        )}
                      </span>
                      {!locked && (
                        <span className="mt-0.5 shrink-0 text-[11px] text-ink-soft transition group-open:rotate-180" aria-hidden="true">
                          ▾
                        </span>
                      )}
                    </summary>
                    {!locked && <p className="px-3 pt-0 pb-3 pl-[5.9rem] text-[12px] leading-relaxed text-ink-soft">{f.why}</p>}
                  </details>
                </li>
              ))}
            </ol>
            <dl className="mt-3 grid gap-1 text-[11px] leading-relaxed text-ink-soft">
              {(Object.keys(MOODS) as (keyof typeof MOODS)[]).map((m) => (
                <div key={m} className="flex gap-2">
                  <dt className="w-14 shrink-0 font-bold text-ink">{MOOD[m].mark}</dt>
                  <dd>{MOODS[m]}</dd>
                </div>
              ))}
            </dl>
            <p className="mt-2 text-[11px] leading-relaxed text-ink-soft">
              대운은 1월 1일이 아니라 태어난 날 무렵에 넘어가요. 바뀌는 해 앞뒤 1년쯤은 두 흐름이 섞여 느껴져요.
            </p>
            {ask?.("인생 흐름")}
            {locked ? (
              <>
                {(lift || ease) && (
                  <div className="mt-3 rounded-xl bg-seal/5 px-3 py-2.5 text-[13px] leading-relaxed">
                    {lift && (
                      <p>
                        {name}님에게 다음으로 힘이 {lift.level === 5 ? "크게 " : ""}붙는 10년은 <b className="text-seal">{lift.from}년 무렵부터</b>예요.
                      </p>
                    )}
                    {ease && (
                      <p>
                        크게 벌이기보다 다져야 할 10년은 <b>{ease.from}년 무렵부터</b>예요.
                      </p>
                    )}
                  </div>
                )}
                <LockedLine href={lifeHref} chapter="next" className="mt-2" />
              </>
            ) : onLifeReport ? (
              <a href="#report-start" className="mt-3 block text-right text-[12px] font-bold text-seal">
                시기마다 무슨 일이 생기는지, 아래에서 이어 보기 ↓
              </a>
            ) : (
              <Link href={`/reports/pyeongsaeng${q}`} className="mt-3 block text-right text-[12px] font-bold text-seal">
                시기마다 무슨 일이 생기는지, 평생 사주 →
              </Link>
            )}
          </>
        ) : (
          <p className="mt-3 text-center text-[14px] leading-relaxed">
            성별을 알려 주시면 10년 단위 인생 흐름을 그려 드려요.{" "}
            <Link href={addGender} className="font-bold text-seal underline">
              성별 넣고 다시 보기
            </Link>
          </p>
        )}
      </Card>
    </>
  );
}
