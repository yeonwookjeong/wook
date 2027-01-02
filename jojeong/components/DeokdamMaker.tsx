"use client";

import Image from "next/image";
import Link from "next/link";
import { useActionState, useEffect, useRef, useState } from "react";
import { deokdamAction, keepLineAction, type DeokdamState } from "@/app/deokdam/actions";
import { DEOKDAM_ART, DEOKDAM_WISH, deokdamText, LINE_MAX, lineError, SEND_WISHES, tidyLine, TTI, type DeokdamCard } from "@/lib/deokdam";
import { keepValues } from "@/lib/keepForm";
import PersonFields from "./PersonFields";
import { trackEvent } from "./VisitBeacon";

const MINE = "dd-mine";
const seal = "rounded-2xl bg-seal py-4 text-center font-myeongjo text-lg font-extrabold text-hanji shadow-[0_6px_0_#7d1a14] transition active:translate-y-1 active:shadow-[0_2px_0_#7d1a14] disabled:opacity-60";

// The card, 3:4: the words stand in the empty middle of the picture.
function Paper({ head, to, lines, end, sign, short }: { head: string; to: string; lines: string[]; end: string; sign: string; short: boolean }) {
  return (
    <article data-clarity-mask="true" className="@container relative mx-auto aspect-3/4 w-full max-w-[380px] animate-rise overflow-hidden rounded-3xl bg-[#fbf5e6] text-ink shadow-[0_10px_30px_rgb(33_27_23/0.22)]">
      <Image src={DEOKDAM_ART.card} alt="" fill priority sizes="380px" className="object-cover" />
      {/* One block from just under the plum branch, clear of the hills; it ends on the year's wish, not on a sale. */}
      <div className="absolute inset-x-[7.5%] top-[22%] bottom-[27%] flex flex-col items-center text-center break-keep">
        <h2 className="font-myeongjo text-[5.8cqw] leading-snug font-extrabold">
          {head}
          <br />
          <span className="text-seal">{to}</span>
        </h2>
        {lines.map((l) => (
          <p key={l} className={`mt-[2.6cqw] font-myeongjo leading-[1.6] font-bold ${short ? "px-[3.5%] text-[5cqw]" : "text-[4cqw]"}`}>
            {/* Broken where the sentence breathes. */}
            {l.split(/(?<=[.,]) /).map((s) => (
              <span key={s} className="block text-balance">
                {s}
              </span>
            ))}
          </p>
        ))}
        <p className={`font-myeongjo leading-[1.6] ${short ? "mt-[5cqw] text-[4.8cqw]" : "mt-[3.4cqw] text-[4.2cqw]"} font-extrabold text-balance wrap-anywhere text-seal`}>{end}</p>
        <p className="mt-[1.6cqw] text-[3cqw] text-ink-soft">{sign}</p>
      </div>
    </article>
  );
}
const Card = ({ card }: { card: DeokdamCard }) => {
  const t = deokdamText(card);
  return <Paper head={`${card.name}님,`} to={t.to} lines={t.lines} end={DEOKDAM_WISH} sign="훈도사주 정 훈도 올림" short={card.kind === "tti"} />;
};
// What a friend's link opens on: the greeting its sender picked, ending on their own line if they wrote one.
const Sent = ({ from, wish, line }: { from: string; wish: number; line: string | null }) => <Paper head={`${from}님이 보낸`} to="새해 덕담이옵니다" lines={[SEND_WISHES[wish].text]} end={line ? `“${line}”` : "새해 복 많이 받으시옵소서"} sign={`${from} 드림`} short />;

