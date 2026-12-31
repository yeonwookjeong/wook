import type { Classic } from "@/lib/classics";

// One line of the classics: the book and chapter, the text, and what it says in plain words.
export function ClassicLine({ c }: { c: Classic }) {
  return (
    <p className="mt-1.5 border-t border-ink/10 pt-1.5">
      <b className="text-seal">원전</b> {c.book} 「{c.chapter}」 <span className="font-myeongjo text-ink">{c.text}</span>
      <span className="block">— {c.ko}</span>
    </p>
  );
}
