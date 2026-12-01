// EP07 1인칭판 "고개를 돌리고 마시는 나라".
// 보는 사람 = 나. 화면 아래에서 내 손이 들어와 잔·병을 잡는다. 건너편 사람은 졸라맨.
// 배경은 1인칭 와이드(1376x768)를 2.5배로 키워 세로 화면에 깔고, 고개를 돌리면 카메라가 옆으로 홱 이동(whip pan).
// 좌표: "정면을 볼 때의 화면 좌표"로 세상 물건을 놓고, 카메라 이동은 세상 전체를 panX만큼 옮겨서 한다.
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { EP07 } from "../ep07/Ep07";
import { INK, Look, Pose, reachPoint, stand, walk } from "./Stick";
import { CB, cbAt, Caption, NumCard, Stamp } from "./Ep04Stick";
import { Bottle, BOSS, Clink, ELDER, FRIENDS, Glass, Line, ME, NEW, Person, SAY, Say, Stream, TitleBar, WayTag } from "./Ep07Stick";

type Lang = "en" | "es";
type Cap = { text: string; hl?: boolean }[];
type Fx = [string, number, number];
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = (t: number) => t * t * (3 - 2 * t);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp2 = (a: [number, number], b: [number, number], t: number): [number, number] => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
const D2R = Math.PI / 180;

// ---------------------------------------------------------------- 장소 (배경 2.5배, 정면 = 건너편 자리가 화면 가운데)
const BS = 2.5;
type Place = { bg: string; left: number; turn: number };
const POCHA: Place = { bg: "m07/pov_pocha.png", left: 540 - 700 * BS, turn: 1175 }; // 돌면 왼쪽 천막 벽
const BBQ: Place = { bg: "m07/pov_bbq.png", left: 540 - 690 * BS, turn: 975 }; // 돌면 왼쪽 창문 벽

// 건너편 자리 (포장마차 의자 / 고깃집 방석)
const OPP = { x: 540, floor: 1500, h: 680 };
const OPP_BBQ = { x: 540, floor: 1500, h: 620, clip: 1290 };

// 내 잔 기본 위치(식탁 앞쪽, 카메라 가까이)와 마시는 곳(화면 아래 가운데)
const G0: [number, number] = [560, 1800];
const GS0 = 3.2;
const MOUTH: [number, number] = [540, 1840];
const G_RECV: [number, number] = [540, 1640]; // 두 손으로 내밀어 받는 곳

// 고개 홱: at부터 9프레임 동안 a→b, 중간에 흐림
const whip = (f: number, at: number, a: number, b: number, dur = 9) => {
  const t = interpolate(f, [at, at + dur], [0, 1], cl);
  return { pan: lerp(a, b, ease(t)), blur: Math.sin(Math.PI * t) * 14 };
};

// ---------------------------------------------------------------- 화면 틀
const View: React.FC<{ place: Place; pan: number; blur?: number; z?: number; world?: React.ReactNode; hands?: React.ReactNode; ui?: React.ReactNode }> = ({ place, pan, blur = 0, z = 1, world, hands, ui }) => (
  <AbsoluteFill style={{ background: "#2a1c24", overflow: "hidden" }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: "540px 1500px", filter: blur > 0.5 ? `blur(${blur}px)` : undefined }}>
      <div style={{ position: "absolute", left: pan, top: 0, width: 1080, height: 1920 }}>
        <Img src={staticFile(place.bg)} style={{ position: "absolute", left: place.left, top: 0, width: 1376 * BS, height: 1920 }} />
        {world}
      </div>
    </AbsoluteFill>
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: "540px 1500px" }}>{hands}</AbsoluteFill>
    {ui}
  </AbsoluteFill>
);

