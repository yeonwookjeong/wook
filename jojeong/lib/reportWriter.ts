import "server-only";
import { createHash } from "node:crypto";
import Anthropic from "@anthropic-ai/sdk";
import { GoogleGenAI, ThinkingLevel } from "@google/genai";
import { chartBrief as chartBriefOf, nextYearBrief, pairBrief } from "./brief";
import { isEngine2 } from "./patterns";
import { coupleBrief, gunghapAvg, gunghapScore } from "./couple";
import { coupleBriefV1 } from "./coupleLegacy";
import { decodePerson, profileOf, RELATIONS, relationOf } from "./pairToken";
import { ADULT_ONLY, FIXED_RELATION, isAdult, isPair, productById, YEONUN_PAST_TOC, type ProductId } from "./products";
import { intimacyBrief } from "./intimacy";
import { reunionBrief } from "./reunion";
import { bondOf } from "./bond";
import { pairYears, pairYearsBrief, REL_OF } from "./pairYears";
import type { Relation } from "./relations";
import type { Person } from "./pairToken";
import { freeBrief } from "./freeReading";
import { decadeBrief, decadeOf, domainBrief, isDomain } from "./domains";
import { newYearOf, reportYear, sajuYear, thisYear, yearOf, yearName, yeonunBrief } from "./yeonun";
import { chaptersForRel, focusForRel, NEW_YEAR_CHAPTER, PROMPT_NOW, SPECS, systemPromptFor, userPrompt, yearChaptersFor, type PromptVersion } from "./reportPrompts";
import { dayStart, KINDS, parseSearch, pickDays, searchDay, taekilBrief } from "./taekil";
import type { Gender } from "./profile";
import type { Profile } from "./profile";
import type { Pillars } from "./saju";
import { getProfile } from "./store";
import type { Usage } from "./aiCost";
import { courtOfReader, subjectFor } from "./subject";

// Written reports: the engine's chart brief goes to a language model, which writes the reading in 정 훈도's
// voice. Each report is written once per unique input and cached.
//
// The model is picked by REPORT_MODEL: "claude-…" (ANTHROPIC_API_KEY) or "gemini-…" (GEMINI_API_KEY). Unset,
// it follows whichever key is present, Claude first.
export const REPORT_MODEL =
  process.env.REPORT_MODEL ?? (process.env.ANTHROPIC_API_KEY || !process.env.GEMINI_API_KEY ? "claude-opus-5" : "gemini-3.8-flash");
const isGemini = REPORT_MODEL.startsWith("gemini");
export const aiEnabled = () =>
  Boolean(isGemini ? process.env.GEMINI_API_KEY : process.env.ANTHROPIC_API_KEY) || process.env.REPORT_MOCK === "1";

export type ReportJob = { key: string; system: string; prompt: string; title: string; modern: boolean };
export type JobRequest = { product: string; court?: string; m?: string; t?: string; a?: string; b?: string; rel?: string; p?: string; kind?: string; from?: string; n?: string; d?: string; y?: string };

