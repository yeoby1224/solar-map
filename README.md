# 태양계 실시간 지도 (solar.yeobylab.com)

여비랩(YeobyLab)의 무료 태양계 3D 지도 웹 앱입니다. `https://solar.yeobylab.com/`로 배포됩니다.

- **태양계 지도**: NASA JPL 케플러 궤도 계산으로 9개 행성(명왕성 포함)과 21개 위성의 현재 위치를 3D로 표시, 타임머신·타임랩스·기준(태양↔지구)·간격(보기 편한 간격↔실제 거리 비율)·명왕성 토글
- **지구 시선**: 관측 지점(지구 또는 선택한 행성)에서 바라본 태양·행성 방향을 실제 황도 좌표 그대로 1인칭 하늘로 표시 — 이각·황경·합/충 정렬 안내
- **달 위치 기준 간단 보기**: 상단 오른쪽 「간단 보기」 버튼 → 오늘·앱 위치 기준 **달 남중(달이 가장 높이 뜨는 시각)**의 남쪽 하늘 미니 그래픽(동 90° 왼쪽 ~ 남 180° 가운데 ~ 서 270° 오른쪽, 지평선 0° ~ 천정 90°) + `−1h / 남중 / +1h / 지금` 시간 조절 + 지평선 위 행성 표(고도·방위·달 기준 동쪽/서쪽 각도). Android 홈 위젯과 같은 계산·배치 규칙, 한글/EN 전환
- **내 하늘 · 별자리**: 위치·시간 기준 태양·달·8행성 고도/방위, 별자리 23개 같이 보기, 하단 도크 퀵 바의 **「별자리」 · 「북쪽 정렬」**(북쪽 N을 화면 맨 위 12시 방향으로 고정 · 끄면 좌우 자유 회전)
- **조작**: 드래그 회전·핀치/휠 확대, 자유 이동(이동 모드·우클릭 드래그·Shift+드래그·두 손가락 드래그), 하단 컴팩트 범례, 선택 행성 위성 카드
- **슬림 모바일 UI**: 상단 HUD 한 줄 레일(가로 스와이프), 하단 도크 한 줄 레일(모드 탭 + 빠른 시점 · 내 하늘 모드에선 퀵 바 「별자리」·「북쪽 정렬」) · 범례 · **한 줄 시간·재생 바**(▶/⏸ · 간격 · 실시간 · 날짜), 내 하늘·시선 패널은 컴팩트 칩으로 접힘(탭하면 27dvh 시트), 배속 **1분/초·1주/초** 추가
- **언어**: 상단 `한글 | EN` 전환 (`localStorage['solar.lang']`)
- 소스: `/workspace/solar-system-miniapp/index.html` (미니앱)을 웹 배포용으로 복사해 SEO·OG 메타 태그·JSON-LD와 Cloudflare Web Analytics 스니펫을 추가한 단일 `index.html` — 동기화: `python3 scripts/sync_index.py`
- 배포: GitHub Pages (`yeoby1224/solar-map`, `CNAME` = `solar.yeobylab.com`, Cloudflare DNS only CNAME → `yeoby1224.github.io`)
- 자산 재생성: `scripts/make_assets.py` (og-image.png · apple-touch-icon.png)
- 로컬 검증: `LD_LIBRARY_PATH=/workspace/browser-libs/usr/lib/x86_64-linux-gnu:/workspace/browser-libs/lib/x86_64-linux-gnu python3 tests/test_site.py`
- **개인정보처리방침**: `privacy.html` (`https://solar.yeobylab.com/privacy.html`) — 앱 `com.yeoby.solarmap`과 웹사이트에 공통 적용. Play Console 앱 콘텐츠 개인정보처리방침 URL로 사용
