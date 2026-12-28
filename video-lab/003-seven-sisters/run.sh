#!/bin/bash
# 세븐시스터즈 영상 만들기. 사용: ./run.sh test | ./run.sh | ./run.sh high
# 중간에 멈춰도 다시 실행하면 이어서 그린다.
set -euo pipefail
cd "$(dirname "$0")"
MODE="${1:-normal}"
case "$MODE" in
  test)   W=1280; SPP=24; FR="0,60,119"; EXR=exr_test ;;
  normal) W=1920; SPP=48; FR="0:120";    EXR=exr_normal ;;
  high)   W=2560; SPP=96; FR="0:120";    EXR=exr_high ;;
  *) echo "사용: ./run.sh test | ./run.sh | ./run.sh high"; exit 1 ;;
esac
if [ "$(uname -s)" = "Darwin" ] && [ "$(uname -m)" != "arm64" ]; then echo "인텔 맥이거나 터미널이 Rosetta로 실행 중입니다. 애플 실리콘 맥의 기본 터미널에서 실행해 주세요."; exit 1; fi
if [ ! -x .venv/bin/python ]; then
  if ! command -v uv >/dev/null 2>&1; then export PATH="$HOME/.local/bin:$PATH"; fi
  if ! command -v uv >/dev/null 2>&1; then echo "uv가 없습니다. 먼저 설치해 주세요: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; fi
  uv venv --python 3.13 .venv
fi
if [ ! -f .venv/ready ]; then
  echo "블렌더 엔진을 설치합니다 (처음 한 번, 약 500MB)"
  uv pip install --python .venv/bin/python bpy==5.3.1 numpy scipy pillow OpenEXR imageio-ffmpeg && touch .venv/ready
fi
PY=.venv/bin/python
$PY land.py
if command -v caffeinate >/dev/null 2>&1; then KEEP="caffeinate -i"; else KEEP=""; fi   # 렌더링 중 잠자기 방지
$KEEP $PY scene.py --out "$EXR" --width $W --spp $SPP --frames "$FR" 2>&1 | grep --line-buffered -E '번 |장치|Error|Traceback|error' || true
PNG="png_$MODE"; $PY grade.py "$EXR" "$PNG"
if [ "$MODE" = test ]; then echo "정지 화면 3장: $PWD/$PNG"; if command -v open >/dev/null 2>&1; then open "$PNG"; fi; exit 0; fi
N=$(ls "$PNG"/*.png | wc -l | tr -d ' ')
if [ "$N" != 120 ]; then echo "120장 중 $N장만 나왔습니다. 다시 실행하면 이어서 그립니다."; exit 1; fi
$PY sound.py
FF=$($PY -c "import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())")
"$FF" -y -loglevel error -framerate 24 -i "$PNG/%04d.png" -i a.wav -vf scale=out_color_matrix=bt709 -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "seven-sisters-$MODE.mp4"
echo "완성: $PWD/seven-sisters-$MODE.mp4"; if command -v open >/dev/null 2>&1; then open "seven-sisters-$MODE.mp4"; fi
