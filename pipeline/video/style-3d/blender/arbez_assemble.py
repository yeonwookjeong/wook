# 아르베 회색 상자 프레임 + 목소리 + 한 줄 자막 + 마지막 '사진 자리' 판 → mp4
#   python3 arbez_assemble.py
# 자막: 화면 가운데 아래, 한 줄씩. 화면 아래 20%와 오른쪽 끝은 비운다 (앱 버튼 자리).
import json, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser('~/Desktop/토리블/03_작업'); FR = f'{WORK}/arbez'; SUB = f'{WORK}/arbez_sub'
os.makedirs(SUB, exist_ok=True)
FONT = f'{HERE}/../node_modules/pretendard/dist/public/static/Pretendard-Bold.otf'   # '사진 자리' 판
JUA = '/Library/Fonts/Jua-Regular.ttf'   # 자막: 주아체 (DECISIONS.md 2026-12-29)
TL = json.load(open(f'{HERE}/../voice/arbez-timing.json')); MP3 = f'{HERE}/../voice/arbez-narration.mp3'
W, H = 360, 640; DUR = 61.6; FPS = 24
SUBF = ImageFont.truetype(JUA, 26); MAXW = 290; YSUB = int(H * .70)   # 아래 20%를 비우고 그 위에

def chunks(text):
    """한 줄에 들어가게 구절(쉼표·마침표) 단위로 나누고, 그래도 길면 고르게 자른다."""
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); out = []
    parts, cur = [], ''
    for ch in text:
        cur += ch
        if ch in ',.?': parts.append(cur.strip()); cur = ''
    if cur.strip(): parts.append(cur.strip())
    def split(p):
        if d.textlength(p, font=SUBF) <= MAXW: return [p]
        ws = p.split(' ')
        if len(ws) < 2: return [p]
        # 가장 긴 쪽이 가장 짧아지는 자리에서 자르고, 그래도 길면 다시 자른다
        k = min(range(1, len(ws)), key=lambda k: max(d.textlength(' '.join(ws[:k]), font=SUBF), d.textlength(' '.join(ws[k:]), font=SUBF)))
        return split(' '.join(ws[:k])) + split(' '.join(ws[k:]))
    for p in parts: out += split(p)
    return out
HL = ['일곱 번째 칸', '열방의 의인']   # 형광 연두 강조 (한 편에 2~3곳)
LIME, INK = (198, 255, 26), (17, 17, 17)
def subtitle(text, path):
    """흰 주아체 + 두꺼운 검은 테두리 + 오른쪽 아래 그림자, 오른쪽으로 9도 기울임. 강조 말은 형광 연두."""
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    segs, rest = [], text
    while rest:
        hits = [(rest.find(h), h) for h in HL if h in rest]
        if not hits: segs.append((rest, 'white')); break
        i, h = min(hits); segs += [(rest[:i], 'white'), (h, LIME)]; rest = rest[i + len(h):]
    segs = [s for s in segs if s[0]]
    x0 = W / 2 - 8 - d0.textlength(text, font=SUBF) / 2
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for dx, dy, fill, sw in ((2, 2, INK, 3), (0, 0, INK, 3), (0, 0, None, 0)):   # 그림자 → 테두리 → 글자 (구절 경계에서 테두리가 글자를 덮지 않게)
        x = x0
        for s, c in segs:
            d.text((x + dx, YSUB + dy), s, font=SUBF, fill=fill or c, stroke_width=sw, stroke_fill=INK); x += d0.textlength(s, font=SUBF)
    k = math.tan(math.radians(9)); cy = YSUB + 13
    im = im.transform((W, H), Image.AFFINE, (1, k, -k * cy, 0, 1, 0), resample=Image.BICUBIC)
    im.save(path)
def card(path):
    """마지막 실제 사진 자리 (인터넷 사진은 허락 전이라 넣지 않는다)."""
    im = Image.new('RGBA', (W, H), (58, 60, 64, 255)); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(140, 140, 140), width=2)
    d.text((W / 2, H / 2 - 40), '사진 자리', font=ImageFont.truetype(FONT, 26), fill=(210, 210, 210), anchor='mm')
    im.save(path)

BREAKS = {   # 자동으로 끊으면 어색한 줄 (글자는 그대로)
    3: ['그런데 한때는,', '이 계단 한 칸에', '사람 목숨이', '걸려 있었습니다.'],
    6: ['1862년,', '두 나라가 국경을', '새로 긋는데,', '하필 이 남자 땅을', '지나갑니다.'],
    11: ['그런데 80년쯤 뒤,', '프랑스에 걸쳐', '지은 게 문제가 됩니다.', '2차 대전이 터진 거죠.'],
    15: ['숨겨 준 건', '주인 막스 아르베', '부부였습니다.'],
    16: ['훗날 이스라엘은,', "그를 '열방의 의인'으로", '기립니다.'],
}   # 자동으로 끊으면 어색한 줄 (글자는 그대로)
items = []
for x in TL:
    cs = BREAKS.get(x['n']) or chunks(x['text']); assert ''.join(cs).replace(' ', '') == x['text'].replace(' ', ''), cs
    tot = sum(len(c.replace(' ', '')) for c in cs); t = x['start']
    for j, c in enumerate(cs):
        dur = (x['end'] - x['start']) * len(c.replace(' ', '')) / tot
        items.append({'n': x['n'], 'k': j, 'text': c, 'start': t, 'end': t + dur - (.1 if j < len(cs) - 1 else 0)}); t += dur
assert all(ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(x['text'], font=SUBF) <= MAXW for x in items), [x['text'] for x in items if ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(x['text'], font=SUBF) > MAXW]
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
