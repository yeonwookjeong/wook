"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

// `isNew`: a small red NEW before the text, for something that just opened.
export type Notice = { text: string; href: string; isNew?: boolean };

// How long each notice stays before the strip slides to the next, and how long it waits after a person moves it.
const EVERY = 4000;
const AFTER_TOUCH = 8000;

// The home page's top strip: short notices sliding sideways one at a time (대표님 12/03: 옆으로 자동으로, 내가 넘길 수도),
// so news and events are seen on the first screen without pushing the hero down. A swipe or a dot moves it by hand,
// and the automatic slide waits a while after that. On the narrowest phones the 알림 badge steps aside for the text.
// Holds still for people who ask the system for less motion.
export default function NoticeBar({ notices }: { notices: Notice[] }) {
  const track = useRef<HTMLDivElement>(null);
  const [i, setI] = useState(0);
  const held = useRef(0);

  const go = (k: number) => {
    const el = track.current;
    if (el) el.scrollTo({ left: k * el.clientWidth, behavior: "smooth" });
  };

  useEffect(() => {
    if (notices.length < 2 || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const t = setInterval(() => {
      const el = track.current;
      if (!el || Date.now() < held.current) return;
      const now = Math.round(el.scrollLeft / el.clientWidth);
      el.scrollTo({ left: ((now + 1) % notices.length) * el.clientWidth, behavior: "smooth" });
    }, EVERY);
    return () => clearInterval(t);
  }, [notices.length]);

  if (!notices.length) return null;
  const hold = () => {
    held.current = Date.now() + AFTER_TOUCH;
  };
  return (
    <div className="card mt-3 flex items-center gap-3 rounded-2xl py-3 pl-4 pr-3 max-[359px]:gap-2 max-[359px]:pl-3">
      <span aria-hidden className="shrink-0 rounded-md bg-seal max-[359px]:hidden px-1.5 py-0.5 font-myeongjo text-[11px] font-extrabold text-hanji">
        알림
      </span>
      <div
        ref={track}
        onTouchStart={hold}
        onPointerDown={hold}
        onWheel={hold}
        onScroll={(e) => {
          const el = e.currentTarget;
          setI(Math.round(el.scrollLeft / el.clientWidth));
        }}
        className="flex min-w-0 flex-1 snap-x snap-mandatory overflow-x-auto [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
      >
        {notices.map((n) => (
          <Link key={n.href} href={n.href} className="flex w-full shrink-0 snap-start items-center gap-1.5 text-[13.5px] font-bold max-[359px]:text-[13px]">
            {n.isNew && (
              <span className="shrink-0 rounded bg-[#b3261e] px-1 text-[9px] font-black leading-[15px] tracking-wide text-white">NEW</span>
            )}
            <span className="min-w-0 truncate">{n.text}</span>
          </Link>
        ))}
      </div>
      {notices.length > 1 && (
        <span className="flex shrink-0 gap-0.5">
          {notices.map((n, k) => (
            <button
              key={n.href}
              type="button"
              aria-label={`${k + 1}번째 알림 보기`}
              onClick={() => {
                hold();
                go(k);
              }}
              className="flex h-6 items-center px-[1px]"
            >
              <span className={`block h-1.5 rounded-full transition-all ${k === i ? "w-4 bg-ink/60" : "w-1.5 bg-ink/20"}`} />
            </button>
          ))}
        </span>
      )}
    </div>
  );
}
