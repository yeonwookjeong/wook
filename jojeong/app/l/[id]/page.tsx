import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import { wishNo } from "@/lib/deokdam";
import { getShare } from "@/lib/store";

// The short address a friend is sent ("친구에게 보내기"): it leads on to the signed address it stands for, where the
// result and the preview image are (app/s/[kind]/[token]). A chat app follows the redirect to read the preview.
export const metadata: Metadata = { robots: { index: false } };

export default async function ShortShare({ params, searchParams }: PageProps<"/l/[id]">) {
  const path = await getShare((await params).id).catch(() => null);
  if (!path) notFound();
  // 새해 덕담: the greeting the sender picked (lib/deokdam.ts SEND_WISHES) and the line they wrote are chosen after the address is made.
  const { w, m } = await searchParams;
  redirect(path.startsWith("/deokdam?") && w ? `${path}&w=${wishNo(w)}${typeof m === "string" && /^[\w-]{8}$/.test(m) ? `&m=${m}` : ""}` : path);
}
