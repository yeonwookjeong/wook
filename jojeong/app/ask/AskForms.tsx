"use client";

import Image from "next/image";
import { useActionState, useEffect, useRef, useState } from "react";
import PersonFields from "@/components/PersonFields";
import { keepValues } from "@/lib/keepForm";
import { RELS, REL_LABEL } from "@/lib/rels";
import { askAction, attachOtherAction, openRoomAction, removePersonAction, type FormState } from "./actions";
import { trackEvent } from "@/components/VisitBeacon";
import { clearPending, pendingRoom, setPending, stepOnce } from "@/lib/askFlow";

// The guest's side of 정 훈도에게 묻기 (app/ask): the same forms as the owner's trial room (app/admin/ask), on the
// member's own actions, which spend a question per answer.

const TOPICS = ["연애", "일", "돈", "사람", "기타"] as const;

// Starters for an empty box: a situation half written, so the guest tells what is going on, which is where a
// question beats a report.
const STARTERS: { topic: (typeof TOPICS)[number]; label: string; text: string }[] = [
  { topic: "일", label: "이직, 제안", text: "요즘 이직(또는 새 제안)을 고민 중인데, " },
  { topic: "연애", label: "그 사람", text: "요즘 마음 가는 사람이 있는데, " },
  { topic: "돈", label: "돈 결정", text: "돈이 들어가는 결정을 앞두고 있는데, " },
  { topic: "사람", label: "관계 고민", text: "가까운 사람과 사이가 어긋나서, " },
];
const MAX = 300;

// A question in flight can lose its connection (the phone locks, another app is opened, the signal drops) and
// Safari then throws "Load failed". The answer may still have been written on the server, and a question is spent
// only once an answer is saved, so the reader is told to reload; the question goes back in the box.
const DROPPED = "답서를 쓰는 사이 연결이 끊겼사옵니다. 새로고침하시면 답서가 보일 수 있사옵니다. 답서가 없으면 질문권도 그대로이옵니다.";
async function askSafe(prev: FormState, formData: FormData): Promise<FormState> {
  try {
    return await askAction(prev, formData);
  } catch {
    return { error: DROPPED };
  }
}
function Reload() {
  return (
    <button type="button" onClick={() => window.location.reload()} className="mt-2 w-full rounded-xl bg-seal py-2.5 text-sm font-bold text-hanji">
      새로고침해서 답서 확인하기
    </button>
  );
}

function ErrorLine({ error }: { error: string | null }) {
  return error ? (
    <div role="alert" className="rounded-xl bg-seal/10 px-4 py-3 text-sm text-seal">
      <p>{error}</p>
      {error === DROPPED && <Reload />}
    </div>
  ) : null;
}

export function OpenRoomForm() {
  const [state, action, pending] = useActionState<FormState, FormData>(openRoomAction, { error: null });
  return (
    <form action={action} onSubmit={keepValues(action)} className="mt-3 flex flex-col gap-3">
      <PersonFields nameLabel="이름" unknownHour="모름" modern binaryGender genderLabel="성별, 배우자의 별과 10년 흐름을 볼 때 꼭 필요해요" />
      <ErrorLine error={state.error} />
      <button type="submit" disabled={pending} className="rounded-xl bg-ink py-3 text-sm font-extrabold text-hanji disabled:opacity-60">
        {pending ? "방을 여는 중이에요…" : "내 사주로 사랑방 열기"}
      </button>
    </form>
  );
}

const STEPS = ["여덟 글자를 펼치는 중…", "올해와 이달의 흐름을 짚는 중…", "지난 상담 메모를 읽는 중…", "답서를 쓰는 중…"];

