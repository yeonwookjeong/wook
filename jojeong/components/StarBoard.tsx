"use client";

import { useRef, useState } from "react";
import { searchMatchAction } from "@/app/star/actions";
import type { Hit, StarBoard as Board } from "@/lib/celebs";
import { SaveBtn, useStarShare } from "./StarShare";
import { trackEvent } from "./VisitBeacon";

// 나와 같은 일주 유명인 (대표님 11/20: 같은 일주가 본 놀이, 궁합은 연결 상품): same 일주 first, then 사주 쌍둥이,
// then the ten best 궁합 as a taste (대표님 12/02: TOP 10, "궁합" 말 대신 잘 통하는) and the paid 궁합 report. One name search, no category tabs. Names only, never a photo.

const sub = (h: Hit) => [h.tags.includes("역사 인물") ? h.note : h.note || h.tags[0], h.tags.includes("역사 인물") ? "" : `${h.year}년생`].filter(Boolean).join(", ");

// 와/과 after a name: 과 when the last syllable closes on a consonant.
const wa = (w: string) => {
  const c = w.charCodeAt(w.length - 1) - 0xac00;
  return c >= 0 && c < 11172 && c % 28 ? "과" : "와";
};

function More({ shown, total, onMore }: { shown: number; total: number; onMore: () => void }) {
  if (shown >= total) return null;
  return (
    <button type="button" onClick={onMore} className="mt-3 w-full rounded-full border border-gold/40 py-2.5 text-[13px] font-bold text-gold">
      더 보기 ({total - shown}명 더)
    </button>
  );
}

// One ranked list: the best (상위 n%) or the worst (하위 n%) of the 궁합.
type Saver = { onSave: (h: Hit) => void; making?: string };

function Ranked({ list, n, foe, saver }: { list: Hit[]; n: number; foe?: boolean; saver?: Saver }) {
  if (list.length === 0) return <p className="mt-4 text-[14px] text-ink-soft">이 갈래에서는 아직 찾지 못했사옵니다.</p>;
  return (
    <ol className="mt-3 flex flex-col gap-2">
      {list.slice(0, n).map((h, i) => (
        <li key={`${h.name}-${h.year}-${i}`} className="flex items-start gap-3 rounded-[14px] bg-[#fffaf0] px-4 py-3 shadow-[0_1px_0_rgb(134_96_26/0.2),inset_0_0_0_1px_rgb(134_96_26/0.16)]">
          <span className={`w-6 shrink-0 pt-0.5 text-center font-myeongjo text-[18px] font-extrabold ${foe ? "text-ink-soft" : "text-gold"}`}>{i + 1}</span>
          <div className="min-w-0 flex-1">
            {/* The name is never cut; a long group name wraps below it instead (대표님 12/02: 스테파니가 "스."로 보임). */}
            <div className="flex flex-wrap items-baseline gap-x-2">
              <b className="text-[16px] break-keep">{h.name}</b>
              <span className="text-[12px] text-ink-soft">{sub(h)}</span>
            </div>
            {h.why && h.why.length > 0 && <p className="mt-1 text-[12.5px] leading-snug text-ink-soft">{h.why.join(", ")}</p>}
          </div>
          <div className="shrink-0 text-right">
            <span
              className={`inline-block rounded-md px-2 py-0.5 font-myeongjo text-[12.5px] font-extrabold ${
                h.title === "천생연분" ? "bg-seal text-white" : h.title === "견원지간" ? "bg-ink text-white" : foe ? "bg-ink/10 text-ink" : "bg-gold/15 text-gold"
              }`}
            >
              {h.title}
            </span>
            <p className="mt-1 text-[11px] text-ink-soft">
              {foe ? "하위" : "상위"} {h.pct}%
            </p>
            {saver && <SaveBtn hit={h} {...saver} />}
          </div>
        </li>
      ))}
    </ol>
  );
}

const SUGGEST = ["차은우", "장원영", "손흥민", "아이유", "정국", "카리나"];