// `v`: which prompt writes it. v5 is kept only to find the reports bought before v6, so they open as they were read.
// `oldBrief`: the three-grade life flow the writer was told before the five grades (see app/api/report/route.ts).
// `at`: when it was bought (ms). The 연운 speaks of its year from the year it was bought in ("이미 지난 해다(지금은
// 2026년)"), so a report bought in 2026 keeps that wording, and so its key, after the new year. Unset: now.
// `at`: when it was bought (the year it is read for). `readAt`: the moment its charts are read as of, the same
// unless the owner had it written again (lib/pay.ts rewriteReport).
export async function jobFor(req: JobRequest, v: PromptVersion = PROMPT_NOW, oldBrief = false, at?: number, readAt = at): Promise<ReportJob | { error: string; status: number }> {
  const nowYear = thisYear(at === undefined ? undefined : new Date(at));
  // The year the charts are read for (lib/yeonun.ts reportYear): bought in 2026, the brief stays 2026's, and so its key.
  const briefYear = reportYear(at);
  // Bought before ENGINE2_SINCE: each chart is read as it was then, so the pinned text is found under its key.
  const v2 = isEngine2(readAt);
  const chartBrief = (name: string, p: Pillars, profile: Profile | null, y: number, lover = true) => chartBriefOf(name, p, profile, y, lover, v2);
  const product = productById(req.product);
  const spec = product && SPECS[v][product.id as ProductId];
  // A free report is never written (no spec either): free means no AI cost.
  if (!product || product.free || !spec) return { error: "없는 보고서예요.", status: 404 };

  // 평생 사주 bought from CH11_SINCE between September and 입춘: little of 올해 is left, so chapter 11 (지금 어디쯤인가)
  // reads the coming year too, from its own brief. A report bought before keeps its prompt, and so its key.
  const boughtAt = at ?? Date.now();
  const ny = product.id === "pyeongsaeng" && (v === "v8" || v === "v9") && boughtAt >= CH11_SINCE ? newYearOf(new Date(boughtAt)) : null;
  const ch11Year = ny !== null && ny > briefYear ? ny : null;
  const nextBrief = (p: Pillars, profile: Profile | null) => (ch11Year !== null ? [nextYearBrief(p, profile, ch11Year)].filter(Boolean) : []);

  let subjectLine = "";
  let briefs = "";
  if (product.id === "taekil") {
    // The computed days and the chart(s): the writer explains the choice, it does not choose.
    const found = parseSearch(req.kind, req.from, req.n, false);
    const a = decodePerson(req.a);
    const b = found && KINDS[found.kind].people === 2 ? decodePerson(req.b) : null;
    if (!found || !a || (KINDS[found.kind].people === 2 && !b)) return { error: "날짜 조건을 다시 골라 주세요.", status: 400 };
    const days = pickDays(found.kind, b ? [a, b] : [a], found.from, found.n, dayStart(searchDay(req.d)));
    subjectLine = `[대상] 읽는 사람: ${a.name} ('${a.name}님'이라 부를 것)${b ? ` / 함께하는 사람: ${b.name}` : ""} / 택일: ${KINDS[found.kind].title}`;
    briefs = [
      chartBrief(a.name, a.pillars, profileOf(a), briefYear),
      ...(b ? [chartBrief(b.name, b.pillars, profileOf(b), briefYear), coupleBriefV1(a, b)] : []),
      taekilBrief(found.kind, days, found.label),
    ].join("\n\n");
  } else if (isPair(product)) {
    // Two people carried in the link (lib/pairToken.ts), no court needed.
    const a = decodePerson(req.a);
    const b = decodePerson(req.b);
    if (!a || !b) return { error: "두 사람의 사주를 다시 입력해 주세요.", status: 400 };
    if (ADULT_ONLY.includes(product.id) && !(isAdult(a.birthYear) && isAdult(b.birthYear)))
      return { error: "만 19세 이상 두 사람만 볼 수 있는 보고서예요.", status: 403 };
    const rel = FIXED_RELATION[product.id] ?? relationOf(req.rel);
    subjectLine =
      product.id === "jaehoe"
        ? `[대상] 읽는 사람: ${a.name} ('${a.name}님'이라 부를 것) / 헤어진 상대: ${b.name}`
        : `[대상] 읽는 사람: ${a.name} ('${a.name}님'이라 부를 것) / 상대: ${b.name} / 관계: ${RELATIONS[rel]}`;
    briefs = [
      chartBrief(a.name, a.pillars, profileOf(a), briefYear, REL_OF[rel] === "연인"),
      chartBrief(b.name, b.pillars, profileOf(b), briefYear, REL_OF[rel] === "연인"),
      pairBrief(a.name, a.pillars, b.name, b.pillars, product.id === "gunghap" && v2 ? { score: gunghapScore(a, b, REL_OF[rel]), avg: gunghapAvg(a, b, REL_OF[rel]) } : undefined),
      // 궁합 reads the relation, and from v8 tells the years once, by its ten-year table (pairBriefs). The other pair
      // reports keep the frozen brief, so what was written for them opens unchanged (lib/coupleLegacy.ts).
      product.id === "gunghap"
        ? coupleBrief(a, b, briefYear, REL_OF[rel], !(v === "v8" || v === "v9"), v2)
        : product.id === "jaehoe"
          ? coupleBriefV1(a, b, briefYear)
          : coupleBriefV1(a, b),
      // v8 궁합: the two people's ten years and six months, as the report's pictures show them.
      ...(product.id === "gunghap" && (v === "v8" || v === "v9") ? pairBriefs(a, b, rel, nowYear, at ?? Date.now()) : []),
      ...(product.id === "sokgunghap" ? [intimacyBrief(a, b)] : []),
      ...(product.id === "jaehoe" ? [reunionBrief(a, b, sajuYear(at === undefined ? undefined : new Date(at)), at ?? Date.now())] : []),
    ].join("\n\n");
  } else if (product.id === "gwangye" || product.id === "dwitjosa" || product.id === "insa") {
    if (!req.court) return { error: "조정을 찾을 수 없사옵니다.", status: 400 };
    const room = await courtOfReader(req.court);
    if (!room) return { error: "이 조정의 전하나 신하만 볼 수 있사옵니다.", status: 403 };
    const { court, ministers, isKing, me } = room;
    if (product.id === "gwangye") {
      const people: { name: string; pillars: Pillars }[] = [{ name: `${court.kingName}(왕)`, pillars: court.king }, ...ministers.slice(0, 11).map((m) => ({ name: m.name, pillars: m.pillars }))];
      if (people.length < 3) return { error: "모임 관계도는 신하가 두 명 이상 모이면 열리옵니다.", status: 400 };
      subjectLine = `[대상] ${court.kingName} 전하의 조정, ${people.length}명의 모임`;
      const pairs: string[] = [];
      for (let i = 0; i < people.length; i++)
        for (let j = i + 1; j < people.length; j++) pairs.push(pairBrief(people[i].name, people[i].pillars, people[j].name, people[j].pillars));
      briefs = [...people.map((x) => chartBrief(x.name, x.pillars, null, briefYear)), ...pairs].join("\n\n");
    } else if (product.id === "dwitjosa") {
      if (!isKing) return { error: "전하만 신하를 뒷조사하실 수 있사옵니다.", status: 403 };
      const target = ministers.find((m) => m.id === req.t);
      if (!target) return { error: "뒷조사할 신하를 골라 주시옵소서.", status: 400 };
      subjectLine = `[대상] 읽는 사람: ${court.kingName} 전하 / 뒷조사 대상: ${target.name}`;
      const kp = await getProfile(court.id, "king");
      briefs = [chartBrief(`${court.kingName}(전하)`, court.king, kp, briefYear), chartBrief(target.name, target.pillars, null, briefYear), pairBrief(court.kingName, court.king, target.name, target.pillars)].join("\n\n");
    } else {
      const mine = ministers.find((m) => m.id === me);
      if (!mine) return { error: "입궐한 신하 본인만 볼 수 있사옵니다.", status: 403 };
      subjectLine = `[대상] 읽는 사람: 신하 ${mine.name} / 그 조정의 왕: ${court.kingName}`;
      const mp = await getProfile(court.id, mine.id);
      briefs = [chartBrief(mine.name, mine.pillars, mp, briefYear), chartBrief(`${court.kingName}(왕)`, court.king, null, briefYear), pairBrief(court.kingName, court.king, mine.name, mine.pillars)].join("\n\n");
    }
  } else if (req.p) {
    // The reader's own chart remembered in the browser (lib/me.ts), carried like one person of a 궁합.
    const me = decodePerson(req.p);
    if (!me) return { error: "사주를 다시 입력해 주세요.", status: 400 };
    subjectLine = product.modern ? `[대상] ${me.name} ('${me.name}님'이라 부를 것)` : `[대상] ${me.name} ('그대'라 부를 것)`;
    // 연운: the year chosen is part of what was bought.
    const y = product.id === "yeonun" ? yearOf(req.y, profileOf(me), nowYear) : null;
    if (product.id === "yeonun" && y === null) return { error: "볼 해를 다시 골라 주세요.", status: 400 };
    if (y !== null) subjectLine += ` / 연운: ${y}년(${yearName(y).ko})`;
    briefs = [
      chartBrief(me.name, me.pillars, profileOf(me), briefYear),
      freeBrief(me.pillars, profileOf(me), briefYear, oldBrief),
      ...deep(product.id, me.pillars, me.gender, briefYear),
      ...nextBrief(me.pillars, profileOf(me)),
      ...(y !== null ? [yeonunBrief(me.pillars, profileOf(me), y, nowYear)] : []),
    ].join("\n\n");
  } else {
    if (product.id === "yeonun") return { error: "볼 사람과 해를 다시 골라 주세요.", status: 400 };
    const subject = await subjectFor(product, req.court, req.m);
    if (!subject || !subject.self) return { error: "본인의 사주로만 보실 수 있어요. 먼저 즉위하거나 입궐해 주세요.", status: 403 };
    const profile = await getProfile(subject.courtId, subject.who);
    subjectLine = product.modern
      ? `[대상] ${subject.name} ('${subject.name}님'이라 부를 것)`
      : `[대상] ${subject.name}${subject.king ? " (조정의 왕이므로 '전하'라 부를 것)" : " ('그대'라 부를 것)"}`;
    briefs = [chartBrief(subject.name, subject.pillars, profile, briefYear), freeBrief(subject.pillars, profile, briefYear, oldBrief), ...deep(product.id, subject.pillars, profile?.gender ?? null, briefYear), ...nextBrief(subject.pillars, profile)].join("\n\n");
  }

  const system = systemPromptFor(product, v);
  // 연운 for a year already gone asks its twelve questions in the past tense.
  const past = product.id === "yeonun" && req.y !== undefined && Number(req.y) < nowYear;
  // v9's 신년운세 (the coming year, lib/yeonun.ts newYearOf, as of when it was bought) asks one chapter more.
  const newYear = product.id === "yeonun" && v === "v9" && !past && Number(req.y) === newYearOf(at === undefined ? undefined : new Date(at));
  const asked = past
    ? { ...spec, chapters: YEONUN_PAST_TOC }
    : newYear
      ? { chapters: yearChaptersFor(true), focus: `${spec.focus}\n- 마지막 장 '${NEW_YEAR_CHAPTER}'은 입춘부터 석 달(2~4월)의 월운 판정을 근거로, 달마다 할 일 하나씩 구체적으로 쓴다(이 석 달은 화면에 달력으로 보인다).` }
      : ch11Year !== null
        ? { ...spec, focus: ch11Focus(spec.focus, ch11Year) }
        : spec;
  // 궁합 outside lovers: chapter titles without love words (lib/reportPrompts.ts chaptersForRel).
  // As of when it is read (bought, or written again from the owner's page), so a report written again comes out new.
  const relNow = REL_OF[relationOf(req.rel)];
  const titled =
    product.id === "gunghap"
      ? { chapters: chaptersForRel(asked.chapters, product.id, relNow, readAt), focus: focusForRel(asked.focus, product.id, relNow, readAt) }
      : asked;
  const prompt = userPrompt(titled, subjectLine, briefs);
  const key = createHash("sha256").update([v, REPORT_MODEL, product.id, system, prompt].join("\n")).digest("base64url");
  return { key, system, prompt, title: product.title, modern: Boolean(product.modern) };
}

