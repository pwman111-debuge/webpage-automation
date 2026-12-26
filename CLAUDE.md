# 웹페이지자동화 워크스페이스 가이드

## 워크스페이스 구조
이 프로젝트는 genesis-report.com (한국 주식 AI 분석 웹사이트)의 콘텐츠 자동 생성 및 게시 시스템입니다.

---

## 명령어 가이드

### "제네시스 하자" (메인 명령어)

오늘 한국 날짜/요일을 확인하고, 아래 순서대로 각 워크플로우를 실행하여 보고서를 생성한다.
생성된 보고서는 **`https://github.com/pwman111-debuge/stockanalysis`** 의 해당 경로로 push한다.

```
매일:        시황분석 → 시장 신호등 → 포트폴리오 점검 → 투자 성과 리포트
편입일 추가: 시황분석 → 시장 신호등 → 포트폴리오 점검 → 종목분석(새로 편입된 종목 전부, 코어 ETF 제외) → 투자 성과 리포트
```

> 단기·중기·장기 유망종목 발행은 2026-11-02부로 중단했다. 월간 "제네시스 모의 포트폴리오"로 대체한다.
> 기준 기록: `content/portfolio-log/` (명단·매매 기준, 사이트 미노출)

**시장 신호등:** 매일 게시하며 4막 위치를 포함한다. 조언 문구 없이 위치·상태만 표시한다. 절차: `시황분석/workflows/제네시스.md` Step 3-1. 페이지: `/signal`. 데이터: `public/charts/signal/`

**포트폴리오 점검:** `python -X utf8 scripts/portfolio_check.py` 로 위성 종목의 사건 편출 공시를 확인한다. 걸리면 자동 편출하지 말고 원문 확인 후 황원장에게 보고한다. 횡령·배임은 편입 후 새로 공시되고 자기자본의 2.5% 이상일 때만 편출 대상이다. 확정된 변경은 `public/charts/portfolio/events.json`(`date`, `type`, `detail`)에 기록해 `/portfolio` 변경 내역에 게시하고, 그날 투자 성과 리포트에도 한 줄 싣는다.

**투자 성과 리포트:** 매일 보유 종목의 등락과 종목별 차트 신호(주도섹터 `사용법.md`의 "차트 신호" 규칙)를 게시한다. 차트 신호는 참고 표시이며 달 중간 매매는 없다. 절차: `투자성과리뷰/agents/workflows/제네시스.md`. 스크립트: `scripts/portfolio_review.py`

**월말 교체 (매달 마지막 거래일, 20:40 이후):** 주도섹터 점수·모니터가 그날 값인지 확인한 뒤 `../주도섹터/.venv/Scripts/python.exe -X utf8 scripts/portfolio_monthly.py` 로 명단을 확인하고, 황원장에게 보고 후 `--apply --start 다음달첫거래일` 로 저장·push한다. 출력의 [종목분석 대상]이 다음 편입일 종목분석 대상이다.

**사건 편출 기록:** 해당 달 포트폴리오 JSON의 종목에 `exitDate`, `exitPrice`를 적고 `events.json`에 기록한다.

**시작일 시가:** 시작일 장 시작 후 `python -X utf8 scripts/portfolio_review.py --set-open` 실행.

