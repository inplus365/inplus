#!/usr/bin/env python3
"""대출 비교 최저금리 수집 → data/rates/latest.json 생성.

GitHub Actions(.github/workflows/rates.yml)에서 매일 아침 실행된다.
표준 라이브러리만 사용한다.
"""
import json
import os
import statistics
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

SOURCE_URL = "https://bank-mall.co.kr/api/relay/staticCounts/recent/hybrid/compare"
KST = timezone(timedelta(hours=9))
CATEGORIES = ["아파트담보대출", "전세대출", "주거용오피스텔"]
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "rates")


def fetch():
    req = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Mozilla/5.0 (inplus rates bot)", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def classify(item):
    method = item.get("method") or ""
    pawn = item.get("pawn") or ""
    if "전세" in method or "전세" in pawn:
        return "전세대출"
    if pawn == "아파트":
        return "아파트담보대출"
    if pawn == "오피스텔":
        return "주거용오피스텔"
    return None


def parse_kst(s):
    return datetime.fromisoformat(s[:19]).replace(tzinfo=KST)


def main():
    now = datetime.now(KST)
    since = now - timedelta(hours=24)
    raw = fetch()
    if not isinstance(raw, list):
        sys.exit(f"unexpected payload: {type(raw).__name__}")

    items = []
    for it in raw:
        cat = classify(it)
        try:
            rate = float(it["minRate"])
            at = parse_kst(it["finishAt"])
        except (KeyError, TypeError, ValueError):
            continue
        if cat and at >= since:
            items.append({"category": cat, "minRate": rate,
                          "finishAt": at.strftime("%Y-%m-%d %H:%M"),
                          "method": it.get("method") or "", "pawn": it.get("pawn") or ""})

    summary = {}
    for cat in CATEGORIES:
        rates = [i["minRate"] for i in items if i["category"] == cat]
        summary[cat] = {
            "count": len(rates),
            "min": round(min(rates), 2) if rates else None,
            "median": round(statistics.median(rates), 2) if rates else None,
        }

    out = {
        "generatedAt": now.strftime("%Y-%m-%d %H:%M"),
        "windowFrom": since.strftime("%Y-%m-%d %H:%M"),
        "summary": summary,
        "items": sorted(items, key=lambda i: i["finishAt"], reverse=True),
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "latest.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
