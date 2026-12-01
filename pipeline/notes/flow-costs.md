# 구글 플로우 크레딧 메모 (2026-11-09, 공식 도움말 + 실사용)

- 보유: 매일 50 (그날 첫 생성 기준으로 다음 날 다시 생김, 이월 없음) + AI Plus 월 200 (결제일 갱신, 다음 갱신 12/6 15:35)
- Omni Flash 1.2: 360p 초당 1, 720p 초당 3. **시작+끝 프레임 이어 붙이기는 720p만** → 8초 24, 10초 30
- Veo 3.1 Lite: 720p 4/6/8초, 비Ultra 10 (시작+끝 프레임 지원 여부 미확인)
- 1080p 업스케일: Plus 이상 10초까지 0
- 이미지 Nano Banana Pro: 장당 약 12 (추정, 활동 내역으로 확인 필요)
- 실수 기록: 에이전트 채팅에 맡겼다가 프레임 없이 720p 8초(24) 생성됨 → 시작·끝 프레임이 칸에 들어갔는지 눈으로 확인 후 승인

# 국토지리원 항공사진 (2026-11-19 확인)
- 타일: cyberjapandata.gsi.go.jp/xyz/{ort_riku10 1936~42 | ort_USA10 1945~50 | ort_old10 1961~69 | gazo1~4 1974~90 | seamlessphoto 현재}/{z}/{x}/{y}
- 사진 타일은 '기본측량성과 이외'라 국토지리원 콘텐츠 이용규약(PDL1.0)으로 출처 표기만으로 이용. 가공했으면 가공 사실도 표기
- 표기 예: 출처: 국토지리원 공중사진(1945~1950) 가공 / 지리원 타일 목록 https://maps.gsi.go.jp/development/ichiran.html
- www.gsi.go.jp 접속은 TLS 구형 재협상 허용이 필요 (OPENSSL_CONF로 UnsafeLegacyRenegotiation)

# PLATEAU 3D 도시 모델 (2026-12-01 확인)
- 목록 API: api.plateauview.mlit.go.jp/datacatalog/plateau-datasets → 미나토구 13103 bldg lod1/2/3 (텍스처 포함) 3D Tiles
- 도쿄타워 포함 (measuredHeight 332.1m, 텍스처 있음)
- 이용 조건: PDL1.0, CC BY 4.0 호환. 출처 표기 + 가공 사실 표기. 예) 출처: 국토교통성 PLATEAU 3D 도시 모델(가공)
- 렌더: three.js 0.170 + 3d-tiles-renderer 0.4.6 (GLTFExtensionsPlugin rtc+draco, ReorientationPlugin up +y), 바닥은 국토지리원 seamlessphoto