**SNS 게시 (황원장 지시 2026-12-25): 앞으로 올리는 모든 글은 스레드·링크드인·페이스북 3곳에 모두 게시한다(승인 불필요).** 시황분석·시장 신호등·종목분석·투자 성과 리포트·마켓인사이트·투자 교육글이 대상이다. 각 push 뒤 게시하고 3곳의 결과를 모두 보고한다.
- 시황분석·종목분석·투자 성과 리포트·마켓인사이트: `scripts/post_threads.py <mdx>`, `scripts/post_linkedin.py <mdx>`, `scripts/post_facebook.py --link <사이트URL> --message-file -`(티저를 stdin으로).
- 시장 신호등: `scripts/post_all_sns.py --link https://genesis-report.com/signal --key signal-YYYY-MM-DD --message-file -` 로 티저 하나를 3곳에 게시한다(링크 포함 490자 이하).
- 새 투자 교육글(`content/education/`): 배포 확인 후 `scripts/auto_post_education.py`(스레드·링크드인)와 `scripts/post_facebook.py --link https://genesis-report.com/education/<slug>`.
- 크게 보강한 기존 교육글: `scripts/post_all_sns.py --link https://genesis-report.com/education/<slug> --key edu-<slug>-YYYY-MM-DD` 로 새 티저를 써서 다시 게시한다. 오탈자 등 작은 수정은 다시 올리지 않는다.
- 페이스북과 `post_all_sns.py`는 기록 파일(`scripts/.posted_facebook.csv`, `scripts/.posted_sns.csv`)로 중복을 막는다. `post_threads.py`·`post_linkedin.py`는 중복을 막지 않으므로 같은 글에 두 번 실행하지 않는다.
- 티저는 전문이 아니다: 첫 줄 훅(숫자 대비) → 핵심 수치 2~3줄(✔) → 사이트에서만 볼 내용 예고 + 👇 → 해시태그 3개(마지막은 #제네시스리포트).
- 숫자는 보고서 값 그대로 쓴다. 매수·매도 권유나 조언 문구는 금지. 성과 리포트는 끝에 "※ 모의 운용 기록이며 투자 권유가 아닙니다."를 붙인다.
- 스레드·페이스북 토큰 오류(code 190)가 나면 Claude in Chrome으로 로그인된 화면에서 같은 문구를 게시한다(2026-12-25 검증). 스레드는 `threads.com/@hwanghongseock`, 페이스북은 `facebook.com/profile.php?id=61597917204536`에서 [지금 전환]으로 제네시스 리포트 페이지가 된 것을 확인한 뒤 게시한다(유료 홍보 끔). 끝나면 개인 프로필로 되돌리고 기록 파일(`.posted_*`)에 `chrome`으로 적는다.
- 토큰 재발급: 황원장이 새 토큰을 복사하면 `python -X utf8 scripts/renew_meta_token.py threads`(또는 `facebook`)로 검증·저장하고 `check`로 확인한다. 토큰은 대화창에 받지 않는다.
- 로그인 화면이 나오거나 다른 오류가 나면 그 SNS만 건너뛰고 보고한다. 보고서 push는 그대로 둔다.

**구글 색인 요청 (황원장 지시 2026-12-25): 새로 올리는 모든 글은 SNS 게시 뒤 Claude in Chrome으로 구글 서치 콘솔에 색인을 요청한다(승인 불필요).** "제네시스 하자"에서는 모든 보고서를 올린 뒤 마지막에 한꺼번에 한다.
1. 새 글 주소가 200으로 열리고 `https://genesis-report.com/sitemap.xml`에 들어 있는지 확인한다(배포에 약 8분). 사이트맵에 없으면 `src/app/sitemap.ts`를 점검한다.
2. `https://search.google.com/search-console/sitemaps?resource_id=sc-domain:genesis-report.com` 을 열고 상단 URL 검사창에 글 주소를 넣는다. 크롬이 꺼져 있으면 `Start-Process chrome`으로 켠다.
3. "URL이 Google에 등록되어 있지 않음"이면 [색인 생성 요청]을 누르고 약 1분 뒤 "색인 생성 요청됨"을 확인한다. 이미 등록된 글은 건너뛰되, 크게 보강한 글은 다시 요청한다. 같은 글을 반복 요청하지 않는다.
4. 하루 요청 한도가 있다(2026-12-25에는 8건 뒤 "할당량 초과"). 남은 글은 다음 날 먼저 요청한다. 한도 안내가 뜨면 멈추고 남은 주소를 보고한다. 우선순위: 투자 교육 → 종목분석·마켓인사이트 → 시황분석 → 투자 성과 리포트. `/signal`은 주소가 같으므로 매일 요청하지 않는다.
5. 로그인·보안문자 화면이 나오거나 크롬이 연결되지 않으면 색인만 건너뛰고 보고한다. 끝나면 연 탭을 닫는다.
- 결과는 "요청됨"으로 보고한다. 요청이 색인을 보장하지는 않는다. Indexing API는 구글이 채용·라이브 방송 페이지용으로 제한하므로 쓰지 않는다.

**종목분석 규칙:**
- 새 종목이 편입된 날에만 실행한다. 2026-11-02은 위성 5종목 전부가 대상이다.
- 종목코드를 `종목분석/.agents/workflows/analyze-stock.md` 에 전달하여 즉시 실행
- 결과물: `content/stock-reports/YYYY-MM-DD-[english-slug].mdx` 저장 후 push + SNS 포스팅

**Push 규칙:**
- 각 워크플로우 보고서 생성 완료 즉시 자동으로 GitHub push 실행
- Push 완료 후 커밋 해시 및 경로 보고

> 전체 실행 시 각 워크플로우는 위 순서대로 자동 호출된다.
> 개별 실행이 필요할 때는 아래 개별 명령어를 사용한다.

---

### 개별 워크플로우 직접 실행 (필요 시)

| 명령어 | 실행 워크플로우 |
|--------|--------------|
| "시황분석 제네시스하자" | 시황분석/workflows/제네시스.md |
| "종목분석 제네시스하자" | 종목분석/.agents/workflows/analyze-stock.md |
| "마켓인사이트 제네시스하자" | 마켓인사이트/.agents/workflows/market-insight.md |
| "투자성과리뷰 제네시스하자" | 투자성과리뷰/agents/workflows/제네시스.md |

---

## 폴더 구조

```
웹페이지자동화/
├── 시황분석/          → 일일 시황 리포트 생성 (매일)
├── 단기유망종목/       → 2026-11-02 발행 중단
├── 중기유망종목/       → 2026-11-02 발행 중단
├── 장기유망종목/       → 2026-11-02 발행 중단
├── 종목분석/          → 개별 종목 심층 분석 (포트폴리오 편입일)
├── 마켓인사이트/       → 황원장-우팀장 논의 → 인사이트 리포트 (수시)
└── 투자성과리뷰/       → 과거 투자 결과 복기 및 피드백 리포트 생성 (필요 시)
```

**GitHub 저장소 (보고서):** `https://github.com/pwman111-debuge/stockanalysis`  
**GitHub 저장소 (코드):** `https://github.com/pwman111-debuge/webpage-automation`

---

## 코드·워크플로우 수정 시 Push 규칙

워크플로우(.md), 스킬(SKILL.md), 스크립트(.py, .js) 등 코드 파일을 수정·보완한 경우,
**`https://github.com/pwman111-debuge/webpage-automation`** 의 해당 경로로 push한다.

- 보고서 파일(MDX)과 코드 파일은 저장소를 분리하여 관리한다.
  - 보고서 → `pwman111-debuge/stockanalysis`
  - 코드/워크플로우 → `pwman111-debuge/webpage-automation`
- Push 완료 후 커밋 해시 및 경로 보고

### 이중 .git 디렉토리 구조 (2026-05-19 도입)

같은 작업트리(`웹페이지자동화/`)를 두 git 디렉토리가 분리 추적:

| Git dir | Remote | 추적 대상 | 제외 |
|---------|--------|----------|------|
| `.git/` | origin → stockanalysis | `content/`, 사이트 빌드 자산 | 워크플로우 폴더(.git/info/exclude) |
| `.git-code/` | origin → webpage-automation | 워크플로우 폴더, scripts/, package.json 등 | content/, src/, public/ (.git-code/info/exclude) |

**Push 명령어 (반드시 구분해서 사용):**

```powershell
# 보고서·사이트 push (Cloudflare 배포 트리거)
git push origin main

# 코드·워크플로우 push (webpage-automation 백업)
powershell -File scripts/push-code.ps1 -Message "feat: ..."
# 또는 직접:
git --git-dir=.git-code add .
git --git-dir=.git-code commit -m "feat: ..."
git --git-dir=.git-code push origin main
```

- `legacy-mirror` 브랜치에 이전 stockanalysis 미러 히스토리 백업 보존
- `.git-code/` 자체는 `.gitignore`로 stockanalysis에서 제외됨

---

## ⚠️ 폴더 구조 엄격 규칙 (반드시 준수)

### 각 워크플로우 폴더에 허용되는 파일/폴더

| 폴더 | 허용 항목 | 절대 금지 |
|------|----------|----------|
| `시황분석/` | `workflows/`, `.claude/` | content/, src/, public/, scripts/, skills/, package.json 등 Next.js 파일 |
| `단기유망종목/` | `.agents/workflows/`, `.agents/skills/`, `.claude/` | .agent/, scratch/, *.md 보고서, *.bat |
| `중기유망종목/` | `.agents/workflows/`, `.agents/skills/`, `.agents/rules/`, `.claude/` | content/, src/, public/, package.json 등 Next.js 파일 |
| `장기유망종목/` | `.agents/workflows/`, `.agents/rules/`, `.claude/`, `skills/` | genesis_output/, reports/ |
| `종목분석/` | `.agents/workflows/`, `.agents/rules/`, `.claude/`, `skills/` | *.mdx 보고서, *.html 테스트 파일 |
| `마켓인사이트/` | `.agents/workflows/`, `.claude/`, `archive/` | *.mdx 보고서, content/, src/, public/ |
| `투자성과리뷰/` | `agents/workflows/`, `agents/skills/` | content/, src/, public/, package.json 등 Next.js 파일 |

### 보고서 파일 저장 위치 (루트의 content/ 하위에만 저장)

| 종류 | 경로 |
|------|------|
| 시황분석 | `content/market-analysis/YYYYMMDD-*.mdx` |
| 단기유망종목 (공개 신호등) | `content/picks/YYYYMMDD-genesis-report.mdx` |
| 단기유망종목 (상세 기록, 사이트 미노출) | `content/picks-log/YYYYMMDD-genesis-log.mdx` |
| 중기유망종목 (공개) | `content/picks/YYYYMMDD-genesis-mid-report.mdx` |
| 중기유망종목 (상세 기록, 사이트 미노출) | `content/picks-log/YYYYMMDD-genesis-mid-log.mdx` |
| 장기유망종목 (공개) | `content/picks/YYYYMMDD-genesis-long-report.mdx` |
| 장기유망종목 (상세 기록, 사이트 미노출) | `content/picks-log/YYYYMMDD-genesis-long-log.mdx` |
| 모의 포트폴리오 기록 (사이트 미노출) | `content/portfolio-log/YYYY-MM-*.mdx` |
| 모의 포트폴리오 공개 데이터 | `public/charts/portfolio/YYYY-MM.json` (`/portfolio` 페이지) |
| 투자성과리뷰 (공개 성적표) | `content/picks-feedback/YYYY-MM-DD-performance-review.mdx` |
| 투자성과리뷰 (상세 기록, 사이트 미노출) | `content/review-log/YYYY-MM-DD-review-log.mdx` |
| 종목분석 (공개) | `content/stock-reports/YYYY-MM-DD-[english-slug].mdx` (영문 소문자·하이픈, 예: `2026-04-25-sejin-heavy.mdx`) |
| 종목분석 (상세 기록, 사이트 미노출) | `content/stock-log/YYYY-MM-DD-[english-slug].mdx` |
| 종목분석 차트 신호 데이터 | `public/charts/stock/YYYY-MM-DD-[티커].json` (`scripts/stock_signal.py`, 중기·장기 3종목은 `scripts/picks_signal.py`) |
| 마켓인사이트 | `content/market-insight/YYYYMMDD-[english-slug].mdx` (영문 소문자·하이픈, 예: `20260425-fomc-rate-hold.mdx`) |

### 워크플로우 파일 보호 규칙

각 폴더의 `workflows/`, `.agents/workflows/`, `agents/workflows/`, `agents/skills/` 파일을 **다른 폴더의 것으로 절대 덮어쓰지 않는다.**
과거 폴더 간 워크플로우 혼선으로 시스템이 유실된 사고가 있었다. 항상 해당 폴더 내의 파일만 참조하고 수정한다.

### 절대 하지 말 것

- 워크플로우 폴더(시황분석/, 단기유망종목/ 등) 안에 보고서 파일 저장 금지
- 루트 레벨에 임시 보고서(.md, .mdx), 테스트 파일(.html, test-*.js) 생성 금지
- 워크플로우 폴더 안에 Next.js 관련 파일(package.json, src/, content/ 등) 생성 금지
- 작업 완료 후 scratch/, genesis_output/ 등 임시 산출물 폴더 정리 필수

### 구조 자동 검증 규칙

**다음 상황에서 반드시 `python -X utf8 scripts/check-structure.py` 를 자동 실행한다:**
- 파일/폴더를 새로 생성했을 때
- 보고서를 저장했을 때
- 워크플로우 실행이 완료됐을 때
- 세션 시작 시 첫 작업 전

검증 결과 오류가 있으면 즉시 사용자에게 보고하고 수정한다.

---

