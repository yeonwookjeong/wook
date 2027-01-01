// 새해 덕담 카드 (대표님 2027-01-01): the free New Year's greeting at /deokdam, with its 복주머니 notice and top strip.
// Every greeting is in this file, so the owner can change a line here and nowhere else:
//   TTI_WORDS     띠 12종, for a card made from a name and a 띠 alone
//   STEM_WORDS    일간 10종, the first half of a 일주 card
//   BRANCH_WORDS  일지 12종, the one line that follows it (10 × 12, of which 60 are real 일주)
// These are wishes, not a reading: nothing here says what will happen, and the paid reports share none of it.

// The notice and the strip: 1 to 3 January, Korean time. The page itself: until the end of January.
const POP_FROM = Date.parse("2026-12-31T15:00:00Z");
const POP_UNTIL = Date.parse("2027-01-03T15:00:00Z");
const PAGE_UNTIL = Date.parse("2027-01-31T15:00:00Z");
export const bokjuOn = (now = Date.now()) => now >= POP_FROM && now < POP_UNTIL;
export const deokdamOpen = (now = Date.now()) => now < PAGE_UNTIL;

// The two pictures (그림 대표님): the notice's, 4:3, and the card's background, 3:4 with an empty middle.
export const DEOKDAM_ART = { popup: "/deokdam/popup.webp", card: "/deokdam/card.webp" };
// How every card ends, whoever it is for.
export const DEOKDAM_WISH = "올 한 해, 바라는 일마다 이루시옵소서";

// What a card sent to a friend says: the sender picks one, since nobody knows the friend's 띠 or birth date. The link
// carries only its number (?w=). The first is what goes when nothing is picked. Order is the address: add at the end.
export const SEND_WISHES: { label: string; text: string }[] = [
  { label: "만사형통", text: "바라는 일마다 이루시옵소서. 어려운 일은 비켜 가고, 반가운 일은 먼저 찾아오시옵소서." },
  { label: "건강", text: "아픈 데 없이 지내시옵소서. 밥맛도 좋고 잠도 달고, 아침마다 몸이 가벼우시옵소서." },
  { label: "재물", text: "지갑이 두둑하시옵소서. 들어올 돈은 제때 들어오고, 나갈 돈은 줄어드시옵소서." },
  { label: "인연", text: "사람 복이 넘치시옵소서. 마음 맞는 이는 가까이 오고, 웃으며 마주 앉는 날이 많으시옵소서." },
  { label: "일", text: "애쓴 만큼 인정받으시옵소서. 하는 일은 술술 풀리고, 이름값은 쑥쑥 오르시옵소서." },
  { label: "합격", text: "기다리던 소식을 들으시옵소서. 공들인 시간이 빛을 보고, 마침내 활짝 웃으시옵소서." },
];
export const wishNo = (v: unknown) => (typeof v === "string" && /^\d$/.test(v) && Number(v) < SEND_WISHES.length ? Number(v) : 0);

// The sender's own words under the greeting, one line and optional. Kept in the store, never in the address (an address
// ends up in visit logs). No links, no numbers to call: the page is ours and the words are a stranger's.
export const LINE_MAX = 30;
export const tidyLine = (v: unknown) => (typeof v === "string" ? v.replace(/[\p{C}\u2028\u2029]/gu, " ").replace(/\s+/g, " ").trim() : "");
export function lineError(line: string): string | null {
  if ([...line].length > LINE_MAX) return `${LINE_MAX}자까지 적을 수 있사옵니다.`;
  if (/:\/\/|www\.|[a-z0-9-]\.[a-z]{2,}|@|(\d[\s.\-]*){8,}/i.test(line)) return "링크나 연락처는 담을 수 없사옵니다.";
  return null;
}

export const TTI = ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"] as const;

export const TTI_WORDS: string[] = [
  "작은 것도 놓치지 않는 눈을 지니셨지요. 올해는 그 눈에 반가운 일이 먼저 들어오시옵소서.",
  "묵묵히 갈아 온 밭이 있지요. 올해는 애쓴 만큼 거두는 기쁨이 크시옵소서.",
  "앞장서느라 뒤돌아볼 틈이 없었지요. 올해는 뒤에서 밀어 주는 손이 든든하시옵소서.",
  "남의 마음을 먼저 살펴 오셨지요. 올해는 그대 마음을 먼저 알아주는 사람이 곁에 많으시옵소서.",
  "꿈이 큰 만큼 기다림도 길었지요. 올해는 그 꿈에 성큼 가까워지시옵소서.",
  "말없이 깊이 생각해 오셨지요. 올해는 그 생각이 빛을 보는 날이 많으시옵소서.",
  "쉬지 않고 달려오셨지요. 올해는 달린 만큼 웃고 웃은 만큼 쉬시옵소서.",
  "올해는 그대의 해이옵니다. 다정하게 베푼 마음이 고스란히 돌아오는 한 해 되시옵소서.",
  "재주가 많아 부르는 데도 많았지요. 올해는 그 재주로 제값을 받으시옵소서.",
  "맡은 일을 반듯하게 해내 오셨지요. 올해는 애쓴 티가 나고 칭찬도 넉넉히 받으시옵소서.",
  "한번 믿은 사람을 끝까지 지켜 오셨지요. 올해는 그대 곁을 지켜 주는 사람이 늘어나시옵소서.",
  "가진 것을 나눌 줄 아셨지요. 올해는 나눈 것보다 더 많이 채워지시옵소서.",
];

