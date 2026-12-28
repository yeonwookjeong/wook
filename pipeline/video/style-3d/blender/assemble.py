# 회색 상자 프레임 + v9 내레이션 + 자막 + 마지막 사진 자리 → mp4, 그리고 15줄 한 장 이미지
#   python3 assemble.py          → 회색 상자 (360x640)
#   python3 assemble.py final    → 최종 그림 (1080x1920, 채도 낮춤·가장자리 어둡게)
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser('~/Desktop/토리블/03_작업'); PREVIEW = 'preview' in sys.argv[1:]; FINAL = 'final' in sys.argv[1:] or PREVIEW; S = 1.5 if PREVIEW else (3 if FINAL else 1)
FR = f'{WORK}/' + ('preview' if PREVIEW else 'final' if FINAL else 'blockout'); SUB = f'{WORK}/' + ('preview_sub' if PREVIEW else 'final_sub' if FINAL else 'blockout_sub')
if PREVIEW:  # 시험본은 2장에 1장만 그렸으니 빈 장은 앞 장으로 채운다
    last_f = None
    for k in range(int(round(56.41 * 24)) + 1):
        pth = f'{FR}/f{k:04d}.png'
        if os.path.exists(pth): last_f = pth
        elif last_f: os.link(last_f, pth)
os.makedirs(SUB, exist_ok=True)
FONT = f'{HERE}/../node_modules/pretendard/dist/public/static/Pretendard-Bold.otf'
TL = json.load(open(f'{HERE}/../voice/v9-timing.json')); MP3 = f'{HERE}/../voice/v9-narration.mp3'
W, H = int(360 * S), int(640 * S); T_FREEZE = 56.41; T_DIS = 57.81 - .33; T_NAME = 57.91; DUR = 59.6

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split(' '):
        nxt = (cur + ' ' + w).strip()
        if d.textlength(nxt, font=f) <= maxw: cur = nxt
        else: lines.append(cur); cur = w
    return lines + [cur]
def subtitle(text, path):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, int(21 * S))
    ls = wrap(d, text, f, int(318 * S)); y = int(548 * S) - len(ls) * 27 * S
    for l in ls:
        d.text((W / 2, y), l, font=f, fill='white', anchor='ma', stroke_width=int(3 * S), stroke_fill='black'); y += 27 * S
    im.save(path)
def card(path, name=False):
    im = Image.new('RGBA', (W, H), (58, 60, 64, 255)) if not name else Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if not name:
        d.rectangle([int(20 * S), int(20 * S), W - int(20 * S), H - int(20 * S)], outline=(140, 140, 140), width=int(2 * S))
        d.text((W / 2, H / 2 + int(60 * S)), '[실제 도쿄타워 사진 자리]', font=ImageFont.truetype(FONT, int(20 * S)), fill=(200, 200, 200), anchor='mm')
        d.text((W / 2, H / 2 + int(90 * S)), 'Envato 사진으로 교체', font=ImageFont.truetype(FONT, int(14 * S)), fill=(160, 160, 160), anchor='mm')
    else:
        d.text((W / 2, int(250 * S)), '도쿄타워', font=ImageFont.truetype(FONT, int(46 * S)), fill='white', anchor='mm', stroke_width=int(4 * S), stroke_fill='black')
    im.save(path)