// While he writes (30~60 seconds): the question as sent, and a letter being written, so the wait reads as work.
function Writing({ question, topic }: { question: string; topic: string }) {
  const [step, setStep] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setStep((s) => Math.min(s + 1, STEPS.length - 1)), 9000);
    return () => clearInterval(t);
  }, []);
  return (
    <div className="mt-3 flex flex-col gap-3">
      <div className="ml-12 rounded-[6px] rounded-br-[2px] bg-[#f3e7c7] px-4 py-2.5 text-[15px] leading-relaxed text-ink shadow-[0_3px_10px_rgb(0_0_0/0.35)]">
        {topic && <span className="block text-[11px] font-bold text-seal">{topic}</span>}
        <p className="whitespace-pre-wrap">{question}</p>
      </div>
      {/* 정 훈도 at his desk, brush in hand (public/cards/sarangbang-writing.webp) */}
      <div className="relative overflow-hidden rounded-xl shadow-[0_6px_18px_rgb(0_0_0/0.4)] ring-1 ring-[#e2bc68]/30" role="status">
        <div className="relative aspect-[4/3]">
          <Image src="/cards/sarangbang-writing.webp" alt="정 훈도가 붓을 들어 답서를 쓰는 모습" fill sizes="420px" className="object-cover object-[50%_58%]" />
          <span aria-hidden className="absolute inset-x-0 bottom-0 h-28 bg-gradient-to-b from-transparent to-[#141a22]/95" />
        </div>
        <div className="absolute inset-x-0 bottom-0 px-5 pb-4 text-center text-hanji">
          <p className="font-myeongjo text-[16px] font-extrabold drop-shadow">정 훈도가 답서를 쓰고 있사옵니다</p>
          <p className="mt-1 animate-pulse text-[13px] text-[#e2bc68]">{STEPS[step]}</p>
          <p className="mt-1.5 text-[11px] text-hanji/60">30초~1분쯤 걸려요. 이 화면을 닫지 말아 주세요.</p>
        </div>
      </div>
    </div>
  );
}

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex items-center gap-1.5">
      <span className="w-7 shrink-0 text-[11px] font-bold text-[#e2bc68]/80">{label}</span>
      <div className="flex min-w-0 flex-1 items-center gap-1.5 overflow-x-auto [scrollbar-width:none]">{children}</div>
    </div>
  );
}

function Chip({ on, onClick, children }: { on: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={on}
      className={`shrink-0 rounded-full border px-3 py-1 text-[12.5px] ${on ? "border-[#e2bc68] bg-[#e2bc68] text-[#17304a]" : "border-[#e2bc68]/30 bg-white/[0.05] text-hanji"}`}
    >
      {children}
    </button>
  );
}

export const draftKey = (room: string) => `jj_ask_draft:${room}`;
export const CARRY_KEY = "jj_ask_carry";

