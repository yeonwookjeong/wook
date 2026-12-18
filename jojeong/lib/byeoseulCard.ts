// 벼슬길 교지 카드 (대표님 12/10 "벼슬길 디자인은 해야지"): the ending drawn as a 4:5 image (1080×1350) the player
// can save or post. Drawn on a canvas in the browser, nothing leaves the page. Fonts are the page's own: the
// heading face is read from an element styled with it, so the image matches what is on screen.
//
// 대표님 12/14 "레퍼런스 찾아서 디자인 다시해": drawn after a real 고신 교지 (경국대전 문무관 4품 이상 고신식):
// 敎旨, then one line "아무개 爲 품계 관직 者" in hanja, the date, and the great red seal 施命之寶 over the date.
// The old sheet lies on a dark ground like a piece under museum light, with the reading below it in Korean.

import { officeHanja, rankHanja } from "@/lib/byeoseulHanja";

export type CardInput = {
  name: string;
  rank: string; // 종5품
  office: string; // 홍문관 부교리
  robe: string; // the robe colour of that rank
  fate: string;
  share: string; // "100명 중 24명"
  shareRank: string; // "그대 사주는 종5품까지 닿는 사주,"
  path: number[]; // rank level per step (rank*2 + 당상), first to last
};

const W = 1080;
const H = 1350;
const SEAL = "#b3261e";
const PAPER = "#ecdcb6";
const INK = "#1b1510";

function headingFont(): string {
  const el = document.createElement("span");
  el.className = "font-myeongjo";
  el.style.position = "absolute";
  el.style.visibility = "hidden";
  document.body.appendChild(el);
  const f = getComputedStyle(el).fontFamily || "serif";
  el.remove();
  return f;
}

// Wraps text to the width, at spaces first, else at any character (Korean lines without spaces).
function lines(ctx: CanvasRenderingContext2D, text: string, width: number): string[] {
  const out: string[] = [];
  let cur = "";
  for (const ch of text) {
    const next = cur + ch;
    if (ctx.measureText(next).width > width && cur) {
      const cut = cur.lastIndexOf(" ");
      if (cut > 0) {
        out.push(cur.slice(0, cut));
        cur = cur.slice(cut + 1) + ch;
      } else {
        out.push(cur);
        cur = ch;
      }
    } else cur = next;
  }
  if (cur) out.push(cur);
  return out;
}

// The year as a 간지 and the month and day in 한자 numerals, as a 교지 dates itself.
const STEM = "甲乙丙丁戊己庚辛壬癸";
const BRANCH = "子丑寅卯辰巳午未申酉戌亥";
const NUM = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十"];
const han = (n: number) => (n <= 10 ? NUM[n] : n < 20 ? "十" + NUM[n - 10] : NUM[Math.floor(n / 10)] + "十" + NUM[n % 10]);
function dateLine(d: Date): string {
  const y = d.getFullYear();
  return `${STEM[(y - 4) % 10]}${BRANCH[(y - 4) % 12]}年 ${han(d.getMonth() + 1)}月 ${han(d.getDate())}日`;
}

// One column of vertical writing, top to bottom from y, each character centred on x; a space is half a step.
function column(ctx: CanvasRenderingContext2D, text: string, x: number, y: number, size: number, gap = 1.08): number {
  let at = y;
  for (const ch of text) {
    if (ch === " ") {
      at += size * 0.5;
      continue;
    }
    ctx.fillText(ch, x, at + size * 0.88);
    at += size * gap;
  }
  return at;
}
const colLen = (text: string, size: number, gap = 1.08) => [...text].reduce((a, ch) => a + (ch === " " ? size * 0.5 : size * gap), 0);

