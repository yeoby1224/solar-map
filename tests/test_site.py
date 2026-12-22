#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""태양계 실시간 지도 웹 배포(solar-system-web) 검증.

  LD_LIBRARY_PATH=/workspace/browser-libs/usr/lib/x86_64-linux-gnu:/workspace/browser-libs/lib/x86_64-linux-gnu \
    python3 solar-system-web/tests/test_site.py

- 정적 파일(CNAME·robots·sitemap·메타·JSON-LD·비컨·자산)과 미니앱 복사본 무결성 확인
- 로컬 HTTP 서버로 모바일(390×844): 콘솔 에러 0, 한글↔EN 전환, 지구 시선,
  내 하늘·별자리, 실제 거리, 위성 표시, 자유 이동 확인
- 데스크톱(1280×800): 위성 21개 표시, 우클릭 드래그 자유 이동, 콘솔 에러 0
"""
import functools
import http.server
import json
import math
import os
import re
import socketserver
import threading
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
WEB = HERE.parent
ROOT = WEB.parent
MINIAPP = ROOT / "solar-system-miniapp" / "index.html"
SITE = "https://solar.yeobylab.com/"
TOKEN = "da463881c6ce44639e9d06f9bea7bed0"
PORT = 7834
SHOTS = ROOT / "downloads" / "solar-system-web"
SHOTS.mkdir(parents=True, exist_ok=True)

results = []


def check(name, cond, detail=""):
    results.append((bool(cond), name, str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail != "" else ""))


def stub_beacon(ctx):
    ctx.route("https://static.cloudflareinsights.com/beacon.min.js",
              lambda route: route.fulfill(status=200, content_type="application/javascript",
                                          body="/* Cloudflare Web Analytics beacon (stubbed in local test) */"))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def st(page):
    return page.evaluate("window.__solar.getState()")


def set_date(page, value):
    page.fill("#dtInput", value)
    page.dispatch_event("#dtInput", "change")
    page.wait_for_timeout(500)


def main():
    def tx(rel):
        return (WEB / rel).read_text(encoding="utf-8")

    # ---------- 1. 정적 파일 ----------
    required = ["index.html", "privacy.html", "CNAME", "robots.txt", "sitemap.xml", "favicon.svg", "og-image.png",
                "apple-touch-icon.png", "README.md"]
    missing = [f for f in required if not (WEB / f).is_file()]
    check("필수 파일 %d개 존재" % len(required), not missing, missing)
    check("CNAME = solar.yeobylab.com", tx("CNAME").strip() == "solar.yeobylab.com", tx("CNAME").strip())
    robots = tx("robots.txt")
    check("robots.txt Sitemap = https://solar.yeobylab.com/sitemap.xml",
          "Sitemap: https://solar.yeobylab.com/sitemap.xml" in robots)
    sm = tx("sitemap.xml")
    check("sitemap.xml loc = https://solar.yeobylab.com/", f"<loc>{SITE}</loc>" in sm)
    check("sitemap.xml privacy.html 포함", "<loc>https://solar.yeobylab.com/privacy.html</loc>" in sm)
    pv = tx("privacy.html")
    check("privacy.html: 시행일·운영자·문의·패키지명·핵심 문구",
          "시행일: 2026년 12월 20일" in pv and "여비랩" in pv and "lsyibbo@gmail.com" in pv
          and "com.yeoby.solarmap" in pv and "localStorage" in pv and "제3자" in pv
          and "광고·분석 SDK" in pv and "위치" in pv
          and '<link rel="canonical" href="https://solar.yeobylab.com/privacy.html">' in pv)
    im = Image.open(WEB / "og-image.png")
    check("og-image.png 1200×630 PNG", im.size == (1200, 630) and im.format == "PNG", f"{im.size} {im.format}")
    im2 = Image.open(WEB / "apple-touch-icon.png")
    check("apple-touch-icon.png 180×180 PNG", im2.size == (180, 180) and im2.format == "PNG", f"{im2.size}")
    check("favicon.svg 유효", "<svg" in tx("favicon.svg"))

    src = tx("index.html")
    mini = MINIAPP.read_text(encoding="utf-8")
    check("index: canonical = https://solar.yeobylab.com/", f'<link rel="canonical" href="{SITE}">' in src)
    check("index: og:url = https://solar.yeobylab.com/", f'<meta property="og:url" content="{SITE}">' in src)
    check("index: og:image = https://solar.yeobylab.com/og-image.png",
          '<meta property="og:image" content="https://solar.yeobylab.com/og-image.png">' in src)
    check("index: twitter:card = summary_large_image", 'name="twitter:card" content="summary_large_image"' in src)
    check("index: description·robots 메타", '<meta name="description" content="태양계 실시간 지도' in src
          and '<meta name="robots" content="index, follow">' in src)
    ld = json.loads(src.split('<script type="application/ld+json">')[1].split("</script>")[0])
    check("index: JSON-LD WebApplication · 태양계 실시간 지도",
          ld.get("@type") == "WebApplication" and ld.get("name") == "태양계 실시간 지도"
          and ld.get("url") == SITE and ld.get("publisher", {}).get("url") == "https://yeobylab.com/", ld.get("name"))
    check("index: favicon·apple-touch-icon 연결",
          '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in src
          and '<link rel="apple-touch-icon" href="apple-touch-icon.png">' in src)
    check("index: Cloudflare Web Analytics 스니펫 (solar 토큰)",
          "static.cloudflareinsights.com/beacon.min.js" in src
          and f'''data-cf-beacon='{{"token": "{TOKEN}"}}'>''' in src
          and src.rindex("<!-- Cloudflare Web Analytics -->") < src.rindex("</body>"))
    check("index: 옛 github.io 주소 없음", "github.io" not in src)
    check("<title> 태양계 실시간 지도 유지", "<title>태양계 실시간 지도</title>" in src)
    check("본문(스타일~스크립트) 글자 단위 동일 — 헤드 메타·비컨 삽입분만 차이",
          src.split("<style>", 1)[1].split("<!-- Cloudflare Web Analytics -->")[0]
          == mini.split("<style>", 1)[1].split("</body>")[0])

    # ---------- 2. 로컬 서버 ----------
    handler = functools.partial(QuietHandler, directory=str(WEB))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}/"
    for f in ("index.html", "privacy.html", "robots.txt", "sitemap.xml", "og-image.png", "favicon.svg", "apple-touch-icon.png"):
        with urllib.request.urlopen(base + f) as r:
            check("HTTP 200: " + f, r.status == 200, r.status)

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ===================== 모바일 390×844 =====================
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  color_scheme="light", locale="ko-KR", is_mobile=True, has_touch=True)
        stub_beacon(ctx)
        page = ctx.new_page()
        errs, fails, exts = [], [], []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("requestfailed", lambda r: fails.append(r.url))
        page.on("request", lambda r: exts.append(r.url)
                if not r.url.startswith(base) and "cloudflareinsights.com" not in r.url else None)

        page.goto(base, wait_until="networkidle")
        page.wait_for_function("window.__solar && window.__solar.ready === true", timeout=10000)
        page.wait_for_timeout(900)
        s0 = st(page)
        check("모바일: 페이지 로드·window.__solar.ready", s0["ready"] is True)
        check("모바일: 제목 태양계 실시간 지도 · 한글 기본", page.title() == "태양계 실시간 지도" and s0["lang"] == "ko")
        check("모바일: canvas 비어 있지 않음(3D 렌더)", page.evaluate('''() => {
            const c = document.querySelector('#sky'); const g = c.getContext('2d');
            const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0;
            for (let i = 0; i < d.length; i += 4 * 13) if (d[i+3] > 20 && (d[i]+d[i+1]+d[i+2]) > 60) n++;
            return n; }''') >= 2000)
        check("모바일: 가로 스크롤 없음",
              page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        check("모바일: 콘솔·페이지 에러 0", not errs, errs[:3])
        check("모바일: 실패 요청 0", not fails, fails[:3])
        check("모바일: 비컨 외 외부 요청 0", not exts, exts[:3])
        slim0 = page.evaluate('''() => {
            const vh = innerHeight, st = document.querySelector('#stage').getBoundingClientRect();
            const side = document.querySelector('.side').getBoundingClientRect();
            const tr = document.querySelector('.timerow').getBoundingClientRect();
            const cs = ['#playBtn', '#speedSel', '#nowBtn', '#dtInput'].map(s => document.querySelector(s).getBoundingClientRect());
            return { stageRatio: st.height / vh, sideH: side.height, timerH: tr.height,
                     oneRow: cs.every(c => Math.abs(c.top - cs[0].top) <= 1 && c.height >= 43.5) };
        }''')
        check("모바일 슬림: 캔버스 ≥ 75% · 하단 도크 ≤ 155px · 시간 바 한 줄 ≤ 48px",
              slim0["stageRatio"] >= 0.75 and slim0["sideH"] <= 155 and slim0["timerH"] <= 48 and slim0["oneRow"], slim0)
        check("모바일: 1분/초 짧은 간격 옵션 포함",
              [o.strip() for o in page.locator("#speedSel option").all_text_contents()] == ["×1 실시간", "1분/초", "1시간/초", "1일/초", "1주/초", "1달/초", "1년/초"])

        # ---- 위성 표시(기본 전체 지도) ----
        ms0 = s0["moonSystems"]
        check("위성 표시: 전체 지도 기본 화면 위성 있는 6행성(지구·화성·목성·토성·천왕성·해왕성) 모두 표시",
              all(ms0[k]["shown"] == ms0[k]["count"] and ms0[k]["count"] > 0
                  for k in ("earth", "mars", "jupiter", "saturn", "uranus", "neptune"))
              and all(ms0[k]["count"] == 0 for k in ("mercury", "venus", "pluto")),
              {k: (v["count"], v["shown"]) for k, v in ms0.items()})
        check("위성 표시: 위성 점 21개 렌더링 · 행성 원반 밖 배치",
              len(s0["moonsOnMap"]) == 21
              and all(m["distPx"] >= ms0[m["planet"]]["planetR"] + 1.5 for m in s0["moonsOnMap"]),
              len(s0["moonsOnMap"]))

        # ---- 자유 이동(pan) ----
        page.click("#zoomReset")
        page.wait_for_timeout(700)
        s = st(page)
        sun0 = next(h for h in s["hits"] if h["kind"] == "sun")
        page.click("#panModeBtn")
        page.wait_for_timeout(200)
        check("자유 이동: 「이동 모드」 탭 → dragMode=pan · aria-pressed=true",
              st(page)["dragMode"] == "pan" and page.locator("#panModeBtn").get_attribute("aria-pressed") == "true")
        page.mouse.move(190, 260)
        page.mouse.down()
        page.mouse.move(250, 300, steps=10)
        page.mouse.up()
        page.wait_for_timeout(900)
        s = st(page)
        sun1 = next(h for h in s["hits"] if h["kind"] == "sun")
        check("자유 이동: 이동 모드 드래그 → 카메라 타겟(pan) 이동 · 손가락 따라 이동",
              math.hypot(*s["pan"]) > 0.3 and abs((sun1["x"] - sun0["x"]) - 60) < 12
              and abs((sun1["y"] - sun0["y"]) - 40) < 12, (s["pan"], round(sun1["x"] - sun0["x"], 1), round(sun1["y"] - sun0["y"], 1)))
        page.screenshot(path=str(SHOTS / "mobile-pan.png"))
        page.click('#refSeg button[data-ref="sun"]')
        page.wait_for_timeout(800)
        check("자유 이동: 기준 버튼(태양 기준) 재탭 → pan 초기화",
              max(abs(v) for v in st(page)["pan"]) < 1e-6)
        page.click("#panModeBtn")
        page.wait_for_timeout(150)

        # ---- 지구 시선 ----
        set_date(page, "2026-12-19T21:00")
        page.click('#viewRow [data-view="sight"]')
        page.wait_for_timeout(1300)
        s = st(page)
        sg = s["sight"]
        check("지구 시선: viewMode=sight · 관측 지점=지구", s["viewMode"] == "sight" and s["sightAnchor"] == "earth" and sg["anchor"] == "earth")
        check("지구 시선: 시선 패널 표시 · 지도 전용 HUD/범례 숨김",
              page.evaluate("document.body.classList.contains('sight-mode')") and page.locator("#legend").is_hidden()
              and page.evaluate("!document.querySelector('#sightPanel').hidden"))
        check("지구 시선: 제목 \"지구 시선\" · 태양 라벨 0° 기준",
              page.locator("#sightTitle").inner_text().strip() == "지구 시선"
              and any(l["id"] == "sun" and l["text"] == "태양 (Sun)" and l["sub"] == "기준 0°" for l in s["labels"]),
              [(l["id"], l["text"]) for l in s["labels"]][:3])
        check("지구 시선: 보이는 천체에 금성·수성·명왕성 포함(이각 순 목록 9개)",
              len(sg["order"]) == 9 and {"sun", "venus", "mercury", "pluto"} <= {h["id"] for h in s["hits"]},
              (sg["order"], [h["id"] for h in s["hits"]]))
        check("지구 시선: 서방 이각 금성·수성은 태양 오른쪽, 동방 명왕성은 왼쪽",
              next(h for h in s["hits"] if h["id"] == "venus")["x"] > next(h for h in s["hits"] if h["kind"] == "sun")["x"]
              and next(h for h in s["hits"] if h["id"] == "pluto")["x"] < next(h for h in s["hits"] if h["kind"] == "sun")["x"])
        page.wait_for_timeout(600)
        page.screenshot(path=str(SHOTS / "mobile-sight-earth.png"))

        # ---- 내 하늘 · 별자리 ----
        page.click('#viewRow [data-view="iso"]')
        page.wait_for_timeout(700)
        page.click('#modeTabs button[data-mode="sky"]')
        page.wait_for_timeout(1000)
        # 모바일: 내 하늘 패널은 컴팩트 칩으로 접혀 시작 → 탭해 펼친다(슬림 UI)
        sky_col = page.evaluate('''() => {
            const vh = innerHeight, st = document.querySelector('#stage').getBoundingClientRect();
            const vw = innerWidth; let tot = 0, sky = 0;
            for (let y = 6; y < vh; y += 12) for (let x = 6; x < vw; x += 12) {
                tot++; const el = document.elementFromPoint(x, y); if (el && el.id === 'sky') sky++;
            }
            const side = document.querySelector('.side').getBoundingClientRect();
            return { collapsed: document.querySelector('#mySkyPanel').classList.contains('collapsed'),
                     stageRatio: st.height / vh, sideH: side.height, skyRatio: sky / tot };
        }''')
        check("내 하늘(접힘) 슬림: 칩으로 접힘 · 캔버스 ≥ 80% · 도크 ≤ 110px · 가림 없는 하늘 ≥ 75%",
              sky_col["collapsed"] and sky_col["stageRatio"] >= 0.80 and sky_col["sideH"] <= 110 and sky_col["skyRatio"] >= 0.75, sky_col)
        page.click("#msToggle")
        page.wait_for_timeout(500)
        page.select_option("#msBody .ms-city", "seoul")
        set_date(page, "2026-12-19T21:00")
        page.wait_for_timeout(600)
        s = st(page)
        ms = s["mySky"]
        check("내 하늘: viewMode=sky · 위치 서울 · 보이는 행성 4개(달·천왕성·토성·해왕성)",
              s["viewMode"] == "sky" and ms["location"]["presetId"] == "seoul"
              and set(ms["visible"]) == {"moon", "uranus", "saturn", "neptune"}, (s["viewMode"], ms["location"], ms["visible"]))
        check("내 하늘: 기본 별자리 OFF(0개) · 토글 표시",
              s["showConstellations"] is False and len(s["constellations"]) == 0 and page.locator("#conToggle").is_visible())
        page.click("#conToggle")
        page.wait_for_timeout(800)
        s_on = st(page)
        check("내 하늘: 「별자리 같이 보기」 ON → 별자리 23개 이상 로드 · 라벨 표시",
              s_on["showConstellations"] is True and len(s_on["constellations"]) >= 23
              and sum(1 for l in s_on["labels"] if l["kind"] == "constellation") >= 15,
              len(s_on["constellations"]))
        check("내 하늘: 황도 12궁 + 오리온·큰곰·카시오페이아 포함",
              {"양자리 (Aries)", "황소자리 (Taurus)", "사자자리 (Leo)", "전갈자리 (Scorpius)",
               "오리온자리 (Orion)", "큰곰자리 (Ursa Major)", "카시오페이아자리 (Cassiopeia)"} <= {c["label"] for c in s_on["constellations"]})
        page.wait_for_timeout(500)
        page.screenshot(path=str(SHOTS / "mobile-mysky-constellations.png"))
        page.click("#conToggle")
        page.wait_for_timeout(500)
        # ---- 내 하늘 퀵 바: 패널 밖 「별자리」·「북쪽 정렬」 ----
        qb = page.evaluate('''() => {
            const R = s => { const el = document.querySelector(s); if(!el) return null; const r = el.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,right:r.right,bottom:r.bottom,top:r.top,left:r.left}; };
            const q = document.querySelector('#skyQuickBar'), cb = document.querySelector('#quickConBtn'), nb = document.querySelector('#northUpBtn');
            if (!q || !cb || !nb) return null;
            const qr = R('#skyQuickBar'), mr = R('#modeTabs'), cr = R('#mySkyPanel'), zr = R('.zoomctl');
            const ov = (a, b) => !(a.bottom <= b.top + 0.5 || b.bottom <= a.top + 0.5 || a.right <= b.left + 0.5 || b.right <= a.left + 0.5);
            return {display: getComputedStyle(q).display, w: qr.w, h: qr.h, inDock: !!q.closest('.dock-rail') && !q.closest('#mySkyPanel'),
                    con: cb.textContent.trim(), north: nb.textContent.trim(), conH: cb.getBoundingClientRect().height, northH: nb.getBoundingClientRect().height,
                    conP: cb.getAttribute('aria-pressed'), northP: nb.getAttribute('aria-pressed'), conRight: cb.getBoundingClientRect().right, northRight: nb.getBoundingClientRect().right,
                    afterTabs: cb.getBoundingClientRect().left >= mr.right - 0.5, ovChip: ov(qr, cr), ovZoom: ov(qr, zr), vw: innerWidth};
        }''')
        check("내 하늘 퀵 바: 패널 밖 도크 레일(탭 옆)에 「별자리」·「북쪽 정렬」 44px · 기본 OFF · 화면 안 · 겹침 없음",
              qb is not None and qb["display"] != "none" and qb["w"] > 0 and qb["h"] >= 43.5 and qb["inDock"] and qb["afterTabs"]
              and qb["con"] == "별자리" and qb["north"] == "북쪽 정렬" and qb["conH"] >= 43.5 and qb["northH"] >= 43.5
              and qb["conP"] == "false" and qb["northP"] == "false" and qb["northRight"] <= qb["vw"]
              and not qb["ovChip"] and not qb["ovZoom"], qb)
        page.click("#quickConBtn")
        page.wait_for_timeout(600)
        s_q = st(page)
        check("퀵 「별자리」 탭 → ON · 패널 안 토글과 동기화(.on · aria-pressed)",
              s_q["showConstellations"] is True and len(s_q["constellations"]) >= 23
              and page.evaluate("document.querySelector('#quickConBtn').getAttribute('aria-pressed')") == "true"
              and page.evaluate("document.querySelector('#conToggle').getAttribute('aria-pressed')") == "true"
              and page.evaluate("document.querySelector('#conToggle').classList.contains('on')"), s_q["showConstellations"])
        page.click("#quickConBtn")
        page.wait_for_timeout(400)
        check("퀵 「별자리」 다시 탭 → OFF · 패널 토글도 OFF",
              st(page)["showConstellations"] is False and page.evaluate("document.querySelector('#conToggle').getAttribute('aria-pressed')") == "false")
        page.click("#northUpBtn")
        page.wait_for_timeout(1100)
        sn = st(page)
        nn = {c["key"]: c for c in sn["skyCardinals"]}.get("N")
        check("퀵 「북쪽 정렬」 ON → N 라벨이 화면 상단 중앙(x≈W/2 · y<H/2) · skyNorthLock",
              sn["skyNorthLock"] is True and nn is not None and nn["visible"]
              and abs(nn["x"] - sn["canvas"]["w"] / 2) <= 1.5 and nn["y"] < sn["canvas"]["h"] / 2, (nn, sn["canvas"]))
        page.click("#northUpBtn")
        page.wait_for_timeout(400)
        check("퀵 「북쪽 정렬」 다시 탭 → OFF", st(page)["skyNorthLock"] is False and page.evaluate("document.querySelector('#northUpBtn').getAttribute('aria-pressed')") == "false")
        page.click('#modeTabs button[data-mode="map"]')
        page.wait_for_timeout(900)

        # ---- 실제 거리 ----
        page.click('#scaleSeg button[data-scale="real"]')
        page.wait_for_timeout(1400)
        s_r = st(page)
        rn_r = math.hypot(*s_r["planets"]["neptune"]["world"])
        re_r = math.hypot(*s_r["planets"]["earth"]["world"])
        check("실제 거리: 해왕성 ≈ 29.9 AU · 지구 ≈ 1 AU · 비 ≈ 30배",
              abs(rn_r - 29.876) < 0.5 and abs(re_r - 0.9839) < 0.03 and rn_r / re_r >= 25, (round(rn_r, 2), round(re_r, 2)))
        msr = s_r["moonSystems"]
        check("실제 거리: 위성 6행성 모두 표시 · 「내행성 확대」 버튼 표시",
              all(msr[k]["shown"] == msr[k]["count"] and msr[k]["count"] > 0 and msr[k]["outerPx"] >= msr[k]["planetR"] + 6
                  for k in ("earth", "mars", "jupiter", "saturn", "uranus", "neptune"))
              and len(s_r["moonsOnMap"]) >= 18 and s_r["innerBtnVisible"] and page.locator("#innerBtn").is_visible(),
              (len(s_r["moonsOnMap"]), s_r["innerBtnVisible"]))
        page.wait_for_timeout(800)
        page.screenshot(path=str(SHOTS / "mobile-real-scale.png"))
        page.click('#scaleSeg button[data-scale="compact"]')
        page.wait_for_timeout(900)

        # ---- 한글 ↔ EN 전환 ----
        page.click('#langSeg button[data-lang="en"]')
        page.wait_for_timeout(800)
        s = st(page)
        check("EN 전환: state.lang=en · html lang=en · document.title 영문",
              s["lang"] == "en" and page.evaluate("document.documentElement.lang") == "en"
              and page.title() == "Solar System Live Map", page.title())
        check("EN 전환: localStorage solar.lang=en · 헤더·탭·범례 영문",
              page.evaluate("localStorage.getItem('solar.lang')") == "en"
              and page.locator(".brand h1").inner_text().strip() == "Solar System Live Map"
              and page.locator(".brand .sub").inner_text().strip() == "3D sky map · NASA JPL Kepler orbits"
              and [t.strip() for t in page.locator("#modeTabs button").all_text_contents()] == ["Solar System", "My Sky · Constellations"]
              and [t.strip() for t in page.locator("#legend .lg-item").all_text_contents()] ==
              ["Sun", "Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"],
              page.locator(".brand h1").inner_text())
        hang = page.evaluate("(() => { let t = document.querySelector('#app').innerText.split('한글').join(''); return (t.match(/[\\uac00-\\ud7a3]/g) || []); })()")
        check("EN 전환: 한글 잔여 0자(언어 버튼 \"한글\" 제외)", len(hang) == 0, hang[:10])
        page.click('#viewRow [data-view="sight"]')
        page.wait_for_timeout(1100)
        check("EN 전환: 지구 시선 \"Earth Sight\" · 라벨 \"Sun / 0° ref\"",
              page.locator("#sightTitle").inner_text().strip() == "Earth Sight"
              and any(l["id"] == "sun" and l["text"] == "Sun" and l["sub"] == "0° ref" for l in st(page)["labels"]))
        page.click('#viewRow [data-view="iso"]')
        page.wait_for_timeout(600)
        page.click('#langSeg button[data-lang="ko"]')
        page.wait_for_timeout(800)
        s_ko = st(page)
        check("한글 복귀: lang=ko · 제목/탭/범례/저장값 ko",
              s_ko["lang"] == "ko" and page.title() == "태양계 실시간 지도"
              and [t.strip() for t in page.locator("#modeTabs button").all_text_contents()] == ["태양계 지도", "내 하늘 · 별자리"]
              and page.evaluate("localStorage.getItem('solar.lang')") == "ko"
              and [t.strip() for t in page.locator("#legend .lg-item").all_text_contents()][1] == "수성")
        check("최종 모바일: 콘솔·페이지 에러 0", not errs, errs[:3])
        check("최종 모바일: 실패 요청 0 · 비컨 외 외부 요청 0", not fails and not exts, (fails[:2], exts[:2]))
        page.screenshot(path=str(SHOTS / "mobile-main.png"))
        ctx.close()

        # ===================== 데스크톱 1280×800 =====================
        dctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2,
                                   color_scheme="light", locale="ko-KR")
        stub_beacon(dctx)
        dp = dctx.new_page()
        derr, dfail, dext = [], [], []
        dp.on("console", lambda m: derr.append(m.text) if m.type == "error" else None)
        dp.on("pageerror", lambda e: derr.append(str(e)))
        dp.on("requestfailed", lambda r: dfail.append(r.url))
        dp.on("request", lambda r: dext.append(r.url)
              if not r.url.startswith(base) and "cloudflareinsights.com" not in r.url else None)
        dp.goto(base, wait_until="networkidle")
        dp.wait_for_function("window.__solar && window.__solar.ready === true", timeout=10000)
        dp.wait_for_timeout(900)
        ds = st(dp)
        check("데스크톱: 제목·가로 넘침 없음", dp.title() == "태양계 실시간 지도"
              and dp.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        check("데스크톱: 위성 21개 표시", len(ds["moonsOnMap"]) == 21 and all(
            ds["moonSystems"][k]["shown"] == ds["moonSystems"][k]["count"] > 0
            for k in ("earth", "mars", "jupiter", "saturn", "uranus", "neptune")), len(ds["moonsOnMap"]))
        dp.mouse.move(640, 400)
        dp.mouse.down(button="right")
        dp.mouse.move(740, 450, steps=8)
        dp.mouse.up(button="right")
        dp.wait_for_timeout(700)
        check("데스크톱: 우클릭 드래그 → 자유 이동(pan)", math.hypot(*st(dp)["pan"]) > 0.2, st(dp)["pan"])
        dp.click('#refSeg button[data-ref="sun"]')
        dp.wait_for_timeout(700)
        check("데스크톱: 기준 버튼 재탭 → pan 초기화", max(abs(v) for v in st(dp)["pan"]) < 1e-6)
        dp.wait_for_timeout(400)
        dp.screenshot(path=str(SHOTS / "desktop-main.png"))
        check("데스크톱: 콘솔·페이지 에러 0 · 실패 요청 0 · 비컨 외 외부 요청 0",
              not derr and not dfail and not dext, (derr[:2], dfail[:2], dext[:2]))
        dctx.close()
        browser.close()

    httpd.shutdown()

    ok = sum(1 for r in results if r[0])
    print("\n=== %d / %d PASS ===" % (ok, len(results)))
    if ok != len(results):
        print("FAIL 목록:")
        for passed, name, detail in results:
            if not passed:
                print("  -", name, "|", detail)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
