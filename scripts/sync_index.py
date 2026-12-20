#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""미니앱 원본(solar-system-miniapp/index.html) → 웹 배포용 index.html 동기화.

미니앱 본문(<style> 이후 ~ </body> 직전)을 글자 그대로 복사하고,
웹 전용 헤드(SEO·OG 메타·JSON-LD)와 Cloudflare Web Analytics 스니펫만 유지한다.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB = HERE.parent
ROOT = WEB.parent
MINI = ROOT / "solar-system-miniapp" / "index.html"
OUT = WEB / "index.html"

MARK_THEME = '<meta name="theme-color" content="#03060e">\n'
MARK_STYLE = "<style>\n"
MARK_BEACON = "<!-- Cloudflare Web Analytics -->"
MARK_BODY_END = "\n</body>"


def main():
    old = OUT.read_text(encoding="utf-8")
    mini = MINI.read_text(encoding="utf-8")

    # 웹 전용 헤드(테마 컬러 이후 ~ <style> 이전)와 분석 스니펫을 기존 웹 파일에서 보존
    i0 = old.index(MARK_THEME) + len(MARK_THEME)
    i1 = old.index(MARK_STYLE)
    head_extra = old[i0:i1]
    b0 = old.rindex(MARK_BEACON)
    b1 = old.index(MARK_BODY_END, b0)
    beacon = old[b0:b1]

    m0 = mini.index(MARK_STYLE)
    m1 = mini.rindex(MARK_BODY_END)
    new = mini[:m0] + head_extra + mini[m0:m1] + "\n" + beacon + mini[m1:]
    OUT.write_text(new, encoding="utf-8")
    print("synced:", OUT, "chars", len(new))


if __name__ == "__main__":
    main()
