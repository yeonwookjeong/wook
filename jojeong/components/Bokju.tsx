"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect } from "react";
import { DEOKDAM_ART } from "@/lib/deokdam";
import { trackEvent } from "./VisitBeacon";

// 정 훈도의 복주머니 (대표님 2027-01-01), 1 to 3 January: a low sheet at the foot of the screen and a thin strip at the
// top, both leading to /deokdam. The sheet is not a modal: nothing is dimmed, and the page above it stays readable
// and usable.
export function BokjuSheet({ onClose }: { onClose: () => void }) {
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    // Someone starting to type below it needs the room.
    const typing = (e: FocusEvent) => e.target instanceof Element && /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) && onClose();
    addEventListener("keydown", esc);
    addEventListener("focusin", typing);
    return () => {
      removeEventListener("keydown", esc);
      removeEventListener("focusin", typing);
    };
  }, [onClose]);
  // The picture is the whole sheet (대표님): the 복주머니 scene across its width, and the same paper on down under the
  // words. Its scene is 60% as tall as it is wide; on a short screen the sky is slid out of sight.
  return (
    <section
      role="dialog"
      aria-label="정 훈도의 새해 복주머니"
      className="fixed inset-x-0 bottom-0 z-40 mx-auto w-full max-w-[440px] animate-rise overflow-hidden rounded-t-3xl bg-[#f6efe0] px-5 pt-[min(61vw,268px)] pb-[max(0.7rem,env(safe-area-inset-bottom))] text-center text-ink shadow-[0_-10px_40px_rgb(33_27_23/0.35)] [--sky:0px] [@media(max-height:700px)]:pt-[calc(61vw-76px)] [@media(max-height:700px)]:[--sky:-76px]"
    >
      <Image src={DEOKDAM_ART.popup} alt="꽃잎이 피어나는 붉은 복주머니와 곁에 앉은 붉은 양" width={1068} height={1420} priority className="absolute inset-x-0 top-(--sky) h-auto w-full max-w-none" />
      <span aria-hidden className="pointer-events-none absolute inset-0 rounded-t-3xl shadow-[inset_0_0_0_1px_rgb(168_122_34/0.4)]" />
      <button type="button" onClick={onClose} aria-label="닫기" className="absolute top-2 right-2 z-10 flex size-11 items-center justify-center">
        <span aria-hidden className="flex size-8 items-center justify-center rounded-full bg-[#fbf5e6]/85 text-[15px] text-ink">
          ✕
        </span>
      </button>
      <h2 className="relative font-myeongjo text-[20px] leading-snug font-extrabold break-keep">정미년 새해가 밝았사옵니다</h2>
      <p className="relative mt-1 text-[14px] leading-snug font-bold break-keep text-ink-soft max-[374px]:text-[13px]">새해를 기념하여 그대 몫의 덕담을 담았사옵니다</p>
      <Link
        href="/deokdam"
        onClick={() => {
          trackEvent("dd_open");
          onClose();
        }}
        className="relative mt-2.5 block rounded-2xl bg-seal py-3 font-myeongjo text-[17px] font-extrabold text-hanji shadow-[0_5px_0_#7d1a14]"
      >
        복주머니 열어보기
      </Link>
      <button type="button" onClick={onClose} className="relative mt-2 px-4 py-1.5 text-[13px] text-ink-soft underline">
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