// ---------------------------------------------------------------- 내 손 (화면 아래에서 들어옴: 초록 소매 + 먹선 팔뚝 + 손)
const ANCHOR = { R: [990, 2120] as [number, number], L: [90, 2120] as [number, number] };
const MyHand: React.FC<{ at: [number, number]; side: "R" | "L"; r?: number }> = ({ at, side, r = 54 }) => {
  const a = ANCHOR[side];
  const sl: [number, number] = lerp2(a, at, 0.5); // 소매 끝
  return (
    <svg width={1} height={1} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <line x1={sl[0]} y1={sl[1]} x2={at[0]} y2={at[1]} stroke={INK} strokeWidth={30} strokeLinecap="round" />
      <line x1={a[0]} y1={a[1]} x2={sl[0]} y2={sl[1]} stroke={INK} strokeWidth={112} strokeLinecap="round" />
      <line x1={a[0]} y1={a[1]} x2={sl[0]} y2={sl[1]} stroke={ME.accent} strokeWidth={96} strokeLinecap="round" />
      <circle cx={at[0]} cy={at[1]} r={r} fill="#fbf3e4" stroke={INK} strokeWidth={9} />
      <path d={`M${at[0] + (side === "R" ? -r * 0.7 : r * 0.7)},${at[1] - r * 0.5} q${side === "R" ? -r * 0.45 : r * 0.45},${-r * 0.2} ${side === "R" ? -r * 0.4 : r * 0.4},${r * 0.45}`} fill="#fbf3e4" stroke={INK} strokeWidth={8} strokeLinecap="round" />
    </svg>
  );
};
// 잔을 쥔 손 위치 (잔 옆구리)
const gripGlass = (g: [number, number], s: number, side: "R" | "L"): [number, number] => [g[0] + (side === "R" ? 22 : -22) * s, g[1] - 8 * s];
// 병 몸통에서 손이 잡는 곳 (병목에서 d만큼 몸통 쪽)
const bottleGrip = (neck: [number, number], rot: number, s: number, d = 110): [number, number] => [neck[0] - Math.sin(rot * D2R) * d * s, neck[1] + Math.cos(rot * D2R) * d * s];

// 건너편 사람: 팔이 안 닿으면 원근으로 앞으로 뻗은 팔뚝을 덧그림
const Opp: React.FC<{ look: Look; f: number; id: string; hR?: [number, number]; hL?: [number, number]; x?: number; floor?: number; h?: number; base?: Pose; clip?: number }> = ({ look, f, id, hR, hL, x = OPP.x, floor = OPP.floor, h = OPP.h, base, clip }) => {
  const b = base ?? stand(f + 5);
  const ext = (t?: [number, number]) => {
    if (!t) return null;
    const p = reachPoint(b, x, floor, h, true, t[0], t[1]);
    if (Math.hypot(t[0] - p[0], t[1] - p[1]) < 6) return null;
    return (
      <svg width={1} height={1} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <line x1={p[0]} y1={p[1]} x2={t[0]} y2={t[1]} stroke={INK} strokeWidth={18} strokeLinecap="round" />
        <circle cx={t[0]} cy={t[1]} r={24} fill="#fbf3e4" stroke={INK} strokeWidth={7} />
      </svg>
    );
  };
  const body = <Person id={id} look={look} x={x} floor={floor} flip base={b} hR={hR} hL={hL} h={h} />;
  return (
    <>
      {clip ? <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: clip, overflow: "hidden" }}>{body}</div> : body}
      {ext(hR)}
      {ext(hL)}
    </>
  );
};

// 마시기: lift 0..1 (0.7 = 입에 댄 상태). 잔이 카메라 쪽으로 커지며 기울고, 0.7 넘으면 비워짐
const drinkGlass = (lift: number) => {
  const t = ease(Math.min(1, lift / 0.7));
  const pos = lerp2(G0, MOUTH, t);
  const s = lerp(GS0, 5.0, t);
  const rot = lerp(0, -22, t) + (lift > 0.7 ? -30 * ease((lift - 0.7) / 0.3) : 0);
  const fill = lift > 0.7 ? 1 - ease((lift - 0.7) / 0.3) : 1;
  return { pos, s, rot, fill };
};
const MyGlassHand: React.FC<{ lift: number; cover?: number }> = ({ lift, cover = 0 }) => {
  const g = drinkGlass(lift);
  // 가리는 왼손: 화면 아래에서 올라와 잔 오른쪽(상대가 있던 쪽)을 막음
  const cv = ease(cover);
  return (
    <>
      <Glass x={g.pos[0]} y={g.pos[1]} s={g.s} rot={g.rot} fill={g.fill} />
      <MyHand at={gripGlass(g.pos, g.s, "R")} side="R" />
      {cv > 0 && <MyHand at={lerp2([200, 2150], [760, 1640], cv)} side="L" r={64} />}
    </>
  );
};
// 두 손 강조 고리
const Ring: React.FC<{ at: [number, number]; f: number; from: number }> = ({ at, f, from }) => {
  const a = f - from;
  if (a < 0 || a > 24) return null;
  const k = a / 24;
  return <div style={{ position: "absolute", left: at[0] - 90 - 60 * k, top: at[1] - 90 - 60 * k, width: 180 + 120 * k, height: 180 + 120 * k, borderRadius: "50%", border: `12px solid #ffd23a`, opacity: 1 - k }} />;
};

