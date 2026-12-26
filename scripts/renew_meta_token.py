"""
스레드·페이스북 토큰 재발급 저장 도구
토큰을 복사한 상태에서 실행하면 클립보드에서 읽어 검증한 뒤 .env에 저장한다. 토큰 값은 출력하지 않는다.
사용법: python -X utf8 scripts/renew_meta_token.py threads    (Meta 앱의 Threads 사용자 토큰을 복사한 뒤)
        python -X utf8 scripts/renew_meta_token.py facebook   (디버거에서 '확장'한 사용자 토큰을 복사한 뒤)
        python -X utf8 scripts/renew_meta_token.py check      (저장된 토큰 확인만)
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
FB = "https://graph.facebook.com/v21.0"
TH = "https://graph.threads.net"


def read_env():
    with open(ENV_PATH, encoding="utf-8") as f:
        return dict(l.strip().split("=", 1) for l in f if "=" in l and not l.lstrip().startswith("#"))


def save(key, value):
    with open(ENV_PATH, encoding="utf-8") as f:
        lines = f.readlines()
    hits = [i for i, l in enumerate(lines) if l.strip().startswith(key + "=")]
    if len(hits) != 1:
        sys.exit(f"[오류] .env의 {key} 줄이 {len(hits)}개입니다. 저장하지 않았습니다.")
    lines[hits[0]] = f"{key}={value}\n"
    tmp = ENV_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.writelines(lines)
    os.replace(tmp, ENV_PATH)


def get(url, **params):
    try:
        with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except ValueError:
            err = {}
        return {"error": f"HTTP {e.code} code={err.get('code')} {str(err.get('message'))[:160]}"}


def clipboard():
    out = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"], capture_output=True, text=True)
    text = (out.stdout or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_\-|]{60,}", text):
        sys.exit("[오류] 클립보드에 토큰이 없습니다. 토큰을 복사한 뒤 다시 실행하세요.")
    return text


def clear_clipboard():
    subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ' '"], capture_output=True)


def check_threads(env, token):
    d = get(f"{TH}/v1.0/me", fields="id,username", access_token=token)
    if "error" in d:
        return f"실패: {d['error']}"
    if str(d.get("id")) != env["THREADS_USER_ID"]:
        return f"실패: 다른 계정의 토큰입니다(@{d.get('username')})"
    q = get(f"{TH}/v1.0/me/threads_publishing_limit", fields="quota_usage", access_token=token)
    return f"실패: 게시 권한 확인 불가 {q['error']}" if "error" in q else None


def check_facebook(env, token):
    d = get(f"{FB}/debug_token", input_token=token, access_token=token)
    if "error" in d:
        return f"실패: {d['error']}"
    d = d["data"]
    if not d.get("is_valid") or d.get("type") != "PAGE" or str(d.get("profile_id")) != env["FACEBOOK_PAGE_ID"]:
        return "실패: 제네시스 리포트 페이지 토큰이 아닙니다"
    if d.get("expires_at") != 0:
        return "실패: 곧 만료되는 토큰입니다. 디버거에서 '액세스 토큰 확장' 후 새로 나온 토큰을 복사하세요"
    if "pages_manage_posts" not in d.get("scopes", []):
        return "실패: pages_manage_posts 권한이 없습니다"
    return None


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    env = read_env()
    if mode == "check":
        bad = 0
        for name, err in (("스레드", check_threads(env, env["THREADS_ACCESS_TOKEN"])),
                          ("페이스북", check_facebook(env, env["FACEBOOK_PAGE_TOKEN"]))):
            print(f"[{name}] {err or '정상'}")
            bad += bool(err)
        sys.exit(1 if bad else 0)
    if mode == "threads":
        token = clipboard()
        err = check_threads(env, token)
        key = "THREADS_ACCESS_TOKEN"
    elif mode == "facebook":
        d = get(f"{FB}/{env['FACEBOOK_PAGE_ID']}", fields="access_token,name", access_token=clipboard())
        if "error" in d or "access_token" not in d:
            sys.exit(f"[페이스북] 페이지 토큰을 받지 못했습니다: {d.get('error', '페이지 권한 없음')}")
        token = d["access_token"]
        err = check_facebook(env, token)
        key = "FACEBOOK_PAGE_TOKEN"
    else:
        sys.exit(__doc__)
    if err:
        sys.exit(f"[{mode}] {err}\n.env는 바꾸지 않았습니다.")
    save(key, token)
    clear_clipboard()
    print(f"[{mode}] 검증 완료, .env에 저장했습니다.")


if __name__ == "__main__":
    main()
