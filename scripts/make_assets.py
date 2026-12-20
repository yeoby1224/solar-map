#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""태양계 실시간 지도 웹 배포 공유 에셋 생성 — og-image.png(1200×630) · apple-touch-icon.png(180×180).
    LD_LIBRARY_PATH=/workspace/browser-libs/usr/lib/x86_64-linux-gnu:/workspace/browser-libs/lib/x86_64-linux-gnu python3 scripts/make_assets.py
"""
import os
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
WEB = HERE.parent
OUT_OG = WEB / "og-image.png"
OUT_ICON = WEB / "apple-touch-icon.png"
FAVICON = WEB / "favicon.svg"

OG_HTML = r"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:1200px;height:630px;overflow:hidden}
  body{background:radial-gradient(120% 140% at 78% 40%,#0b1a3c 0%,#050b1c 52%,#02040a 100%);color:#eef3ff;position:relative;
    font-family:"Noto Sans CJK KR","Noto Sans KR",sans-serif;letter-spacing:-.02em}
  .stars{position:absolute;inset:0}
  .stars i{position:absolute;border-radius:50%;background:#eef3ff;display:block}
  .wrap{position:relative;display:flex;height:630px;padding:74px 0 48px 60px}
  .left{width:610px;display:flex;flex-direction:column;z-index:2}
  .kick{font-weight:800;font-size:16px;letter-spacing:.22em;color:#8fd3ff}
  .kick b{color:#ffc65c}
  h1{margin-top:18px;font-size:82px;line-height:1.04;letter-spacing:-.05em;font-weight:900;color:#f4f7ff}
  h1 em{font-style:normal;color:#ffc65c}
  .sub{margin-top:14px;font-size:25px;line-height:1.3;font-weight:700;color:#b3c0dd;letter-spacing:.01em}
  .chips{margin-top:26px;display:flex;flex-wrap:wrap;gap:10px;max-width:590px}
  .chip{display:inline-flex;align-items:center;gap:8px;background:rgba(13,22,44,.88);color:#eef3ff;border:1px solid rgba(158,184,255,.32);
    border-radius:999px;padding:8px 15px;font-size:17px;font-weight:800}
  .chip i{width:8px;height:8px;border-radius:50%;background:#ffc65c;display:block}
  .url{margin-top:auto;display:flex;align-items:center;gap:10px;font-size:21px;font-weight:800;color:#8fd3ff}
  .url span{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:20px}
  .url b{display:inline-block;width:28px;height:3px;background:#ffc65c;border-radius:2px}
  .right{flex:1;position:relative;min-width:0}
  .card{position:absolute;right:40px;top:78px;width:486px;height:486px;border-radius:26px;
    background:radial-gradient(90% 90% at 50% 48%,rgba(17,34,72,.9) 0%,rgba(5,11,28,.92) 62%,rgba(2,4,10,.96) 100%);
    border:1.5px solid rgba(158,184,255,.26);box-shadow:0 30px 60px -30px rgba(0,0,0,.9);overflow:hidden}
  .orbit{position:absolute;left:50%;top:50%;border:1.5px solid rgba(143,211,255,.34);border-radius:50%;transform:translate(-50%,-50%);}
  .glow{position:absolute;left:50%;top:50%;width:120px;height:120px;transform:translate(-50%,-50%);border-radius:50%;
    background:radial-gradient(circle,rgba(255,198,92,.55) 0%,rgba(255,198,92,.12) 45%,rgba(255,198,92,0) 70%)}
  .sun{position:absolute;left:50%;top:50%;width:52px;height:52px;transform:translate(-50%,-50%);border-radius:50%;
    background:radial-gradient(circle at 36% 32%,#fff3c9,#ffc65c 46%,#e7811d 100%);box-shadow:0 0 26px rgba(255,180,70,.7)}
  .p{position:absolute;border-radius:50%}
  .lbl{position:absolute;font-size:12.5px;font-weight:700;color:#b3c0dd;white-space:nowrap}
  .ring{position:absolute;border:1.5px solid rgba(232,207,143,.8);border-radius:50%;transform:rotate(-18deg)}
  .moon{position:absolute;width:5px;height:5px;border-radius:50%;background:#dfe3ea}
  .card-cap{position:absolute;left:18px;top:16px;font-size:12.5px;font-weight:800;letter-spacing:.14em;color:#8fd3ff}
  .card-cap b{color:#6fe3a8}
  .card-foot{position:absolute;left:18px;bottom:14px;font-size:12.5px;color:#8493b5;font-weight:700}
</style></head><body>
<div class="stars" id="stars"></div>
<div class="wrap">
  <div class="left">
    <div class="kick">YEBOYLAB <b>·</b> 여비랩</div>
    <h1>태양계<br><em>실시간 지도</em></h1>
    <p class="sub">Solar System Live Map</p>
    <div class="chips">
      <span class="chip"><i></i>행성 9 · 위성 21</span>
      <span class="chip"><i></i>지구 시선 1인칭</span>
      <span class="chip"><i></i>내 하늘 · 별자리</span>
      <span class="chip"><i></i>실제 거리 비율</span>
      <span class="chip"><i></i>한글 | EN</span>
    </div>
    <div class="url"><b></b><span>solar.yeobylab.com</span></div>
  </div>
  <div class="right">
    <div class="card">
      <div class="card-cap">LIVE <b>●</b> 실시간 천문 계산</div>
      <div class="glow"></div>
      <div class="orbit" style="width:420px;height:420px"></div>
      <div class="orbit" style="width:332px;height:332px"></div>
      <div class="orbit" style="width:244px;height:244px"></div>
      <div class="orbit" style="width:158px;height:158px"></div>
      <div class="orbit" style="width:88px;height:88px"></div>
      <div class="sun"></div>
      <div class="p" style="left:122px;top:118px;width:12px;height:12px;background:#b9b0a4"></div>
      <div class="p" style="left:378px;top:144px;width:16px;height:16px;background:#f2c777"></div>
      <div class="p" style="left:344px;top:330px;width:18px;height:18px;background:#4ea3ff"></div>
      <div class="moon" style="left:367px;top:334px"></div>
      <div class="p" style="left:98px;top:322px;width:15px;height:15px;background:#ff6b4a"></div>
      <div class="p" style="left:392px;top:58px;width:30px;height:30px;background:radial-gradient(circle at 36% 32%,#f2d6ad,#d8a878 60%,#9b6a42)"></div>
      <div class="ring" style="left:372px;top:63px;width:70px;height:20px"></div>
      <div class="p" style="left:56px;top:222px;width:24px;height:24px;background:radial-gradient(circle at 36% 32%,#fff0c0,#e8cf8f 60%,#b39a5c)"></div>
      <div class="ring" style="left:34px;top:224px;width:68px;height:20px"></div>
      <div class="p" style="left:232px;top:432px;width:13px;height:13px;background:#8fd3ff"></div>
      <div class="p" style="left:448px;top:280px;width:13px;height:13px;background:#6f9fe8"></div>
      <div class="card-foot">지구에서 본 하늘 · 내 하늘 · 별자리 23</div>
    </div>
  </div>
</div>
<script>
  const box = document.getElementById('stars');
  let seed = 20261220;
  const rnd = () => (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
  for (let i = 0; i < 150; i++) {
    const s = document.createElement('i');
    const z = 1 + rnd() * 2.2;
    s.style.left = (rnd() * 1200).toFixed(1) + 'px';
    s.style.top = (rnd() * 630).toFixed(1) + 'px';
    s.style.width = z.toFixed(1) + 'px';
    s.style.height = z.toFixed(1) + 'px';
    s.style.opacity = (0.25 + rnd() * 0.65).toFixed(2);
    box.appendChild(s);
  }
</script>
</body></html>"""

ICON_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:180px;height:180px;overflow:hidden;background:#050b1c}
body{display:grid;place-items:center}
svg{width:152px;height:152px;display:block}
</style></head><body>__FAVICON__</body></html>"""


def main() -> None:
    fav = FAVICON.read_text(encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.set_content(OG_HTML, wait_until="load")
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT_OG), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        page.close()
        icon = browser.new_page(viewport={"width": 180, "height": 180}, device_scale_factor=1)
        icon.set_content(ICON_HTML.replace("__FAVICON__", fav), wait_until="load")
        icon.wait_for_timeout(100)
        icon.screenshot(path=str(OUT_ICON), clip={"x": 0, "y": 0, "width": 180, "height": 180})
        icon.close()
        browser.close()
    from PIL import Image
    for path in (OUT_OG, OUT_ICON):
        im = Image.open(path)
        print(f"{path}: {im.size[0]}x{im.size[1]} {im.format} {os.path.getsize(path)//1024}KB")


if __name__ == "__main__":
    main()
