"use client";

import { useEffect, useMemo, useState } from "react";
import type { Pillars } from "@/lib/saju";
import { RANK_NAME, TRACK, rankLabel, type Office } from "@/lib/byeoseulRanks";
import { bestRoad, boardOf, doorsAt, EXAM, FIRST, nameAt, nextScene, officeAt, sceneOf, start, tierAt, walk, type Board, type Door, type Life, type Scene, type Step, type Tier } from "@/lib/byeoseulSim";
import POP from "@/lib/byeoseulPop.json";
import TrackLink from "./TrackLink";
import { wordsIn } from "@/lib/byeoseulWords";
import { drawCard } from "@/lib/byeoseulCard";
import { dutyOf } from "@/lib/byeoseulDuty";

// 벼슬길 (2026-11-17, 대표님 "선택극장처럼, 내 사주로 옛날 벼슬 시뮬레이션"): nine scenes, four doors each. Pick a door
// and its outcome lands at once, decided by the chart (the same door goes well for one chart and badly for
// another), the office moves up or down a ladder of real Joseon offices, and the doors not taken can be opened to
// see what they would have brought. The end names the office reached and how far every road would have gone.

const NUM = ["一", "二", "三", "四", "五", "六", "七", "八", "九"];
const DOOR_MARK = ["甲", "乙", "丙", "丁"];
const TIER_LABEL: Record<Tier, { word: string; cls: string }> = {
  0: { word: "잘 풀림", cls: "bg-[#1f6b4a] text-white" },
  1: { word: "그럭저럭", cls: "bg-ink/10 text-ink" },
  2: { word: "역풍", cls: "bg-seal text-white" },
};

// 관복 색: 7품 아래 초록, 3품에서 6품 파랑, 당상 이상 빨강.
const robe = (o: Office) => (o.dangsang || o.rank >= 14 ? "#b3261e" : o.rank >= 6 ? "#1d4e89" : "#2f6b3f");

// 품계 사다리 (대표님 12/10 "지금 부족하잖아"): eighteen bare ticks read as a progress bar, so the ranks are drawn as
// nine 품 columns (종 below 정 in each), labelled 9품 to 1품, with the column now held marked.
const lv = (o: Office) => o.rank * 2 + (o.dangsang ? 1 : 0);

