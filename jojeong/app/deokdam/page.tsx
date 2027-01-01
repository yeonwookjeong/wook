import type { Metadata } from "next";
import { redirect } from "next/navigation";
import DeokdamMaker from "@/components/DeokdamMaker";
import { deokdamOpen, wishNo } from "@/lib/deokdam";
import { readMe } from "@/lib/me";
import { openSender } from "@/lib/shareToken";
import { getLine } from "@/lib/store";

export const dynamic = "force-dynamic";

export async function generateMetadata({ searchParams }: PageProps<"/deokdam">): Promise<Metadata> {
  const from = openSender((await searchParams).f);
  return {
    title: from ? `${from}님이 보낸 복주머니` : "새해 덕담 카드, 이름과 띠만 넣으면 정 훈도가 써 드려요",
    description: from ? "눌러서 열어 보시옵소서" : "이름과 띠만 고르면 새해 덕담 카드가 나와요. 생일을 넣으면 내 일주에 맞춘 덕담으로 바꿔 드려요. 무료이고 로그인도 없어요.",
    alternates: { canonical: "/deokdam" },
    ...(from && { robots: { index: false } }),
  };
}

// 새해 덕담 카드 (lib/deokdam.ts), free and without an account, until 31 January. A friend's link (?f=) opens on
// the 복주머니 that friend sent, shut.
export default async function DeokdamPage({ searchParams }: PageProps<"/deokdam">) {
  if (!deokdamOpen()) redirect("/");
  const { f, w, m } = await searchParams;
  const from = openSender(f);
  const [me, line] = await Promise.all([readMe(), from && m ? getLine(m, from).catch(() => null) : null]);
  return <DeokdamMaker saved={me?.person.name ?? null} sender={from} wish={wishNo(w)} line={line} />;
}