PHOTO = os.path.expanduser('~/Desktop/토리블/01_소재/tokyo-skyline-and-buildings-from-above-view-of-th-2026-09-23-22-59-31-utc.jpg')
def photo_card(path):
    """마지막 장면: 실제 도쿄타워 사진 (세로로 잘라 탑이 가운데 오게)."""
    im = Image.open(PHOTO).convert('RGB'); w, h = im.size; cw = int(h * W / H); cx = int(w * .43)
    x0 = max(0, min(w - cw, cx - cw // 2)); im = im.crop((x0, 0, x0 + cw, h)).resize((W, H), Image.LANCZOS); im.save(path)
def chunks(text, f, maxw):
    """한 줄에 들어가게 나눈다. 줄 길이를 고르게 하고, 쉼표·마침표 뒤에서 끊는 것을 우선한다."""
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); ws = text.split(' '); n = len(ws)
    wd = lambda i, j: d.textlength(' '.join(ws[i:j]), font=f)
    if wd(0, n) <= maxw: return [text]
    best = None
    for k in range(2, n + 1):
        avg = wd(0, n) / k; INF = float('inf'); dp = [[INF] * (n + 1) for _ in range(k + 1)]; bk = [[0] * (n + 1) for _ in range(k + 1)]; dp[0][0] = 0
        for g in range(1, k + 1):
            for j in range(1, n + 1):
                for i in range(g - 1, j):
                    w = wd(i, j)
                    if w > maxw or dp[g - 1][i] == INF: continue
                    c = dp[g - 1][i] + ((w - avg) / avg) ** 2 + (0 if j == n or ws[j - 1][-1] in ',.' else 1.0)
                    if c < dp[g][j]: dp[g][j] = c; bk[g][j] = i
        if dp[k][n] < INF:
            c = dp[k][n] + .3 * k
            if best is None or c < best[0]:
                out, j = [], n
                for g in range(k, 0, -1): i = bk[g][j]; out.append(' '.join(ws[i:j])); j = i
                best = (c, out[::-1])
            if k > 5: break
    return best[1]
# 자동으로 끊으면 어색한 줄은 직접 정한다 (대본 글자는 그대로, 끊는 자리만)
BREAKS = {8: ['그러자 이번엔 철이 문제였습니다.', '4천 톤이 필요한데,', '전쟁에 진 이 나라엔', '좋은 강철이 귀했거든요.'],
          9: ['그때 눈에 들어온 게,', '한국전쟁이 끝나고', '고철이 된 미군 탱크였습니다.'],
          10: ['90대쯤을 녹여,', '탑 위쪽 철골로 썼다고 하죠.', '확실한 기록이 아니라,', '해체업자 쪽 증언으로', '전해지는 이야기입니다.']}
SUBF = ImageFont.truetype(FONT, int(21 * S)); MAXW = 330 * S
def subtitle(text, path):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.text((W / 2, int(520 * S)), text, font=SUBF, fill='white', anchor='ma', stroke_width=int(3 * S), stroke_fill='black'); im.save(path)
items = []
for x in TL:
    if x['n'] == 16: continue  # 16번 '도쿄타워입니다'는 사진 위 이름으로 대신
    cs = BREAKS.get(x['n']) or chunks(x['text'], SUBF, MAXW)
    assert ' '.join(cs) == x['text'], cs
    tot = sum(len(c.replace(' ', '')) for c in cs); t = x['start']
    for j, c in enumerate(cs):
        dur = (x['end'] - x['start']) * len(c.replace(' ', '')) / tot
        items.append({'n': x['n'], 'k': j, 'text': c, 'start': round(t, 3), 'end': round(t + dur - (.13 if j < len(cs) - 1 else 0), 3)}); t += dur
for x in items: subtitle(x['text'], f'{SUB}/s{x["n"]:02d}_{x["k"]}.png')
if FINAL: photo_card(f'{SUB}/card.png')
else: card(f'{SUB}/card.png')
card(f'{SUB}/name.png', True)
print('자막', len(items), '개, 가장 긴 줄', max(len(x['text']) for x in items), '글자')

ins = ['-framerate', '24', '-i', f'{FR}/f%04d.png', '-i', MP3, '-loop', '1', '-t', str(DUR), '-i', f'{SUB}/card.png', '-loop', '1', '-t', str(DUR), '-i', f'{SUB}/name.png']
fc = [f'[0]tpad=stop_mode=clone:stop_duration={DUR - T_FREEZE + .1},trim=0:{DUR},setpts=PTS-STARTPTS' + (',vignette=PI/7' if FINAL else '') + '[v0]',
      f'[2]format=rgba,fade=in:st={T_DIS:.2f}:d=0.33:alpha=1[c]', '[v0][c]overlay=0:0[v1]',
      f"[v1][3]overlay=0:0:enable='gte(t,{T_NAME})'[v2]"]
last = 'v2'
for k, x in enumerate(items):
    ins += ['-loop', '1', '-t', str(DUR), '-i', f'{SUB}/s{x["n"]:02d}_{x["k"]}.png']
    fc.append(f"[{last}][{4 + k}]overlay=0:0:enable='between(t,{x['start']},{x['end'] + .12})'[o{k}]"); last = f'o{k}'
NAME = '시험본' if PREVIEW else '최종' if FINAL else '회색상자'; OUTV = f'{WORK}/도쿄타워-{NAME}-60초.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '1:a',
                '-t', str(DUR), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17' if FINAL else '20', '-c:a', 'aac', '-b:a', '160k', OUTV], check=True)

# 15줄 한 장: 각 줄의 대표 시점 (줄 끝에서 조금 앞, 15번은 사진 위 이름)
pick = {x['n']: x['start'] + (x['end'] - x['start']) * .72 for x in TL}; pick[15] = 58.6
TW, TH = 360, 640
sheet = Image.new('RGB', (5 * TW, 3 * (TH + 34)), (20, 20, 20)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(FONT, 20)
for i, n in enumerate(range(1, 16)):
    tmp = f'{SUB}/pick{n:02d}.png'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{pick[n]:.2f}', '-i', OUTV, '-frames:v', '1', tmp], check=True)
    x0, y0 = (i % 5) * TW, (i // 5) * (TH + 34)
    sheet.paste(Image.open(tmp).convert('RGB').resize((TW, TH), Image.LANCZOS), (x0, y0 + 34))
    d.text((x0 + 10, y0 + 6), f'{n}번  {pick[n]:.1f}초', font=f, fill=(255, 190, 60))
sheet.save(f'{WORK}/도쿄타워-{NAME}-15줄.jpg', quality=90)
print('OK', OUTV)