// The question box, fixed to the bottom of the room: a topic (one question = one topic), then up to 300 characters.
// It is there even with no questions left: the guest writes first, and sending then opens `children` (the packs to
// buy). What was written is kept in this browser (draftKey) until it is sent, so it waits through the payment.
// `people`: those on the room's list; the guest picks who the question is about (or no one).
export function AskForm({
  room,
  people = [],
  defaultWith,
  canAdd = true,
  credits,
  children,
}: {
  room: string;
  people?: { id: string; label: string }[];
  defaultWith?: string;
  canAdd?: boolean;
  credits: number;
  children?: React.ReactNode;
}) {
  const [withId, setWithId] = useState(defaultWith ?? "");
  // Folded to one line while reading; the choices open with the box.
  const [open, setOpen] = useState(false);
  const whoLabel = people.find((x) => x.id === withId)?.label ?? "나";
  const [state, action, pending] = useActionState<FormState, FormData>(askSafe, { error: null });
  const [text, setText] = useState("");
  const [topic, setTopic] = useState("");
  const [needCredits, setNeedCredits] = useState(false);
  // A question written before (here, or before buying more): back in the box.
  useEffect(() => {
    try {
      const d = JSON.parse(localStorage.getItem(draftKey(room)) ?? "null") as { text?: string; topic?: string } | null;
      // eslint-disable-next-line react-hooks/set-state-in-effect -- read once from this browser's storage
      if (d?.text) setText(d.text);
      if (d?.topic) setTopic(d.topic);
      // Brought from a chapter of a bought report: in the address (app/ask/go, straight into this room) or kept by
      // app/ask/DraftCarry.tsx before signing in. Into the first room entered, opened.
      const url = new URL(window.location.href);
      const inUrl = url.searchParams.get("draft")?.trim();
      if (inUrl) localStorage.setItem(CARRY_KEY, inUrl.slice(0, 300));
      // `joined` is set only for a new member (lib/login.ts): counted as a sign-up from the chapter.
      if (url.searchParams.get("joined") && stepOnce("joined")) trackEvent("askflow_join");
      for (const k of ["draft", "joined", "opened"]) url.searchParams.delete(k);
      window.history.replaceState(null, "", url.pathname + url.search);
      const carried = (!d?.text || inUrl) && localStorage.getItem(CARRY_KEY);
      if (carried) {
        setText(carried.slice(0, 300));
        setOpen(true);
        localStorage.removeItem(CARRY_KEY);
        localStorage.setItem(draftKey(room), JSON.stringify({ text: carried.slice(0, 300), topic: "" }));
      }
    } catch {}
  }, [room]);
  const keep = (t: string, tp: string) => {
    try {
      if (t.trim()) localStorage.setItem(draftKey(room), JSON.stringify({ text: t, topic: tp }));
      else localStorage.removeItem(draftKey(room));
    } catch {}
  };
  const box = useRef<HTMLTextAreaElement>(null);
  const formRef = useRef<HTMLFormElement>(null);
  // The packs to buy open just above the question bar, which would cover them: brought into view.
  const buyBox = useRef<HTMLElement>(null);
  useEffect(() => {
    if (needCredits) buyBox.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [needCredits]);
  // Bought more after pressing 묻기 with none left (app/ask/DraftReturn.tsx brings the guest back with ?send=1): the
  // question written then goes by itself, once.
  useEffect(() => {
    try {
      const url = new URL(window.location.href);
      if (!url.searchParams.get("send")) return;
      url.searchParams.delete("send");
      window.history.replaceState(null, "", url.pathname + url.search);
      if (pendingRoom() !== room || credits < 1) return;
      clearPending();
      // After the draft is back in the box (the effect above), and only if it is.
      setTimeout(() => {
        if (box.current?.value.trim()) formRef.current?.requestSubmit();
      }, 300);
    } catch {}
  }, [room, credits]);
  const [sent, setSent] = useState({ question: "", topic: "" });
  const was = useRef(false);
  // The answer has come: bring the new letter into view.
  useEffect(() => {
    if (was.current && !pending && !state.error) {
      document.getElementById("last-answer")?.scrollIntoView({ behavior: "smooth", block: "start" });
      if (stepOnce("sent")) trackEvent("askflow_sent");
    }
    was.current = pending;
  }, [pending, state.error]);
  // The connection dropped: the question goes back in the box, so nothing written is lost.
  useEffect(() => {
    if (state.error !== DROPPED || !sent.question) return;
    // eslint-disable-next-line react-hooks/set-state-in-effect -- restore the question once the failed send returns
    setText(sent.question);
    setTopic(sent.topic);
    try {
      localStorage.setItem(draftKey(room), JSON.stringify({ text: sent.question, topic: sent.topic }));
    } catch {}
  }, [state, sent, room]);
  return (
    <>
      {pending && <Writing question={sent.question} topic={sent.topic} />}
      {needCredits && (
        <section ref={buyBox} className="mt-4 scroll-mb-[180px] rounded-2xl bg-white/[0.04] px-4 py-4 ring-1 ring-[#e2bc68]/30">
          <p className="text-center font-myeongjo text-[15px] font-extrabold text-[#e2bc68]">질문을 채우시면 바로 보내 드려요</p>
          <p className="mt-1 text-center text-[12px] opacity-75">써 두신 질문은 그대로 남아 있어요</p>
          {children}
        </section>
      )}
      <form
        ref={formRef}
        onSubmit={(e) => {
          if (credits < 1) {
            e.preventDefault();
            keep(text, topic);
            setNeedCredits(true);
            setOpen(false);
            setPending(room);
            return;
          }
          clearPending();
          const f = new FormData(e.currentTarget);
          setSent({ question: text.trim(), topic: String(f.get("topic") ?? "") });
          keepValues(action)(e);
          keep("", "");
          setText("");
          setTopic("");
          setOpen(false);
        }}
        className="sticky bottom-0 z-10 -mx-4 mt-4 border-t border-[#e2bc68]/25 bg-[#1e1813]/95 px-3 pt-2.5 pb-[max(0.75rem,env(safe-area-inset-bottom))] text-hanji backdrop-blur"
      >
        <input type="hidden" name="room" value={room} />
        <input type="hidden" name="with" value={withId} />
        <input type="hidden" name="topic" value={topic} />
        {open ? (
          <div className="mb-2 flex flex-col gap-1.5">
            <div className="flex items-center justify-between">
              <span className="text-[11.5px] font-bold text-[#e2bc68]/80">물어볼 것</span>
              <button type="button" onClick={() => setOpen(false)} className="text-[11.5px] text-hanji/60">
                접기 ▾
              </button>
            </div>
            <Row label="누구">
              {[{ id: "", label: "나" }, ...people].map((x) => (
                <Chip key={x.id || "me"} on={withId === x.id} onClick={() => setWithId(x.id)}>
                  {x.label}
                </Chip>
              ))}
              {canAdd && (
                <a href="#people" onClick={() => setOpen(false)} className="shrink-0 px-1.5 py-1 text-[12.5px] text-hanji/60 underline">
                  ＋ 사람
                </a>
              )}
            </Row>
            <Row label="무엇">
              {TOPICS.map((t) => (
                <Chip
                  key={t}
                  on={topic === t}
                  onClick={() => {
                    setTopic(t);
                    keep(text, t);
                  }}
                >
                  {t}
                </Chip>
              ))}
            </Row>
            {!text && (
              <p className="flex gap-x-2.5 overflow-x-auto text-[12px] whitespace-nowrap text-[#e2bc68] [scrollbar-width:none]">
                <span className="shrink-0 text-hanji/55">이렇게 시작해 보세요</span>
                {STARTERS.map((st) => (
                  <button
                    key={st.label}
                    type="button"
                    onClick={() => {
                      setText(st.text);
                      setTopic(st.topic);
                      keep(st.text, st.topic);
                      requestAnimationFrame(() => box.current?.focus());
                    }}
                    className="shrink-0 underline decoration-[#e2bc68]/40 underline-offset-2"
                  >
                    {st.label}
                  </button>
                ))}
              </p>
            )}
          </div>
        ) : (
          <button type="button" onClick={() => setOpen(true)} className="mb-1.5 flex max-w-full items-center gap-1 text-[12px] text-hanji/60">
            <span className="truncate">
              <b className="text-[#e2bc68]">{whoLabel} 이야기</b>, {topic || "주제 고르기"}
            </span>
            <span aria-hidden>▴</span>
          </button>
        )}
        <div className="flex items-end gap-2">
          <textarea
            ref={box}
            name="question"
            value={text}
            onFocus={() => setOpen(true)}
            onChange={(e) => {
              setText(e.target.value.slice(0, MAX));
              keep(e.target.value.slice(0, MAX), topic);
            }}
            rows={open && text ? 3 : text ? 2 : 1}
            maxLength={MAX}
            disabled={pending}
            aria-label="물어볼 것"
            placeholder="지금 상황도 한두 줄 적어 주시옵소서"
            className="min-h-11 flex-1 resize-none rounded-2xl border border-[#e2bc68]/30 bg-[#fbf6ea] px-3.5 py-2.5 text-[15px] leading-snug text-ink disabled:opacity-60"
          />
          <button type="submit" disabled={pending || !text.trim()} className="h-11 shrink-0 rounded-2xl bg-[#e2bc68] px-4 font-myeongjo text-sm font-extrabold text-[#17304a] disabled:opacity-50">
            {pending ? "쓰는 중" : "묻기"}
          </button>
        </div>
        {open && text && (
          <p className="mt-1 text-right text-[11px] text-hanji/55">
            {[...text].length}/{MAX}, 무슨 일이 있는지, 언제까지 정해야 하는지 적어 주실수록 깊어져요
          </p>
        )}
        <ErrorLine error={state.error} />
      </form>
    </>
  );
}

// After several topics came in one question: pick the one to answer first. Nothing is spent until then. The same
// writing screen as the question box while he writes (a minute or so), and the person the question was about
// (`withId`) goes along with the pick.
export function ChooseForm({ room, question, topic, choices, withId }: { room: string; question: string; topic: string; choices: string[]; withId?: string }) {
  const [state, action, pending] = useActionState<FormState, FormData>(askSafe, { error: null });
  const [picked, setPicked] = useState("");
  return (
    <div className="mt-2 flex flex-col gap-1.5">
      {!pending &&
        choices.map((c) => (
          <form
            key={c}
            action={action}
            onSubmit={(e) => {
              setPicked(c);
              keepValues(action)(e);
            }}
          >
            <input type="hidden" name="room" value={room} />
            <input type="hidden" name="question" value={question} />
            <input type="hidden" name="topic" value={topic} />
            <input type="hidden" name="chosen" value={c} />
            {withId && <input type="hidden" name="with" value={withId} />}
            <button type="submit" className="w-full rounded-xl border-2 border-seal/40 bg-white/70 px-3 py-2 text-left text-sm font-bold">
              {c}
            </button>
          </form>
        ))}
      {pending && <Writing question={`먼저 묻기: ${picked}`} topic={topic} />}
      <ErrorLine error={state.error} />
    </div>
  );
}

// A new person for the room's list, or (`person`) the birth of one on it entered again.
export function AttachOtherForm({ room, person }: { room: string; person?: string }) {
  const [state, action, pending] = useActionState<FormState, FormData>(attachOtherAction, { error: null });
  return (
    <form action={action} onSubmit={keepValues(action)} className="mt-3 flex flex-col gap-3">
      <input type="hidden" name="room" value={room} />
      {person && <input type="hidden" name="person" value={person} />}
      {!person && (
        <fieldset className="flex flex-col gap-1.5 text-sm">
          <legend className="mb-1 font-semibold text-ink-soft">어떤 사이인가요</legend>
          <div className="flex flex-wrap gap-1.5">
            {RELS.map((r) => (
              <label key={r} className="cursor-pointer">
                <input type="radio" name="rel" value={r} required className="peer sr-only" />
                <span className="block rounded-full border border-ink/15 bg-white/70 px-3 py-1 text-[13px] peer-checked:border-ink peer-checked:bg-ink peer-checked:text-hanji">
                  {REL_LABEL[r]}
                </span>
              </label>
            ))}
          </div>
        </fieldset>
      )}
      <label className={`flex flex-col gap-1 text-sm ${person ? "hidden" : ""}`}>
        <span className="font-semibold text-ink-soft">그 사람을 뭐라고 부를까요</span>
        <input name="label" placeholder="그 사람, 남자친구, 팀장님 …" maxLength={12} className="rounded-lg border border-ink/15 bg-white/70 px-3 py-2" />
      </label>
      <PersonFields prefix="b_" nameLabel="상대 이름" unknownHour="모름" modern binaryGender genderLabel="상대 성별" />
      <ErrorLine error={state.error} />
      <button type="submit" disabled={pending} className="rounded-xl border-2 border-ink py-2.5 text-sm font-extrabold disabled:opacity-60">
        {pending ? "넣는 중…" : person ? "이 사람 사주 고치기" : "함께 보는 사람 더하기"}
      </button>
    </form>
  );
}

export function RemovePersonButton({ room, person, label }: { room: string; person: string; label: string }) {
  return (
    <form
      action={removePersonAction}
      onSubmit={(e) => {
        if (!confirm(`${label}을(를) 목록에서 지울까요? 나눈 이야기는 정 훈도가 기억해요.`)) e.preventDefault();
      }}
    >
      <input type="hidden" name="room" value={room} />
      <input type="hidden" name="person" value={person} />
      <button type="submit" className="shrink-0 rounded-lg border border-ink/20 px-2.5 py-1 text-[11.5px] text-ink-soft">
        지우기
      </button>
    </form>
  );
}
