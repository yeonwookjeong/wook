import type { Metadata } from "next";
import { redirect } from "next/navigation";
import DeokdamMaker from "@/components/DeokdamMaker";
import { deokdamOpen, wishNo } from "@/lib/deokdam";
import { readMe } from "@/lib/me";
import { openSender } from "@/lib/shareToken";

export const dynamic = "force-dynamic";

export async function generateMetadata({ searchParams }: PageProps<"/deokdam">): Promise<Metadata> {
  const from = openSender((await searchParams).f);
  return {
    title: from ? `${from}님이 새해 복주머니를 보냈사옵니다` : "새해 덕담 카드, 이름과 띠만 넣으면 정 훈도가 써 드려요",
    description: "이름과 띠만 고르면 새해 덕담 카드가 나와요. 생일을 넣으면 내 일주에 맞춘 덕담으로 바꿔 드려요. 무료이고 로그인도 없어요.",
    alternates: { canonical: "/deokdam" },
    ...(from && { robots: { index: false } }),
  };
}

// 새해 덕담 카드 (lib/deokdam.ts), free and without an account, until 31 January. A friend's link (?f=) opens on
// making one's own card.
export default async function DeokdamPage({ searchParams }: PageProps<"/deokdam">) {
  if (!deokdamOpen()) redirect("/");
  const { f, w } = await searchParams;
  const from = openSender(f);
  const me = await readMe();
  return (
    <>
      <header className="pt-6 text-center">
        <p className="font-myeongjo text-[12px] font-extrabold tracking-[0.4em] text-seal">新 年 德 談</p>
        <h1 className="mt-1 font-myeongjo text-[26px] leading-snug font-extrabold break-keep">{from ? `${from}님이 복주머니를 보냈사옵니다` : "새해 덕담 카드"}</h1>
        <p className="mt-2 text-[14px] leading-relaxed break-keep text-ink-soft">
          {from ? "열어 보니 새해 덕담 한 장이 들어 있사옵니다" : "이름과 띠만 고르시면 정 훈도가 새해 덕담을 써 드리옵니다"}
        </p>
      </header>
      <DeokdamMaker saved={me?.person.name ?? null} sender={from} wish={wishNo(w)} />
    </>
  );
}
