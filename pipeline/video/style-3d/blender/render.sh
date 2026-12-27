#!/bin/zsh
# 리벳 공사장 3초 영상 렌더. 중간에 꺼도 다시 실행하면 이어서 그린다.
#   zsh render.sh            → 최종 화질 (2배 크기, 샘플 128)
#   zsh render.sh 32 100     → 빠른 확인용 (샘플 32, 원래 크기)
SAMPLES=${1:-128}; PCT=${2:-200}; TOTAL=72
DIR=~/Desktop/토리블/03_작업/blender; mkdir -p $DIR
find $DIR -name "f_*.png" -size -10k -delete  # 끊겼을 때 남은 빈 자리표시 파일 지우기
cd "${0:A:h}"
blender -b -P rivet.py -- --samples $SAMPLES --pct $PCT --out $DIR/f_ > $DIR/log.txt 2>&1 &
BP=$!; START=$(date +%s); FIRST=0
trap 'kill $BP 2>/dev/null; echo; echo "멈춤. 다시 실행하면 이어서 그립니다."; exit 1' INT
while kill -0 $BP 2>/dev/null; do
  N=$(find $DIR -name 'f_*.png' -size +10k | wc -l | tr -d ' ')
  NOW=$(date +%s); EL=$((NOW-START))
  if [ $N -gt 0 ] && [ $FIRST -eq 0 ]; then FIRST=$NOW; N0=$N; fi
  K=$((N*20/TOTAL)); BAR=${(l:$K::■:)}; PAD=${(l:$((20-K))::□:)}; [ $K -eq 0 ] && BAR=""; [ $K -eq 20 ] && PAD=
  if [ $FIRST -gt 0 ] && [ $N -gt $N0 ]; then
    PER=$(( (NOW-FIRST)/(N-N0) )); LEFT=$(( PER*(TOTAL-N) )); ENDT=$(date -r $((NOW+LEFT)) +%H:%M)
    MSG="장당 $((PER/60))분 $((PER%60))초 · 남은 시간 약 $((LEFT/3600))시간 $((LEFT%3600/60))분 · 끝나는 시각 $ENDT"
  elif [ $N -eq 0 ]; then MSG="장면 짓는 중 ($((EL/60))분 $((EL%60))초째, 보통 3분)"
  else MSG="첫 장 시간 재는 중"; fi
  printf '\r[%s%s] %d/%d (%d%%) · %s      ' "$BAR" "$PAD" $N $TOTAL $((N*100/TOTAL)) "$MSG"
  sleep 10
done
echo
if grep -q "Traceback\|Error" $DIR/log.txt; then echo "오류: $DIR/log.txt 확인"; tail -5 $DIR/log.txt; exit 1; fi
# 영상으로 묶기: 원래 크기로 줄이고, 채도 낮춤, 가장자리 살짝 어둡게
ffmpeg -loglevel error -y -framerate 24 -i $DIR/f_%04d.png \
  -vf "scale=1080:1920:flags=lanczos,eq=saturation=0.82,vignette=PI/6" \
  -c:v libx264 -pix_fmt yuv420p -crf 14 ~/Desktop/토리블/03_작업/리벳-블렌더-3초.mp4 && \
  echo "완성: ~/Desktop/토리블/03_작업/리벳-블렌더-3초.mp4" && open ~/Desktop/토리블/03_작업/리벳-블렌더-3초.mp4
