"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect } from "react";
import { bokjuHello, DEOKDAM_ART } from "@/lib/deokdam";
import { trackEvent } from "./VisitBeacon";

// 정 훈도의 복주머니 (대표님 2027-01-01), 1 to 3 January: a low sheet at the foot of the screen and a thin strip at the
// top, both leading to /deokdam. The sheet is not a modal: nothing is dimmed, and the page above it stays readable
// and usable.
export function BokjuSheet({ onClose }: { onClose: () => void }) {
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    addEventListener("keydown", esc);
    return () => removeEventListener("keydown", esc);
  }, [onClose]);
  return (
    <section
      role="dialog"
      aria-label="정 훈도의 새해 복주머니"
      className="fixed inset-x-0 bottom-0 z-40 mx-auto w-full max-w-[440px] animate-rise rounded-t-3xl bg-[#fbf5e6] px-5 pt-4 pb-[max(0.9rem,env(safe-area-inset-bottom))] text-center text-ink shadow-[0_-10px_40px_rgb(33_27_23/0.35),inset_0_0_0_1px_rgb(168_122_34/0.4)]"
    >
      <button type="button" onClick={onClose} aria-label="닫기" className="absolute top-2 right-2 z-10 flex size-11 items-center justify-center text-[17px] text-ink-soft">
        ✕
      </button>
      {DEOKDAM_ART.popup ? (
        <Image src={DEOKDAM_ART.popup} alt="새해 복주머니" width={800} height={600} className="mx-auto h-[clamp(110px,21dvh,190px)] w-auto rounded-2xl object-contain" />
      ) : (
        <span aria-hidden className="mx-auto flex size-20 items-center justify-center rounded-full bg-seal font-myeongjo text-[40px] font-extrabold text-hanji">
          福
        </span>
      )}
      <p className="mt-2.5 font-myeongjo text-[16.5px] leading-relaxed font-extrabold break-keep">
        {bokjuHello()}
        <br />
        빈손으로 보내긴 아쉬워,
        <br />
        복주머니 하나 챙겨 왔사옵니다.
      </p>
      <Link
        href="/deokdam"
        onClick={() => {
          trackEvent("dd_open");
          onClose();
        }}
        className="mt-3 block rounded-2xl bg-seal py-3.5 font-myeongjo text-[17px] font-extrabold text-hanji shadow-[0_5px_0_#7d1a14]"
      >
        복주머니 열어보기
      </Link>
      <button type="button" onClick={onClose} className="mt-2.5 px-4 py-1.5 text-[13px] text-ink-soft underline">
        오늘은 그냥 볼게요
      </button>
    </section>
  );
}

// Off the pages where something is being paid, asked, signed into or read after buying, and off the card page itself.
const OFF = ["/deokdam", "/pay", "/admin", "/login", "/ask", "/r/", "/my", "/leave", "/logout", "/byeoseul"];
export function BokjuBar() {
  const path = usePathname();
  if (OFF.some((o) => path.startsWith(o))) return null;
  return (
    <Link href="/deokdam" onClick={() => trackEvent("dd_bar")} className="-mx-4 block bg-seal px-3 py-2 text-center text-[12.5px] leading-tight font-bold text-hanji">
      새해 첫 사흘, 정 훈도의 복주머니 — 1월 3일까지
    </Link>
  );
}