export async function drawCard(c: CardInput): Promise<Blob | null> {
  const head = headingFont();
  const brush = `"HanjaBrush", ${head}`;
  try {
    await Promise.all([document.fonts.load(`100px "HanjaBrush"`, "敎旨爲者寶"), document.fonts.ready]);
  } catch {}
  const cv = document.createElement("canvas");
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext("2d");
  if (!ctx) return null;
  let seed = 12;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  // The ground: ink-dark, lit from above.
  ctx.fillStyle = "#16120f";
  ctx.fillRect(0, 0, W, H);
  const lamp = ctx.createRadialGradient(W / 2, 430, 60, W / 2, 430, 820);
  lamp.addColorStop(0, "rgba(120,92,58,0.35)");
  lamp.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = lamp;
  ctx.fillRect(0, 0, W, H);

  // The sheet: a little askew, ragged at the edges, with its shadow.
  const PW = 940;
  const PH = 860;
  ctx.save();
  ctx.translate(W / 2, 70 + PH / 2);
  ctx.rotate((-0.7 * Math.PI) / 180);
  ctx.translate(-PW / 2, -PH / 2);
  const edge = new Path2D();
  const j = () => (rnd() - 0.5) * 2.4;
  edge.moveTo(0, 0);
  for (let x = 10; x <= PW; x += 10) edge.lineTo(x, j());
  for (let y = 10; y <= PH; y += 10) edge.lineTo(PW + j(), y);
  for (let x = PW - 10; x >= 0; x -= 10) edge.lineTo(x, PH + j());
  for (let y = PH - 10; y > 0; y -= 10) edge.lineTo(j(), y);
  edge.closePath();
  ctx.save();
  ctx.shadowColor = "rgba(0,0,0,0.6)";
  ctx.shadowBlur = 50;
  ctx.shadowOffsetY = 18;
  ctx.fillStyle = PAPER;
  ctx.fill(edge);
  ctx.restore();
  ctx.save();
  ctx.clip(edge);
  // The paper: fine even grain, a few long faint fibres, soft mottling. Kept quiet so the writing leads.
  const pc = document.createElement("canvas");
  pc.width = PW;
  pc.height = PH;
  const pg = pc.getContext("2d");
  if (pg) {
    pg.fillStyle = PAPER;
    pg.fillRect(0, 0, PW, PH);
    const grain = pg.getImageData(0, 0, PW, PH);
    const px = grain.data;
    for (let i = 0; i < px.length; i += 4) {
      const n = (rnd() - 0.5) * 14;
      px[i] += n;
      px[i + 1] += n;
      px[i + 2] += n * 0.8;
    }
    pg.putImageData(grain, 0, 0);
    ctx.drawImage(pc, 0, 0);
  }
  for (let k = 0; k < 10; k++) {
    const x = rnd() * PW;
    const y = rnd() * PH;
    const r = 120 + rnd() * 220;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, `rgba(150,110,60,${0.03 + rnd() * 0.04})`);
    g.addColorStop(1, "rgba(150,110,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let k = 0; k < 420; k++) {
    const x = rnd() * PW;
    const y = rnd() * PH;
    const len = 14 + rnd() * 40;
    const a = rnd() * Math.PI;
    ctx.strokeStyle = rnd() < 0.5 ? "rgba(120,92,52,0.05)" : "rgba(255,250,236,0.22)";
    ctx.lineWidth = 0.5 + rnd() * 0.6;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + Math.cos(a + 0.4) * len * 0.5, y + Math.sin(a + 0.4) * len * 0.5, x + Math.cos(a) * len, y + Math.sin(a) * len);
    ctx.stroke();
  }
  const age = ctx.createRadialGradient(PW / 2, PH / 2, PH * 0.4, PW / 2, PH / 2, PW * 0.75);
  age.addColorStop(0, "rgba(120,80,30,0)");
  age.addColorStop(1, "rgba(120,80,30,0.26)");
  ctx.fillStyle = age;
  ctx.fillRect(0, 0, PW, PH);
  // Folds: the sheet was kept folded in four across and two down.
  const fold = (x0: number, y0: number, x1: number, y1: number) => {
    const dx = x0 === x1 ? 2.5 : 0;
    const dy = y0 === y1 ? 2.5 : 0;
    ctx.lineWidth = 2;
    ctx.strokeStyle = "rgba(90,62,28,0.16)";
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(x1, y1);
    ctx.stroke();
    ctx.strokeStyle = "rgba(255,248,228,0.35)";
    ctx.beginPath();
    ctx.moveTo(x0 + dx, y0 + dy);
    ctx.lineTo(x1 + dx, y1 + dy);
    ctx.stroke();
  };
  for (const fx of [PW / 4, PW / 2, (PW * 3) / 4]) fold(fx, 0, fx, PH);
  fold(0, PH / 2, PW, PH / 2);

  // The writing, right to left: 敎旨, the line of the appointment, the date.
  ctx.textAlign = "center";
  ctx.fillStyle = INK;
  const top = 78;
  ctx.font = `150px ${brush}`;
  column(ctx, "敎旨", PW - 120, top, 150, 1.02);

  const base = c.office.replace(/ 출신 거상$/, "");
  const officeH = officeHanja(base) ?? base;
  const l1 = `${c.name}爲${rankHanja(c.rank)}`;
  const l2 = `${officeH}者`;
  const room = PH - top - 70;
  let size = 96;
  while ((colLen(l1, size) > room || colLen(l2, size) > room) && size > 50) size -= 4;
  ctx.font = `${size}px ${brush}`;
  column(ctx, l1, PW - 330, top + 6, size);
  column(ctx, l2, PW - 330 - size * 1.35, top + 6, size);

  const dl = dateLine(new Date());
  const ds = 66;
  const dx = 340;
  ctx.font = `${ds}px ${brush}`;
  column(ctx, dl, dx, top + 30, ds);

  // 施命之寶, square and heavy, beside the date (대표님 12/14: no writing under it).
  const S = 236;
  const sy = top + 30 + ds * 2.4;
  const seal = document.createElement("canvas");
  seal.width = S + 20;
  seal.height = S + 20;
  const sc = seal.getContext("2d");
  if (sc) {
    sc.translate(10 + S / 2, 10 + S / 2);
    sc.fillStyle = SEAL;
    sc.strokeStyle = SEAL;
    sc.lineWidth = 18;
    sc.strokeRect(-S / 2 + 9, -S / 2 + 9, S - 18, S - 18);
    sc.font = `800 88px ${head}`;
    sc.textAlign = "center";
    sc.textBaseline = "middle";
    // Read right column first, top to bottom.
    for (const [ch, x, y] of [["施", 49, -50], ["命", 49, 48], ["之", -49, -50], ["寶", -49, 48]] as const) {
      sc.fillText(ch, x, y);
    }
    // Worn ink: the paper shows through in specks and a few dry patches.
    sc.globalCompositeOperation = "destination-out";
    for (let k = 0; k < 300; k++) {
      sc.globalAlpha = 0.15 + rnd() * 0.5;
      sc.beginPath();
      sc.arc((rnd() - 0.5) * S, (rnd() - 0.5) * S, 0.6 + rnd() * 1.8, 0, Math.PI * 2);
      sc.fill();
    }
    sc.globalAlpha = 1;
    for (let k = 0; k < 4; k++) {
      const x = (rnd() - 0.5) * S;
      const y = (rnd() - 0.5) * S;
      const r = 18 + rnd() * 40;
      const g = sc.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, "rgba(0,0,0,0.3)");
      g.addColorStop(1, "rgba(0,0,0,0)");
      sc.fillStyle = g;
      sc.fillRect(x - r, y - r, r * 2, r * 2);
    }
  }
  ctx.save();
  ctx.translate(dx - ds / 2 - 36 - S / 2, sy);
  ctx.rotate((-2.5 * Math.PI) / 180);
  ctx.globalCompositeOperation = "multiply";
  ctx.globalAlpha = 0.9;
  ctx.drawImage(seal, -S / 2 - 10, -S / 2 - 10);
  ctx.restore();
  ctx.restore(); // clip
  ctx.restore(); // sheet

  // The reading, below the sheet, in Korean.
  const x0 = 90;
  const maxW = W - x0 * 2;
  ctx.textAlign = "left";
  ctx.fillStyle = "#c2a36b";
  ctx.font = `700 32px ${head}`;
  ctx.fillText(`${c.name}의 마지막 벼슬`, x0, 1020);
  ctx.fillStyle = "#f4ead6";
  let big = 70;
  const title = `${c.rank} ${c.office}`;
  ctx.font = `800 ${big}px ${head}`;
  while (ctx.measureText(title).width > maxW && big > 44) ctx.font = `800 ${(big -= 4)}px ${head}`;
  ctx.fillText(title, x0, 1038 + big);
  let y = 1038 + big + 58;
  ctx.fillStyle = "#c9bca6";
  ctx.font = `600 32px ${head}`;
  for (const t of lines(ctx, c.fate, maxW).slice(0, 1)) {
    ctx.fillText(t, x0, y);
    y += 50;
  }
  if (c.share) {
    const lead = `${c.shareRank.replace(/,$/, "")} `;
    ctx.fillText(lead, x0, y);
    const w = ctx.measureText(lead).width;
    ctx.fillStyle = "#ec6a52";
    ctx.font = `800 36px ${head}`;
    ctx.fillText(c.share, x0 + w, y);
  }
  ctx.fillStyle = "#8a7d6c";
  ctx.font = `600 26px ${head}`;
  ctx.fillText("훈도사주", x0, H - 56);
  ctx.textAlign = "right";
  ctx.fillText("벼슬길  hundosaju.com/byeoseul", W - x0, H - 56);

  return new Promise((res) => cv.toBlob((b) => res(b), "image/png"));
}
