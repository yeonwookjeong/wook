import type { Metadata } from "next";
import Link from "next/link";
import { ownedOrders } from "@/lib/pay";
import { productById, SETS } from "@/lib/products";
import { askShown, currentMember, membersEnabled, VIA_LABEL, viaEnabled, type Via } from "@/lib/members";

export const metadata: Metadata = { title: "내 보고서", robots: { index: false } };

// Reports bought in this browser. Each keeps its own permanent link (/r/…) for other devices.
export default async function MyReportsPage({ searchParams }: { searchParams: Promise<{ missing?: string }> }) {
  const missing = (await searchParams).missing === "1";
  const orders = await ownedOrders();
  // Not signed in (with 청심당 open, or in 시안 모드): these live in this browser only until a sign-in keeps them.
  const nudge = orders.length > 0 && membersEnabled() && (await askShown()) && !(await currentMember().catch(() => null));
  return (
    <>
      <section className="mt-6 text-center">
        <p className="font-myeongjo text-sm font-extrabold tracking-[0.4em] text-seal">書 庫</p>
        <h1 className="mt-2 font-myeongjo text-3xl font-extrabold">내 보고서</h1>
        <p className="mt-2 text-sm text-ink-soft">이 브라우저에서 결제한 보고서예요</p>
      </section>
      {/* Came from a /r/… link that leads to no paid order (app/r/[id]/route.ts). */}
      {missing && (
        <p role="alert" className="mt-4 rounded-xl bg-seal/10 px-4 py-3 text-center text-[13px] leading-relaxed text-seal">
          누르신 보고서 링크를 찾지 못했어요. 주소가 끝까지 복사됐는지 확인해 주세요.
          <br />
          그래도 안 열리면 <Link href="/contact" className="font-bold underline">문의하기</Link>로 결제일을 알려 주시면 바로 찾아 드려요.
        </p>
      )}
      {nudge && (
        <section className="mt-5 rounded-2xl border border-[#d4af5f]/50 bg-[#fbf6ea] px-4 py-4 text-center">
          <p className="font-myeongjo text-[16px] font-extrabold">이 브라우저에만 저장된 보고서예요</p>
          <p className="mt-1 text-[13px] leading-relaxed text-ink-soft">
            브라우저 기록을 지우거나 기기를 바꾸면 못 열 수 있어요. 로그인해 두면 계정에 보관돼 어느 기기에서든 열려요.
          </p>
          <Link href="/login?next=/my" className="mt-3 block rounded-2xl bg-ink py-3 font-bold text-hanji">
            로그인하고 계정에 보관하기
            <span className="block text-[11px] font-normal opacity-70">
              {(Object.keys(VIA_LABEL) as Via[])
                .filter(viaEnabled)
                .map((v) => VIA_LABEL[v])
                .join(", ")}
            </span>
          </Link>
        </section>
      )}
      {orders.length === 0 ? (
        <div className="doc-paper mt-6 px-5 py-8 text-center text-sm leading-relaxed">
          <p>아직 결제한 보고서가 없어요.</p>
          <p className="mt-1 text-xs text-ink-soft">
            다른 기기에서 결제했다면 보고서 화면의 링크로 열 수 있어요. 링크를 잃어버렸다면{" "}
            <Link href="/contact" className="underline">
              문의하기
            </Link>
            로 알려 주세요.
          </p>
          <Link href="/" className="mt-5 block bg-seal py-3 font-myeongjo font-extrabold text-hanji">
            보고서 둘러보기
          </Link>
        </div>
      ) : (
        <ul className="mt-6 flex flex-col gap-3">
          {orders.map((o) => {
            const p = productById(o.product);
            return (
              <li key={o.id}>
                <Link href={`/r/${o.id}`} className="doc-paper flex items-center gap-4 px-5 py-4">
                  <span className="flex size-12 shrink-0 items-center justify-center border-2 border-seal/60 font-myeongjo text-sm font-extrabold text-seal">
                    {p?.hanja}
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block font-myeongjo text-lg font-extrabold">{o.set ? SETS[o.set].title : p?.title}</span>
                    <span className="block text-[13px] text-ink-soft">
                      {o.who}, {new Date(o.paidAt ?? o.createdAt).toLocaleDateString("ko-KR", { timeZone: "Asia/Seoul" })}
                    </span>
                  </span>
                  <span className="text-seal">→</span>
                </Link>
                {/* A set: every report in it gets its own button, since the card's link opens only the first. */}
                {o.bundle && o.bundle.length > 1 && (
                  <div className="mt-1.5 grid grid-cols-2 gap-1.5">
                    {o.bundle.map((id) => (
                      <Link key={id} href={`/reports/${id}?order=${o.id}`} className="rounded-xl border border-seal/40 bg-white/70 px-3 py-2.5 text-center text-[13px] font-bold text-seal">
                        {productById(id)?.title ?? id} →
                      </Link>
                    ))}
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </>
  );
}
