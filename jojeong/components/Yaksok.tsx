"use client";

import { useEffect, useMemo, useState } from "react";
import type { Person } from "@/lib/pairToken";
import { byCode, guaOf, label, MAP, meetDays, meetPlaces, needOf, scoreAll, SIDOS, whyOf, type Region, type Scored } from "@/lib/place";
import { CARD, H3, HOME_KEY, HomePick, QUIET, Rows, SELECT } from "./Myeongdang";
import { ShareLinkButton } from "./ShareButtons";

// 약속 명당 on its own page: the reader's 시군구 (the same one 내 사주 명당 keeps in this browser) and the friends'
// (kept only on this screen), the fairest places for everyone, the best for the reader's chart among them, and the
// days of the next two weeks good for meeting people.
export default function Yaksok({ person }: { person: Person }) {
  const [home, setHome] = useState<Region | null | undefined>(undefined);
  useEffect(() => {
    let code: string | null = null;
    try {
      code = localStorage.getItem(HOME_KEY);
    } catch {}
    // eslint-disable-next-line react-hooks/set-state-in-effect -- read once from this browser's storage
    setHome(byCode(code ?? "") ?? null);
  }, []);
  const pick = (r: Region) => {
    try {
      localStorage.setItem(HOME_KEY, r.code);
    } catch {}
    setHome(r);
  };
  if (home === undefined) return <div className="min-h-[40vh]" />;
  if (home === null) return <HomePick name={person.name} onPick={pick} />;
  return <Meet me={person} home={home} onMove={() => setHome(null)} />;
}

// 약속 명당: friends' 시군구 (kept only on this screen), the fairest places for everyone, best for my chart among them,
// and the days of the next two weeks good for meeting.
function Meet({ me, home, onMove }: { me: Person; home: Region; onMove: () => void }) {
  const need = useMemo(() => needOf(me.pillars), [me]);
  const gua = useMemo(() => guaOf(me), [me]);
  const all = useMemo<Scored[]>(() => (need ? scoreAll(home, need, gua) : []), [home, need, gua]);
  const [picked, setPicked] = useState<Scored | null>(null);
  const onPick = (r: Scored) => setPicked(picked?.code === r.code ? null : r);
  const [friends, setFriends] = useState<Region[]>([]);
  const [sido, setSido] = useState(home.sido);
  const people = useMemo(() => [home, ...friends], [home, friends]);
  const places = useMemo(() => meetPlaces(all, people), [all, people]);
  const days = useMemo(() => meetDays(me), [me]);
  const add = (code: string) => {
    const r = byCode(code);
    if (r && friends.length < 5) setFriends([...friends, r]);
  };
  const text = `우리 약속 장소 후보예요. 다들 오기 공평한 곳으로 골랐어요.\n${places.map((x, i) => `${i + 1}. ${label(x.r)}`).join("\n")}\n날짜는 ${days.map((d) => `${d.date}(${d.weekday})`).join(", ")} 중에 어때요?`;
  return (
    <section className={CARD}>
      <h3 className={H3}>모두 오기 공평하고, {me.name}님에게 좋은 약속 장소</h3>
      <p className={QUIET}>같이 만날 사람이 사는 곳을 골라 주세요(5명까지). 고른 곳은 저장하지 않아요.</p>
      <div className="mt-3 flex flex-wrap gap-1.5">
        <button type="button" className="rounded-full bg-hanji-deep px-3 py-1.5 text-sm" onClick={onMove} aria-label="내 사는 곳 바꾸기">
          나: {home.name} ✎
        </button>
        {friends.map((f, i) => (
          <button key={f.code + i} type="button" className="rounded-full border border-ink/20 bg-white px-3 py-1.5 text-sm" onClick={() => setFriends(friends.filter((_, j) => j !== i))} aria-label={`${label(f)} 빼기`}>
            {label(f)} ✕
          </button>
        ))}
      </div>
      {friends.length < 5 && (
        <div className="mt-3 grid grid-cols-2 gap-2">
          <select aria-label="친구 시도" className={SELECT} value={sido} onChange={(e) => setSido(e.target.value)}>
            {SIDOS.map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <select aria-label="친구 시군구" className={SELECT} value="" onChange={(e) => add(e.target.value)}>
            <option value="">친구 사는 곳 더하기</option>
            {MAP.regions
              .filter((r) => r.sido === sido)
              .map((r) => (
                <option key={r.code} value={r.code}>
                  {r.name}
                </option>
              ))}
          </select>
        </div>
      )}
      {places.length > 0 && (
        <>
          <Rows list={places.map((x) => x.r)} onPick={onPick} right={(r) => <span className="text-xs font-normal text-ink-soft">가장 먼 사람 {Math.round(places.find((x) => x.r.code === r.code)!.far)}km</span>} />
          {picked && need && (
            <div className="mt-1 rounded-xl bg-hanji-deep/40 px-4 py-3 text-[14px] leading-relaxed">
              <b>{label(picked)}</b>
              {whyOf(picked, need).map((l) => (
                <p key={l}>{l}</p>
              ))}
            </div>
          )}
          <p className={QUIET}>거리는 사는 곳 가운데끼리 잰 직선거리예요. 그중 {me.name}님 기운을 채우는 곳을 앞에 뒀어요.</p>
          <p className="mt-4 text-xs font-extrabold text-gold">만나기 좋은 날 (2주 안)</p>
          {days.map((d) => (
            <p key={d.date} className="mt-1.5 text-[14px] leading-relaxed">
              <b>
                {d.date} ({d.weekday})
              </b>{" "}
              {d.weekend && <span className="rounded-md bg-seal/10 px-1.5 py-0.5 text-xs text-seal">주말</span>} <span className="text-ink-soft">{d.why}</span>
            </p>
          ))}
          <div className="mt-4">
            <ShareLinkButton path="/myeongdang" text={text} label="약속 후보 보내기" event="share_result" />
          </div>
        </>
      )}
    </section>
  );
}
