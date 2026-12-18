import type { Metadata } from "next";
import Link from "next/link";
import { askShown } from "@/lib/members";

export const metadata: Metadata = {
  title: "새 소식",
  description: "훈도사주에 새로 생긴 것과 바뀐 것을 날짜별로 알려 드려요.",
};

// What changed on the site, newest first.
// `tag`: what kind of news, beside the date. `go`: where to try it, under the items (대표님 12/03: 가독성).
const NEWS: { date: string; title: string; items: string[]; ask?: boolean; tag: string; go: { href: string; label: string } }[] = [
  {
    date: "2026년 12월 12일",
    tag: "새 무료",
    go: { href: "/byeoseul", label: "벼슬길 걸어 보기" },
    title: "새 무료 놀이, 내 사주 벼슬길",
    items: [
      "조선에 태어났다면 벼슬길에서 어디까지 올랐을까요. 과거장부터 마지막 물음까지 갈림길 아홉 번, 문은 매번 넷이에요.",
      "같은 문을 골라도 사주에 따라 잘 풀리기도, 역풍을 맞기도 해요. 종9품 참봉부터 정1품 영의정까지 진짜 조선 관직으로 올라가요.",
      "끝까지 가면 그대 사주와 어긋난 선택이 무엇이었는지, 그대 사주로 오를 수 있던 자리가 어디인지 알려 드려요.",
      "결과는 교지 이미지로 저장하거나 친구에게 보낼 수 있어요.",
    ],
  },
  {
    date: "2026년 12월 2일",
    tag: "새 무료",
    go: { href: "/star", label: "나와 같은 일주 유명인 찾기" },
    title: "새 무료 놀이, 나와 같은 일주 유명인",
    items: [
      "생일만 넣으면 아이돌, 배우, 가수, 방송인, 유튜버, 운동선수, 그리고 세종과 이순신 같은 역사 인물 가운데 나와 태어난 날 기둥이 같은 사람을 찾아 드려요.",
      "여섯 글자 가운데 넷 이상이 같은 사주 쌍둥이와, 사주로 보면 나와 잘 통하는 유명인 TOP 10도 보여 드려요.",
      "좋아하는 유명인 이름을 넣으면 나와 얼마나 잘 맞는지, 실제 사람 20만 쌍 가운데 상위 몇 %인지 알려 드려요.",
      "유명인의 생일은 위키데이터와 위키백과의 공개 자료예요. 목록에서 빼 달라는 요청은 문의하기로 주시면 바로 내려요.",
    ],
  },
  {
    ask: true,
    date: "2026년 10월 12일",
    tag: "새 기능",
    go: { href: "/ask", label: "정 훈도에게 묻기" },
    title: "정 훈도에게 묻기, 정식으로 열었어요",
    items: [
      "그대 사주를 펼쳐 놓고 고민 하나를 물으면, 정 훈도가 그 사주로 답서를 써 드려요. 지난 상담은 기억해 두었다가 이어 가요.",
      "답서는 결론부터, 왜 지금인지, 그대라는 사람, 다가올 때, 오늘 한 가지 순서로 써 드려요. 이미지로 저장할 수도 있어요.",
      "카카오로 로그인하면 첫 질문 1개를 드려요. 질문은 1개 990원, 3개 2,700원, 5개 3,900원이에요.",
      "카카오로 로그인하면 이 브라우저에서 산 보고서도 계정에 담겨, 다른 기기에서도 열려요. 카카오에서 받는 것은 회원 번호와 닉네임뿐이에요.",
    ],
  },
  {
    date: "2026년 10월 13일",
    tag: "바뀐 점",
    go: { href: "/reports/gukjeong?new=1", label: "내 사주 무료로 보기" },
    title: "무료 사주가 새로워졌어요",
    items: [
      "사주표 아래 만세력 줄(십성, 지장간, 12운성, 신살)을 더했어요. 여덟 글자를 더 자세히 볼 수 있어요.",
      "2027년 정미년이 내 사주와 어떻게 만나는지, 열두 달 흐름까지 무료로 보여 드려요.",
      "인생 흐름 막대에 10년마다 바뀌는 글자 관계를 표시했어요.",
      "판정은 그대로 무료로 보고, 이유와 시기는 평생 사주에서 13장에 걸쳐 자세히 풀어 드려요.",
    ],
  },
];

export default async function NewsPage() {
  const ask = await askShown();
  return (
    <>
      <section className="mt-6 text-center">
        <p className="font-myeongjo text-xs font-extrabold tracking-[0.4em] text-seal">新 消 息</p>
        <h1 className="mt-1 font-myeongjo text-2xl font-extrabold">새 소식</h1>
        <p className="mt-1 text-sm text-ink-soft">훈도사주에 새로 생긴 것과 바뀐 것</p>
      </section>
      {NEWS.filter((n) => !n.ask || ask).map((n) => (
        <article key={n.date} className="doc-paper mt-4 px-5 py-5">
          <p className="flex items-center gap-2 text-[12px] font-bold text-seal">
            <span className="rounded bg-seal/10 px-1.5 py-0.5 text-[11px]">{n.tag}</span>
            {n.date}
          </p>
          <h2 className="mt-1 font-myeongjo text-lg font-extrabold">{n.title}</h2>
          <ul className="mt-3 flex flex-col gap-2 text-[14px] leading-relaxed">
            {n.items.map((t) => (
              <li key={t} className="flex gap-2">
                <span aria-hidden className="mt-[0.6em] size-1 shrink-0 rounded-full bg-seal" />
                <span>{t}</span>
              </li>
            ))}
          </ul>
          <Link href={n.go.href} className="mt-3 block text-right text-[13px] font-bold text-seal">
            {n.go.label} →
          </Link>
        </article>
      ))}
      {ask && (
        <Link href="/ask" className="mt-5 block rounded-full bg-[#FEE500] py-3 text-center font-bold text-[#191919]">
          정 훈도에게 첫 질문 받기
        </Link>
      )}
      <Link href="/reports/gukjeong?new=1" className="mt-2 block rounded-full bg-seal py-3 text-center font-bold text-hanji">
        새로워진 내 사주 무료로 보기
      </Link>
    </>
  );
}
