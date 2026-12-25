"""
티저 하나를 스레드·링크드인·페이스북에 함께 게시 (2026-12-25 황원장 지시: 모든 글은 SNS 3곳에 게시)
MDX 파일이 없는 글(시장 신호등)과 크게 보강해 다시 알리는 글에 쓴다.
사용법: python -X utf8 scripts/post_all_sns.py --link <URL> --key <중복방지키> --message-file <txt | - (stdin)> [--dry-run]
기록: 스레드·링크드인은 scripts/.posted_sns.csv, 페이스북은 scripts/.posted_facebook.csv
실패한 곳만 다음 실행 때 다시 올린다.
"""
import argparse
import csv
import os
import sys
from datetime import datetime

import post_facebook as fb
import post_linkedin as li
import post_threads as th

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".posted_sns.csv")
THREADS_LIMIT = 490


def already_posted(platform, key):
    if platform == "facebook":
        return fb.already_posted(key)
    if not os.path.exists(LOG):
        return False
    with open(LOG, encoding="utf-8") as f:
        return any(r["platform"] == platform and r["key"] == key for r in csv.DictReader(f))


def record(platform, key, link, post_id):
    if platform == "facebook":
        fb.record_posted(key, link, post_id)
        return
    is_new = not os.path.exists(LOG)
    with open(LOG, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if is_new:
            w.writerow(["date", "platform", "key", "link", "post_id"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), platform, key, link, post_id])


def send(platform, message, link):
    text = f"{message}\n\n🔗 {link}"
    if platform == "threads":
        user_id, token = th.load_env()
        return th.post_to_threads(user_id, th.refresh_token(user_id, token), text)
    if platform == "linkedin":
        token, urn = li.load_env()
        return li.post_to_linkedin(token, urn, text, title=message.splitlines()[0][:100])
    return fb.post(message, link)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--link", required=True)
    p.add_argument("--key", required=True, help="예: signal-YYYY-MM-DD, edu-<slug>-YYYY-MM-DD")
    p.add_argument("--message-file", required=True, help="파일 경로 또는 - (stdin)")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    if a.message_file == "-":
        message = sys.stdin.read().strip()
    else:
        with open(a.message_file, encoding="utf-8") as f:
            message = f.read().strip()
    if not message:
        sys.exit("[오류] 티저가 비어 있습니다.")
    length = len(f"{message}\n\n🔗 {a.link}")
    if length > THREADS_LIMIT:
        sys.exit(f"[오류] 링크 포함 {length}자 — 스레드 한도에 맞게 {THREADS_LIMIT}자 이하로 줄이세요. 아무 곳에도 게시하지 않았습니다.")

    failed = []
    for platform in ("threads", "linkedin", "facebook"):
        if already_posted(platform, a.key):
            print(f"[{platform}] 이미 게시됨 — 건너뜀: {a.key}")
            continue
        if a.dry_run:
            print(f"[{platform}] 게시 예정: {a.key} ({length}자)")
            continue
        try:
            post_id = send(platform, message, a.link)
        except (Exception, SystemExit) as e:  # 한 곳이 실패해도 나머지는 계속
            print(f"[{platform}] 오류: {e}")
            post_id = None
        if post_id:
            record(platform, a.key, a.link, post_id)
            print(f"[{platform}] 게시 완료: {post_id}")
        else:
            failed.append(platform)
    if failed:
        sys.exit(f"[실패] {', '.join(failed)} — 같은 명령을 다시 실행하면 실패한 곳만 게시합니다.")


if __name__ == "__main__":
    main()