// 갑을병정무기경신임계.
export const STEM_WORDS: string[] = [
  "그대는 곧게 선 큰 나무이옵니다. 올해는 뻗은 가지마다 꽃이 피고, 그 그늘에 좋은 사람이 모이시옵소서.",
  "그대는 바람에 휘어도 꺾이지 않는 풀꽃이옵니다. 올해는 볕 드는 자리에서 마음껏 피어나시옵소서.",
  "그대는 하늘에 뜬 해이옵니다. 올해는 남을 비추느라 애쓴 만큼 그대 앞길도 환하시옵소서.",
  "그대는 어두울수록 빛나는 촛불이옵니다. 올해는 그 불빛을 알아보고 찾아오는 이가 많으시옵소서.",
  "그대는 듬직한 큰 산이옵니다. 올해는 지고 온 짐을 내려놓고, 멀리 트인 경치를 누리시옵소서.",
  "그대는 무엇이든 길러 내는 밭이옵니다. 올해는 뿌린 씨앗마다 싹이 트고, 그대 몫도 넉넉하시옵소서.",
  "그대는 단단한 쇠이옵니다. 올해는 두드려 온 날들이 쓸모가 되어, 이름값을 톡톡히 하시옵소서.",
  "그대는 곱게 다듬은 보석이옵니다. 올해는 그 빛을 알아보는 눈 밝은 사람을 만나시옵소서.",
  "그대는 깊고 너른 강물이옵니다. 올해는 막혔던 물길이 트여, 가고 싶던 데까지 시원하게 흐르시옵소서.",
  "그대는 메마른 땅을 적시는 단비이옵니다. 올해는 남몰래 베푼 마음만큼 고맙다는 말을 많이 들으시옵소서.",
];

// 자축인묘진사오미신유술해.
export const BRANCH_WORDS: string[] = [
  "발밑에 맑은 샘이 있으니, 지칠 때마다 쉬어 갈 곳이 마르지 않으시옵소서.",
  "곳간을 깔고 앉았으니, 차곡차곡 모은 것이 든든한 밑천이 되시옵소서.",
  "새벽 숲을 딛고 섰으니, 새로 시작하는 일마다 발걸음이 가벼우시옵소서.",
  "봄 풀밭을 딛고 섰으니, 사람을 만나는 자리마다 웃을 일이 돋아나시옵소서.",
  "물 머금은 땅을 딛고 섰으니, 품은 뜻이 마르지 않고 크게 자라시옵소서.",
  "따뜻한 아궁이를 곁에 두었으니, 집안에 온기가 식지 않으시옵소서.",
  "한낮의 볕을 딛고 섰으니, 하고 싶던 일을 환하게 펼치시옵소서.",
  "올해와 같은 양의 자리에 앉았으니, 한 해가 내 집처럼 편안하시옵소서.",
  "길목에 자리를 잡았으니, 오가는 길마다 반가운 소식을 만나시옵소서.",
  "잘 익은 술독을 곁에 두었으니, 공들인 일이 알맞게 익어 제맛을 내시옵소서.",
  "가을걷이 마친 들을 지키니, 애써 거둔 것을 두루 누리시옵소서.",
  "큰 바다를 곁에 두었으니, 들어오는 복이 넓고 깊으시옵소서.",
];

const STEM_KO = "갑을병정무기경신임계";
const BRANCH_KO = "자축인묘진사오미신유술해";

export type DeokdamCard = { name: string } & ({ kind: "tti"; tti: number } | { kind: "ilju"; stem: number; branch: number });

// What a card says: whom it is for, and its one or two sentences.
export function deokdamText(c: DeokdamCard): { to: string; lines: string[] } {
  if (c.kind === "tti") return { to: `${TTI[c.tti]}띠인 그대에게`, lines: [TTI_WORDS[c.tti]] };
  return { to: `${STEM_KO[c.stem]}${BRANCH_KO[c.branch]}일주인 그대에게`, lines: [STEM_WORDS[c.stem], BRANCH_WORDS[c.branch]] };
}
