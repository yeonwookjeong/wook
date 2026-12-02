"use server";

import { searchMatch, type Hit } from "@/lib/celebs";
import { readMe } from "@/lib/me";

// The name search on /star (대표님 12/02): the reader's own chart from the cookie, matched with the five names found.
// The list stays on the server; no birthday is stored, only read from the cookie the reader already holds.
export async function searchMatchAction(q: string): Promise<Hit[]> {
  const me = await readMe();
  if (!me) return [];
  return searchMatch(me.person.pillars, String(q ?? "").slice(0, 20));
}
