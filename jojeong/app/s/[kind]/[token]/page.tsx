import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import AdSlot from "@/components/AdSlot";
import ChartIntro from "@/components/ChartIntro";
import FreeReading from "@/components/FreeReading";
import Hundo from "@/components/Hundo";
import MeForm from "@/components/MeForm";
import HopaePair, { sideOf } from "@/components/HopaePair";
import SinbunReport from "@/components/SinbunReport";
import SinsalShared from "@/components/SinsalShared";
import RoyalDoc from "@/components/RoyalDoc";
import { freeReadingOf } from "@/lib/freeReading";
import { josa } from "@/lib/josa";
import { readMe } from "@/lib/me";
import { profileOf, samePerson } from "@/lib/pairToken";
import { distinctOf } from "@/lib/rarity";
import { iljuFacts } from "@/lib/cards";
import { ReadingCard, SinbunCard } from "@/components/ResultCards";
import { isShareKind, openCard, openPerson, type ReadingSummary, type SinbunSummary } from "@/lib/shareToken";
import { track } from "@/lib/stats";
import { yearReading } from "@/lib/yearly";
import { TAG_OF_RANK, yearGanji } from "@/lib/hopae";
import { boxOf, friendKeyOf } from "@/lib/hopaeBox";
import { sinbunStory } from "@/lib/sinbun";
import { hangHopae } from "@/lib/store";

// What a friend opens from "친구에게 보내기". Two kinds of link, both signed (lib/shareToken.ts), nothing stored:
//   the whole free result as the sender saw it, with the form for their own at the top and the foot; or
//   the sender's summary card only (no chart), with the form below it.
// Either leads to the same free page.
const NEXT = { reading: "/reports/gukjeong", sinbun: "/reports/sinbun", sinsal: "/sinsal" } as const;

async function load(params: PageProps<"/s/[kind]/[token]">["params"]) {
  const { kind, token } = await params;
  if (!isShareKind(kind)) return null;
  const person = openPerson(kind, token);
  if (person) return { kind, token, person, card: null };
  const card = openCard(kind, token);
  return card ? { kind, token, person: null, card } : null;
}

export async function generateMetadata({ params }: PageProps<"/s/[kind]/[token]">): Promise<Metadata> {
  const got = await load(params);
  if (!got) return {};
  const { kind } = got;
  const who = got.person ? got.person.name : got.card!.n;
  const title = kind === "reading" ? `${who}님의 사주 풀이` : kind === "sinsal" ? `${who}님이 보낸 신살 유형 테스트` : `${josa(who, "이/가")} 조선에 태어났다면`;
  const description =
    kind === "reading"
      ? "그대의 사주는 어떠하옵니까? 생년월일만 넣으면 무료로 바로 보여 드려요."
      : kind === "sinsal"
        ? "나는 무슨 살을 타고났을까. 생일만 넣으면 내 살 카드가 바로 펼쳐져요."
        : "그대는 조선에서 무엇이었을까요? 생년월일만 넣으면 무료로 바로 감정해 드려요.";
  return { title, description, robots: { index: false }, openGraph: { title, description } };
}

