// 벼슬길 관직표 (2026-11-17, 대표님 "정1품부터 종9품까지 벼슬들 싹 다 데이터 모아서, 어디를 가면 어디까지 올라갈 수
// 있는지"). The real offices of Joseon as the 경국대전 sets them, grouped into the roads a career actually walked.
// Each road is a ladder from its entry office to the highest it leads to; a road's top is where that road ends
// (a 기술관 road stops at 정3품 당하, as it did). Rank index 0 = 종9품 … 17 = 정1품.

export const RANK_NAME = [
  "종9품", "정9품", "종8품", "정8품", "종7품", "정7품", "종6품", "정6품", "종5품",
  "정5품", "종4품", "정4품", "종3품", "정3품", "종2품", "정2품", "종1품", "정1품",
] as const;

// 정3품 당상 (통정대부) sits above 정3품 당하 within the same rank; it is written as its own step in the ladders.
export type Office = { rank: number; name: string; dangsang?: true };

export type Track =
  | "jo" // 의정부와 육조 (나라 살림의 큰길)
  | "eon" // 사헌부, 사간원 (언관)
  | "hong" // 홍문관 (임금의 학문)
  | "seong" // 성균관 (나라의 학교)
  | "suryeong" // 지방관 (수령에서 관찰사)
  | "hun" // 훈련도감 (군영)
  | "byeon" // 변방 병마, 수군
  | "podo" // 포도청
  | "gwansang" // 관상감
  | "naeui" // 내의원
  | "yeok" // 사역원
  // 대표님 12/12 "벼슬 종류를 늘릴 수 있는 최대": more roads, each a real office ladder.
  | "seungjeong" // 승정원 (임금의 비서)
  | "uigeum" // 의금부 (임금 직속 옥사)
  | "gyujang" // 규장각 (임금의 서고)
  | "sugun" // 수군 (삼도수군통제영)
  | "eoyeong" // 어영청 (임금 호위 군영)
  | "jeonui" // 전의감 (의학 교육과 약재)
  | "hyemin" // 혜민서 (백성 의료)
  | "dohwa" // 도화서 (화원)
  | "jangak" // 장악원 (악사, 잡직)
  | "yul" // 형조 율학 (율관)
  | "san"; // 호조 산학 (산원)

// 육조 가운데 어느 조로 가는지는 사주로: 관성 이조, 재성 호조, 인성 예조, 편관 병조, 상관 형조, 식신 공조.
export type Jo = "이조" | "호조" | "예조" | "병조" | "형조" | "공조";

