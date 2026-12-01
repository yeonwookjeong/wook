import { ASK_OPEN } from "@/lib/members";
import type { MetadataRoute } from "next";
import { siteUrl } from "@/lib/brand";
import { publishedColumns } from "@/lib/columns";
import { intlColumns } from "@/lib/intl/columns";
import { EN_READINGS } from "@/lib/en/catalog";
import { SHELF } from "@/lib/products";

// Refreshed hourly: columns open on their dates.
export const revalidate = 3600;

export default function sitemap(): MetadataRoute.Sitemap {
  const base = siteUrl();
  const page = (path: string, priority: number): MetadataRoute.Sitemap[number] => ({ url: `${base}${path}`, changeFrequency: "weekly", priority });
  return [
    page("/", 1),
    page("/reports", 0.8),
    ...SHELF.filter((p) => p.modern || p.free).map((p) => page(`/reports/${p.id}`, 0.8)),
    page("/king", 0.7),
    page("/samjae", 0.6),
    page("/sinsal", 0.7),
    page("/myeongdang", 0.7),
    page("/yaksok", 0.6),
    page("/ranking", 0.7),
    page("/byeoseul", 0.7),
    page("/star", 0.7),
    page("/column", 0.7),
    page("/news", 0.4),
    ...(ASK_OPEN ? [page("/ask", 0.7)] : []),
    // Each column with its day, so a crawler knows which ones are new.
    ...publishedColumns().map((c) => ({ ...page(`/column/${c.slug}`, 0.6), lastModified: new Date(`${c.date}T00:00:00+09:00`) })),
    // English and Japanese (2026-11-16): the homes, the reading pages and the columns.
    ...(["en", "ja"] as const).flatMap((l) => [
      page(`/${l}`, 0.7),
      page(`/${l}/column`, 0.6),
      ...EN_READINGS.map((r) => page(`/${l}/readings/${r.id}`, 0.5)),
      ...intlColumns(l).map((c) => ({ ...page(`/${l}/column/${c.slug}`, 0.6), lastModified: new Date(`${c.date}T00:00:00+09:00`) })),
    ]),
    page("/en/name", 0.6),
    page("/about", 0.5),
    page("/terms", 0.2),
    page("/refund", 0.2),
    page("/privacy", 0.2),
    page("/contact", 0.2),
  ];
}