// 이름으로 찾아 나와 얼마나 잘 맞는지 (대표님 12/02): type a name, the five best-known matches each with the title,
// 상위 or 하위 n%, and one line of why.
function MatchSearch({ saver }: { saver: Saver }) {
  const [q, setQ] = useState("");
  const [found, setFound] = useState<Hit[] | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  // Counted once per visit to the page, on the first name searched (/admin 무료 놀이 star_search).
  const counted = useRef(false);
  const run = (v: string, wait: number) => {
    setQ(v);
    if (timer.current) clearTimeout(timer.current);
    if (!v.trim()) return setFound(null);
    timer.current = setTimeout(() => {
      if (!counted.current) {
        counted.current = true;
        trackEvent("star_search");
      }
      searchMatchAction(v).then(setFound).catch(() => setFound([]));
    }, wait);
  };
  return (
    <section className="mt-9">
      <h2 className="font-myeongjo text-[19px] font-extrabold">좋아하는 유명인과 나는 얼마나 잘 맞을까</h2>
      <input
        type="search"
        value={q}
        placeholder="유명인 이름을 넣어 보시옵소서"
        aria-label="유명인 이름"
        onChange={(e) => run(e.target.value, 250)}
        className="mt-3 w-full rounded-xl border border-gold/40 bg-white px-4 py-3 text-[16px] text-ink outline-none placeholder:text-ink-soft/60 focus:border-seal"
      />
      {/* A first name to try before one comes to mind (12/03 점검: 빈 검색창은 누구를 넣을지 막막하다). */}
      {!q && (
        <div className="mt-2 flex flex-wrap gap-1.5">
          {SUGGEST.map((n) => (
            <button key={n} type="button" onClick={() => run(n, 0)} className="rounded-full bg-white/80 px-3 py-1 text-[13px] font-bold text-ink-soft shadow-[inset_0_0_0_1px_rgb(134_96_26/0.22)]">
              {n}
            </button>
          ))}
        </div>
      )}
      {found && (
        <ul className="mt-2 flex flex-col gap-2">
          {found.length === 0 && <li className="px-1 text-[13px] text-ink-soft">이 이름은 명단에서 찾지 못했사옵니다.</li>}
          {found.map((h) => (
            <li key={`${h.name}-${h.year}`} className="rounded-[14px] bg-[#fffaf0] px-4 py-3 shadow-[inset_0_0_0_1px_rgb(134_96_26/0.16)]">
              <div className="flex items-start gap-2">
                <div className="flex min-w-0 flex-1 flex-wrap items-baseline gap-x-2">
                  <b className="text-[16px] break-keep">{h.name}</b>
                  <span className="text-[12px] text-ink-soft">{sub(h)}</span>
                </div>
                <span className={`shrink-0 rounded-md px-2 py-0.5 font-myeongjo text-[12.5px] font-extrabold ${h.low || h.mid ? "bg-ink/10 text-ink" : h.title === "천생연분" ? "bg-seal text-white" : "bg-gold/15 text-gold"}`}>{h.title}</span>
              </div>
              <div className="mt-1 flex items-end gap-2">
              <p className="min-w-0 flex-1 text-[12.5px] leading-snug text-ink-soft">
                <b className={h.low || h.mid ? "text-ink" : "text-seal"}>
                  {h.low ? "하위" : "상위"} {h.pct}%
                </b>
                {h.why && h.why.length > 0 && `, ${h.why.join(", ")}`}
              </p>
              <span className="shrink-0">
                <SaveBtn hit={h} {...saver} />
              </span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default function StarBoard({ board, ilju, letters, me }: { board: Board; ilju: string; letters: { label: string; ch: string }[]; me: string }) {
  const share = useStarShare(me || "나", ilju);
  const saver: Saver = { onSave: share.save, making: share.making };
  const [nSame, setNSame] = useState(30);
  const [nTwin, setNTwin] = useState(8);
  // Already ranked and worded on the server (lib/celebs.ts starBoard).
  const best = board.best;
  const same = board.sameIlju;
  const twins = board.twins;

  return (
    <div className="mt-6">
      <section className="doc-paper px-5 py-5 text-center">
        <p className="text-[13px] text-ink-soft">그대가 태어난 날의 기둥은</p>
        <p className="mt-1 font-myeongjo text-[30px] font-extrabold">{ilju}일주</p>
        <div className="mx-auto mt-3 flex w-fit gap-1.5">
          {letters.map((l, i) => (
            <span key={i} className={`flex w-9 flex-col items-center rounded-md py-1 ${i >= 4 ? "bg-seal text-white" : "bg-gold/10 text-ink"}`}>
              <span className="font-myeongjo text-[18px] leading-tight font-extrabold">{l.ch}</span>
              <span className={`text-[9px] ${i >= 4 ? "text-white/80" : "text-ink-soft"}`}>{l.label}</span>
            </span>
          ))}
        </div>
        <p className="mt-3 text-[12px] text-ink-soft">태어난 시 없이 여섯 글자로 맞대어 보았사옵니다</p>
      </section>

      <section className="mt-6">
        <h2 className="font-myeongjo text-[19px] font-extrabold">
          나와 같은 {ilju}일주 유명인 <span className="text-gold">{same.length}</span>명
        </h2>
        <p className="mt-1 text-[13px] text-ink-soft">태어난 날의 두 글자가 같아, 성정이 닮았다고 보는 사이이옵니다</p>
        {same.length === 0 ? (
          <p className="mt-4 text-[14px] text-ink-soft">이 갈래에서는 아직 찾지 못했사옵니다.</p>
        ) : (
          <ul className="mt-3 flex flex-wrap gap-1.5">
            {same.slice(0, nSame).map((h, i) => (
              <li key={`${h.name}-${h.year}-${i}`} className="rounded-full bg-white/80 px-3 py-1.5 text-[13.5px] shadow-[inset_0_0_0_1px_rgb(134_96_26/0.22)]">
                <b>{h.name}</b>
                <span className="ml-1 text-[11.5px] text-ink-soft">{h.tags.includes("역사 인물") ? "역사 인물" : h.note || h.tags[0]}</span>
              </li>
            ))}
          </ul>
        )}
        <More shown={nSame} total={same.length} onMore={() => setNSame((n) => n + 30)} />
      </section>

      {/* One search box instead of category tabs (대표님 12/02: 검색창이 있으면 나눌 필요 없다), after the 같은 일주 list, the main play. */}
      <MatchSearch saver={saver} />

      {best.length > 0 && (
        <section className="mt-9">
          <h2 className="font-myeongjo text-[19px] font-extrabold">사주로 보면 나와 잘 통하는 유명인 TOP 10</h2>
          <p className="mt-1 text-[13px] text-ink-soft">두 분의 여섯 글자가 얼마나 잘 맞물리는지, 실제 사람 둘을 짝지은 경우와 견주어 상위 몇 %인지 드리옵니다</p>
          <Ranked list={best} n={10} saver={saver} />
        </section>
      )}

      {twins.length > 0 && (
        <section className="mt-9">
          <h2 className="font-myeongjo text-[19px] font-extrabold">사주 쌍둥이</h2>
          <p className="mt-1 text-[13px] text-ink-soft">여섯 글자 가운데 넷 이상이 그대와 같은 유명인이옵니다</p>
          <ul className="mt-3 flex flex-col gap-2">
            {twins.slice(0, nTwin).map((h, i) => (
              <li key={`${h.name}-${h.year}-${i}`} className="flex items-center gap-3 rounded-[14px] bg-[#fffaf0] px-4 py-2.5 shadow-[inset_0_0_0_1px_rgb(134_96_26/0.16)]">
                <span className="shrink-0 font-myeongjo text-[15px] font-extrabold whitespace-nowrap text-seal">
                  {h.same}
                  <span className="text-[11px] text-ink-soft">/6</span>
                </span>
                <b className="shrink-0 text-[15px]">{h.name}</b>
                <span className="min-w-0 truncate text-[12px] text-ink-soft">{sub(h)}</span>
                {h.same === 6 && <span className="ml-auto shrink-0 rounded-md bg-seal px-2 py-0.5 text-[11.5px] font-bold whitespace-nowrap text-white">여섯 글자 모두</span>}
              </li>
            ))}
          </ul>
          <More shown={nTwin} total={twins.length} onMore={() => setNTwin((n) => n + 8)} />
        </section>
      )}

      {/* 유입 (대표님 11/21: 완성하고 내자): the result names two famous faces, the easiest thing to pass to a friend. */}
      <button
        type="button"
        onClick={() => {
          const top = board.sameIlju.slice(0, 2).map((h) => h.name).join(", ");
          const text = `나는 ${ilju}일주${top ? `, ${top}${wa(top)} 같은 날 기둥` : ""}. 너는 누구랑 같을까`;
          const url = "https://www.hundosaju.com/star";
          if (navigator.share) navigator.share({ title: "나와 같은 일주 유명인", text, url }).catch(() => {});
          else navigator.clipboard?.writeText(`${text} ${url}`).then(() => alert("링크를 복사했사옵니다")).catch(() => {});
        }}
        className="mt-9 w-full rounded-xl py-3.5 font-myeongjo text-[15px] font-extrabold text-seal shadow-[inset_0_0_0_1px_rgb(179_38_30/0.4)]"
      >
        벗에게 보내기
      </button>
      {share.Layer}

    </div>
  );
}
