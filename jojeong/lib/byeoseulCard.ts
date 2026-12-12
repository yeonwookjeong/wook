// 벼슬길 교지 카드 (대표님 12/10 "벼슬길 디자인은 해야지"): the ending drawn as a 4:5 image (1080×1350) the player
// can save or post. Drawn on a canvas in the browser, nothing leaves the page. Fonts are the page's own: the
// heading face is read from an element styled with it, so the image matches what is on screen.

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
const SOFT = "#62564c";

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

// 이/을 after the name, 로/으로 after the office: read on the last Hangul syllable (ㄹ takes 로).
const has = (w: string) => {
  const h = [...w].reverse().find((ch) => ch >= "가" && ch <= "힣");
  return h ? (h.charCodeAt(0) - 0xac00) % 28 : 0;
};
const eul = (w: string) => w + (has(w) ? "을" : "를");
const ro = (w: string) => w + (has(w) && has(w) !== 8 ? "으로" : "로");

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
function column(ctx: CanvasRenderingContext2D, text: string, x: number, y: number, size: number, gap = 1.12): number {
  let at = y;
  for (const ch of text) {
    if (ch === " ") {
      at += size * 0.5;
      continue;
    }
    ctx.fillText(ch, x, at + size);
    at += size * gap;
  }
  return at;
}
const colLen = (text: string, size: number, gap = 1.12) => [...text].reduce((a, ch) => a + (ch === " " ? size * 0.5 : size * gap), 0);

// 대표님 12/12 "실제 교지 스타일로": hanji, the text in vertical columns read right to left (敎旨, then whom it makes
// what, then the date), and the great red seal 施命之寶 stamped over the date. No frame, no chart.
export async function drawCard(c: CardInput): Promise<Blob | null> {
  const head = headingFont();
  try {
    await document.fonts.ready;
  } catch {}
  const cv = document.createElement("canvas");
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext("2d");
  if (!ctx) return null;

  // Hanji: a warm ground, fibres, darker edges and folds.
  ctx.fillStyle = "#efe2c4";
  ctx.fillRect(0, 0, W, H);
  let seed = 12;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 2600; k++) {
    const x = rnd() * W;
    const y = rnd() * H;
    const len = 6 + rnd() * 26;
    const a = rnd() * Math.PI;
    ctx.strokeStyle = rnd() < 0.5 ? "rgba(120,92,52,0.07)" : "rgba(255,250,236,0.35)";
    ctx.lineWidth = 0.6 + rnd() * 1.2;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(a) * len, y + Math.sin(a) * len);
    ctx.stroke();
  }
  const edge = ctx.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75);
  edge.addColorStop(0, "rgba(120,86,40,0)");
  edge.addColorStop(1, "rgba(120,86,40,0.28)");
  ctx.fillStyle = edge;
  ctx.fillRect(0, 0, W, H);
  for (const fx of [W * 0.25, W * 0.5, W * 0.75]) {
    const g = ctx.createLinearGradient(fx - 14, 0, fx + 14, 0);
    g.addColorStop(0, "rgba(90,64,30,0)");
    g.addColorStop(0.5, "rgba(90,64,30,0.10)");
    g.addColorStop(1, "rgba(255,248,230,0)");
    ctx.fillStyle = g;
    ctx.fillRect(fx - 14, 0, 28, H);
  }

  ctx.textAlign = "center";
  ctx.fillStyle = "#1d1712";
  const top = 110;
  const room = 1000;

  // 敎旨, large, on the right.
  ctx.font = `800 170px ${head}`;
  column(ctx, "敎旨", 900, top, 170, 1.08);

  // Whom, made what: the name and the rank, then the office.
  // The rank as a 교지 writes it: 從三品, 正三品 堂上.
  const rankHan = c.rank.replace(/^정/, "正").replace(/^종/, "從").replace(/(\d)품/, (_, d: string) => `${NUM[Number(d)]}品`).replace(" 당상", " 堂上");
  const l2 = `${eul(c.name)} ${rankHan}`;
  const l3 = `${ro(c.office)} 삼는다`;
  let size = 84;
  while ((colLen(l2, size) > room || colLen(l3, size) > room) && size > 48) size -= 4;
  ctx.font = `800 ${size}px ${head}`;
  column(ctx, l2, 730, top + 30, size);
  column(ctx, l3, 600, top + 30, size);

  // The date, and the seal over it.
  ctx.font = `700 62px ${head}`;
  const dl = dateLine(new Date());
  const dy = top + 300;
  column(ctx, dl, 430, dy, 62);
  const sy = dy + colLen(dl, 62) / 2 - 20;
  ctx.save();
  ctx.translate(430, sy);
  ctx.rotate((-3 * Math.PI) / 180);
  ctx.globalAlpha = 0.82;
  ctx.globalCompositeOperation = "multiply";
  const S = 300;
  ctx.strokeStyle = SEAL;
  ctx.lineWidth = 16;
  ctx.strokeRect(-S / 2, -S / 2, S, S);
  ctx.lineWidth = 5;
  ctx.strokeRect(-S / 2 + 20, -S / 2 + 20, S - 40, S - 40);
  ctx.fillStyle = SEAL;
  ctx.font = `800 104px ${head}`;
  ctx.textBaseline = "middle";
  // 施命之寶 read right column first, top to bottom.
  ctx.fillText("施", 56, -58);
  ctx.fillText("命", 56, 58);
  ctx.fillText("之", -56, -58);
  ctx.fillText("寶", -56, 58);
  // Worn edges: specks of paper through the ink.
  ctx.globalCompositeOperation = "source-over";
  ctx.globalAlpha = 1;
  ctx.fillStyle = "#efe2c4";
  for (let k = 0; k < 160; k++) {
    ctx.globalAlpha = 0.25 + rnd() * 0.5;
    ctx.beginPath();
    ctx.arc((rnd() - 0.5) * S, (rnd() - 0.5) * S, 1 + rnd() * 3, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
  ctx.textBaseline = "alphabetic";

  // The game's own lines, small, along the bottom left.
  ctx.textAlign = "left";
  ctx.fillStyle = SOFT;
  ctx.font = `600 34px ${head}`;
  const x0 = 80;
  let y = 1135;
  for (const t of lines(ctx, c.fate, 330).slice(0, 2)) {
    ctx.fillText(t, x0, y);
    y += 46;
  }
  if (c.share) {
    ctx.font = `600 30px ${head}`;
    ctx.fillText(c.shareRank.replace(/,$/, ""), x0, y + 6);
    ctx.fillStyle = SEAL;
    ctx.font = `800 34px ${head}`;
    ctx.fillText(c.share, x0, y + 50);
  }
  ctx.textAlign = "right";
  ctx.fillStyle = SOFT;
  ctx.font = `600 28px ${head}`;
  ctx.fillText("벼슬길  hundosaju.com/byeoseul", W - 70, H - 60);

  return new Promise((res) => cv.toBlob((b) => res(b), "image/png"));
}
