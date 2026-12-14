// The reading under a free tool (2026-12-14, AdSense 'low value' review): what the page shows, how it is worked out
// and how to read it, in plain words, below the tool and its offers so the flow above is unchanged. The text lives
// in lib/pageGuides.ts beside the rules it describes.
import type { Guide } from "@/lib/pageGuides";

export default function PageGuide({ guide }: { guide: Guide }) {
  return (
    <section className="doc-paper mt-10 px-5 py-6 text-ink" aria-labelledby={`guide-${guide.id}`}>
      <p className="font-myeongjo text-[12px] font-extrabold tracking-[0.3em] text-seal">{guide.hanja}</p>
      <h2 id={`guide-${guide.id}`} className="mt-1 font-myeongjo text-[20px] font-extrabold">
        {guide.title}
      </h2>
      {guide.lead && <p className="mt-2 text-[14.5px] leading-relaxed text-ink-soft">{guide.lead}</p>}
      <div className="mt-4 flex flex-col gap-5">
        {guide.items.map((it) => (
          <div key={it.q}>
            <h3 className="font-myeongjo text-[16px] font-extrabold">{it.q}</h3>
            {it.a.map((t, i) => (
              <p key={i} className="mt-1.5 text-[14.5px] leading-relaxed">
                {t}
              </p>
            ))}
          </div>
        ))}
      </div>
    </section>
  );
}
