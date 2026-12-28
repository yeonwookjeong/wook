#!/bin/zsh
# 도쿄타워 60초 최종 그림 렌더 (EEVEE 1080x1920). 중간에 꺼도 다시 실행하면 이어서 그린다.
#   zsh render_final.sh                         → 본 렌더 (03_작업/final)
#   zsh render_final.sh preview --pct 50 --samples 8  → 빠른 시험본 (03_작업/preview)
TOTAL=${TOTAL:-1355}; NAME=${1:-final}; shift 2>/dev/null; DIR=~/Desktop/토리블/03_작업/$NAME; mkdir -p $DIR
cd "${0:A:h}"
blender -b -P final.py -- --out $DIR/f "$@" > $DIR/log.txt 2>&1 &
BP=$!; START=$(date +%s); FIRST=0
trap 'kill $BP 2>/dev/null; echo; echo "멈춤. 다시 실행하면 이어서 그립니다."; exit 1' INT
while kill -0 $BP 2>/dev/null; do
  N=$(ls $DIR | grep -c '^f[0-9]*\.png$')
  NOW=$(date +%s); EL=$((NOW-START))
  if [ $N -gt 0 ] && [ $FIRST -eq 0 ]; then FIRST=$NOW; N0=$N; fi
  K=$((N*20/TOTAL)); BAR=${(l:$K::■:)}; PAD=${(l:$((20-K))::□:)}; [ $K -eq 0 ] && BAR=""; [ $K -eq 20 ] && PAD=
  if [ $FIRST -gt 0 ] && [ $N -gt $N0 ]; then
    PER10=$(( (NOW-FIRST)*10/(N-N0) )); LEFT=$(( PER10*(TOTAL-N)/10 )); ENDT=$(date -r $((NOW+LEFT)) +%H:%M)
    MSG="장당 $((PER10/10)).$((PER10%10))초 · 남은 시간 약 $((LEFT/3600))시간 $((LEFT%3600/60))분 · 끝나는 시각 $ENDT"
  elif [ $N -eq 0 ]; then MSG="장면 짓는 중 ($((EL/60))분 $((EL%60))초째, 보통 1분)"
  else MSG="첫 장 시간 재는 중"; fi
  printf '\r[%s%s] %d/%d (%d%%) · %s      ' "$BAR" "$PAD" $N $TOTAL $((N*100/TOTAL)) "$MSG"
  sleep 15
done
echo
if grep -q "Traceback" $DIR/log.txt; then echo "오류: $DIR/log.txt 확인"; tail -5 $DIR/log.txt; exit 1; fi
echo "렌더 끝"; python3 check.py $DIR