const L_EXTRA: Record<string, Line> = {
  eo: { ko: "어?", rom: "Eo?", tr: { en: "Huh?", es: "¿Eh?" } },
};

// ---------------------------------------------------------------- 장면
type SP = { f: number; dur: number; lang: Lang; cb: number[] };
const OPP_GLASS: [number, number] = [680, 1545];

const S0: React.FC<SP> = ({ cb, f, lang }) => {
  // "In Korea," 건너편 어르신 → "at a drinking table," 그를 보며 잔을 입에 댐: 어르신 "어?" + WRONG WAY
  // → "don't let them / see you drink." 고개 홱(카메라 왼쪽) + 왼손으로 가리고 마심: RIGHT WAY
  const c = (k: number) => cbAt(cb, k);
  const lift = f < c(3) ? interpolate(f, [c(1) + 2, c(1) + 12], [0, 0.7], cl) : interpolate(f, [c(3) + 4, c(3) + 16], [0.7, 1], cl);
  const w = whip(f, c(3), 0, POCHA.turn);
  return (
    <View place={POCHA} pan={w.pan} blur={w.blur}
      world={<>
        <Opp look={ELDER} f={f} id="e0" hR={[OPP_GLASS[0], OPP_GLASS[1] - 20]} />
        <Glass x={OPP_GLASS[0]} y={OPP_GLASS[1]} fill={1} s={1.1} />
        <Bottle x={720} y={1440} s={1.2} />
      </>}
      hands={<MyGlassHand lift={lift} cover={interpolate(f, [c(3) + 2, c(3) + 10], [0, 1], cl)} />}
      ui={<>
        <Say line={L_EXTRA.eo} lang={lang} x={640 + w.pan} y={860} f={f} at={c(1) + 10} until={c(3)} anchor="l" />
        <WayTag ok={false} lang={lang} x={540} y={600} f={f} at={c(1) + 14} until={c(3)} />
        <WayTag ok lang={lang} x={540} y={600} f={f} at={c(3) + 8} />
      </>} />
  );
};

const S1: React.FC<SP> = ({ cb, f }) => {
  // "With someone older," 어르신 / "your boss," 고깃집 사장 / "someone you've just met," 처음 본 사람 / "turn your head away" 홱 / "and drink." 가리고 마심
  const c = (k: number) => cbAt(cb, k);
  const who = f < c(1) ? 0 : f < c(2) ? 1 : 2;
  const segStart = who === 0 ? 0 : c(who);
  const z = 1 + 0.07 * (1 - ease(interpolate(f, [segStart, segStart + 7], [0, 1], cl)));
  const place = who === 1 ? BBQ : POCHA;
  const w = whip(f, c(3), 0, place.turn);
  const lift = f < c(3) ? 0 : f < c(4) ? interpolate(f, [c(3) + 2, c(3) + 10], [0, 0.7], cl) : interpolate(f, [c(4), c(4) + 12], [0.7, 1], cl);
  const cover = interpolate(f, [c(3) + 2, c(3) + 10], [0, 1], cl);
  const world = who === 1 ? (
    <>
      <Opp look={BOSS} f={f} id="b1" x={OPP_BBQ.x} floor={OPP_BBQ.floor} h={OPP_BBQ.h} clip={OPP_BBQ.clip} hR={[660, 1150]} />
      <Glass x={660} y={1170} fill={1} s={1.0} />
    </>
  ) : (
    <>
      <Opp look={who === 0 ? ELDER : NEW} f={f} id="o1" hR={[OPP_GLASS[0], OPP_GLASS[1] - 20]} />
      <Glass x={OPP_GLASS[0]} y={OPP_GLASS[1]} fill={1} s={1.1} />
    </>
  );
  return <View place={place} pan={w.pan} blur={w.blur} z={z} world={world} hands={<MyGlassHand lift={lift} cover={cover} />} />;
};

