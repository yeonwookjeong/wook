# 렌더한 프레임 자동 검사: 화면 아래쪽(땅) 밝기가 주변 장들과 달리 갑자기 튀는 구간을 찾는다.
#   python3 check.py ~/Desktop/토리블/03_작업/preview
# 카메라가 빠르게 날아가는 구간(장면 전환)은 원래 크게 바뀌므로, 앞뒤가 비슷한데 가운데만 다른 '구멍'만 문제로 본다.
import glob, os, sys
from PIL import Image, ImageStat
d = sys.argv[1]; fs = sorted(glob.glob(os.path.join(d, 'f[0-9]*.png')))
fn = [int(os.path.basename(f)[1:5]) for f in fs]
m = [ImageStat.Stat(Image.open(f).convert('L').resize((54, 96)).crop((0, 60, 54, 96))).mean[0] for f in fs]
bad = []; i = 1
while i < len(m) - 1:
    if abs(m[i] - m[i - 1]) > 7:
        for L in range(1, 25):  # (장 수가 아니라 실제 프레임 번호로 시간을 잰다)                       # 최대 1초 동안 갔다가 원래대로 돌아오면 깜빡임
            j = i + L
            if j >= len(m): break
            if abs(m[j] - m[i - 1]) < 4 and all(abs(m[k] - m[i - 1]) > 7 for k in range(i, j)):
                bad.append((i, j - 1)); break
    i += 1
print(f'검사 {len(m)}장, 깜빡임 {len(bad)}곳')
for a, b in bad: print(f'  {fn[a] / 24:.2f}초 ~ {fn[b] / 24:.2f}초 ({b - a + 1}장)')