function Ladder({ office, labels = false, dark = false }: { office: Office; labels?: boolean; dark?: boolean }) {
  const off = dark ? "rgb(244 236 219 / 0.15)" : "rgb(33 27 23 / 0.1)";
  const here = Math.floor(office.rank / 2);
  return (
    <div aria-label={office.rank >= 0 ? rankLabel(office) : "품계 없음"}>
      <div className="flex w-full gap-[3px]">
        {Array.from({ length: 9 }, (_, p) => (
          <span key={p} className="flex flex-1 gap-[1px]">
            {[0, 1].map((h) => {
              const r = p * 2 + h;
              return <span key={h} className="h-2 flex-1 rounded-[2px]" style={{ background: r <= office.rank ? robe(office) : off }} />;
            })}
          </span>
        ))}
      </div>
      {labels && (
        <div className="mt-1 flex w-full gap-[3px] text-center text-[9.5px] leading-none">
          {Array.from({ length: 9 }, (_, p) => (
            <span key={p} className={`flex-1 ${office.rank >= 0 && p === here ? "font-extrabold text-seal" : dark ? "text-hanji/50" : "text-ink-soft/70"}`}>
              {9 - p}품
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

function Hud({ b, l, at }: { b: Board; l: Life; at: number }) {
  const o = TRACK[l.track].ladder[l.index];
  const started = l.steps.length > 1;
  return (
    <div className="sticky top-0 z-10 -mx-4 border-b border-seal/15 bg-[#f3ebdd]/95 px-4 pt-2.5 pb-2.5 backdrop-blur">
      <div className="flex items-center justify-between gap-2">
        <div className="flex min-w-0 items-center gap-2">
          <span className="size-3 shrink-0 rounded-full" style={{ background: started ? robe(o) : "rgb(33 27 23 / 0.25)" }} />
          <p className="truncate font-myeongjo text-[14px] font-extrabold">{started ? `${rankLabel(o)} ${nameAt(b, l.track, l.index)}` : "아직 벼슬이 없는 선비"}</p>
        </div>
        <p className="shrink-0 font-myeongjo text-[12px] font-extrabold text-ink-soft">
          갈림길 <span className="text-seal">{Math.min(at, 9)}</span>/9
        </p>
      </div>
      <div className="mt-2">
        <Ladder office={started ? o : { rank: -1, name: "" }} labels />
      </div>
    </div>
  );
}

// The old words in what is on screen, each with a one-line meaning, small under the card.
function Words({ texts }: { texts: string[] }) {
  const ws = wordsIn(texts);
  if (!ws.length) return null;
  return (
    <div className="mt-4 rounded-xl bg-ink/[0.04] px-3.5 py-2.5 text-[11.5px] leading-relaxed text-ink-soft">
      <p className="mb-0.5 font-bold text-ink/70">낱말 풀이</p>
      {ws.map((w) => (
        <p key={w.k}>
          <b className="font-bold text-ink/80">{w.k}</b> {w.v}
        </p>
      ))}
    </div>
  );
}

function Art({ name }: { name: string }) {
  const cut = name === "gansin" || name === "exile" || name === "gate";
  return (
    <div className="relative h-40 overflow-hidden bg-[#0f2236]">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={`/king/${name}.webp`} alt="" className={`size-full ${cut ? "object-contain p-3" : "object-cover"}`} />
      <div className="absolute inset-x-0 bottom-0 h-10 bg-gradient-to-t from-[#fbf7ef] to-transparent" />
    </div>
  );
}

// This browser's memory of past games; a private window or blocked storage just starts over.
const stored = (k: string) => {
  try {
    return localStorage.getItem(k);
  } catch {
    return null;
  }
};
const store = (k: string, v: string) => {
  try {
    localStorage.setItem(k, v);
  } catch {}
};

const fill = (text: string, b: Board, l: Life) => text.replace("{office}", l.steps.length > 1 ? nameAt(b, l.track, l.index) : "선비");

// 을/를 and the like after a word: read on the last Hangul syllable.
const josa = (w: string, a: string, b: string) => {
  const h = [...w].reverse().find((c) => c >= "가" && c <= "힣");
  return w + (h && (h.charCodeAt(0) - 0xac00) % 28 ? a : b);
};

// "정관 없음, 정인이 받침" in plain words, for a road's line.
// 그대 사주와 어긋난 선택 (대표님 12/12): the game says nothing of the chart's limits while playing; the end tells
// which picks went against this chart, biggest first: the road (과거장, 첫 벼슬, a later move), then doors that met
// 역풍 where another door would have gone well or middling, then middling ones where one would have gone well.
type Miss = { at: number; title: string; text: string };
function missesOf(b: Board, l: Life, reached: boolean): Miss[] {
  const out: Miss[] = [];
  const steps = l.steps;
  // The road. 과거장: the 과 picked could not lead to this chart's road at all. 첫 벼슬: the road was on offer and
  // another was taken. A later move: the walk left (or never found) the road and ended elsewhere.
  const roadMiss: Miss[] = [];
  const exam = sceneOf(steps[0]?.scene ?? "")?.doors.find((d) => d.id === steps[0].door);
  const first = steps[1] ? sceneOf(steps[1].scene) : undefined;
  const offered = first && doorsAt(b, first).some((d) => d.to === b.own);
  if (exam && first && !offered) {
    // The gates whose first office has a door to this chart's road (문과 for most of its roads, 음서 for some more).
    const gates = EXAM.doors.filter((d) => FIRST[d.id]?.doors.some((x) => x.to === b.own)).map((d) => d.label.split(",")[0]);
    roadMiss.push({ at: 0, title: sceneOf(steps[0].scene)!.title, text: `${josa(exam.label.split(",")[0], "을", "를")} 골랐으나, 그대 사주에 맞는 ${TRACK[b.own].name} 길은 ${gates.join(", ")} 쪽에서 열리옵니다.${reached || l.track === b.own ? "" : " 그래서 그 길에 들어서지 못했사옵니다."}` });
  } else if (first && offered && steps[1].track !== b.own) {
    roadMiss.push({ at: 1, title: first.title, text: `${josa(TRACK[steps[1].track].name, "을", "를")} 골랐으나, 그대 사주엔 ${TRACK[b.own].name} 길이 맞았사옵니다.` });
  } else if (steps.length > 2 && l.track !== b.own && !l.fled) {
    let k = steps.length - 1;
    while (k > 2 && steps[k - 1].track === l.track) k--;
    roadMiss.push({ at: k, title: sceneOf(steps[k].scene)!.title, text: `${TRACK[l.track].name} 길로 옮겼으나, 그대 사주엔 ${TRACK[b.own].name} 길이 맞았사옵니다.` });
  }
  out.push(...roadMiss);
  const doors: (Miss & { w: number })[] = [];
  steps.forEach((s, i) => {
    if (i < 2) return;
    const sc = sceneOf(s.scene);
    if (!sc) return;
    const shown = doorsAt(b, sc);
    const tiers = shown.map((d) => tierAt(b, d));
    const bestT = Math.min(...tiers) as Tier;
    if (s.tier <= bestT) return;
    const better = shown[tiers.indexOf(bestT)];
    const mine = sc.doors.find((d) => d.id === s.door)!;
    const mark = (d: Door) => DOOR_MARK[shown.indexOf(d)];
    doors.push({
      at: i,
      w: (s.tier - bestT) * 10 - i,
      title: sc.title,
      text: `${mark(mine)}은 ${TIER_LABEL[s.tier].word}이었사옵니다. 그대 사주엔 ${mark(better)} 「${better.label}」 쪽이 ${bestT === 0 ? "잘 풀렸사옵니다" : "나았사옵니다"}.`,
    });
  });
  doors.sort((a, c) => c.w - a.w);
  // The biggest three, told in the order they happened.
  return [...out, ...doors].slice(0, 3).sort((a, c) => a.at - c.at);
}

function Misfits({ b, l }: { b: Board; l: Life }) {
  const top = officeAt(b, b.own, b.ceil[b.own]);
  const here = officeAt(b, l.track, l.index);
  // The chart's top is its own road's top: a higher rank on another road is not it (대표님 12/12 성향이 맞는 길).
  const reached = !l.fled && !l.dead && l.track === b.own && l.index >= b.ceil[b.own];
  const higherElse = !l.fled && !l.dead && !reached && lv(here) >= lv(top);
  const ms = missesOf(b, l, reached);
  return (
    <div className="mt-4 rounded-sm bg-[#fbf5e6] px-5 py-5 shadow-[0_6px_18px_rgb(33_27_23/0.1),inset_0_0_0_4px_#fbf5e6,inset_0_0_0_5px_rgb(179_38_30/0.45)]">
      <p className="font-myeongjo text-[17px] font-extrabold">그대 사주와 어긋난 선택</p>
      {ms.length ? (
        <ol className="mt-3 flex flex-col gap-1.5">
          {ms.map((m) => (
            <li key={m.at} className="rounded-lg bg-white/80 px-3 py-2">
              <p className="text-[11.5px] text-ink-soft">
                第{NUM[m.at]} {m.title}
              </p>
              <p className="text-[13.5px] leading-snug">{m.text}</p>
            </li>
          ))}
        </ol>
      ) : (
        <p className="mt-2 text-[13.5px] leading-relaxed">어긋난 선택이 없사옵니다. 그대 사주에 맞는 문만 골랐사옵니다.</p>
      )}
      <div className="mt-4 border-t border-seal/20 pt-3">
        <p className="text-[12.5px] text-ink-soft">그대 사주에 맞는 길의 꼭대기</p>
        <p className="mt-0.5 font-myeongjo text-[20px] leading-snug font-extrabold">
          <span className="text-seal">{rankLabel(top)}</span> {nameAt(b, b.own, b.ceil[b.own])}
        </p>
        {dutyOf(top.name) && <p className="mt-0.5 text-[12.5px] text-ink-soft">{dutyOf(top.name)}</p>}
        <p className="mt-2 text-[13.5px] leading-relaxed">
          {reached ? "그대 사주에 맞는 길의 꼭대기에 올랐사옵니다!" : higherElse ? "품계는 높았으나, 그대 사주에 맞는 길은 따로 있었사옵니다." : ms.length ? "어긋난 선택을 바꾸면 여기까지 오를 수 있사옵니다." : "다시 걸으면 여기까지 오를 수 있사옵니다."}
        </p>
      </div>
    </div>
  );
}

// 그대가 거친 자리 as a climb: one point per office held, higher for a higher rank, the start, the peak and the end
// named. Replaces the ▲▼ list, which read as noise (대표님 12/10).
function Road({ held, jo }: { held: Step[]; jo: string }) {
  if (held.length < 2) return null;
  const W = 300;
  const H = 160;
  const px = 18;
  const py = 26;
  const vals = held.map((s) => lv(s.to));
  const lo = Math.max(0, Math.min(...vals) - 2);
  const hi = Math.min(35, Math.max(...vals) + 2);
  const x = (i: number) => px + ((W - px * 2) * i) / (held.length - 1);
  const y = (v: number) => py + (H - py * 2) * (1 - (v - lo) / Math.max(1, hi - lo));
  const peak = vals.indexOf(Math.max(...vals));
  const nm = (o: Office) => o.name.replace("{조}", jo);
  const NUMS = "①②③④⑤⑥⑦⑧⑨";
  return (
    <div className="mt-5 rounded-sm bg-[#fbf5e6] px-4 pt-4 pb-3 shadow-[0_6px_18px_rgb(33_27_23/0.1),inset_0_0_0_4px_#fbf5e6,inset_0_0_0_5px_rgb(179_38_30/0.45)]">
      <p className="px-1 font-myeongjo text-[17px] font-extrabold">그대가 걸어온 벼슬길</p>
      <svg viewBox={`0 0 ${W} ${H}`} className="mt-2 w-full" role="img" aria-label={held.map((s) => `${rankLabel(s.to)} ${nm(s.to)}`).join(", ")}>
        {[0, 1, 2, 3].map((r) => (
          <line key={r} x1={px} x2={W - px} y1={py + ((H - py * 2) * r) / 3} y2={py + ((H - py * 2) * r) / 3} stroke="rgb(33 27 23 / 0.08)" />
        ))}
        <polyline points={vals.map((v, i) => `${x(i)},${y(v)}`).join(" ")} fill="none" stroke="#b3261e" strokeWidth={2.5} strokeLinejoin="round" />
        {vals.map((v, i) => (
          <g key={i}>
            <circle cx={x(i)} cy={y(v)} r={i === held.length - 1 ? 5 : 3.2} fill={i === held.length - 1 ? "#b3261e" : "#fbf5e6"} stroke="#b3261e" strokeWidth={2} />
            <text x={x(i)} y={y(v) - 9} textAnchor="middle" fontSize="11" fontWeight="700" fill="#b3261e">
              {NUMS[i]}
            </text>
          </g>
        ))}
      </svg>
      <ol className="mt-2 flex flex-col gap-1.5 px-1 text-[13px]">
        {held.map((s, i) => {
          const sc = sceneOf(s.scene);
          const tag = i === 0 ? "처음" : i === held.length - 1 ? "마지막" : i === peak ? "가장 높이" : "";
          return (
            <li key={i} className="flex items-baseline gap-2">
              <span className="w-4 shrink-0 font-bold text-seal">{NUMS[i]}</span>
              <span className="w-[4.6rem] shrink-0 whitespace-nowrap text-ink-soft">{rankLabel(s.to)}</span>
              <span className="min-w-0 flex-1">
                <span className="font-myeongjo font-extrabold">{nm(s.to)}</span>
                {tag && <span className="ml-1 text-[11px] font-bold text-seal">{tag}</span>}
                {sc && <span className="block text-[11px] text-ink-soft">{sc.title}에서</span>}
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function Move({ from, to, b, l }: { from: Office; to: Office; b: Board; l: Life }) {
  const same = to === from;
  const up = to.rank > from.rank || (to.rank === from.rank && !!to.dangsang && !from.dangsang);
  const side = !same && !up && to.rank === from.rank;
  return (
    <div className="mt-4 rounded-2xl bg-white/80 px-4 py-3 shadow-[inset_0_0_0_1px_rgb(33_27_23/0.1)]">
      <p className="text-[12px] text-ink-soft">{same ? "자리는 그대로" : up ? "올랐사옵니다 ▲" : side ? "자리를 옮겼사옵니다" : "내려앉았사옵니다 ▼"}</p>
      <p className="mt-0.5 font-myeongjo text-[17px] leading-snug font-extrabold">
        <span style={{ color: robe(to) }}>{rankLabel(to)}</span> {nameAt(b, l.track, l.index)}
      </p>
      <div className="mt-2">
        <Ladder office={to} />
      </div>
    </div>
  );
}

export default function ByeoseulGame({ pillars, name }: { pillars: Pillars; name: string }) {
  const b = useMemo(() => boardOf(pillars), [pillars]);
  const [l, setL] = useState<Life>(start);
  const [picked, setPicked] = useState<{ scene: Scene; door: Door; before: Life } | null>(null);
  const [peek, setPeek] = useState(false);
  const [began, setBegan] = useState(false);
  // The door just tapped, stamped for a moment before its outcome shows.
  const [press, setPress] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  // Game mode: once the game starts, the page's intro and the site footer step aside, so each scene is the whole
  // screen and does not end in the same company address every time. Cleared when leaving the page.
  useEffect(() => {
    const el = document.documentElement;
    if (began) el.dataset.game = "byeoseul";
    else delete el.dataset.game;
    return () => {
      delete el.dataset.game;
    };
  }, [began]);
  // A안 (대표님 12/09): the answer is not given at once. The roads' names and the chart's own road open after three
  // finished games or one share; 🔍 stays on every scene (대표님: 선택마다 있던 것은 그대로). Kept in this browser only.
  // Read on the first client render; the opening screen shows neither, so the server's 0 never shows.
  const [plays, setPlays] = useState(() => (typeof window === "undefined" ? 0 : Number(stored("byeoseul:plays")) || 0));
  const [shared, setShared] = useState(() => typeof window !== "undefined" && stored("byeoseul:shared") === "1");
  const road = useMemo(() => (b ? bestRoad(b) : null), [b]);
  if (!b || !road) return null;
  const unlocked = plays >= 3 || shared;
  const scene = nextScene(l);
  const chapter = l.steps.length + (picked ? 0 : 1);

  const choose = (s: Scene, d: Door) => {
    if (press) return;
    setPress(d.id);
    window.setTimeout(() => {
      setPicked({ scene: s, door: d, before: l });
      setL(walk(b, l, s, d));
      setPeek(false);
      setPress(null);
      window.scrollTo({ top: 0, behavior: "smooth" });
    }, 650);
  };
  const goOn = () => {
    // The last door taken: one more game played to the end.
    if (!nextScene(l)) {
      const n = plays + 1;
      setPlays(n);
      store("byeoseul:plays", String(n));
    }
    setPicked(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };
  const again = () => {
    setL(start());
    setPicked(null);
    setBegan(true);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  if (!began)
    return (
      <div className="mt-5 overflow-hidden rounded-3xl bg-[#fbf7ef] shadow-[0_10px_30px_rgb(33_27_23/0.12)]">
        <Art name="hero" />
        <div className="px-6 pt-4 pb-6">
          <p className="font-myeongjo text-[24px] leading-snug font-extrabold">
            {name} 선비,
            <br />
            조선에서 벼슬길에 오른다면
            <br />
            어디까지 올라갈까요
          </p>
          <ul className="mt-4 flex flex-col gap-1.5 text-[14px] leading-snug text-ink-soft">
            <li>· 갈림길 아홉 번, 문은 매번 넷</li>
            <li>· 같은 문이라도 사주에 따라 결과가 달라요</li>
            <li>· 안 고른 문의 결과도 열어 볼 수 있어요</li>
            <li>· 종9품 참봉부터 정1품 영의정까지, 진짜 조선 관직 100여 개</li>
          </ul>
          <button type="button" onClick={() => setBegan(true)} className="mt-6 w-full rounded-2xl bg-seal py-4 font-myeongjo text-[17px] font-extrabold text-hanji shadow-[0_5px_0_#7d1a14]">
            과거 보러 가기
          </button>
        </div>
      </div>
    );

  // ── The outcome of the door just taken.
  if (picked) {
    const step = l.steps[l.steps.length - 1];
    const others = doorsAt(b, picked.scene).filter((d) => d.id !== picked.door.id);
    return (
      <div className="mt-2">
        <Hud b={b} l={l} at={chapter} />
        <div key={l.steps.length} className="animate-rise mt-3 overflow-hidden rounded-3xl bg-[#fbf7ef] px-5 pt-5 pb-6 shadow-[0_10px_30px_rgb(33_27_23/0.12)]">
          <p className="text-[12.5px] text-ink-soft">그대의 선택</p>
          <p className="font-myeongjo text-[16px] font-extrabold">
            {DOOR_MARK[doorsAt(b, picked.scene).indexOf(picked.door)]} {picked.door.label}
          </p>
          <span className={`animate-stamp mt-4 inline-block rounded-md px-3 py-1 font-myeongjo text-[14px] font-extrabold [animation-delay:0.1s] ${TIER_LABEL[step.tier].cls}`}>{TIER_LABEL[step.tier].word}</span>
          <p className="mt-2 font-myeongjo text-[20px] leading-relaxed font-extrabold">{step.out.text}</p>
          {step.tier !== 1 && (
            <p className="mt-3 flex items-start gap-1.5 text-[12.5px] leading-snug text-ink-soft">
            <span className="mt-px shrink-0 rounded border border-seal/50 px-1 font-myeongjo text-[10px] font-extrabold text-seal">命</span>
            <span>
              {step.tier === 0 ? "그대 사주와 맞는 문이었사옵니다." : "그대 사주와 어긋난 문이었사옵니다."}
            </span>
          </p>
          )}
          {!l.fled && !l.dead && picked.scene.id !== "exam" && <Move from={step.from} to={step.to} b={b} l={l} />}
          {step.tier === 0 && !l.dead && step.to === step.from && picked.scene.id !== "exam" && !picked.scene.id.startsWith("first") && (
            <p className="mt-2 text-[13px] leading-snug font-bold text-seal">자리는 그대로이나 이름을 떨쳤사옵니다.</p>
          )}

          <button type="button" onClick={() => setPeek((v) => !v)} className="mt-5 w-full rounded-xl py-3 text-[14px] font-bold text-seal shadow-[inset_0_0_0_1px_rgb(179_38_30/0.4)]">
            {peek ? "닫기" : "다른 문을 골랐다면? 🔍"}
          </button>
          {peek && (
            <div className="animate-rise mt-3 flex flex-col gap-2">
              {!doorsAt(b, picked.scene).some((d) => tierAt(b, d) === 0) && (
                <p className="rounded-xl bg-[#f3ead8] px-3.5 py-2.5 text-[12.5px] leading-snug text-ink-soft">
                  <b className="text-ink">이 갈림길엔 그대 사주와 맞는 문이 없사옵니다.</b> 이런 갈림길은 크게 잃지 않고 버티는 것이 상책이옵니다.
                </p>
              )}
              {others.map((d) => {
                const t = tierAt(b, d);
                return (
                  <div key={d.id} className="rounded-xl bg-white/80 px-3.5 py-3 shadow-[inset_0_0_0_1px_rgb(33_27_23/0.1)]">
                    <div className="flex items-center justify-between gap-2">
                      <p className="font-myeongjo text-[14px] font-extrabold">
                        {DOOR_MARK[doorsAt(b, picked.scene).indexOf(d)]} {d.label}
                      </p>
                      <span className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-bold ${TIER_LABEL[t].cls}`}>{TIER_LABEL[t].word}</span>
                    </div>
                    <p className="mt-1 text-[13.5px] leading-snug">{d.out[t].text}</p>
                  </div>
                );
              })}
            </div>
          )}
          <Words texts={[picked.door.label, step.out.text, ...(peek ? others.flatMap((d) => [d.label, d.out[tierAt(b, d)].text]) : [])]} />
          <button type="button" onClick={goOn} className="mt-5 w-full rounded-2xl bg-[#0f2236] py-3.5 font-myeongjo text-[16px] font-extrabold text-hanji">
            {nextScene(l) ? "세월이 흐르고 ▸" : "벼슬길의 끝 ▸"}
          </button>
        </div>
      </div>
    );
  }

  // ── A scene with its four doors.
  if (scene)
    return (
      <div className="mt-2">
        <Hud b={b} l={l} at={chapter} />
        <div key={scene.id} className="animate-rise mt-3 overflow-hidden rounded-3xl bg-[#fbf7ef] shadow-[0_10px_30px_rgb(33_27_23/0.12)]">
          <Art name={scene.art} />
          <div className="px-5 pt-3 pb-6">
            <p className="font-myeongjo text-[13px] font-extrabold tracking-[0.25em] text-seal">
              第{NUM[chapter - 1]} 갈림길 · {scene.title}
            </p>
            <p className="mt-2 font-myeongjo text-[19px] leading-relaxed font-extrabold">{fill(scene.text, b, l)}</p>
            <div className="mt-4 flex flex-col gap-2.5">
              {doorsAt(b, scene).map((d, i) => (
                <button
                  key={d.id}
                  type="button"
                  onClick={() => choose(scene, d)}
                  disabled={!!press}
                  className={`relative flex items-center gap-3 rounded-2xl px-4 py-3.5 text-left transition active:translate-y-[1px] active:scale-[0.99] ${
                    press === d.id
                      ? "bg-[#fff4ef] shadow-[inset_0_0_0_2px_#b3261e]"
                      : press
                        ? "bg-white opacity-40 shadow-[inset_0_0_0_1px_rgb(33_27_23/0.12)]"
                        : "bg-white shadow-[0_2px_0_rgb(33_27_23/0.12),inset_0_0_0_1px_rgb(33_27_23/0.12)]"
                  }`}
                >
                  {press === d.id && (
                    <span className="animate-stamp absolute top-1/2 right-3 -mt-6 flex size-12 items-center justify-center rounded-md border-[3px] border-seal bg-white/60 font-myeongjo text-[20px] font-extrabold text-seal [animation-delay:0s]">
                      決
                    </span>
                  )}
                  <span className="flex size-8 shrink-0 items-center justify-center rounded-lg border-2 border-seal font-myeongjo text-[14px] font-extrabold text-seal">{DOOR_MARK[i]}</span>
                  <span className="font-myeongjo text-[15.5px] leading-snug font-bold">{d.label}</span>
                </button>
              ))}
            </div>
            <Words texts={[fill(scene.text, b, l), ...doorsAt(b, scene).map((d) => d.label)]} />
          </div>
        </div>
      </div>
    );

  // ── The end.
  const o = TRACK[l.track].ladder[l.index];
  const here = nameAt(b, l.track, l.index);
  const best = { track: b.own, office: officeAt(b, b.own, b.ceil[b.own]) };
  // Out of 100 players picking at random, how many end at this office's rank or higher.
  const share = (POP.played as number[])[o.rank];
  const shareText = share < 1 ? (share < 0.1 ? "1만 명 중 몇 명" : `1000명 중 ${Math.max(1, Math.round(share * 10))}명`) : `100명 중 ${Math.round(share)}명`;
  const fate = l.sayak
    ? "목숨을 건 상소 끝에 사약을 받았사옵니다"
    : l.dead
      ? "뜻을 다 펴지 못하고 생을 마쳤사옵니다"
      : l.fled
        ? "벼슬을 버리고 국경 너머 거상이 되었사옵니다"
        : l.track === b.own && l.index >= b.ceil[b.own]
          ? "그대 사주에 맞는 길의 꼭대기에 올랐사옵니다"
          : "벼슬길을 끝까지 걸었사옵니다";
  const held = l.steps.slice(1).filter((s, i, a) => i === 0 || s.to !== a[i - 1].to);
  return (
    <div className="mt-2">
      <div className="animate-rise relative mt-3 overflow-hidden rounded-sm bg-[#fbf5e6] px-6 py-8 text-center shadow-[0_8px_24px_rgb(33_27_23/0.18),inset_0_0_0_6px_#fbf5e6,inset_0_0_0_7px_rgb(179_38_30/0.5)]">
        <span className="animate-stamp absolute top-4 right-4 flex size-12 rotate-[-8deg] items-center justify-center border-[3px] border-seal font-myeongjo text-[14px] leading-tight font-extrabold text-seal">
          御寶
        </span>
        <p className="font-myeongjo text-[34px] leading-none font-extrabold tracking-[0.5em] text-seal">敎旨</p>
        <p className="mt-5 text-[14px] text-ink-soft">{name}의 마지막 벼슬</p>
        <p className="mt-2 font-myeongjo text-[15px] font-extrabold" style={{ color: robe(o) }}>
          {rankLabel(o)}
        </p>
        <p className="font-myeongjo text-[30px] leading-tight font-extrabold">
          {here}
          {l.fled ? " 출신 거상" : ""}
        </p>
        {!l.fled && dutyOf(o.name) && <p className="mt-1 text-[12.5px] text-ink-soft">{dutyOf(o.name)}</p>}
        <p className="mt-3 text-[14px] leading-relaxed">{fate}</p>
        <div className="mx-auto mt-4 max-w-[280px]">
          <Ladder office={o} labels />
        </div>
        <p className={`mt-4 rounded-xl bg-white/70 px-3 py-2 text-[13px] ${share > 50 ? "hidden" : ""}`}>
          {RANK_NAME[o.rank]} 이상 오른 선비는 <b className="text-seal">{shareText}</b>
        </p>
      </div>

      <Road held={held} jo={b.jo} />
      <Misfits b={b} l={l} />

      {unlocked ? (
        <>
          <div className="mt-4 rounded-sm bg-[#fbf5e6] px-5 py-5 shadow-[0_6px_18px_rgb(33_27_23/0.1),inset_0_0_0_4px_#fbf5e6,inset_0_0_0_5px_rgb(179_38_30/0.45)]">
            <p className="font-myeongjo text-[17px] font-extrabold">사주가 고른 길</p>
            <p className="mt-1 text-[12.5px] text-ink-soft">그대 사주로 가장 높이 오르는 아홉 번의 선택이옵니다.</p>
            <ol className="mt-3 flex flex-col gap-1.5">
              {road.steps.map((s, i) => {
                const sc = sceneOf(s.scene);
                const d = sc?.doors.find((x) => x.id === s.door);
                return (
                  <li key={s.scene} className="rounded-lg bg-white/80 px-3 py-2">
                    <p className="text-[11.5px] text-ink-soft">
                      第{NUM[i]} {sc?.title}
                    </p>
                    <p className="font-myeongjo text-[14px] leading-snug font-extrabold">{d?.label}</p>
                  </li>
                );
              })}
            </ol>
            <p className="mt-3 text-[13px] leading-relaxed text-ink">
              이 길의 끝은 <b className="text-seal">{rankLabel(officeAt(b, road.track, road.index))} {nameAt(b, road.track, road.index)}</b>이옵니다.
            </p>
          </div>
        </>
      ) : (
        <div className="mt-4 rounded-sm bg-[#fbf5e6] px-5 py-5 shadow-[0_6px_18px_rgb(33_27_23/0.1),inset_0_0_0_4px_#fbf5e6,inset_0_0_0_5px_rgb(179_38_30/0.45)]">
          <p className="font-myeongjo text-[17px] font-extrabold">어느 길, 어느 문인지는</p>
          <p className="mt-1 text-[13px] leading-relaxed text-ink">
            그대 사주로 {rankLabel(best.office)}까지 오르는 길이 있사옵니다. 어느 길에서 어느 문을 골라야 하는지는 직접 찾아보시옵소서.
          </p>
          <p className="mt-3 rounded-lg bg-white/80 px-3 py-2 text-[12.5px] leading-relaxed text-ink">
            세 번 끝까지 가 보거나 결과를 벗에게 보내면, 사주가 고른 길을 보여 드리옵니다. 지금까지 {Math.min(plays, 3)}번 끝까지 가셨사옵니다.
          </p>
        </div>
      )}

      <button
        type="button"
        disabled={saving}
        onClick={async () => {
          setSaving(true);
          try {
            const blob = await drawCard({
              name,
              rank: rankLabel(o),
              office: `${here}${l.fled ? " 출신 거상" : ""}`,
              robe: robe(o),
              fate,
              shareRank: share > 50 ? "벼슬길을 끝까지 걸었사옵니다" : `${RANK_NAME[o.rank]} 이상 오른 선비는`,
              share: share > 50 ? "" : shareText,
              path: held.map((s) => lv(s.to)),
            });
            if (!blob) return;
            const file = new File([blob], "byeoseul.png", { type: "image/png" });
            // Phones: the share sheet (save to photos, post); elsewhere a download.
            if (navigator.canShare?.({ files: [file] })) {
              await navigator.share({ files: [file], title: "벼슬길" }).catch(() => {});
            } else {
              const a = document.createElement("a");
              a.href = URL.createObjectURL(blob);
              a.download = "byeoseul.png";
              a.click();
              setTimeout(() => URL.revokeObjectURL(a.href), 2000);
            }
            setShared(true);
            store("byeoseul:shared", "1");
          } finally {
            setSaving(false);
          }
        }}
        className="mt-4 w-full rounded-xl bg-[#0f2236] py-3.5 font-myeongjo text-[15px] font-extrabold text-hanji disabled:opacity-60"
      >
        {saving ? "교지를 쓰는 중…" : "교지 이미지로 저장"}
      </button>
      <div className="mt-2 grid grid-cols-2 gap-2">
        <button type="button" onClick={again} className="rounded-xl bg-seal py-3.5 font-myeongjo text-[15px] font-extrabold text-hanji">
          다른 길로 다시
        </button>
        <button
          type="button"
          onClick={() => {
            const text = `조선에서 나는 ${rankLabel(o)} ${here}${l.fled ? " 출신 거상" : ""}. 그대는 어디까지 오를까`;
            setShared(true);
            store("byeoseul:shared", "1");
            if (navigator.share) navigator.share({ title: "벼슬길", text, url: "https://www.hundosaju.com/byeoseul" }).catch(() => {});
            else navigator.clipboard?.writeText(`${text} https://www.hundosaju.com/byeoseul`).catch(() => {});
          }}
          className="rounded-xl py-3.5 font-myeongjo text-[15px] font-extrabold text-seal shadow-[inset_0_0_0_1px_rgb(179_38_30/0.4)]"
        >
          벗에게 보내기
        </button>
      </div>
      <TrackLink
        event="to_saju"
        from="byeoseul"
        href="/reports/jikup"
        className="mt-4 flex items-center gap-3 rounded-2xl bg-white px-4 py-3.5 text-left shadow-[0_6px_16px_rgb(15_34_54/0.12),inset_0_0_0_1px_rgb(179_38_30/0.3)]"
      >
        <span className="flex size-11 shrink-0 -rotate-3 items-center justify-center border-[3px] border-seal font-myeongjo text-lg font-extrabold text-seal">業</span>
        <span className="min-w-0 flex-1">
          <span className="block font-myeongjo text-[16px] leading-snug font-extrabold">{unlocked ? `조선에선 ${TRACK[best.track].name}, 지금 나에게 맞는 일은?` : "조선에서 오른 자리, 지금 나에게 맞는 일은?"}</span>
          <span className="mt-0.5 block text-[12px] leading-snug text-ink-soft">내 사주 직업, 적성 무료로 먼저 보기</span>
        </span>
        <span className="shrink-0 font-myeongjo text-sm font-extrabold text-seal">보기 →</span>
      </TrackLink>
    </div>
  );
}