// 상대가 내 잔에 따라 줌 (t: 0 병 들기 → 1 다 채움). 나는 두 손으로 잔을 내밀어 받음
const pourToMe = (t: number) => {
  const reach = ease(Math.min(1, t / 0.35));
  const tilt = ease(interpolate(t, [0.3, 0.45], [0, 1], cl));
  const fill = interpolate(t, [0.45, 0.95], [0, 1], cl);
  const neck = lerp2([720, 1440], [600, 1515], reach);
  const rot = lerp(0, -118, tilt);
  const s = lerp(1.2, 1.4, reach);
  return { neck, rot, s, fill, grip: bottleGrip(neck, rot, s), on: tilt > 0.95 && fill < 1 };
};
const RecvHands: React.FC<{ k: number; fill: number }> = ({ k, fill }) => {
  const g = lerp2(G0, G_RECV, ease(k));
  const s = lerp(GS0, 2.3, ease(k));
  return (
    <>
      <Glass x={g[0]} y={g[1]} s={s} fill={fill} />
      <MyHand at={[g[0] - 6, g[1] + 34]} side="L" r={58} />
      <MyHand at={gripGlass(g, s, "R")} side="R" />
    </>
  );
};

const S2: React.FC<SP> = ({ cb, f, dur, lang }) => {
  // "When they pour for you," 어르신이 병을 들고 "자, 한 잔 받아" → "you hold your glass" 두 손으로 내밂 → "with two hands." 고리 강조
  const c = (k: number) => cbAt(cb, k);
  const w = whip(f, 0, POCHA.turn, 0, 10); // 돌린 고개를 다시 정면으로
  const t = interpolate(f, [6, dur - 6], [0, 1], cl);
  const p = pourToMe(t);
  const k = interpolate(f, [c(1) - 4, c(1) + 8], [0, 1], cl);
  return (
    <View place={POCHA} pan={w.pan} blur={w.blur}
      world={<>
        <Opp look={ELDER} f={f} id="e2" hR={p.grip} hL={[OPP_GLASS[0], OPP_GLASS[1] - 20]} />
        <Glass x={OPP_GLASS[0]} y={OPP_GLASS[1]} fill={1} s={1.1} />
      </>}
      hands={<>
        <RecvHands k={k} fill={p.fill} />
        <Bottle x={p.neck[0]} y={p.neck[1]} rot={p.rot} s={p.s} />
        <Stream x0={p.neck[0]} y0={p.neck[1]} x1={G_RECV[0]} y1={G_RECV[1] - 60} on={p.on} />
        <Ring at={[G_RECV[0] - 6, G_RECV[1] + 34]} f={f} from={c(2)} />
        <Ring at={gripGlass(G_RECV, 2.3, "R")} f={f} from={c(2) + 3} />
      </>}
      ui={<Say line={SAY.take} lang={lang} x={640} y={860} f={f} at={8} until={c(2)} anchor="r" />} />
  );
};