// From this moment (2026-11-26 16:00 KST, after it is deployed) a 평생 사주 bought near the year's end gets the chapter 11 below.
export const CH11_SINCE = Date.parse("2026-11-26T07:00:00Z");
// The line as v9 asks it, and as v8 still words it (lib/reportPrompts.ts FOCUS_V9).
const CH11_OLD = ["올해", "2026년"].map((y) => `- 지금 어디쯤인가: 현재 대운과 ${y}, 나이에 맞춰 지금 겪고 있을 고민과 올해 안의 때(달)를 짚는다.`);
// 11장 '지금 나는 인생의 어디쯤일까' bought near the year's end: 올해 has a month or so left, so its months said nothing
// (a buyer of 11/19: every chapter but 11 was uncanny). The weight moves to the coming year, read from its brief.
function ch11Focus(focus: string, y: number): string {
  const line = `- 지금 어디쯤인가: 올해는 얼마 남지 않았다. 현재 대운의 몇 년째인지와 나이에 맞춰 지금 겪고 있을 고민은 짧게 짚고, 무게는 내년 ${y}년(${yearName(y).ko})에 둔다. 브리프 '■ 내년 ${y}'의 판정과 월운에서 움직이기 좋은 달 두세 개와 조심할 달 하나를 근거와 함께 짚는다. 이미 지난 달은 쓰지 않는다.`;
  const old = CH11_OLD.find((o) => focus.includes(o));
  return old ? focus.replace(old, line) : `${focus}\n${line}`;
}

