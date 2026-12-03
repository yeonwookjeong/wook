"use client";

import { useRef, useState } from "react";
import { keepPng, makePng } from "@/lib/cardExport";
import type { Hit } from "@/lib/celebs";
import { trackEvent } from "./VisitBeacon";

// 좋아하는 유명인과 상위 몇 %, 이미지로 (대표님 12/03): one 4:5 card per match, from the search or the TOP 10.
// The card is drawn off screen, kept as a PNG (iPhone share sheet, elsewhere a download), then shown on top of
// the page so it can also be long-pressed. No birth date on the card, only the 일주 and the result.
function Card({ h, me, ilju }: { h: Hit; me: string; ilju: string }) {
  const low = !!h.low;
  // 무난한 사이: counted from the top, in plain ink rather than the seal red of a good match.
  const plain = low || !!h.mid;
  return (
    <div className="relative flex h-[400px] w-[320px] flex-col items-center overflow-hidden rounded-[22px] bg-hanji px-6 pt-7 pb-5 text-center text-ink shadow-[inset_0_0_0_1.5px_rgb(179_38_30/0.55),inset_0_0_0_5px_#f4ecdb,inset_0_0_0_6px_rgb(179_38_30/0.35)]">
      <p className="font-myeongjo text-[11px] font-extrabold tracking-[0.45em] text-seal">宮 合</p>
      <p className="mt-4 text-[12px] text-ink-soft">{ilju}일주</p>
      <p className="mt-0.5 font-myeongjo text-[22px] leading-tight font-extrabold break-keep">
        {me}
        <span className="mx-1.5 text-[16px] text-gold">×</span>
        {h.name}
      </p>
      <span className={`mt-5 rounded-lg px-3.5 py-1 font-myeongjo text-[20px] font-extrabold ${low ? "bg-ink text-white" : h.mid ? "bg-ink/10 text-ink" : "bg-seal text-white"}`}>{h.title}</span>
      <p className="mt-4 font-myeongjo text-[15px] font-extrabold text-ink-soft">{low ? "하위" : "상위"}</p>
      <p className={`-mt-1 font-myeongjo text-[64px] leading-none font-extrabold ${plain ? "text-ink" : "text-seal"}`}>
        {h.pct}
        <span className="text-[30px]">%</span>
      </p>
      {h.why && h.why.length > 0 && <p className="mt-4 text-[13px] leading-snug text-ink-soft break-keep">{h.why.slice(0, 2).join(", ")}</p>}
      <div className="mt-auto w-full border-t border-gold/30 pt-3">
        <p className="text-[11.5px] font-bold text-gold">나랑 잘 맞는 유명인은 누구일까</p>
        <p className="mt-0.5 font-myeongjo text-[13px] font-extrabold tracking-wide text-seal">hundosaju.com/star</p>
      </div>
    </div>
  );
}

// The small button on a result row.
export function SaveBtn({ hit, onSave, making }: { hit: Hit; onSave: (h: Hit) => void; making?: string }) {
  return (
    <button
      type="button"
      onClick={() => onSave(hit)}
      disabled={making !== undefined}
      aria-label={`${hit.name} 결과 이미지로 저장`}
      className="mt-1 inline-flex items-center gap-1 rounded-md border border-gold/35 px-1.5 py-0.5 text-[11px] font-bold text-gold disabled:opacity-50"
    >
      <svg aria-hidden viewBox="0 0 16 16" className="size-3" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M3 13h10" />
      </svg>
      {making === hit.name ? "만드는 중" : "이미지 저장"}
    </button>
  );
}

// The off-screen card and the saved image on top of the page.
export function useStarShare(me: string, ilju: string) {
  const [h, setH] = useState<Hit | null>(null);
  const [img, setImg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  async function save(hit: Hit) {
    if (busy) return;
    trackEvent("save_image", "star");
    setH(hit);
    setBusy(true);
    setErr(false);
    try {
      // The card has to be on the page to be drawn into an image.
      await new Promise((r) => setTimeout(r, 150));
      const node = box.current?.firstElementChild as HTMLElement | null;
      if (!node) throw new Error("no card");
      const png = await makePng(node, `hundosaju-star-${hit.name}`);
      setImg(URL.createObjectURL(png));
      await keepPng(png);
    } catch {
      setErr(true);
    } finally {
      setBusy(false);
    }
  }

  const Layer = (
    <>
      {/* Drawn off screen at its real size, only while a card is being made. */}
      {h && busy && (
        <div aria-hidden className="pointer-events-none fixed top-0 -left-[2000px]">
          <div ref={box}>
            <Card h={h} me={me} ilju={ilju} />
          </div>
        </div>
      )}
      {(img || err) && (
        <div role="dialog" aria-label="저장한 이미지" className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-black/70 px-6" onClick={() => (setImg(null), setErr(false))}>
          {img ? (
            <>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={img} alt={`${h?.name ?? ""} 궁합 결과 카드`} className="w-full max-w-[300px] rounded-2xl" onClick={(e) => e.stopPropagation()} />
              <p className="mt-3 text-center text-[12.5px] leading-relaxed text-white/85">저장이 안 됐다면 이미지를 길게 눌러 저장해 주시옵소서</p>
            </>
          ) : (
            <p className="text-center text-[13px] text-white">이미지를 만들지 못했사옵니다. 화면을 캡처해 주시옵소서.</p>
          )}
          <button type="button" className="mt-4 rounded-full bg-white px-6 py-2 text-[13px] font-bold text-ink">
            닫기
          </button>
        </div>
      )}
    </>
  );

  return { save, busy, making: busy ? h?.name : undefined, Layer };
}