// 내가 상대 잔에 따름: 오른손으로 병, 왼손은 오른 팔뚝을 받침. 상대는 두 손으로 잔을 내밂
const OPP_RECV: [number, number] = [560, 1450];
const pourToThem = (t: number) => {
  const reach = ease(Math.min(1, t / 0.35));
  const tilt = ease(interpolate(t, [0.3, 0.45], [0, 1], cl));
  const fill = interpolate(t, [0.45, 0.95], [0, 1], cl);
  const neck = lerp2([760, 1560], [590, 1372], reach);
  const rot = lerp(0, -40, tilt) + lerp(0, -6, reach);
  const s = 1.8;
  const grip = bottleGrip(neck, rot, s, 105);
  return { neck, rot, s, fill, grip, on: tilt > 0.95 && fill < 1, oppK: reach };
};
const PourHands: React.FC<{ p: ReturnType<typeof pourToThem> }> = ({ p }) => {
  const sup = lerp2(ANCHOR.R, p.grip, 0.78);
  return (
    <>
      <Bottle x={p.neck[0]} y={p.neck[1]} rot={p.rot} s={p.s} />
      <MyHand at={p.grip} side="R" />
      <MyHand at={[sup[0] - 10, sup[1] + 8]} side="L" r={58} />
    </>
  );
};
const S3: React.FC<SP> = ({ cb, f, dur, lang }) => {
  // "And when you pour for them," 내가 병을 들어 → "two hands again." 두 손으로 따름
  const c = (k: number) => cbAt(cb, k);
  const p = pourToThem(interpolate(f, [4, dur - 4], [0, 1], cl));
  const og = lerp2(OPP_GLASS, OPP_RECV, p.oppK);
  return (
    <View place={POCHA} pan={0}
      world={<>
        <Opp look={ELDER} f={f} id="e3" hR={[og[0] + 22, og[1] - 22]} hL={[og[0] - 22, og[1] - 4]} />
        <Glass x={og[0]} y={og[1]} fill={p.fill} s={lerp(1.1, 1.4, p.oppK)} />
        <Stream x0={p.neck[0]} y0={p.neck[1]} x1={og[0]} y1={og[1] - 40} on={p.on} />
      </>}
      hands={<>
        <Glass x={G0[0] - 300} y={G0[1] + 40} s={GS0} fill={1} />
        <PourHands p={p} />
        <Ring at={p.grip} f={f} from={c(1)} />
        <Ring at={lerp2(ANCHOR.R, p.grip, 0.78)} f={f} from={c(1) + 3} />
      </>}
      ui={<Say line={SAY.pour} lang={lang} x={250} y={820} f={f} at={6} until={c(1) + 10} anchor="l" />} />
  );
};

const S4: React.FC<SP> = ({ cb, f, lang }) => {
  // "One more rule:" 내 손이 병을 듦 → "never fill your own glass." 내 잔 쪽으로 기울이는 순간 어르신 손이 탁 막음 "어허!" + NO!
  // → "Someone else fills it for you," 어르신이 따라 줌 → "and you fill theirs." 내가 따름 → 짠
  const c = (k: number) => cbAt(cb, k);
  const end = cb[cb.length - 1];
  const clinkAt = end - 10;
  const phase = f < c(2) ? 0 : f < c(3) ? 1 : 2;
  let world: React.ReactNode, hands: React.ReactNode;
  if (phase === 0) {
    const up = ease(interpolate(f, [4, c(1) - 2], [0, 1], cl));
    const tilt = Math.min(ease(interpolate(f, [c(1), c(1) + 12], [0, 1], cl)), 0.8); // 따르기 직전에 막혀서 멈춤
    const neck = lerp2(lerp2([720, 1440], [680, 1470], up), [480, 1610], tilt);
    const rot = lerp(0, -118, tilt);
    const grip = bottleGrip(neck, rot, 1.5);
    const block = ease(interpolate(f, [c(1) + 6, c(1) + 11], [0, 1], cl));
    const bh: [number, number] = lerp2([640, 1300], [grip[0] - 30, grip[1] - 60], block);
    world = <><Opp look={ELDER} f={f} id="e4" hR={block > 0 ? bh : [OPP_GLASS[0], OPP_GLASS[1] - 20]} /><Glass x={OPP_GLASS[0]} y={OPP_GLASS[1]} fill={0.1} s={1.1} /></>;
    hands = <><Glass x={G0[0] - 120} y={G0[1]} s={GS0} fill={0.1} /><Bottle x={neck[0]} y={neck[1]} rot={rot} s={1.5} /><MyHand at={grip} side="R" /></>;
  } else if (phase === 1) {
    const p = pourToMe(interpolate(f, [c(2), c(3) - 2], [0, 1], cl));
    world = <><Opp look={ELDER} f={f} id="e4" hR={p.grip} hL={[OPP_GLASS[0], OPP_GLASS[1] - 20]} /><Glass x={OPP_GLASS[0]} y={OPP_GLASS[1]} fill={0.1} s={1.1} /></>;
    hands = <><RecvHands k={interpolate(f, [c(2), c(2) + 8], [0, 1], cl)} fill={Math.max(0.1, p.fill)} /><Bottle x={p.neck[0]} y={p.neck[1]} rot={p.rot} s={p.s} /><Stream x0={p.neck[0]} y0={p.neck[1]} x1={G_RECV[0]} y1={G_RECV[1] - 60} on={p.on} /></>;
  } else {
    const p = pourToThem(interpolate(f, [c(3), clinkAt - 6], [0, 1], cl));
    const ck = ease(interpolate(f, [clinkAt - 6, clinkAt], [0, 1], cl));
    const og = lerp2(lerp2(OPP_GLASS, OPP_RECV, p.oppK), [575, 1500], ck);
    const mine = lerp2([G0[0] - 300, G0[1] + 40], [505, 1560], ck);
    world = <><Opp look={ELDER} f={f} id="e4" hR={[og[0] + 22, og[1] - 22]} hL={[og[0] - 22, og[1] - 4]} /><Glass x={og[0]} y={og[1]} fill={Math.max(0.1, p.fill)} s={lerp(1.4, 1.7, ck)} /><Stream x0={p.neck[0]} y0={p.neck[1]} x1={og[0]} y1={og[1] - 40} on={p.on && ck === 0} /></>;
    hands = ck > 0
      ? <><Glass x={mine[0]} y={mine[1]} s={lerp(GS0, 2.0, ck)} fill={1} /><MyHand at={gripGlass(mine, lerp(GS0, 2.0, ck), "L")} side="L" /><Clink x={540} y={1440} f={f} at={clinkAt} /></>
      : <><Glass x={G0[0] - 300} y={G0[1] + 40} s={GS0} fill={1} /><PourHands p={p} /></>;
  }
  return (
    <View place={POCHA} pan={0} world={world} hands={hands}
      ui={<>
        {phase === 0 && f >= c(1) + 8 && <Stamp word={lang === "es" ? "¡NO!" : "NO!"} x={330} y={800} f={f} at={c(1) + 9} />}
        <Say line={SAY.eoheo} lang={lang} x={620} y={860} f={f} at={c(1) + 8} until={c(2)} anchor="l" />
        <Say line={SAY.jjan} lang={lang} x={540} y={1300} f={f} at={clinkAt - 2} />
      </>} />
  );
};

