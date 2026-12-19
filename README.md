# SEALAB Research Agent v0.3

Claude Code와 함께 문헌조사부터 논문 집필까지 여섯 단계로 연구를 수행하는 저장소 템플릿. 실행은 에이전트가 돕고, 중요한 결정은 사람이 승인.

English guide: [README.en.md](README.en.md)

| Stage | Claude Code 명령 | 주요 산출물 | 사람의 승인 |
|---|---|---|---|
| [1. Literature review](#1-literature-review) | `/stage1-literature` | `literature/related-work.md`, `research/gap.md` | 참고문헌 확인 |
| [2. Research question](#2-research-question) | `/stage2-question` | `research/plan.md` | `rq` |
| [3. Method design](#3-method-design) | `/stage3-method` | `research/method.md`, `experiments/protocol.md` | `method` |
| [4. Experiment](#4-experiment) | `/stage4-experiment` | `results/runs/`, `results/run-log.md` | `experiment:<ID>` |
| [5. Analysis](#5-analysis) | `/stage5-analysis` | `results/analysis.md`, `research/validation.md` | `conclusion` |
| [6. Paper writing](#6-paper-writing) | `/stage6-writing` | `paper/manuscript.tex`, `paper/review.md` | 최종 원고와 투고 |

현재 위치와 다음 할 일 확인: `/research-status`

**연구 윤리:** 시작 전과 단계를 마칠 때마다 [연구 윤리 체크리스트](ETHICS.md) 확인

## Setup

### 1. 준비물 (컴퓨터마다 한 번)

| 준비물 | 확인 명령 | 없을 때 |
|---|---|---|
| Python 3.11 이상 | `python3 --version` | [python.org](https://www.python.org/downloads/)에서 설치 |
| Git | `git --version` | [git-scm.com](https://git-scm.com/downloads)에서 설치 |
| Claude Code | `claude --version` | 아래 명령으로 설치 |

Claude Code 설치 (macOS, Linux, WSL)

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

- 설치 후 새 터미널 열기
- Claude Code를 쓸 수 있는 Claude 유료 계정 또는 Console 계정 필요
- Windows는 WSL 2 안에서 사용 권장. 안전장치가 Bash 기준으로 작성됨
- 다른 설치 방법: [Claude Code 설치 안내](https://code.claude.com/docs/en/setup)

### 2. 저장소 준비 (연구마다 한 번)

1. GitHub에서 이 템플릿으로 **비공개** 저장소 생성. 미발표 연구를 공개 포크에 넣지 않기
2. 컴퓨터로 복제 후 폴더로 이동

   ```bash
   git clone <내 저장소 주소>
   cd <저장소 폴더>
   ```

### 3. 설치 (연구마다 한 번)

저장소 폴더에서 차례로 실행

```bash
python3 -m venv .venv                  # 가상환경 만들기
source .venv/bin/activate              # 가상환경 켜기
python -m pip install -e .             # 필요한 패키지 설치
python tools/setup_agent.py            # Claude Code 명령과 안전장치 설치
python -m unittest discover -s tests   # 설치 확인
```

- `setup_agent.py`가 `Claude Code setup is ready`를 출력하면 성공
- 마지막 명령이 `OK`로 끝나면 설치 완료

### 4. 연구 정보 입력

`research.yaml`에 연구 제목, 이름, 목적, 키워드, 목표 학회 입력

첫 실행 전에 [연구 윤리 체크리스트](ETHICS.md)의 "시작하기 전에" 항목 확인

> ⚠️ **공개되지 않은 자료는 가급적 이 폴더에 넣지 않기.** Claude Code가 폴더의 파일을 읽어 외부 서버로 전송하며, 한번 입력한 자료는 되돌리기 어려움

### 5. 첫 실행

```bash
claude
```

1. 처음이면 브라우저에서 로그인
2. 폴더를 신뢰할지 묻는 화면에서 내용을 확인하고 승인. 승인하지 않으면 안전장치가 작동하지 않음
3. `/research-status` 입력, 여섯 단계가 나오면 준비 완료
4. `/stage1-literature <연구 주제>`로 시작

처음이라면 [예제 실험](examples/traceability/README.md)으로 먼저 연습

### 매번 시작할 때

```bash
cd <저장소 폴더>
source .venv/bin/activate
claude
```

이어서 `/research-status`로 다음 할 일 확인

### 문제가 생기면

| 증상 | 해결 |
|---|---|
| `requires a different Python` | Python 3.11 이상 설치 후 `.venv`를 새로 생성 |
| `No module named pypdf` 또는 `python: command not found` | `source .venv/bin/activate` 후 다시 실행 |
| `claude: command not found` | 새 터미널 열기, 계속되면 [설치 문제 해결](https://code.claude.com/docs/en/troubleshoot-install) 참고 |
| `/stage1-literature`가 목록에 없음 | `python tools/setup_agent.py` 실행 후 `claude` 재시작 |
| `Kept your .claude/settings.json` 출력 | 기존 설정을 보존한 상태로 안전장치 미설치. 설정을 비교한 뒤 `python tools/setup_agent.py --replace-settings` 실행 |
| `Approval must be typed by a person` | 승인 명령을 Claude Code 밖의 별도 터미널에서 실행 |

## How approvals work

- 에이전트는 승인을 요청만 하고, **승인 기록은 사람이 별도 터미널에서 직접 입력**
- 예: `python tools/approve.py rq`
- 승인 뒤 해당 파일이 바뀌면 승인이 자동으로 무효(stale)가 되어 다시 승인 필요
- `rq`, `method`, `experiment:<ID>` 승인이 없으면 실험 도구가 실행을 거부
- 승인 현황: `python tools/approve.py status`

---

## 1. Literature review

**목표:** 검증된 논문 목록과 설명 가능한 연구 공백

```text
/stage1-literature software traceability link recovery
```

**진행**
1. 검색어와 선정 기준을 제안받고 확정
2. OpenAlex와 Semantic Scholar 검색, 제외 이유 기록
3. 확보한 PDF의 본문 분석, 쪽 번호와 함께 정리
4. 연구 공백 작성, 공백을 반박하는 검색까지 수행

**직접 할 일**
- PDF 준비 후 분석 요청: `python tools/literature.py analyze paper.pdf`
- 참고문헌 추가: 별도 터미널에서 `python tools/literature.py add <DOI>` 실행, 논문과 대조 후 `yes` 입력

**사람의 결정:** 선정 기준, 핵심 논문의 해석

**완료 기준**
- 모든 발견에 쪽 번호 표시, 초록만 읽은 논문 구분
- 모든 인용이 `literature/references.bib`에 존재

**참고 저장소:** [academic-research-skills](https://github.com/Imbad0202/academic-research-skills)

## 2. Research question

**목표:** 검증도 반박도 가능한 연구 질문과 가설

```text
/stage2-question
```

**진행**
1. 연구 공백에서 후보 질문 3~5개 제안
2. 질문마다 근거 논문, 답이 되는 결과, 반박이 되는 결과, 필요한 자원 비교
3. 선택한 질문으로 `research/plan.md` 작성

**사람의 결정:** 최종 연구 질문과 그 중요성

**승인:** 지도교수와 `research/plan.md` 검토 후 `python tools/approve.py rq`

**완료 기준:** 가설마다 비교 대상, 지표, 예상 방향, 반박 조건 명시

**참고 저장소:** [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2)

## 3. Method design

**목표:** 결과를 보기 전에 확정한, 다른 사람도 실행할 수 있는 실험 계획

```text
/stage3-method
```

**진행**
1. 방법, 데이터셋, 베이스라인, 실험 설계를 차례로 작성
2. 독립 검토 에이전트(`independent-reviewer`)가 데이터 누출과 불공정 비교 점검
3. 실험마다 설정 파일 `experiments/<ID>.json` 작성

**사람의 결정:** 비교 대상, 평가 지표, 데이터 분할

**승인:** `research/method.md`, `datasets/catalog.md`, `experiments/protocol.md` 검토 후 `python tools/approve.py method`

**완료 기준**
- 주 지표 하나, 시드, 통계 분석, 중단 조건 확정
- 데이터 분할 목록을 파일로 고정

**참고 저장소:** [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory)

## 4. Experiment

**목표:** 실패까지 모두 남긴, 재현 가능한 실행 기록

```text
/stage4-experiment BM25
```

**진행**
1. 실행 전 점검: `python tools/run_experiment.py experiments/<ID>.json --check`
2. 승인 후 시드별 실행: `python tools/run_experiment.py experiments/<ID>.json`
3. 명령, 시드, 입력 해시, Git 커밋, 환경, 출력, 지표를 자동 저장

**사람의 결정:** 지표, 예산, 중단 조건

**승인:** 설정 파일 확인 후 `python tools/approve.py experiment:<ID>`

**지킬 것**
- 개발과 반복은 검증셋(`validation`)에서만 수행
- 테스트셋(`test`)은 마지막에 한 번만 사용, 재사용 시 `--rerun-test "이유"` 필요
- 실행 시간 상한은 `research.yaml`의 `max_experiment_hours`

**참고 저장소:** [autoresearch](https://github.com/karpathy/autoresearch)

## 5. Analysis

**목표:** 근거보다 강하지 않은 결론

```text
/stage5-analysis BM25 PROPOSED
```

**진행**
1. 전체 시도와 성공 횟수 집계: `python tools/analyze_runs.py summary`
2. 짝지은 비교: `python tools/analyze_runs.py compare BM25 PROPOSED --metric map`
3. 오류 사례 검토, 불리한 결과와 타당성 위협 정리
4. 근거 연결 점검: `python tools/validate.py`

**사람의 결정:** 결과의 의미, 진행·보완·방향 전환 여부

**승인:** `results/analysis.md` 검토 후 `python tools/approve.py conclusion`

**완료 기준**
- 모든 수치에 출처 파일 표시
- 계획한 분석과 나중에 떠올린 분석 구분
- 방향 전환 횟수와 이유를 `logs/decisions.md`에 기록

**참고 저장소:** [AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw)

## 6. Paper writing

**목표:** 주장마다 근거를 확인할 수 있는 원고

```text
/stage6-writing introduction
```

**진행**
1. 기여와 목차 합의 후 절별 초안 작성
2. 주장마다 `% CLAIM: CLAIM1` 표시로 근거 연결
3. 인용과 근거 점검: `python tools/check_paper.py --online`
4. 독립 검토 에이전트의 심사 의견을 `paper/review.md`에 정리

**사람의 결정:** 기여, 주장의 범위, 최종 문장, 저자, 투고

**완료 기준**
- `check_paper.py` 오류 없음
- 목표 학회의 최신 정책에 맞춘 AI 사용 공개 문구 포함
- 저자 모두가 내용을 설명 가능
- [연구 윤리 체크리스트](ETHICS.md)의 모든 항목 확인

**참고 저장소:** [AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-research-SKILLs)

---

## Folder structure

```text
research.yaml          연구 정보와 실험 상한
literature/            1단계  검색 기록, 문헌 정리, 참고문헌
research/              2, 3, 5단계  공백, 계획, 방법, 근거 연결, 검증
datasets/              3단계  데이터 목록 (원본은 raw/, Git 제외)
experiments/           3, 4단계  실험 계획과 설정 파일
src/                   3, 4단계  제안 방법과 베이스라인 코드
results/               4, 5단계  실행 기록과 분석
paper/                 6단계  원고와 검토 의견
logs/                  승인과 결정 기록
tools/                 단계별 명령줄 도구
examples/              연습용 예제
.agents/skills/        스킬 원본
.agents/claude/        검토 에이전트와 안전장치 원본
.claude/               설치 명령이 만드는 Claude Code용 사본
index.html             학생용 공지문 (한국어, 영어)
dashboard.html         직접 체크하는 진행 현황판
```

## Safeguards and limits

- **차단:** 에이전트의 승인 기록, 원본 데이터 수정, 실행 기록 수정, 참고문헌 자동 추가
- **확인 요청:** Git 커밋과 푸시, 외부 코드 설치, 테스트셋 재사용
- **한계:** 실수를 줄이는 장치이며 완전한 보안 장치는 아님. 민감한 데이터는 이 폴더에 두지 않기
- **API 키:** 검색 도구는 키 없이 사용 가능, 요청이 많으면 `OPENALEX_API_KEY`, `SEMANTIC_SCHOLAR_API_KEY` 환경 변수 설정
- **PDF:** 스캔본은 별도 OCR 필요, 추출한 본문은 `literature/private/`에만 저장

## Dashboard

- `dashboard.html`을 브라우저에서 열어 단계별 할 일을 직접 체크. macOS: `open dashboard.html`
- 기록은 브라우저에만 저장되므로 **JSON 내보내기**로 백업
- 실제 파일과 승인 상태는 `/research-status` 또는 `python tools/status.py`로 확인

## For maintainers

- 스킬과 안전장치 수정은 `.agents/`에서 하고 `python tools/setup_agent.py` 실행
- 설치 후 `.claude/`를 커밋하면 학생은 복제 직후부터 사용 가능
- 규칙은 [AGENTS.md](AGENTS.md), 설계 근거와 변경 절차는 [Design.md](Design.md) 참고
- Codex 등 다른 에이전트는 `.agents/skills/`를 사용. 자동 차단 장치는 Claude Code에서만 작동
