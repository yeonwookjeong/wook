# 실험 001: 빛을 남기는 무용수

실제 무용수의 모션캡처에 코드로 빚은 몸을 입히고, 손끝(금색)과 발끝(파랑)이 지나간 길을 빛으로 남긴 5.3초 세로 영상.

## 다시 만들기

```bash
pip install bpy numpy scipy scikit-image pillow   # 블렌더 5.3.1, 파이썬 3.13에서 확인. ffmpeg 필요
mkdir -p full
python dance.py "$PWD/full" 720 24 0:128          # 폭, 샘플 수, 프레임 구간. 그래픽카드 없이 약 20분
python finish.py                                  # 빛 번짐과 소리, out.mp4
```

정지 화면만 볼 때는 구간 대신 `30,76,100`처럼 프레임 번호를 준다.

## 알아낸 것

- 되는 것: 3D 모델 파일 없이 관절 좌표만으로 매끈한 몸, 궤적, 카메라, 동작에 맞춘 소리.
- 남은 것: 발이 바닥에서 조금 떠 보이는 순간이 있다(발 고정 처리 없음). 무릎과 손목이 마네킹 같다. 얼굴, 손가락, 옷이 없다. 720x1280으로 그려 1080x1920으로 키웠다.

## 출처

CMU 모션캡처 05_09. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