// What a friend's link opens on: the 복주머니, shut, and nothing to read but who sent it.
const Pouch = ({ from, onOpen }: { from: string; onOpen: () => void }) => (
  <section className="@container relative mx-auto mt-5 aspect-3/4 w-full max-w-[380px] animate-rise overflow-hidden rounded-3xl bg-[#f6efe0] text-center text-ink shadow-[0_10px_30px_rgb(33_27_23/0.22)]">
    <Image src={DEOKDAM_ART.popup} alt="붉은 복주머니와 곁에 앉은 붉은 양" fill priority sizes="380px" className="object-cover object-top" />
    <h1 className={`absolute inset-x-[4%] top-[53%] font-myeongjo leading-snug font-extrabold break-keep ${from.length > 7 ? "text-[6.1cqw]" : "text-[7.4cqw]"}`}>
      {from}님이 보낸
      <br />
      <span className="text-seal">복주머니이옵니다</span>
    </h1>
    {/* The whole picture opens it, not the button alone. */}
    <button type="button" onClick={onOpen} className="absolute inset-0 flex items-end justify-center px-[8%] pb-[9%]">
      <span className={`block w-full ${seal}`}>복주머니 열어보기</span>
    </button>
  </section>
);

// Make a card from a name and a 띠, then, with a birth date, trade it for the 일주 one; then send it on or go to the
// 신년운세. `saved`: the name on the chart this browser keeps; `sender`: the name of the friend whose link this is, `wish`, `line`: the greeting they picked
// and what they wrote.
export default function DeokdamMaker({ saved, sender, wish, line }: { saved: string | null; sender: string | null; wish: number; line: string | null }) {
  const [state, act, pending] = useActionState<DeokdamState, FormData>(deokdamAction, { card: null, share: null, error: null });
  const [toast, setToast] = useState<string | null>(null);
  // The saved chart as it was when the page opened: making a 일주 card saves one, and the button must not appear then.
  const [savedAtStart] = useState(saved);
  const [pick, setPick] = useState(0);
  const [own, setOwn] = useState("");
  // The line is kept as soon as the writer leaves the field: a phone opens its share sheet only right after a tap.
  const kept = useRef<{ text: string; code: Promise<string | null> } | null>(null);
  const keep = (name: string) => {
    const text = tidyLine(own);
    if (!text || lineError(text)) return null;
    if (kept.current?.text !== name + text) kept.current = { text: name + text, code: keepLineAction(name, text).catch(() => null) };
    return kept.current.code;
  };
  // A friend opens the 복주머니, reads the greeting, and then asks for their own.
  const [step, setStep] = useState<"shut" | "read" | "make">(sender ? "shut" : "make");
  const top = useRef<HTMLDivElement>(null);
  const made = useRef({ any: false, ilju: false });
  const { card, share } = state;

  // A friend's link opened by someone other than the one who sent it.
  useEffect(() => {
    if (!sender) return;
    try {
      if (localStorage.getItem(MINE) === sender || sessionStorage.getItem("dd-land")) return;
      sessionStorage.setItem("dd-land", "1");
    } catch {}
    trackEvent("dd_land");
  }, [sender]);

  // Counted once a page: a card made, and a card made from a birth date.
  useEffect(() => {
    if (!card) return;
    if (!made.current.any) {
      made.current.any = true;
      trackEvent("dd_card");
      if (sender) trackEvent("dd_friend_card");
    }
    if (card.kind === "ilju" && !made.current.ilju) {
      made.current.ilju = true;
      trackEvent("dd_ilju");
    }
    top.current?.scrollIntoView({ block: "start", behavior: "smooth" });
  }, [card, sender]);

  async function send() {
    if (!card || !share || lineError(tidyLine(own))) return;
    const code = await keep(card.name);
    if (tidyLine(own) && !code) {
      kept.current = null;
      setToast("적으신 한 줄을 담지 못했사옵니다. 다시 눌러 주시옵소서");
      setTimeout(() => setToast(null), 2600);
      return;
    }
    trackEvent("dd_share");
    if (code) trackEvent("dd_line");
    // Opening one's own link later is not a friend's visit.
    try {
      localStorage.setItem(MINE, card.name);
    } catch {}
    const to = new URL(share, location.origin);
    to.searchParams.set("w", String(pick));
    if (code) to.searchParams.set("m", code);
    const url = to.toString();
    const text = `${card.name}님이 보낸 복주머니이옵니다. 눌러서 열어 보시옵소서.`;
    if (navigator.share) {
      try {
        await navigator.share({ text, url });
        return;
      } catch (e) {
        if ((e as Error).name === "AbortError") return;
      }
    }
    try {
      await navigator.clipboard.writeText(`${text}\n${url}`);
      setToast("링크를 복사했사옵니다. 카톡에 붙여 넣으시옵소서");
      setTimeout(() => setToast(null), 2600);
    } catch {
      window.prompt("이 링크를 복사해 주시옵소서", url);
    }
  }

  const error = state.error && (
    <p role="alert" className="rounded-xl bg-seal/10 px-4 py-3 text-sm text-seal">
      {state.error}
    </p>
  );
  const birthForm = (
    <form data-clarity-mask="true" action={act} onSubmit={keepValues(act)} className="flex flex-col gap-4">
      <input type="hidden" name="how" value="birth" />
      <PersonFields nameLabel="이름" unknownHour="모름" defaultName={card?.name} foldExtras />
      {card?.kind === "tti" && error}
      <button type="submit" disabled={pending} className={seal}>
        {pending ? "덕담을 쓰는 중…" : "내 일주 덕담 받기"}
      </button>
      <p className="text-center text-xs leading-relaxed text-ink-soft">생년월일은 사주 계산에만 쓰고 저장하지 않사옵니다</p>
    </form>
  );
  const savedForm = savedAtStart && (
    <form action={act}>
      <input type="hidden" name="how" value="saved" />
      <button type="submit" disabled={pending} className={`w-full ${seal}`}>
        {savedAtStart}님 일주 덕담 바로 받기
      </button>
    </form>
  );

  if (!card && sender && step === "shut") return <Pouch from={sender} onOpen={() => setStep("read")} />;
  if (!card && sender && step === "read")
    return (
      <div className="mt-5 flex flex-col gap-5">
        <Sent from={sender} wish={wish} line={line} />
        <button type="button" onClick={() => setStep("make")} className={seal}>
          내 복주머니도 열어보기
        </button>
      </div>
    );

  if (!card)
    return (
      <>
      <header className="pt-6 text-center">
        <p className="font-myeongjo text-[12px] font-extrabold tracking-[0.4em] text-seal">新 年 德 談</p>
        <h1 className="mt-1 font-myeongjo text-[26px] leading-snug font-extrabold break-keep">{sender ? "그대의 복주머니" : "새해 덕담 카드"}</h1>
        <p className="mt-2 text-[14px] leading-relaxed break-keep text-ink-soft">이름과 띠만 고르시면 새해 덕담이 나오옵니다</p>
      </header>
      <section className="doc-paper mt-5 flex flex-col gap-4 px-5 py-5">
        {savedForm && (
          <>
            {savedForm}
            <p className="text-center text-[12.5px] text-ink-soft">다른 이름으로 만들려면 아래에 적어 주시옵소서</p>
          </>
        )}
        <form action={act} onSubmit={keepValues(act)} className="flex flex-col gap-4">
          <input type="hidden" name="how" value="tti" />
          <label className="flex flex-col gap-1.5">
            <span className="text-sm font-semibold text-ink-soft">이름</span>
            <input name="name" required maxLength={10} autoComplete="nickname" placeholder="이름 또는 별명 (10자 이내)" className="rounded-xl border border-ink/15 bg-white/70 px-4 py-3 text-base outline-none focus:border-seal" />
          </label>
          <fieldset>
            <legend className="mb-1.5 text-sm font-semibold text-ink-soft">띠</legend>
            <div className="grid grid-cols-4 gap-2">
              {TTI.map((t, i) => (
                <label key={t} className="cursor-pointer">
                  <input type="radio" name="tti" value={i} required className="peer sr-only" />
                  <span className="block rounded-xl border border-ink/15 bg-white/50 py-2.5 text-center text-sm peer-checked:border-ink peer-checked:bg-ink peer-checked:text-hanji peer-focus-visible:ring-2 peer-focus-visible:ring-seal">{t}띠</span>
                </label>
              ))}
            </div>
          </fieldset>
          {error}
          <button type="submit" disabled={pending} className={seal}>
            {pending ? "덕담을 쓰는 중…" : "내 덕담 꺼내기"}
          </button>
        </form>
      </section>
      </>
    );

  return (
    <div ref={top} className="mt-5 flex scroll-mt-4 flex-col gap-3.5">
      <Card key={`${card.kind}${card.name}`} card={card} />
      <section className="doc-paper mt-2 px-4 pt-4 pb-5">
        <h2 id="wish" className="text-center font-myeongjo text-[18px] font-extrabold">친구에게 복주머니 보내기</h2>
        <div role="radiogroup" aria-labelledby="wish" className="mt-3 grid grid-cols-3 gap-2">
          {SEND_WISHES.map((w, i) => (
            <label key={w.label} className="cursor-pointer">
              <input type="radio" name="wish" checked={pick === i} onChange={() => setPick(i)} className="peer sr-only" />
              <span className="block rounded-xl border border-ink/15 bg-white/50 py-2.5 text-center text-[14px] font-bold peer-checked:border-seal peer-checked:bg-seal peer-checked:text-hanji peer-focus-visible:ring-2 peer-focus-visible:ring-seal">{w.label}</span>
            </label>
          ))}
        </div>
        <input
          value={own}
          onChange={(e) => setOwn(e.target.value)}
          onBlur={() => void keep(card.name)}
          maxLength={LINE_MAX}
          data-clarity-mask="true"
          autoComplete="off"
          enterKeyHint="done"
          aria-label="친구에게 내 말 한 줄, 안 적어도 됨"
          aria-invalid={!!lineError(tidyLine(own))}
          placeholder="내 말 한 줄 (안 적어도 돼요)"
          className="mt-3 w-full rounded-xl border border-ink/15 bg-white/70 px-4 py-3 text-center text-base outline-none focus:border-seal"
        />
        {lineError(tidyLine(own)) && (
          <p role="alert" className="mt-1.5 text-center text-[13px] text-seal">
            {lineError(tidyLine(own))}
          </p>
        )}
        <button type="button" onClick={send} className="mt-4 w-full rounded-2xl bg-[#fee500] py-4 font-myeongjo text-lg font-extrabold text-[#191600] shadow-[0_6px_0_#c9b400] transition active:translate-y-1 active:shadow-[0_2px_0_#c9b400]">
          {SEND_WISHES[pick].label} 복주머니 보내기
        </button>
      </section>
      <Link href="/reports/yeonun?y=2027&utm_source=deokdam&utm_medium=card" onClick={() => trackEvent("dd_yeonun")} className="mt-1 rounded-2xl border-2 border-ink py-3.5 text-center font-myeongjo text-base font-extrabold">
        내 2027년 판정 보기
      </Link>
      {card.kind === "tti" && (
        <section className="doc-paper mt-3 px-5 py-5">
          <h2 className="text-center font-myeongjo text-[18px] leading-snug font-extrabold break-keep">생일을 넣으면 그대의 일주에 맞춘 덕담으로 바꿔 드리옵니다</h2>
          <p className="mt-1.5 mb-4 text-center text-[13px] break-keep text-ink-soft">일주는 태어난 날의 두 글자로, 예순 가지가 있사옵니다</p>
          {birthForm}
        </section>
      )}
      {/* A plain load, so the page starts over. */}
      <a href="/deokdam" className="self-center px-4 py-2 text-[13px] text-ink-soft underline">
        다른 이름으로 다시 만들기
      </a>
      {toast && <div role="status" className="fixed inset-x-0 bottom-8 z-50 mx-auto w-fit rounded-full bg-ink px-5 py-2.5 text-sm text-hanji shadow-lg">{toast}</div>}
    </div>
  );
}
