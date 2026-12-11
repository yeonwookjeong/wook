// 벼슬길 교지 카드 (대표님 12/10 "벼슬길 디자인은 해야지"): the ending drawn as a 4:5 image (1080×1350) the player
// can save or post. Drawn on a canvas in the browser, nothing leaves the page. Fonts are the page's own: the
// heading face is read from an element styled with it, so the image matches what is on screen.

export type CardInput = {
  name: string;
  rank: string; // 종5품
  office: string; // 홍문관 부교리
  robe: string; // the robe colour of that rank
  fate: string;
  share: string; // "100명 중 63명"
  shareRank: string; // "종5품 이상까지 오르는 사람은"
  path: number[]; // rank level per step (rank*2 + 당상), first to last
};

const W = 1080;
const H = 1350;
const SEAL = "#b3261e";
const INK = "#211b17";
const SOFT = "#62564c";
const PAPER = "#fbf5e6";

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

  // Paper, then the red double frame of a royal document.
  ctx.fillStyle = PAPER;
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = SEAL;
  ctx.globalAlpha = 0.7;
  ctx.lineWidth = 6;
  ctx.strokeRect(44, 44, W - 88, H - 88);
  ctx.lineWidth = 2;
  ctx.strokeRect(62, 62, W - 124, H - 124);
  ctx.globalAlpha = 1;

  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  ctx.fillStyle = SEAL;
  ctx.font = `800 120px ${head}`;
  ctx.fillText("敎 旨", W / 2, 230);

  ctx.fillStyle = SOFT;
  ctx.font = `500 40px ${head}`;
  ctx.fillText(`${c.name}의 마지막 벼슬`, W / 2, 330);

  ctx.fillStyle = c.robe;
  ctx.font = `800 52px ${head}`;
  ctx.fillText(c.rank, W / 2, 430);

  ctx.fillStyle = INK;
  let size = 104;
  ctx.font = `800 ${size}px ${head}`;
  while (ctx.measureText(c.office).width > W - 200 && size > 60) {
    size -= 4;
    ctx.font = `800 ${size}px ${head}`;
  }
  ctx.fillText(c.office, W / 2, 545);

  ctx.font = `500 38px ${head}`;
  lines(ctx, c.fate, W - 240).forEach((t, i) => ctx.fillText(t, W / 2, 625 + i * 52));

  // The road walked, as a line climbing and falling through the ranks.
  const gx = 150;
  const gy = 740;
  const gw = W - 300;
  const gh = 280;
  ctx.strokeStyle = "rgba(33,27,23,0.12)";
  ctx.lineWidth = 2;
  for (let r = 0; r <= 4; r++) {
    const y = gy + (gh * r) / 4;
    ctx.beginPath();
    ctx.moveTo(gx, y);
    ctx.lineTo(gx + gw, y);
    ctx.stroke();
  }
  ctx.fillStyle = SOFT;
  ctx.font = `500 26px ${head}`;
  ctx.textAlign = "right";
  ctx.fillText("정1품", gx - 16, gy + 9);
  ctx.fillText("종9품", gx - 16, gy + gh + 9);
  const top = 35; // 정1품 당상 level
  const pts = c.path.map((v, i) => [gx + (c.path.length < 2 ? gw / 2 : (gw * i) / (c.path.length - 1)), gy + gh - (gh * v) / top] as const);
  ctx.strokeStyle = SEAL;
  ctx.lineWidth = 7;
  ctx.lineJoin = "round";
  ctx.beginPath();
  pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.stroke();
  pts.forEach(([x, y], i) => {
    ctx.beginPath();
    ctx.arc(x, y, i === pts.length - 1 ? 16 : 9, 0, Math.PI * 2);
    ctx.fillStyle = i === pts.length - 1 ? SEAL : PAPER;
    ctx.fill();
    ctx.lineWidth = 5;
    ctx.stroke();
  });

  // How rare the reach is.
  ctx.textAlign = "center";
  ctx.fillStyle = "rgba(255,255,255,0.75)";
  ctx.fillRect(130, 1080, W - 260, 100);
  ctx.fillStyle = INK;
  ctx.font = `600 36px ${head}`;
  const a = `${c.shareRank} `;
  const wa = ctx.measureText(a).width;
  ctx.font = `800 36px ${head}`;
  const wb = ctx.measureText(c.share).width;
  const x0 = W / 2 - (wa + wb) / 2;
  ctx.textAlign = "left";
  ctx.font = `600 36px ${head}`;
  ctx.fillText(a, x0, 1143);
  ctx.fillStyle = SEAL;
  ctx.font = `800 36px ${head}`;
  ctx.fillText(c.share, x0 + wa, 1143);

  // The royal seal and the address.
  ctx.save();
  ctx.translate(W - 190, 190);
  ctx.rotate((-8 * Math.PI) / 180);
  ctx.strokeStyle = SEAL;
  ctx.lineWidth = 8;
  ctx.strokeRect(-62, -62, 124, 124);
  ctx.fillStyle = SEAL;
  ctx.textAlign = "center";
  ctx.font = `800 44px ${head}`;
  ctx.fillText("御", 0, -8);
  ctx.fillText("寶", 0, 44);
  ctx.restore();

  ctx.textAlign = "center";
  ctx.fillStyle = SOFT;
  ctx.font = `600 32px ${head}`;
  ctx.fillText("내 사주로 조선 벼슬길  hundosaju.com/byeoseul", W / 2, 1250);

  return new Promise((res) => cv.toBlob((b) => res(b), "image/png"));
}
