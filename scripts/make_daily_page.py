"""오늘 날짜의 금리 스냅샷 페이지(pages/d/<무작위>.html)를 만들고 data/rates/today.json에 링크를 기록.

- 데이터가 페이지 안에 고정되므로, 예전 링크는 그날 금리만 보여 준다.
- 같은 날 다시 실행하면 같은 주소의 페이지를 최신 데이터로 덮어쓴다.
"""
import json, os, secrets, string
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "https://inplus365.github.io/inplus/pages/d/"
KST = timezone(timedelta(hours=9))


def read(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def main():
    today = datetime.now(KST)
    date = today.strftime("%Y-%m-%d")
    prev = read("data/rates/today.json") or {}
    if prev.get("date") == date and prev.get("file"):
        name = prev["file"]
    else:
        alphabet = string.ascii_lowercase + string.digits
        name = "".join(secrets.choice(alphabet) for _ in range(16)) + ".html"
    banks, latest = read("data/rates/banks.json"), read("data/rates/latest.json")
    tpl = open(os.path.join(ROOT, "scripts/templates/daily.html"), encoding="utf-8").read()
    dump = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    html = (tpl.replace("__TITLE__", f"{today.month}/{today.day}")
               .replace("__BANKS__", dump(banks)).replace("__LATEST__", dump(latest)))
    os.makedirs(os.path.join(ROOT, "pages/d"), exist_ok=True)
    with open(os.path.join(ROOT, "pages/d", name), "w", encoding="utf-8") as f:
        f.write(html)
    with open(os.path.join(ROOT, "data/rates/today.json"), "w", encoding="utf-8") as f:
        json.dump({"date": date, "file": name, "url": BASE_URL + name,
                   "generatedAt": today.strftime("%Y-%m-%d %H:%M")}, f, ensure_ascii=False, indent=2)
    print(BASE_URL + name)


if __name__ == "__main__":
    main()
