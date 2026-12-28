# 실험 002: 빛에 무너지는 건물

5층 건물에 빛나는 구체가 박혀 층을 뚫고 떨어지며 무너지는 4.2초 세로 영상. 3D 모델, 음원, 영상 생성 AI 없이 전부 코드로 만들었다.

## 다시 만들기

```bash
pip install bpy numpy scipy pillow OpenEXR   # 블렌더 5.3.1, 파이썬 3.13에서 확인. ffmpeg 필요
python sim.py 55 3.9                         # 물리 계산, 약 2분 (조각 밀도, 초)
mkdir -p full && python shot.py "$PWD/full" 648 12 0:100   # 그래픽카드 없이 약 25분
python post.py full png all                  # 먼지, 빛 번짐, 색 보정, 약 1분
python sound.py
ffmpeg -framerate 24 -i png/%04d.png -i a.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -shortest out.mp4
```

## 알아낸 것

- 조각 4,889개를 블렌더 강체 물리로 계산하는 데 2분이면 된다. 병목은 물리가 아니라 렌더링이다(한 장 12~17초).
- 조각마다 풀려나는 시각을 정해 두면 건물이 한꺼번에 부서지지 않고 순서대로 무너진다. 접착을 물리로 푼 것이 아니라 연출한 것이다.
- 먼지는 3D 연기가 아니라 깊이값으로 가린 2D 입자다. 한 장에 2초 안쪽으로 끝난다.
- 남은 것: 철근, 유리, 가구가 없다. 648x1152로 그려 1080x1920으로 키웠다. 잔해가 완전히 멈추기 전에 끝난다.
