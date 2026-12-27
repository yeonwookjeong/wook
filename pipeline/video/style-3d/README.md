# 3D 그림체 시험 (2026-12-27)
three.js 0.170으로 그린 도쿄타워. 잎 단위 나무, 파란 그림자, 외곽선, 먼 도시 안개. 사진·AI 이미지 미사용.
실행: 이 폴더에서 `npm i three@0.170.0 playwright && npx playwright install chromium && python3 -m http.server 8790` 후 다른 창에서 `node shot.cjs 1080 abc`(정지) / `mkdir -p fr && node anim.cjs 0 1`(프레임) → ffmpeg로 묶기

## 마지막 공개 장면 (f.html, anim2.cjs, cap.cjs, go.sh)
실제 사진의 시점에 3D 카메라를 맞춘 뒤 0.2초 동안 사진으로 바꾼다. `window.fin()`이 사진용 카메라.
맞추는 순서: 사진에서 높이를 아는 지점 3곳(꼭대기, 전망대, 지평선)으로 축척 계산 → 거리·방위각 추정 → 탑 폭과 주변 건물 위치 조정.
시험에 쓴 사진은 도쿄타워 공식 홈페이지 것이라 레포에 넣지 않음. 업로드용은 Envato 등 사용 가능한 사진으로 교체할 것.
실행하려면 사진을 세로로 잘라 `end.png`(1080x1920)로 두고, `npm i pretendard@1.3.9`, `mkdir ff`, `node cap.cjs`, `node anim2.cjs 0 1`, `bash go.sh`.
