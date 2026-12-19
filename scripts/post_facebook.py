"""
페이스북 페이지 포스팅 (Graph API, 영구 페이지 토큰)
사용법: python -X utf8 scripts/post_facebook.py --link <URL> --message-file <txt | - (stdin)>
        python -X utf8 scripts/post_facebook.py --link <URL> --message "본문" [--key signal-YYYY-MM-DD]
.env: FACEBOOK_PAGE_ID, FACEBOOK_PAGE_TOKEN
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(ROOT, ".env")
POSTED_LOG = os.path.join(ROOT, "scripts", ".posted_facebook.csv")
GRAPH_VERSION = "v21.0"


def load_env():
    env = {}
    with open(ENV_PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, val = line.partition("=")
                env[key.strip()] = val.strip()
    page_id = env.get("FACEBOOK_PAGE_ID", "")
    token = env.get("FACEBOOK_PAGE_TOKEN", "")
    if not page_id or not token:
        print("[오류] .env에 FACEBOOK_PAGE_ID, FACEBOOK_PAGE_TOKEN을 입력하세요.")
        sys.exit(1)
    return page_id, token


def already_posted(key):
    if not os.path.exists(POSTED_LOG):
        return False
    with open(POSTED_LOG, encoding="utf-8") as f:
        return any(row.get("key") == key for row in csv.DictReader(f))


def record_posted(key, link, post_id):
    is_new = not os.path.exists(POSTED_LOG)
    with open(POSTED_LOG, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["date", "key", "link", "post_id"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), key, link, post_id])


def post(message, link):
    page_id, token = load_env()
    params = {"message": message, "link": link, "access_token": token}
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/feed"
    req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode("utf-8"), method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            result = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"[Facebook] 실패: HTTP {e.code} {e.read().decode('utf-8', errors='replace')}")
        return None
    return result.get("id")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--link", required=True)
    parser.add_argument("--message")
    parser.add_argument("--message-file")
    parser.add_argument("--key", help="중복 방지 키 (기본: 링크). /signal처럼 날짜 없는 링크는 signal-YYYY-MM-DD")
    parser.add_argument("--force", action="store_true", help="이미 올린 링크도 다시 게시")
    args = parser.parse_args()

    if args.message_file == "-":
        message = sys.stdin.read().strip()
    elif args.message_file:
        with open(args.message_file, encoding="utf-8") as f:
            message = f.read().strip()
    else:
        message = (args.message or "").strip()
    if not message:
        print("[오류] --message 또는 --message-file 필요")
        sys.exit(1)

    key = args.key or args.link
    if already_posted(key) and not args.force:
        print(f"[Facebook] 이미 게시됨 — 건너뜀: {key}")
        return

    post_id = post(message, args.link)
    if not post_id:
        sys.exit(1)
    record_posted(key, args.link, post_id)
    print(f"[Facebook] 게시 완료: https://www.facebook.com/{post_id}")


if __name__ == "__main__":
    main()
