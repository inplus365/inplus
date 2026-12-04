#!/usr/bin/env python3
"""은행별 금리표 수집 → data/rates/banks.json 생성.

아파트담보대출 / 주거용오피스텔 / 전세대출 금리표 페이지를 브라우저로 열어
은행별 · 기간별(3개월~만기고정) · 매매/가계(전세는 보증기관별) 금리와
금리 조건 · 우대 · 중도상환 · 부수거래 · 기타 메모를 그대로 읽어온다.
표의 일부(조건 메모, 전세 금리)는 스크립트로 채워지므로 Playwright로 렌더링한다.
GitHub Actions(.github/workflows/rates.yml)에서 매일 아침 실행된다.
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright

KST = timezone(timedelta(hours=9))
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "rates")
PAGES = [
    ("아파트담보대출", "https://findsr.kr/new1/board_ver3_view_test9.html"),
    ("주거용오피스텔", "https://findsr.kr/new1/op.html"),
    ("전세대출", "https://findsr.kr/new1/js.html"),
]
NOTE_KEYS = {"금리": "condition", "우대": "preferential", "중도": "prepayment", "부수": "ancillary", "기타": "etc"}

EXTRACT_JS = r"""
() => {
  const T = el => (el ? (el.innerText || el.textContent || "") : "").replace(/\s+/g, " ").trim();
  const out = [];
  for (const bank of document.querySelectorAll("div.bank")) {
    const name = T(bank.querySelector(".bk-nm"));
    const periods = [...bank.querySelectorAll(".p-hd .pc")].map(T);
    const rows = [];
    let change = [];
    for (const dr of bank.querySelectorAll(".data-grid > .dr")) {
      if (dr.classList.contains("dsr-row")) continue;
      const label = T(dr.querySelector(".dr-lbl"));
      const rv = [...dr.querySelectorAll(".rc .rv")];
      if (rv.length) rows.push({ label, values: rv.map(s => T(s) || s.getAttribute("value") || "") });
      else if (/대비/.test(label)) change = [...dr.querySelectorAll(".dc")].map(T);
    }
    const notes = {};
    const scope = [bank];
    for (let el = bank.nextElementSibling; el && !el.classList.contains("bank"); el = el.nextElementSibling) scope.push(el);
    for (const sc of scope) for (const lb of sc.querySelectorAll(".det-label")) {
      const k = T(lb), v = T(lb.nextElementSibling);
      if (v && !(k in notes)) notes[k] = v;
    }
    out.push({ name, periods, rows, change, notes });
  }
  return out;
}
"""

EMPTY_NOTES = {"등록된 정보 없음", "-"}


def to_rate(s):
    m = re.fullmatch(r"\d{1,2}(?:\.\d+)?", (s or "").strip())
    return round(float(m.group(0)), 3) if m else None


def normalize(raw):
    banks = []
    for b in raw:
        periods = [p.replace(" ", "") for p in b["periods"]]
        rows = []
        for r in b["rows"]:
            rates = []
            for i, v in enumerate(r["values"]):
                rate = to_rate(v)
                if rate is not None and i < len(periods):
                    chg = b["change"][i] if i < len(b["change"]) else ""
                    rates.append({"period": periods[i], "rate": rate, "change": chg or None})
            if rates:
                rows.append({"label": r["label"], "rates": rates})
        if not rows:
            continue
        notes = {}
        for k, key in NOTE_KEYS.items():
            v = b["notes"].get(k, "").strip()
            if v and v not in EMPTY_NOTES:
                notes[key] = v
        banks.append({"name": b["name"], "rows": rows, "notes": notes})
    return banks


def lowest_by_period(banks):
    """기간별 최저금리(매매 또는 첫 번째 행 기준이 아니라 모든 행 중 최저)."""
    best = {}
    for b in banks:
        for r in b["rows"]:
            for x in r["rates"]:
                cur = best.get(x["period"])
                if cur is None or x["rate"] < cur["rate"]:
                    best[x["period"]] = {"period": x["period"], "rate": x["rate"], "bank": b["name"], "label": r["label"]}
    return best


def main():
    now = datetime.now(KST)
    categories = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(user_agent="Mozilla/5.0 (inplus rates bot)")
        for cat, url in PAGES:
            page.goto(url, wait_until="networkidle", timeout=60000)
            page.wait_for_selector("div.bank", timeout=30000)
            page.wait_for_timeout(2000)
            header = page.locator("text=/\\d{4}\\.\\d{2}\\.\\d{2}.*기준/").first
            asof = re.sub(r"\s+", " ", header.inner_text()).strip() if header.count() else None
            raw = page.evaluate(EXTRACT_JS)
            banks = normalize(raw)
            if not banks:
                sys.exit(f"{cat}: 금리를 하나도 읽지 못했습니다 (페이지 구조 변경 가능)")
            periods = []
            for r in raw:
                for pr in r["periods"]:
                    pr = pr.replace(" ", "")
                    if pr not in periods:
                        periods.append(pr)
            order = ["3개월", "6개월", "1년", "2년", "3년", "5년주기", "5년혼합", "10년고정", "만기고정"]
            periods.sort(key=lambda x: order.index(x) if x in order else len(order))
            low = lowest_by_period(banks)
            categories[cat] = {
                "asOf": asof,
                "periods": periods,
                "lowestByPeriod": [low[p] for p in periods if p in low],
                "banks": banks,
            }
        browser.close()

    out = {"generatedAt": now.strftime("%Y-%m-%d %H:%M"), "categories": categories}
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "banks.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for cat, c in categories.items():
        print(cat, len(c["banks"]), "곳", c["asOf"])


if __name__ == "__main__":
    main()
