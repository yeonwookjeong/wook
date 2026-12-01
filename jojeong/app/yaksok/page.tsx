import type { Metadata } from "next";
import AdSlot from "@/components/AdSlot";
import FreeSeen from "@/components/FreeSeen";
import MeForm from "@/components/MeForm";
import NextStep from "@/components/NextStep";
import Yaksok from "@/components/Yaksok";
import { readMe } from "@/lib/me";
import { STEPS } from "@/lib/nextStep";

export const metadata: Metadata = {
  title: "약속 명당, 친구들과 어디서 만날까",
  description: "친구들이 사는 곳을 고르면 모두 오기 공평한 약속 장소와, 내 사주에 맞는 곳, 2주 안에 만나기 좋은 날까지 무료로 골라 드려요.",
};

// Free, rule-based (lib/place.ts meetPlaces and meetDays): split from 내 사주 명당 so each page answers one question.
export default async function YaksokPage() {
  const me = await readMe();
  return (
    <>
      <section className="mt-6 text-center">
        <p className="font-myeongjo text-sm font-extrabold tracking-[0.4em] text-seal">約 束</p>
        <h1 className="mt-2 font-myeongjo text-3xl font-extrabold">약속 명당</h1>
        <p className="mt-2 text-[15px] leading-relaxed">친구들과 어디서, 언제 만나면 좋을까</p>
        <p className="mt-1 text-xs text-ink-soft">무료, 생년월일과 친구들 사는 곳은 저장하지 않아요</p>
      </section>
      {me ? (
        <>
          <FreeSeen k="yaksok" />
          <Yaksok person={me.person} />
        </>
      ) : (
        <>
          <section className="card mt-4 px-5 py-5 text-[14px] leading-relaxed">
            <p>만날 사람들이 사는 곳을 고르면, 모두에게 가장 공평한 거리의 동네를 찾아요.</p>
            <p className="mt-2">그중 내 사주에 맞는 곳을 앞에 두고, 2주 안에 사람 만나기 좋은 날도 골라 드려요.</p>
          </section>
          <section className="card mt-4 px-5 pt-5 pb-6">
            <MeForm next="/yaksok" submit="약속 명당 찾기" />
          </section>
        </>
      )}
      <NextStep from="yaksok" steps={STEPS.yaksok()} />
      <AdSlot />
    </>
  );
}
