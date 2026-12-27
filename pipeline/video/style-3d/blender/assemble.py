# 회색 상자 프레임 + v9 내레이션 + 자막 + 마지막 사진 자리 → mp4, 그리고 15줄 한 장 이미지
#   python3 assemble.py          → 회색 상자 (360x640)
#   python3 assemble.py final    → 최종 그림 (1080x1920, 채도 낮춤·가장자리 어둡게)
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.expanduser('~/Desktop/토리블/03_작업'); FINAL = 'final' in sys.argv[1:]; S = 3 if FINAL else 1
FR = f'{WORK}/' + ('final' if FINAL else 'blockout'); SUB = f'{WORK}/' + ('final_sub' if FINAL else 'blockout_sub')
os.makedirs(SUB, exist_ok=True)
FONT = f'{HERE}/../node_modules/pretendard/dist/public/static/Pretendard-Bold.otf'
TL = json.load(open(f'{HERE}/../voice/v9-timing.json')); MP3 = f'{HERE}/../voice/v9-narration.mp3'
W, H = 360 * S, 640 * S; T_FREEZE = 56.41; T_DIS = 57.81 - .33; T_NAME = 57.91; DUR = 59.6

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split(' '):
        nxt = (cur + ' ' + w).strip()
        if d.textlength(nxt, font=f) <= maxw: cur = nxt
        else: lines.append(cur); cur = w
    return lines + [cur]
def subtitle(text, path):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 21 * S)
    ls = wrap(d, text, f, 318 * S); y = 548 * S - len(ls) * 27 * S
    for l in ls:
        d.text((W / 2, y), l, font=f, fill='white', anchor='ma', stroke_width=3 * S, stroke_fill='black'); y += 27 * S
    im.save(path)
def card(path, name=False):
    im = Image.new('RGBA', (W, H), (58, 60, 64, 255)) if not name else Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if not name:
        d.rectangle([20 * S, 20 * S, W - 20 * S, H - 20 * S], outline=(140, 140, 140), width=2 * S)
        d.text((W / 2, H / 2 + 60 * S), '[실제 도쿄타워 사진 자리]', font=ImageFont.truetype(FONT, 20 * S), fill=(200, 200, 200), anchor='mm')
        d.text((W / 2, H / 2 + 90 * S), 'Envato 사진으로 교체', font=ImageFont.truetype(FONT, 14 * S), fill=(160, 160, 160), anchor='mm')
    else:
        d.text((W / 2, 250 * S), '도쿄타워', font=ImageFont.truetype(FONT, 46 * S), fill='white', anchor='mm', stroke_width=4 * S, stroke_fill='black')
    im.save(path)

items = [x for x in TL if x['n'] != 16]  # 16번 '도쿄타워입니다'는 사진 위 이름으로 대신
for x in items: subtitle(x['text'], f'{SUB}/s{x["n"]:02d}.png')
card(f'{SUB}/card.png'); card(f'{SUB}/name.png', True)

ins = ['-framerate', '24', '-i', f'{FR}/f%04d.png', '-i', MP3, '-loop', '1', '-t', str(DUR), '-i', f'{SUB}/card.png', '-loop', '1', '-t', str(DUR), '-i', f'{SUB}/name.png']
fc = [f'[0]tpad=stop_mode=clone:stop_duration={DUR - T_FREEZE + .1},trim=0:{DUR},setpts=PTS-STARTPTS' + (',eq=saturation=0.82,vignette=PI/6' if FINAL else '') + '[v0]',
      f'[2]format=rgba,fade=in:st={T_DIS:.2f}:d=0.33:alpha=1[c]', '[v0][c]overlay=0:0[v1]',
      f"[v1][3]overlay=0:0:enable='gte(t,{T_NAME})'[v2]"]
last = 'v2'
for k, x in enumerate(items):
    ins += ['-loop', '1', '-t', str(DUR), '-i', f'{SUB}/s{x["n"]:02d}.png']
    fc.append(f"[{last}][{4 + k}]overlay=0:0:enable='between(t,{x['start']},{x['end'] + .12})'[o{k}]"); last = f'o{k}'
NAME = '최종' if FINAL else '회색상자'; OUTV = f'{WORK}/도쿄타워-{NAME}-60초.mp4'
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
