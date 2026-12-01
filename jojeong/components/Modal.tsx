"use client";

import { useEffect, useRef, type ReactNode } from "react";

// One native modal for the site's pop-ups (the 왕/호패 notice and a review opened whole), per the Modern Web
// Guidance dialog guides: a real <dialog> opened with showModal() gives the top layer, focus kept inside, Esc and
// the phone's back gesture, and focus back where it was, so none of that is hand-written here. A tap outside the
// box closes it: closedby="any" where the browser knows it, and a pointer check elsewhere (Safari, the Kakao and
// Samsung in-app browsers), the press and the release both outside, so a drag that ends on the dim does not close.
// Scroll behind it is held by CSS in globals.css (dialog:modal / ::backdrop), never by locking the body.
export default function Modal({
  label,
  onClose,
  className,
  children,
}: {
  label: string;
  onClose: () => void;
  className?: string;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const closeRef = useRef(onClose);
  useEffect(() => {
    closeRef.current = onClose;
  });
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    try {
      if (!d.open) d.showModal();
    } catch {
      d.setAttribute("open", "");
    }
    // Focus starts on the box's main action (data-autofocus), not on ✕, and without a ring for a finger.
    d.querySelector<HTMLElement>("[data-autofocus]")?.focus({ focusVisible: false } as FocusOptions);
    // A close queued by an earlier cleanup (React's dev double mount) arrives after the box is open again: skip it.
    const done = () => {
      if (!d.open) closeRef.current();
    };
    d.addEventListener("close", done);
    let off = () => {};
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      const outside = (e: PointerEvent) => {
        const r = d.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      let pressedOutside = false;
      const down = (e: PointerEvent) => (pressedOutside = outside(e));
      const up = (e: PointerEvent) => {
        if (pressedOutside && outside(e)) d.close();
      };
      d.addEventListener("pointerdown", down);
      d.addEventListener("pointerup", up);
      off = () => {
        d.removeEventListener("pointerdown", down);
        d.removeEventListener("pointerup", up);
      };
    }
    return () => {
      d.removeEventListener("close", done);
      off();
      if (d.open) d.close();
    };
  }, []);
  return (
    // closedby is newer than React's typings, so it goes in as a plain attribute.
    <dialog ref={ref} aria-label={label} {...{ closedby: "any" }} className={`site-modal ${className ?? ""}`}>
      {children}
    </dialog>
  );
}