const S5: React.FC<SP> = ({ cb, f, lang }) => {
  // "With close friends, / people relax these rules." 친구들 잔이 카메라 앞으로 모여 짠 → "But the first drink / with someone new?" 새 사람이 걸어 들어옴 → "Head turns." 홱 + 가리고 마심
  const c = (k: number) => cbAt(cb, k);
  const cheer = ease(interpolate(f, [0, 8], [0, 1], cl)) * (1 - ease(interpolate(f, [c(1) - 6, c(1) + 4], [0, 1], cl)));
  const w = whip(f, c(4), 0, POCHA.turn);
  const comeIn = ease(interpolate(f, [c(2), c(3) + 6], [0, 1], cl));
  const f1g = lerp2([600, 1545], [570, 1420], cheer);
  const f2g = lerp2([900, 1640], [640, 1470], cheer);
  const mine = lerp2(G0, [505, 1540], cheer);
  const lift = f >= c(4) ? interpolate(f, [c(4) + 2, c(4) + 10], [0, 0.7], cl) + interpolate(f, [c(4) + 12, c(4) + 22], [0, 0.3], cl) : 0;
  return (
    <View place={POCHA} pan={w.pan} blur={w.blur}
      world={<>
        <Opp look={FRIENDS[0]} f={f} id="f51" x={430} hR={[f1g[0] + 10, f1g[1] - 20]} />
        <Glass x={f1g[0]} y={f1g[1]} fill={0.8} s={lerp(1.1, 1.5, cheer)} />
        {comeIn > 0 && <Person id="n5" look={NEW} x={lerp(1300, 760, comeIn)} floor={1480} flip base={comeIn < 1 ? walk(f) : stand(f)} h={620} />}
        <Opp look={FRIENDS[1]} f={f} id="f52" x={1010} floor={1830} h={760} hR={[f2g[0] + 14, f2g[1] - 24]} />
        <Glass x={f2g[0]} y={f2g[1]} fill={0.8} s={lerp(1.5, 1.8, cheer)} />
        <Clink x={560} y={1400} f={f} at={8} />
      </>}
      hands={f < c(4)
        ? <><Glass x={mine[0]} y={mine[1]} s={lerp(GS0, 2.1, cheer)} fill={0.8} /><MyHand at={gripGlass(mine, lerp(GS0, 2.1, cheer), "R")} side="R" /></>
        : <MyGlassHand lift={lift} cover={interpolate(f, [c(4) + 2, c(4) + 10], [0, 1], cl)} />}
      ui={<Say line={SAY.jjan} lang={lang} x={560} y={1250} f={f} at={6} until={c(1)} />} />
  );
};

