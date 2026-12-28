# 아르베 회색 상자 프레임 + 목소리 + 한 줄 자막 + 마지막 '사진 자리' 판 → mp4
#   python3 arbez_assemble.py
# 자막: 화면 가운데 아래, 한 줄씩. 화면 아래 20%와 오른쪽 끝은 비운다 (앱 버튼 자리).
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser('~/Desktop/토리블/03_작업'); FR = f'{WORK}/arbez'; SUB = f'{WORK}/arbez_sub'
os.makedirs(SUB, exist_ok=True)
FONT = f'{HERE}/../node_modules/pretendard/dist/public/static/Pretendard-Bold.otf'
TL = json.load(open(f'{HERE}/../voice/arbez-timing.json')); MP3 = f'{HERE}/../voice/arbez-narration.mp3'
W, H = 360, 640; DUR = 55.9; FPS = 24
SUBF = ImageFont.truetype(FONT, 20); MAXW = 290; YSUB = int(H * .70)   # 아래 20%를 비우고 그 위에

def chunks(text):
    """한 줄에 들어가게 구절(쉼표·마침표) 단위로 나누고, 그래도 길면 고르게 자른다."""
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); out = []
    parts, cur = [], ''
    for ch in text:
        cur += ch
        if ch in ',.?': parts.append(cur.strip()); cur = ''
    if cur.strip(): parts.append(cur.strip())
    for p in parts:
        if d.textlength(p, font=SUBF) <= MAXW: out.append(p); continue
        ws = p.split(' '); best = None
        for k in range(1, len(ws)):
            a, b = ' '.join(ws[:k]), ' '.join(ws[k:])
            if d.textlength(a, font=SUBF) <= MAXW and d.textlength(b, font=SUBF) <= MAXW:
                c = abs(d.textlength(a, font=SUBF) - d.textlength(b, font=SUBF))
                if best is None or c < best[0]: best = (c, a, b)
        out += [best[1], best[2]] if best else [p]
    return out
def subtitle(text, path):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.text((W / 2 - 8, YSUB), text, font=SUBF, fill='white', anchor='ma', stroke_width=3, stroke_fill='black'); im.save(path)
def card(path):
    """마지막 실제 사진 자리 (인터넷 사진은 허락 전이라 넣지 않는다)."""
    im = Image.new('RGBA', (W, H), (58, 60, 64, 255)); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(140, 140, 140), width=2)
    d.text((W / 2, H / 2 - 40), '사진 자리', font=ImageFont.truetype(FONT, 26), fill=(210, 210, 210), anchor='mm')
    im.save(path)

BREAKS = {3: ['그런데 한때는,', '이 계단 한 칸에', '사람 목숨이 걸려 있었습니다.']}   # 자동으로 끊으면 어색한 줄 (글자는 그대로)
items = []
for x in TL:
    cs = BREAKS.get(x['n']) or chunks(x['text']); assert ''.join(cs).replace(' ', '') == x['text'].replace(' ', ''), cs
    tot = sum(len(c.replace(' ', '')) for c in cs); t = x['start']
    for j, c in enumerate(cs):
        dur = (x['end'] - x['start']) * len(c.replace(' ', '')) / tot
        items.append({'n': x['n'], 'k': j, 'text': c, 'start': t, 'end': t + dur - (.1 if j < len(cs) - 1 else 0)}); t += dur
for x in items: subtitle(x['text'], f'{SUB}/s{x["n"]:02d}_{x["k"]}.png')
card(f'{SUB}/card.png')
T_CARD = items[-1]['start'] - .33   # '아르베 호텔입니다'가 시작될 때 사진 자리가 다 떠 있게
print('자막', len(items), '개, 가장 긴 줄', max(len(x['text']) for x in items), '글자')

# 자막은 입력 하나로: 빈 장과 자막 장을 시간 순서대로 잇는 목록 (입력 수십 개를 겹치면 ffmpeg가 멈춘다)
Image.new('RGBA', (W, H)).save(f'{SUB}/blank.png')
seq, t = [], 0.0
for x in items:
    e = x['end'] + .1
    if x['start'] > t: seq.append(('blank.png', x['start'] - t))
    seq.append((f's{x["n"]:02d}_{x["k"]}.png', e - max(t, x['start']))); t = e
seq.append(('blank.png', max(.1, DUR - t)))
with open(f'{SUB}/subs.txt', 'w') as fp:
    for f, d in seq: fp.write(f"file '{f}'\nduration {d:.3f}\n")
    fp.write(f"file '{seq[-1][0]}'\n")
ins = ['-framerate', str(FPS), '-i', f'{FR}/f%04d.png', '-i', MP3, '-loop', '1', '-framerate', str(FPS), '-t', str(DUR), '-i', f'{SUB}/card.png',
       '-f', 'concat', '-safe', '0', '-i', f'{SUB}/subs.txt']
fc = [f'[0]tpad=stop_mode=clone:stop_duration=1,trim=0:{DUR},setpts=PTS-STARTPTS[v0]',
      f'[2]format=rgba,fade=in:st={T_CARD:.2f}:d=0.33:alpha=1[c]', '[v0][c]overlay=0:0[v1]',
      f'[3]format=rgba,fps={FPS}[s]', '[v1][s]overlay=0:0:eof_action=pass[vout]']
last = 'vout'
OUTV = f'{WORK}/아르베-회색상자.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '1:a',
                '-t', str(DUR), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', OUTV], check=True)
print('OK', OUTV)
