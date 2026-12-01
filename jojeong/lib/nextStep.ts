// Every free page ends on the question it leaves ("삼재면 올해 어떡해?") and one step that answers it: a free
// page first where there is one, the paid report after (무료 → 무료 → 유료). The pages and their steps live here,
// so a new free page is one more line. Each click is counted as `to:<from>` as well as `to_saju`, for the
// owner's dashboard (which page actually sends people on).
export const STEP_FROM = ["king", "court", "minister", "sinbun", "reading", "gukjeong", "ranking", "samjae", "today", "ilju", "column", "sinsal", "byeoseul", "myeongdang", "yaksok"] as const;
export type StepFrom = (typeof STEP_FROM)[number];
// The free pages that carry a result card to save or send (components/SaveCard.tsx), counted per page.
export const SHARE_FROM: StepFrom[] = ["sinbun", "reading", "ilju", "sinsal"];
export const isStepFrom = (v: unknown): v is StepFrom => STEP_FROM.includes(v as StepFrom);

export const STEP_LABEL: Record<StepFrom, string> = {
  king: "왕이 될 사주 첫 화면",
  court: "조정 (전하)",
  minister: "신하 결과",
  sinbun: "조선 신분 감정",
  reading: "무료 사주 분석",
  gukjeong: "2026 신년 운세",
  ranking: "이달의 일주 랭킹",
  samjae: "삼재",
  today: "오늘의 운세",
  ilju: "60일주 사전",
  column: "사주 이야기 (칼럼)",
  sinsal: "신살 유형 테스트",
  byeoseul: "벼슬길",
  myeongdang: "내 사주 명당",
  yaksok: "약속 명당",
};

export type Step = { href: string; title: string; line?: string; seal?: string; kicker?: string; free?: boolean };
export type Steps = { ask?: string; main: Step; more?: Step[] };

const q = (query?: string) => (query ? `?${query}` : "");

// The fixed ones; the court pages build theirs from the chart (lib/gameBridge.ts).
export const STEPS = {
  king: (): Steps => ({
    ask: "명과학 훈도가 지금도 봐 드리는 것",
    main: { href: "/reports/sinbun", seal: "身分", kicker: "무료", title: "조선 신분 감정", line: "조선에 태어났다면 나는 양반? 상민? 그 한평생", free: true },
    more: [
      { href: "/reports/pyeongsaeng", title: "평생 사주" },
      { href: "/reports/gunghap", title: "궁합" },
      { href: "/reports/taekil", title: "택일" },
    ],
  }),
  sinbun: (query?: string): Steps => ({
    ask: "조선의 나 다음엔, 내 살은?",
    main: { href: "/sinsal", seal: "神煞", kicker: "무료", title: "나는 어떤 살의 사람일까, 신살 유형 테스트", line: "20가지 살 유형 중 내 유형과 100명 중 몇 명인지", free: true },
    more: [
      { href: `/reports/gukjeong${q(query)}`, title: "내 사주 무료 풀이" },
      { href: `/reports/pyeongsaeng${q(query)}`, title: "평생 사주" },
    ],
  }),
  samjae: (year: number): Steps => ({
    ask: "삼재는 띠 한 글자만 보는 풀이예요",
    main: { href: "/reports/gukjeong", seal: "八字", kicker: "무료", title: `여덟 글자로 보는 내 ${year}년 운세`, line: "삼재인지보다, 내 사주에 올해가 어떤 해인지", free: true },
    more: [{ href: `/reports/yeonun?y=${year + 1}`, title: `${year + 1}년 미리 보기` }],
  }),
  ranking: (year: number, known: boolean): Steps =>
    known
      ? {
          ask: "일주는 여덟 글자 중 두 글자예요",
          main: { href: `/reports/yeonun?y=${year}`, seal: "年", kicker: "연운", title: `내 사주 전체로 보는 ${year}년, 달마다`, line: "한 해 판정과 좋은 달, 조심할 달은 무료로 먼저", free: true },
          more: [{ href: "/reports/pyeongsaeng", title: "무료 사주 분석" }],
        }
      : {
          ask: "내 일주를 모르겠다면",
          main: { href: "/reports/pyeongsaeng", seal: "日柱", kicker: "무료", title: "생년월일만 넣으면 바로 알려 드려요", line: "내 일주와 이번 달 순위, 사주 분석까지", free: true },
        },
  // 신살 are marks laid over the chart: the step is the chart itself.
  sinsal: (): Steps => ({
    ask: "살은 여덟 글자 위에 얹힌 표시예요",
    main: { href: "/reports/sinbun", seal: "身分", kicker: "무료", title: "조선에 태어났다면 나는? 내 호패 받기", line: "백 가지가 넘는 삶 가운데 하나, 상아부터 나무까지 다섯 가지 호패로", free: true },
    more: [{ href: "/reports/gukjeong", title: "내 사주 무료 풀이" }, { href: "/reports/pyeongsaeng", title: "평생 사주" }],
  }),
  // The land fills what the chart lacks: the step is the chart itself, read in full.
  myeongdang: (): Steps => ({
    ask: "왜 하필 그 기운이 모자랄까요",
    main: { href: "/reports/pyeongsaeng", seal: "八字", kicker: "무료", title: "내 사주 전체 보기, 무엇이 많고 무엇이 모자란지", line: "성향 지도, 돈과 사랑과 일 판정, 10년 흐름까지", free: true },
    more: [{ href: "/reports/taekil", title: "이사 날짜 잡기 (택일)" }, { href: "/sinsal", title: "신살 유형 테스트" }],
  }),
  // Where to meet leads on to where to live.
  yaksok: (): Steps => ({
    ask: "만날 곳 다음엔, 살 곳은?",
    main: { href: "/myeongdang", seal: "明堂", kicker: "무료", title: "내 사주 명당, 우리 지역에서 나와 맞는 동네", line: "사는 곳 근처 1위 동네와 그 안의 동까지", free: true },
    more: [{ href: "/reports/gunghap", title: "궁합" }],
  }),
  // A day pillar is two of the eight characters: the step is the other six.
  ilju: (name: string): Steps => ({
    ask: `같은 ${name}라도 여덟 글자가 다르면 다른 사람이에요`,
    main: { href: "/reports/pyeongsaeng", seal: "八字", kicker: "무료", title: "나머지 여섯 글자까지, 내 사주 전체 보기", line: "성향 지도, 돈, 사랑, 일 판정, 10년 흐름까지", free: true },
    more: [{ href: "/reports/gunghap", title: "궁합" }, { href: "/ranking", title: "이달의 일주 랭킹" }],
  }),
};