const S6: React.FC<SP> = ({ cb, f, lang }) => {
  // 고개를 다시 정면으로 → 규칙 카드 세 장 + 물음표. 내 손은 빈 잔을 쥐고 있음
  const L = lang === "es" ? ["GIRA", "2 MANOS", "NO TU VASO"] : ["TURN", "2 HANDS", "NOT YOURS"];
  const w = whip(f, 0, POCHA.turn, 0, 10);
  return (
    <View place={POCHA} pan={w.pan} blur={w.blur}
      world={<><Glass x={OPP_GLASS[0]} y={OPP_GLASS[1]} fill={0.3} s={1.1} /></>}
      hands={<><Glass x={G0[0]} y={G0[1]} s={GS0} fill={0} /><MyHand at={gripGlass(G0, GS0, "R")} side="R" /></>}
      ui={<>
        {[0, 1, 2].map((i) => <NumCard key={i} n={L[i]} x={210 + i * 330} y={900} f={f} at={4 + i * 6} s={0.72} hl={i === 1} />)}
        <NumCard n="?" x={540} y={1200} f={f} at={cbAt(cb, 1) + 4} s={0.9} hl />
      </>} />
  );
};

const SCENES = [S0, S1, S2, S3, S4, S5, S6];
const sfxOf = (i: number, cb: number[]): Fx[] => {
  const c = (k: number) => cbAt(cb, k);
  const end = cb[cb.length - 1];
  switch (i) {
    case 0: return [["pop", c(1) + 10, 0.3], ["thud", c(1) + 14, 0.45], ["whoosh", c(3), 0.5], ["ding", c(3) + 8, 0.4]];
    case 1: return [["pop", c(1), 0.35], ["pop", c(2), 0.35], ["whoosh", c(3), 0.5]];
    case 2: return [["whoosh", 0, 0.3], ["pop", 8, 0.25], ["ding", c(2), 0.4]];
    case 3: return [["pop", 6, 0.25], ["ding", c(1), 0.4]];
    case 4: return [["thud", c(1) + 9, 0.5], ["pop", c(1) + 8, 0.25], ["ding", end - 10, 0.45]];
    case 5: return [["ding", 8, 0.45], ["pop", c(2), 0.3], ["whoosh", c(4), 0.55]];
    case 6: return [["whoosh", 0, 0.3], ["pop", 4, 0.35], ["pop", 10, 0.35], ["pop", 16, 0.35], ["ding", c(1) + 4, 0.45]];
    default: return [];
  }
};

const ShotP: React.FC<{ i: number; lang: Lang }> = ({ i, lang }) => {
  const f = useCurrentFrame();
  const S = SCENES[i];
  return <S cb={CB.ep07[lang][i]} f={f} dur={EP07[lang].frames[i]} lang={lang} />;
};
export const Ep07Pov: React.FC<{ lang?: Lang }> = ({ lang = "en" }) => {
  const b = EP07[lang];
  const caps = b.caps as Cap[][];
  return (
    <AbsoluteFill style={{ background: "#2a1c24" }}>
      {caps.map((_, i) => (
        <Sequence key={i} from={b.starts[i]} durationInFrames={b.frames[i]}>
          <ShotP i={i} lang={lang} />
          {sfxOf(i, CB.ep07[lang][i]).map(([name, fr, vol], k) => (
            <Sequence key={k} from={Math.max(0, fr)} layout="none"><Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} /></Sequence>
          ))}
        </Sequence>
      ))}
      {caps.map((cs, i) => (
        <Sequence key={`c${i}`} from={b.starts[i]} durationInFrames={b.frames[i]} layout="none">
          {cs.map((c, k) => (
            <Sequence key={k} from={CB.ep07[lang][i][k]} durationInFrames={CB.ep07[lang][i][k + 1] - CB.ep07[lang][i][k]} layout="none"><Caption cap={c} /></Sequence>
          ))}
        </Sequence>
      ))}
      {b.VO.sentences.map((v, i) => (
        <Sequence key={v.id} from={b.starts[i]} layout="none"><Audio src={staticFile(v.file)} /></Sequence>
      ))}
      <TitleBar lang={lang} />
    </AbsoluteFill>
  );
};
