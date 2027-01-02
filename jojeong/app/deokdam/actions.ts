"use server";

import { deokdamOpen, lineError, tidyLine, type DeokdamCard } from "@/lib/deokdam";
import { readMe, rememberMe } from "@/lib/me";
import type { Person } from "@/lib/pairToken";
import { personOf } from "@/lib/personForm";
import { BirthInputError } from "@/lib/saju";
import { sealSender } from "@/lib/shareToken";
import { track } from "@/lib/stats";
import { noteReading, putLine, putShare } from "@/lib/store";

export type DeokdamState = { card: DeokdamCard | null; share: string | null; error: string | null };

// A card from a name and a 띠 (how=tti), from a birth date (how=birth), or from the chart this browser already keeps
// (how=saved). A birth date is used for the eight characters and dropped, as in every form here; the characters are
// remembered in this browser (lib/me.ts), so 신년운세 opens without asking again.
export async function deokdamAction(prev: DeokdamState, formData: FormData): Promise<DeokdamState> {
  const fail = (error: string) => ({ ...prev, error });
  if (!deokdamOpen()) return fail("새해 덕담 카드는 1월 31일에 마쳤사옵니다.");
  const how = formData.get("how");
  let card: DeokdamCard;
  try {
    if (how === "tti") {
      const name = String(formData.get("name") ?? "").trim().slice(0, 10);
      const raw = String(formData.get("tti") ?? "");
      if (!name) return fail("이름을 적어 주시옵소서.");
      if (!/^(\d|1[01])$/.test(raw)) return fail("띠를 골라 주시옵소서.");
      card = { name, kind: "tti", tti: Number(raw) };
    } else {
      const before = await readMe();
      let person: Person;
      if (how === "saved" && before) person = before.person;
      else {
        person = await personOf(formData, "", "내 사주");
        await rememberMe(person);
        const same = before && before.person.birthYear === person.birthYear && before.person.pillars.dayStem === person.pillars.dayStem && before.person.pillars.dayBranch === person.pillars.dayBranch;
        if (!same) await Promise.all([noteReading(), track("fe:deokdam")]).catch(() => {});
      }
      card = { name: person.name, kind: "ilju", stem: person.pillars.dayStem, branch: person.pillars.dayBranch };
    }
  } catch (e) {
    if (e instanceof BirthInputError) return fail((e.court ?? e.message).replace(/^내 사주: /, ""));
    console.error(e);
    return fail("카드를 쓰다 문제가 생겼사옵니다. 잠시 뒤 다시 눌러 주시옵소서.");
  }
  // The friend's link: a short address when the store answers, the long signed one otherwise.
  const path = `/deokdam?f=${sealSender(card.name)}&utm_source=deokdam&utm_medium=share`;
  const share = await putShare(path)
    .then((code) => `/l/${code}`)
    .catch(() => path);
  return { card, share, error: null };
}

// The sender's own line, kept before the link goes out. Null when it may not be sent or the store is down.
export async function keepLineAction(name: unknown, line: unknown): Promise<string | null> {
  const by = typeof name === "string" ? name.trim().slice(0, 10) : "";
  const text = tidyLine(line);
  if (!deokdamOpen() || !by || !text || lineError(text)) return null;
  return putLine(by, text).catch(() => null);
}
