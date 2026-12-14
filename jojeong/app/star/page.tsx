import type { Metadata } from "next";
import FreeSeen from "@/components/FreeSeen";
import MeForm from "@/components/MeForm";
import LifeOffer from "@/components/LifeOffer";
import StarBoard from "@/components/StarBoard";
import { starBoard } from "@/lib/celebs";
import { homeReviews } from "@/lib/feedback";
import { readMe } from "@/lib/me";
import { pricingNow } from "@/lib/pricing";
import { basePrice, priceFor } from "@/lib/products";
import { BRANCHES, STEMS, STEMS_KO, BRANCHES_KO } from "@/lib/saju";
import PageGuide from "@/components/PageGuide";
import { STAR_GUIDE } from "@/lib/pageGuides";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "나와 같은 일주 유명인, 아이돌 배우 운동선수 역사 인물 가운데 나와 같은 날 기둥",
  description: "생일만 넣으면 나와 같은 일주로 태어난 아이돌, 배우, 가수, 방송인, 유튜버, 운동선수, 그리고 세종과 이순신 같은 역사 인물까지 찾아 드려요. 좋아하는 유명인 이름을 넣으면 나와 얼마나 잘 맞는지, 상위 몇 %인지도 보여 드려요.",
  alternates: { canonical: "/star" },
};

export default async function StarPage() {
  const me = await readMe();
  const p = me?.person.pillars;
  const pr = await pricingNow();
  return (
    <>
      <header className="pt-6 text-center">
        <p className="font-myeongjo text-[12px] font-extrabold tracking-[0.4em] text-seal">同 日 柱</p>
        <h1 className="mt-1 font-myeongjo text-3xl font-extrabold">나와 같은 일주 유명인</h1>
        <p className="mt-2 text-[14px] leading-relaxed text-ink-soft">
          아이돌, 배우, 가수, 방송인, 유튜버, 운동선수, 역사 인물의 사주 가운데
          <br />
          그대와 같은 날 기둥으로 태어난 이를 찾아 드리옵니다
        </p>
      </header>
      {p && p.yearStem !== undefined && p.monthStem !== undefined && p.monthBranch !== undefined ? (
        <>
          <FreeSeen k="star" />
          <StarBoard
            board={starBoard(p)}
            me={me?.person.name ?? ""}
            ilju={`${STEMS_KO[p.dayStem]}${BRANCHES_KO[p.dayBranch]}`}
            letters={[
              { label: "해", ch: STEMS[p.yearStem] },
              { label: "해", ch: BRANCHES[p.yearBranch] },
              { label: "달", ch: STEMS[p.monthStem] },
              { label: "달", ch: BRANCHES[p.monthBranch] },
              { label: "날", ch: STEMS[p.dayStem] },
              { label: "날", ch: BRANCHES[p.dayBranch] },
            ]}
          />
          {/* The paid step (대표님 12/02: 궁합으로 가고 싶게): the 궁합 report as the site's pay card, price and buyers' words. */}
          <LifeOffer
            href="/reports/gunghap"
            price={priceFor("gunghap", pr)}
            regular={basePrice("gunghap", pr)}
            reviews={await homeReviews().catch(() => [])}
            product="궁합"
            hanja="宮 合"
            head="유명인 말고, 내 사람과는 어떠하올지"
            line="두 사람의 생일을 나란히 놓고 왜 끌리고 어디서 부딪히는지 아홉 장에 걸쳐 풀어 드리옵니다"
            cta="내 사람과 궁합 보기"
            from="star"
          />
          {/* A friend's birthday, or one typed wrong (대표님 12/02 전체 검수). */}
          <details className="card mt-4 px-5 py-4">
            <summary className="cursor-pointer text-center text-[14px] font-bold text-seal">다른 생일로 보기</summary>
            <div className="mt-4">
              <MeForm next="/star" noGender submit="이 생일로 유명인 찾아보기" />
            </div>
          </details>
        </>
      ) : (
        <section className="doc-paper mt-6 px-5 py-5">
          <p className="mb-4 text-center text-[14px] text-ink-soft">생일을 넣으면 나와 같은 일주 유명인이 보이옵니다</p>
          <MeForm next="/star" noGender submit="유명인 찾아보기" />
        </section>
      )}
      <PageGuide guide={STAR_GUIDE} />
      <p className="mt-10 text-center text-[11.5px] leading-relaxed text-ink-soft/80">
        유명인의 생일은 위키데이터와 위키백과의 공개 자료이옵니다. 역사 인물은 실록과 위키백과에 남은 생일로, 음력 생일은 음력 그대로 셈하였사옵니다. 태어난 시가 알려지지 않아 여섯 글자로만 보았고, 재미로 보는 궁합이옵니다.
        <br />
        목록에서 빼 달라는 요청은 문의하기로 주시면 바로 내리옵니다.
      </p>
    </>
  );
}