export const TRACK: Record<Track, { name: string; line: string; ladder: Office[] }> = {
  jo: {
    name: "의정부와 육조",
    line: "나라 살림을 맡는 큰길. 정승까지 이어지는 유일한 길이옵니다",
    ladder: [
      { rank: 0, name: "승문원 부정자" },
      { rank: 1, name: "승문원 정자" },
      { rank: 3, name: "승문원 저작" },
      { rank: 5, name: "승문원 박사" },
      { rank: 7, name: "{조} 좌랑" },
      { rank: 9, name: "{조} 정랑" },
      { rank: 11, name: "의정부 사인" },
      { rank: 13, name: "승정원 동부승지", dangsang: true },
      { rank: 13, name: "승정원 도승지", dangsang: true },
      { rank: 14, name: "{조} 참판" },
      { rank: 15, name: "{조} 판서" },
      { rank: 16, name: "의정부 좌찬성" },
      { rank: 17, name: "우의정" },
      { rank: 17, name: "좌의정" },
      { rank: 17, name: "영의정" },
    ],
  },
  eon: {
    name: "사헌부와 사간원",
    line: "임금과 대신의 잘못을 따지는 언관의 길",
    ladder: [
      { rank: 1, name: "예문관 검열" },
      { rank: 3, name: "예문관 대교" },
      { rank: 5, name: "예문관 봉교" },
      { rank: 7, name: "사간원 정언" },
      { rank: 9, name: "사간원 헌납" },
      { rank: 9, name: "사헌부 지평" },
      { rank: 11, name: "사헌부 장령" },
      { rank: 12, name: "사헌부 집의" },
      { rank: 13, name: "사간원 대사간", dangsang: true },
      { rank: 14, name: "사헌부 대사헌" },
    ],
  },
  hong: {
    name: "홍문관",
    line: "임금의 학문을 돕는 옥당. 글로 이름을 남기는 길",
    ladder: [
      { rank: 1, name: "홍문관 정자" },
      { rank: 3, name: "홍문관 저작" },
      { rank: 5, name: "홍문관 박사" },
      { rank: 6, name: "홍문관 부수찬" },
      { rank: 7, name: "홍문관 수찬" },
      { rank: 8, name: "홍문관 부교리" },
      { rank: 9, name: "홍문관 교리" },
      { rank: 10, name: "홍문관 부응교" },
      { rank: 11, name: "홍문관 응교" },
      { rank: 12, name: "홍문관 전한" },
      { rank: 13, name: "홍문관 직제학" },
      { rank: 13, name: "홍문관 부제학", dangsang: true },
      { rank: 14, name: "홍문관 제학" },
      { rank: 15, name: "홍문관 대제학" },
    ],
  },
  seong: {
    name: "성균관",
    line: "나라의 인재를 기르는 학교, 스승의 길",
    ladder: [
      { rank: 0, name: "성균관 학유" },
      { rank: 1, name: "성균관 학록" },
      { rank: 3, name: "성균관 학정" },
      { rank: 5, name: "성균관 박사" },
      { rank: 7, name: "성균관 전적" },
      { rank: 9, name: "성균관 직강" },
      { rank: 11, name: "성균관 사예" },
      { rank: 12, name: "성균관 사성" },
      { rank: 13, name: "성균관 대사성", dangsang: true },
    ],
  },
  suryeong: {
    name: "지방관",
    line: "고을을 맡아 백성을 직접 다스리는 길",
    ladder: [
      { rank: 0, name: "능참봉" },
      { rank: 6, name: "찰방" },
      { rank: 6, name: "현감" },
      { rank: 8, name: "현령" },
      { rank: 10, name: "군수" },
      { rank: 12, name: "도호부사" },
      { rank: 13, name: "목사", dangsang: true },
      { rank: 14, name: "관찰사" },
      { rank: 15, name: "한성부 판윤" },
    ],
  },
  hun: {
    name: "훈련도감",
    line: "한양을 지키는 군영, 군사를 길러 내는 길",
    ladder: [
      { rank: 0, name: "훈련도감 초관" },
      { rank: 6, name: "훈련도감 종사관" },
      { rank: 10, name: "훈련도감 파총" },
      { rank: 13, name: "훈련도감 천총", dangsang: true },
      { rank: 14, name: "훈련도감 중군" },
      { rank: 14, name: "훈련대장" },
      { rank: 15, name: "오위도총부 도총관" },
    ],
  },
  byeon: {
    name: "변방의 병마",
    line: "국경과 바다를 지키는 장수의 길",
    ladder: [
      { rank: 0, name: "권관" },
      { rank: 6, name: "병마절제도위" },
      { rank: 12, name: "병마첨절제사" },
      { rank: 14, name: "병마절도사" },
    ],
  },
  podo: {
    name: "포도청",
    line: "한양의 도적을 잡는 길",
    ladder: [
      { rank: 0, name: "포도청 부장" },
      { rank: 6, name: "포도청 종사관" },
      { rank: 14, name: "포도대장" },
    ],
  },
  gwansang: {
    name: "관상감",
    line: "하늘을 살피고 날을 고르는 기술관의 길. 정 훈도도 이곳 사람이옵니다",
    ladder: [
      { rank: 0, name: "관상감 참봉" },
      { rank: 1, name: "관상감 명과학 훈도" },
      { rank: 2, name: "관상감 봉사" },
      { rank: 4, name: "관상감 직장" },
      { rank: 6, name: "관상감 주부" },
      { rank: 8, name: "관상감 판관" },
      { rank: 10, name: "관상감 첨정" },
      { rank: 12, name: "관상감 부정" },
      { rank: 13, name: "관상감 정" },
    ],
  },
  naeui: {
    name: "내의원",
    line: "임금의 몸을 돌보는 의관의 길",
    ladder: [
      { rank: 0, name: "내의원 참봉" },
      { rank: 1, name: "내의원 부봉사" },
      { rank: 2, name: "내의원 봉사" },
      { rank: 4, name: "내의원 직장" },
      { rank: 6, name: "내의원 주부" },
      { rank: 8, name: "내의원 판관" },
      { rank: 10, name: "내의원 첨정" },
      { rank: 13, name: "내의원 정" },
    ],
  },
  yeok: {
    name: "사역원",
    line: "외국 말을 맡아 사신을 따르는 역관의 길",
    ladder: [
      { rank: 0, name: "사역원 참봉" },
      { rank: 1, name: "사역원 훈도" },
      { rank: 2, name: "사역원 봉사" },
      { rank: 4, name: "사역원 직장" },
      { rank: 6, name: "사역원 주부" },
      { rank: 8, name: "사역원 판관" },
      { rank: 10, name: "사역원 첨정" },
      { rank: 12, name: "사역원 부정" },
      { rank: 13, name: "사역원 정" },
    ],
  },
  // Sources (12/12): 한국민족문화대백과사전 and 조선왕조실록사전 entries for each office; 경국대전 ranks, 의금부 도사 종5품
  // (경국대전), 규장각 제학 종1~정2품 (written 정2품), 직제학 종2~정3품 당상 (written 정3품 당상), 직각 정3~종6품 (entry 종6품).
  seungjeong: {
    name: "승정원",
    line: "임금의 말을 받아 적고 전하는 비서의 길",
    ladder: [
      { rank: 5, name: "승정원 주서" },
      { rank: 13, name: "승정원 동부승지", dangsang: true },
      { rank: 13, name: "승정원 우부승지", dangsang: true },
      { rank: 13, name: "승정원 좌부승지", dangsang: true },
      { rank: 13, name: "승정원 우승지", dangsang: true },
      { rank: 13, name: "승정원 좌승지", dangsang: true },
      { rank: 13, name: "승정원 도승지", dangsang: true },
    ],
  },
  uigeum: {
    name: "의금부",
    line: "임금의 명으로 나라의 큰 죄인을 다스리는 길",
    ladder: [
      { rank: 8, name: "의금부 도사" },
      { rank: 10, name: "의금부 경력" },
      { rank: 14, name: "동지의금부사" },
      { rank: 15, name: "지의금부사" },
      { rank: 16, name: "판의금부사" },
    ],
  },
  gyujang: {
    name: "규장각",
    line: "임금의 책과 글을 지키는 학자의 길",
    ladder: [
      { rank: 1, name: "규장각 대교" },
      { rank: 6, name: "규장각 직각" },
      { rank: 13, name: "규장각 직제학", dangsang: true },
      { rank: 15, name: "규장각 제학" },
    ],
  },
  sugun: {
    name: "수군",
    line: "바다를 지키는 수군 장수의 길",
    ladder: [
      { rank: 0, name: "권관" },
      { rank: 10, name: "수군만호" },
      { rank: 12, name: "수군첨절제사" },
      { rank: 13, name: "수군절도사", dangsang: true },
      { rank: 14, name: "삼도수군통제사" },
    ],
  },
  eoyeong: {
    name: "어영청",
    line: "임금을 지키는 군영의 길",
    ladder: [
      { rank: 0, name: "어영청 초관" },
      { rank: 10, name: "어영청 파총" },
      { rank: 13, name: "어영청 천총" },
      { rank: 14, name: "어영청 중군" },
      { rank: 14, name: "어영대장" },
    ],
  },
  jeonui: {
    name: "전의감",
    line: "의원을 길러 내고 약재를 맡는 의관의 길",
    ladder: [
      { rank: 0, name: "전의감 참봉" },
      { rank: 1, name: "전의감 부봉사" },
      { rank: 2, name: "전의감 봉사" },
      { rank: 4, name: "전의감 직장" },
      { rank: 6, name: "전의감 주부" },
      { rank: 8, name: "전의감 판관" },
      { rank: 10, name: "전의감 첨정" },
      { rank: 12, name: "전의감 부정" },
      { rank: 13, name: "전의감 정" },
    ],
  },
  hyemin: {
    name: "혜민서",
    line: "가난한 백성의 병을 고치는 의원의 길",
    ladder: [
      { rank: 0, name: "혜민서 참봉" },
      { rank: 2, name: "혜민서 봉사" },
      { rank: 4, name: "혜민서 직장" },
      { rank: 6, name: "혜민서 주부" },
    ],
  },
  dohwa: {
    name: "도화서",
    line: "붓 하나로 임금의 얼굴과 나라의 행사를 그리는 화원의 길",
    ladder: [
      { rank: 0, name: "도화서 회사" },
      { rank: 2, name: "도화서 화사" },
      { rank: 4, name: "도화서 선회" },
      { rank: 6, name: "도화서 선화" },
    ],
  },
  jangak: {
    name: "장악원",
    line: "궁중 음악을 연주하고 가르치는 악사의 길",
    ladder: [
      { rank: 0, name: "장악원 부전성" },
      { rank: 1, name: "장악원 전성" },
      { rank: 2, name: "장악원 부전음" },
      { rank: 3, name: "장악원 전음" },
      { rank: 4, name: "장악원 부전율" },
      { rank: 5, name: "장악원 전율" },
      { rank: 6, name: "장악원 부전악" },
      { rank: 7, name: "장악원 전악" },
    ],
  },
  yul: {
    name: "형조 율학",
    line: "법을 풀어 죄의 무게를 정하는 율관의 길",
    ladder: [
      { rank: 0, name: "형조 검률" },
      { rank: 1, name: "형조 율학훈도" },
      { rank: 2, name: "형조 심률" },
      { rank: 4, name: "형조 명률" },
      { rank: 6, name: "형조 율학교수" },
    ],
  },
  san: {
    name: "호조 산학",
    line: "나라 살림을 셈하는 산원의 길",
    ladder: [
      { rank: 0, name: "호조 회사" },
      { rank: 1, name: "호조 산학훈도" },
      { rank: 2, name: "호조 계사" },
      { rank: 4, name: "호조 산사" },
      { rank: 6, name: "호조 산학교수" },
    ],
  },
};

export const TRACKS = Object.keys(TRACK) as Track[];

export const officeName = (o: Office, jo: Jo) => o.name.replace("{조}", jo);
export const rankLabel = (o: Office) => `${RANK_NAME[o.rank]}${o.dangsang ? " 당상" : ""}`;

// Moving to another road keeps the rank: the highest step of the new ladder not above the rank now held.
export function sameRankIndex(to: Track, rank: number): number {
  const l = TRACK[to].ladder;
  let i = 0;
  for (let k = 0; k < l.length; k++) if (l[k].rank <= rank) i = k;
  return i;
}