function pairBriefs(a: Person, b: Person, rel: Relation, year: number, at: number): string[] {
  const years = pairYears(a, b, rel, year);
  const bond = bondOf(a, b, b.name, REL_OF[rel], at);
  return [
    ...(years ? [pairYearsBrief(a, b, years)] : []),
    ...(bond
      ? [`■ ★ 두 사람의 여섯 달 (화면에 달력으로 보인다)\n${bond.months.map((m) => `- ${m.label}(${m.from}~): ${a.name} ${"✕△○◎"[m.me]} / ${b.name} ${"✕△○◎"[m.them]} → ${m.both}${m.meet ? ` (${m.meet})` : ""}`).join("\n")}`]
      : []),
  ];
}

// The deep reports (재물·연애·직업) get their own evidence and ten-year calendar (lib/domains.ts).
function deep(id: string, pillars: Pillars, gender: Gender | null, from: number): string[] {
  if (!isDomain(id)) return [];
  return [domainBrief(id, pillars, gender), decadeBrief(id, decadeOf(id, pillars, gender, from))].filter(Boolean);
}

let client: Anthropic | null = null;
export function anthropic() {
  client ??= new Anthropic();
  return client;
}

// Streams the report text as it is written; resolves with the full text (or null when it did not finish).
// `onUsage` hears the tokens the call used (lib/aiCost.ts), for the owner's cost view.
export async function writeReport(job: ReportJob, onText: (t: string) => void, onUsage?: (u: Usage) => void): Promise<string | null> {
  // Local UI testing without an API key: stream a canned report.
  if (process.env.REPORT_MOCK === "1" && !(isGemini ? process.env.GEMINI_API_KEY : process.env.ANTHROPIC_API_KEY)) {
    const { MOCK_REPORT, mockFor } = await import("./reportMock");
    const text = mockFor(job.prompt, job.system) ?? MOCK_REPORT;
    for (const piece of text.match(/[\s\S]{1,40}/g) ?? []) {
      onText(piece);
      await new Promise((r) => setTimeout(r, Number(process.env.REPORT_MOCK_MS ?? 15)));
    }
    return text;
  }
  if (isGemini) return writeWithGemini(job, onText, onUsage);
  const stream = anthropic().beta.messages.stream({
    model: REPORT_MODEL,
    max_tokens: 32000,
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    thinking: { type: "adaptive" },
    output_config: { effort: "medium" },
    system: job.system,
    messages: [{ role: "user", content: job.prompt }],
  });
  let text = "";
  for await (const event of stream) {
    if (event.type === "content_block_delta" && event.delta.type === "text_delta") {
      text += event.delta.text;
      onText(event.delta.text);
    }
  }
  const final = await stream.finalMessage();
  onUsage?.({
    model: final.model ?? REPORT_MODEL,
    input: final.usage.input_tokens,
    output: final.usage.output_tokens,
    cacheRead: final.usage.cache_read_input_tokens ?? 0,
    cacheWrite: final.usage.cache_creation_input_tokens ?? 0,
  });
  if (final.stop_reason !== "end_turn") return null;
  return text;
}

