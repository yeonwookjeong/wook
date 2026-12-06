import Link from "next/link";
import type { HomeReview } from "@/lib/feedback";
import type { StepFrom } from "@/lib/nextStep";
import TrackLink from "./TrackLink";

// The free screen's last card, where the reader decides: the life report with its price said out loud and what
// buyers wrote about it, so nobody has to tap through to learn either. Reviews are the owner's picks for the home
// page (lib/feedback.ts homeReviews), the life report's own only, short ones, at most two; no names, ever.
const SHORT = 60;
const BUY = "mt-3 flex items-center justify-between rounded-2xl bg-seal px-4 py-3 font-myeongjo text-hanji shadow-[0_4px_0_#7d1a14]";
export default function LifeOffer({
  href,
  price,
  regular,
  reviews,
  product = "평생 사주",
  hanja = "命 書",
  head = "잠긴 이유와 시기, 이 사주로 13장에 걸쳐 풀어 드려요",
  line = "나는 어떤 사람인지부터 앞으로 10년, 꼭 잡아야 할 기회까지",
  cta = "평생 사주 이어 보기",
  from,
}: {
  href: string;
  price: number;
  regular?: number | null;
  reviews: HomeReview[];
  // The same card for another report (the 궁합 at the end of /star, 대표님 12/02).
  product?: string;
  hanja?: string;
  head?: string;
  line?: string;
  cta?: string;
  // The free page this card closes, so the step to the paid report is counted for it (/admin 무료 놀이별).
  from?: StepFrom;
}) {
  // Only this report's own reviews: another report's words (a 궁합 about a fight) do not sell this one.
  const picks = reviews.filter((r) => r.product === product && r.text.length <= SHORT).slice(0, 2);
  const won = (n: number) => `${n.toLocaleString("ko-KR")}원`;
  const button = (
    <>
      <span className="text-[15px] font-extrabold">{cta}</span>
      <span className="flex items-baseline gap-1.5">
        {regular && regular > price && <s className="text-[12px] text-hanji/70">{won(regular)}</s>}
        <b className="text-[17px] tabular-nums">{won(price)}</b>
        <span aria-hidden="true">→</span>
      </span>
    </>
  );
  return (
    <div className="doc-paper mt-4 px-5 py-4">
      <span className="block text-[12px] font-bold text-seal">
        {hanja}, {product}
      </span>
      <b className="mt-1 block font-myeongjo text-lg leading-snug">{head}</b>
      <span className="mt-1 block text-[13px] text-ink-soft">{line}</span>
      {picks.length > 0 && (
        <ul className="mt-3 grid gap-1.5">
          {picks.map((r, i) => (
            <li key={i} className="rounded-xl bg-[#fffaf0] px-3 py-2 text-[13px] leading-snug shadow-[inset_0_0_0_1px_rgb(134_96_26/0.16)]">
              <span className="font-myeongjo font-semibold">“{r.text}”</span>
              <span className="mt-0.5 block text-[11px] text-ink-soft">{r.product ? `${r.product} 구매한 손님` : "구매한 손님"}</span>
            </li>
          ))}
        </ul>
      )}
      {from ? (
        <TrackLink event="to_saju" from={from} href={href} className={BUY}>
          {button}
        </TrackLink>
      ) : (
        <Link href={href} className={BUY}>
          {button}
        </Link>
      )}
      <p className="mt-1.5 text-center text-[11px] text-ink-soft">산 보고서는 &lsquo;내 보고서&rsquo;에서 언제든 다시 열려요</p>
    </div>
  );
}