export default async function SharedPage({ params }: PageProps<"/s/[kind]/[token]">) {
  const got = await load(params);
  if (!got) notFound();
  const { kind, token, person, card } = got;
  const me = await readMe();
  // A friend's link opened: how many arrive this way (the owner's table).
  await track(`sl:${kind}`).catch(() => {});
  if (kind === "sinsal") {
    if (!person) notFound();
    return (
      <>
        <SinsalShared sender={person} me={me?.person ?? null} token={token} />
        <AdSlot />
      </>
    );
  }

  const name = person ? person.name : (card as { n: string }).n;
  const profile = person ? profileOf(person) : null;
  const pillars = person?.pillars;
  const reading = person && pillars && kind === "reading" ? yearReading(pillars, profile) : null;
  const distinct = reading && pillars ? distinctOf(pillars, person!.gender) : null;
  const free = reading && pillars ? freeReadingOf(pillars, profile) : null;

  // 신분 감정: once the friend's own chart is on this device, the two 호패 side by side at the top.
  const sinbunCard = kind === "sinbun" && card ? (card as SinbunSummary) : null;
  const them = kind === "sinbun" ? (person ? sideOf(name, person.pillars, person.gender) : sinbunCard ? sideOf(sinbunCard.n, null, null, { rank: sinbunCard.r, job: sinbunCard.j, line: sinbunCard.l, tag: sinbunCard.t }) : null) : null;
  const meSide = kind === "sinbun" && me && !(person && samePerson(person, me.person)) && !(sinbunCard && sinbunCard.n === me.person.name) ? sideOf(me.person.name, me.person.pillars, me.person.gender) : null;
  // The friend's tag goes into the sender's 호패함 (lib/hopaeBox.ts): a name, a job and a tag, never the chart.
  if (them && meSide && me) {
    const owner = sinbunCard
      ? { n: sinbunCard.n, r: sinbunCard.r, j: sinbunCard.j, l: sinbunCard.l, t: sinbunCard.t }
      : (() => {
          const s = sinbunStory(person!.pillars, person!.gender);
          return { n: person!.name.slice(0, 12), r: s.rank, j: s.job, l: s.line, t: s.tag };
        })();
    await hangHopae(boxOf(owner), { k: friendKeyOf(me.token), n: me.person.name.slice(0, 12), j: meSide.life.job, t: meSide.tag.kind }).catch(() => {});
  }
  // Back here after the form, so the pair shows.
  const next = kind === "sinbun" ? `/s/sinbun/${token}` : NEXT[kind];

  // The friend's own: the form, or (a chart already kept on this device) straight to their result.
  const mine = (
    <section id="mine" className="doc-paper mt-6 scroll-mt-4 px-5 pt-6 pb-6">
      <h2 className="text-center font-myeongjo text-lg font-extrabold">{kind === "sinbun" ? "나는 조선에서 뭐였을까?" : "내 사주도 받아 보기"}</h2>
      {me ? (
        <>
          <p className="mt-2 text-center text-[13px] leading-relaxed text-ink-soft">{me.person.name}님의 사주가 이 기기에 저장돼 있어요.</p>
          <Link href={NEXT[kind]} className="mt-4 block rounded-2xl bg-seal py-4 text-center font-myeongjo text-lg font-extrabold text-hanji shadow-[0_6px_0_#7d1a14]">
            내 결과 바로 보기
          </Link>
        </>
      ) : (
        <>
          <p className="mt-2 rounded-xl bg-gold/10 px-3 py-2 text-center text-[13px] leading-relaxed">
            생년월일만 넣으면 <b>무료</b>로 바로 보여 드려요
          </p>
          <div className="mt-4">
            <MeForm next={next} noGender={kind === "sinbun"} submit={kind === "sinbun" ? "내 호패 보고 나란히 놓기" : "내 결과 보기"} />
          </div>
        </>
      )}
    </section>
  );

  return (
    <>
      <section className="mt-6 text-center">
        <p className="font-myeongjo text-sm font-extrabold tracking-[0.4em] text-seal">傳 達</p>
        <h1 className="mt-2 font-myeongjo text-2xl font-extrabold">{josa(name, "이/가")} 보내왔어요</h1>
        <p className="mt-1 text-xs text-ink-soft">{kind === "sinbun" ? "조선에 태어났다면 무엇이었을까" : "무료 사주 풀이"}</p>
        {!(them && meSide) && (
          <a href="#mine" className="mt-3 inline-block rounded-full border-2 border-seal bg-white/70 px-5 py-2 font-myeongjo text-sm font-extrabold text-seal">
            나도 내 결과 보기 ↓
          </a>
        )}
      </section>

      {them && meSide && (
        <div className="mt-5">
          <HopaePair me={meSide} them={them} />
        </div>
      )}

      {card && (
        <section className="mt-5">
          <style>{`@font-face{font-family:"GanzhiBrush";src:url(/fonts/ganzhi-syuku.woff2) format("woff2");font-display:block}`}</style>
          {kind === "sinbun" ? (
            (() => {
              const d = card as SinbunSummary;
              return <SinbunCard who={`${josa(d.n, "이/가")} 조선에 태어났다면`} rank={d.r} job={d.j} line={d.l} rise={d.w} yong={d.y} tag={{ kind: d.t ?? TAG_OF_RANK[d.r], job: d.j, born: "", issued: yearGanji() }} />;
            })()
          ) : (
            (() => {
              const d = card as ReadingSummary;
              const f = iljuFacts(d.s, d.b);
              return (
                <ReadingCard
                  who={`${d.n}님의 사주`}
                  ilju={{ hanja: f.hanja, name: f.name.replace("일주", "") }}
                  image={f.image ?? null}
                  powers={d.p.map(([group, n, pct]) => ({ group: group as never, name: n, pct, rank: null }))}
                  kinds={d.k.map(([label, type]) => ({ label, type }))}
                  same={d.r || null}
                />
              );
            })()
          )}
        </section>
      )}

      {person && kind === "sinbun" && pillars ? (
        <SinbunReport pillars={pillars} gender={person.gender} heading={`${josa(name, "이/가")} 조선에 태어났다면`} query="" />
      ) : reading ? (
        // The chart and its free reading, as on the sender's own free screen: no year section, which would be the
        // 2026 text called "올해" (2027-01).
        <>
          <RoyalDoc className="mt-3" paperClassName="px-5">
            <p className="text-center font-myeongjo text-sm font-extrabold tracking-[0.4em] text-seal">命 盤</p>
            <h1 className="mt-2 text-center font-myeongjo text-2xl font-extrabold">{name}님의 사주</h1>
          </RoyalDoc>
          {distinct && <ChartIntro name={name} d={distinct} slots={reading.chart.slots} chips={!free} />}
          {free && <FreeReading name={name} r={free} query="" addGender="#mine" />}
        </>
      ) : null}

      <section className="mt-6">
        <Hundo>{kind === "sinbun" ? "그대는 조선에서 무엇이었사옵니까? 소신이 감정해 드리겠사옵니다." : "그대의 사주는 어떠하옵니까? 소신이 풀어 드리겠사옵니다."}</Hundo>
      </section>

      {mine}
      <AdSlot />
    </>
  );
}