let gemini: GoogleGenAI | null = null;

// Why the last Gemini write came back empty (finishReason, e.g. MAX_TOKENS or SAFETY), for the owner's error note.
export let lastFinishReason: string | undefined;

// Gemini refuses now and then while it is busy (503 UNAVAILABLE, 429 RESOURCE_EXHAUSTED, 500) even with credit left.
const transient = (e: unknown) => /\b(429|500|503)\b|UNAVAILABLE|RESOURCE_EXHAUSTED|overloaded|INTERNAL/i.test(e instanceof Error ? e.message : String(e));

async function writeWithGemini(job: ReportJob, onText: (t: string) => void, onUsage?: (u: Usage) => void): Promise<string | null> {
  // Tried again only while nothing has reached the reader, so the page never shows the start twice.
  for (let attempt = 0; ; attempt++) {
    let wrote = false;
    try {
      return await writeWithGeminiOnce(job, (t) => {
        wrote = true;
        onText(t);
      }, onUsage);
    } catch (e) {
      if (wrote || attempt >= 2 || !transient(e)) throw e;
      await new Promise((r) => setTimeout(r, 4000 * (attempt + 1)));
    }
  }
}

async function writeWithGeminiOnce(job: ReportJob, onText: (t: string) => void, onUsage?: (u: Usage) => void): Promise<string | null> {
  gemini ??= new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY });
  const stream = await gemini.models.generateContentStream({
    model: REPORT_MODEL,
    contents: job.prompt,
    config: {
      systemInstruction: job.system,
      maxOutputTokens: 32000,
      thinkingConfig: { thinkingLevel: ThinkingLevel.LOW },
    },
  });
  let text = "";
  let finish: string | undefined;
  let usage: { promptTokenCount?: number; candidatesTokenCount?: number; thoughtsTokenCount?: number; cachedContentTokenCount?: number } | undefined;
  for await (const chunk of stream) {
    usage = chunk.usageMetadata ?? usage;
    const t = chunk.text;
    if (t) {
      text += t;
      onText(t);
    }
    finish = chunk.candidates?.[0]?.finishReason ?? finish;
  }
  if (usage)
    onUsage?.({
      model: REPORT_MODEL,
      input: (usage.promptTokenCount ?? 0) - (usage.cachedContentTokenCount ?? 0),
      output: (usage.candidatesTokenCount ?? 0) + (usage.thoughtsTokenCount ?? 0),
      cacheRead: usage.cachedContentTokenCount ?? 0,
      cacheWrite: 0,
    });
  lastFinishReason = `${finish ?? "끝 신호 없음"}, ${text.length}자`;
  return finish === "STOP" && text ? text : null;
}
