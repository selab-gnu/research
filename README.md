# SEALAB Research Agent v0.4

Claude Code와 함께 문헌조사부터 논문 집필까지 여섯 단계로 연구를 수행하는 저장소 템플릿. 한 단계는 AI가 끝까지 수행하고 스스로 보완하며, 다음으로 갈지는 사람이 결과를 보고 결정.

English guide: [README.en.md](README.en.md)

| Stage | Claude Code 명령 | 주요 산출물 | 결과를 본 뒤 승인 |
|---|---|---|---|
| [1. Literature review](#1-literature-review) | `/stage1-literature` | `literature/related-work.md`, `research/gap.md` | `stage1` |
| [2. Research question](#2-research-question) | `/stage2-question` | `research/plan.md`, `research/candidates.md` | `stage2` |
| [3. Method design](#3-method-design) | `/stage3-method` | `research/method.md`, `experiments/protocol.md`, 코드 | `stage3` |
| [4. Experiment](#4-experiment) | `/stage4-experiment` | `results/runs/`, `results/dev-log.md` | `stage4` |
| [5. Analysis](#5-analysis) | `/stage5-analysis` | `results/analysis.md`, `research/validation.md` | `stage5` |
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

단계가 실행되는 동안 Claude Code가 명령 실행을 허락해 달라고 물을 수 있음. 내용을 확인하고 믿을 수 있는 명령이면 다시 묻지 않도록 선택 가능

처음이라면 [예제 실험](examples/traceability/README.md)으로 먼저 연습

### 매번 시작할 때

```bash
cd <저장소 폴더>
source .venv/bin/activate
claude
```

이어서 `/research-status`로 다음 할 일 확인

### 템플릿 업데이트 받기

연구실에서 도구나 절차를 고치면 공지. 단계를 마친 뒤에 받기를 권장

```bash
git status                       # 저장하지 않은 변경이 있으면 먼저 커밋
python tools/update.py --check   # 무엇이 바뀌는지 보기만 함
python tools/update.py           # 목록을 보고 yes를 입력하면 반영
```

- 바뀌는 것: 직접 고친 적이 없는 도구, 스킬, 안내 문서
- 바뀌지 않는 것: 직접 고친 파일, 연구 내용, 승인 기록, 실험 결과. 직접 고친 도구는 목록으로 안내
- 반영 후 안내에 따라 테스트하고 커밋
- 변경 내용: [CHANGELOG.md](CHANGELOG.md)

### 문제가 생기면

| 증상 | 해결 |
|---|---|
| `requires a different Python` | Python 3.11 이상 설치 후 `.venv`를 새로 생성 |
| `No module named pypdf` 또는 `python: command not found` | `source .venv/bin/activate` 후 다시 실행 |
| `claude: command not found` | 새 터미널 열기, 계속되면 [설치 문제 해결](https://code.claude.com/docs/en/troubleshoot-install) 참고 |
| `/stage1-literature`가 목록에 없음 | `python tools/setup_agent.py` 실행 후 `claude` 재시작 |
| `Kept your .claude/settings.json` 출력 | 기존 설정을 보존한 상태로 안전장치 미설치. 설정을 비교한 뒤 `python tools/setup_agent.py --replace-settings` 실행 |
| `Approval must be typed by a person` | 승인 명령을 Claude Code 밖의 별도 터미널에서 실행 |

## How it works

**한 단계의 흐름**

1. 학생이 명령을 한 번 입력
2. AI가 중간에 묻지 않고 단계를 끝까지 수행
3. 스스로 품질 개선: 작성 → 자동 점검 → 독립 검토 AI의 채점 → 낮은 항목 보완, 최대 3회
4. 한 쪽짜리 보고서 `reports/stageN.md` 작성

**보고서를 읽고 셋 중 하나 선택**

| 선택 | 방법 |
|---|---|
| 다음으로 진행 | 별도 터미널에서 `python tools/approve.py stage1` 실행 후 다음 단계 명령 입력 |
| 고쳐서 다시 | `/stage1-literature redo: 최근 3년 논문을 더 찾고 공백 2번을 구체적으로` |
| 이전 단계로 | 이전 단계 명령을 이유와 함께 입력 |

- 보고서에서 먼저 볼 곳: **Choices made for you** (AI가 대신 정한 것과 다른 선택지), **Weak points**, **Check these yourself**
- 다시 수행해도 이전 결과는 `reports/history/`에 보존
- 승인한 파일이 바뀌면 승인이 무효(stale)가 되어 다시 승인 필요
- 점수는 AI가 매긴 값. 품질을 보장하지 않으므로 판단은 직접
- 다음 단계로 가기 전 [연구 윤리 체크리스트](ETHICS.md) 확인

**AI가 도중에 멈추는 경우:** 승인 누락, 비용이나 자료 공개 위험, 외부 코드 설치, 학생만 가진 파일이 꼭 필요한 때

---

## 1. Literature review

```text
/stage1-literature software traceability link recovery
```

**AI가 하는 일**
- 검색어와 선정 기준을 정하고, 새 논문이 나오지 않을 때까지 여러 차례 검색
- 핵심 논문의 인용을 앞뒤로 추적, 공개 PDF를 받아 본문 분석
- 주제별로 지지하는 근거와 반박하는 근거 비교
- 연구 공백 후보를 세우고, 이를 반박하는 검색으로 검증

**미리 하면 좋은 일:** 유료 논문 PDF를 `literature/private/`에 넣기. 없으면 초록만 읽은 논문으로 표시

**학생이 볼 것:** 빠진 핵심 논문, 공백의 중요성. 승인하면 참고문헌 후보가 `literature/references.bib`에 추가

**매주 새 논문 고르기**

1단계를 승인하면 매주 검색을 켤지 한 번 물음. 켜면 매주 월요일 오전 9시, 컴퓨터가 꺼져 있었으면 켠 뒤에 자동 실행

1. 정리한 논문 목록과 가장 가까운 논문을 최대 5편 추천. 쪽수, 무료 PDF 여부, 추천 이유 표시
2. `literature/weekly/<날짜>.md`를 보고 이번 주에 읽을 논문 선택. 한두 편이면 충분하고 건너뛰어도 됨
3. 고른 번호만 입력하면 AI가 본문을 분석해 기존 정리에 추가

   ```text
   /stage1-literature update 1 3
   ```

- 가까운 정도는 내용, 인용 관계, 함께 인용한 문헌으로 계산. 검색 자체에는 AI를 쓰지 않으므로 사용량 없음
- 한 번 추천한 논문은 다시 나오지 않음
- 편수 변경: `research.yaml`의 `weekly_papers`
- 켜기와 끄기: 별도 터미널에서 `python tools/weekly.py on`, `python tools/weekly.py off`
- macOS에서는 저장소를 데스크탑, 문서, 다운로드 폴더 밖에 두기. 자동 실행이 막힐 수 있음
- Windows(WSL)는 WSL이 켜져 있을 때만 자동 실행. 놓치면 Claude Code를 열 때 안내

**참고한 방법:** [academic-research-skills](https://github.com/Imbad0202/academic-research-skills)의 근거 비교표와 반론 검토

## 2. Research question

```text
/stage2-question
```

**AI가 하는 일**
- 서로 다른 관점에서 질문 후보 5개 작성
- 후보마다 기존 연구를 검색하며 2회 이상 보완
- 새로움, 중요성, 검증 가능성, 실행 가능성을 비교해 순위 결정
- 1순위로 `research/plan.md` 작성, 나머지는 `research/candidates.md`에 보존

**학생이 볼 것:** 이 질문이 왜 중요한지 AI 없이 설명할 수 있는지. 다른 후보를 원하면 `/stage2-question redo: 3번 후보로`. 지도교수와 함께 승인 권장

**참고한 방법:** [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2)의 검색과 반복 보완

## 3. Method design

```text
/stage3-method
```

**AI가 하는 일**
- 질문에 답할 수 있는 가장 단순한 실험부터 설계
- 제안하는 역할과 반박하는 역할로 나누어 계획 검토
- 데이터, 베이스라인, 지표, 시드, 통계, 시도 횟수 확정
- 결과 예측을 미리 기록, 코드와 실험 설정 작성 후 시험

**학생이 볼 것:** 비교의 공정성, 예상 시간과 비용. 승인 한 번으로 방법과 모든 실험 설정을 함께 승인

**참고한 방법:** [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory)의 역할별 토론과 단순한 설계

## 4. Experiment

```text
/stage4-experiment
```

**AI가 하는 일**
- 베이스라인부터 실행해 알려진 성능과 비교
- 검증셋에서 한 번에 하나씩 바꾸며 유지 또는 폐기
- 실패 원인 분류와 수정, 지나치게 좋은 결과의 원인 조사
- 최종 코드로 모든 시드 실행, 모든 시도 기록

**학생이 볼 것:** 예측과 결과의 차이, 시도 횟수, AI가 작성한 코드

**주의:** 승인하면 5단계에서 테스트셋을 한 번 사용. 고칠 점이 있으면 승인 전에 `redo`

**참고한 방법:** [autoresearch](https://github.com/karpathy/autoresearch)의 한 번에 하나씩 바꾸는 실험과 단순함 우선

## 5. Analysis

```text
/stage5-analysis
```

**AI가 하는 일**
- 승인된 최종 실험을 테스트셋에서 한 번 실행
- 짝지은 비교, 95% 신뢰구간, 효과 크기 계산
- 오류 20개 이상을 원인별로 분류
- 가장 강한 해석, 가장 강한 의심, 측정 문제의 세 관점에서 토론
- 주장마다 근거 연결 점검

**학생이 볼 것:** 결과의 의미, 다른 설명의 가능성. 집필, 보완, 방향 전환 중 무엇이 맞는지

**참고한 방법:** [AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw)의 여러 관점 토론과 실패 원인 분류

## 6. Paper writing

```text
/stage6-writing
```

**AI가 하는 일**
- 기여를 한 문장으로 정하고 대표 그림과 결과 표부터 작성
- 전체 초안 작성, 주장마다 근거 표시
- 인용, 근거, **원고의 숫자가 실제 결과에 있는지** 점검
- 심사자 관점의 검토와 보완

**학생이 할 것:** 초안을 자기 관점으로 다시 쓰기, 인용한 논문을 모두 직접 열어 보기, 저자와 투고 결정. 별도 승인 명령 없음

**참고한 방법:** [AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-research-SKILLs)의 한 문장 기여와 작성 순서, [AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw)의 수치 대조

> 참고 저장소의 문구나 코드는 복사하지 않고 방법만 참고해 새로 작성. 사람의 확인 없이 계속 진행하는 방식은 채택하지 않음

---

## Folder structure

```text
research.yaml          연구 정보와 실험 상한
literature/            1단계  검색 기록, 문헌 정리, 참고문헌
research/              1, 2, 3, 5단계  공백, 질문 후보, 계획, 방법, 근거 연결, 검증
datasets/              3단계  데이터 목록 (원본은 raw/, Git 제외)
experiments/           3, 4단계  실험 계획과 설정 파일
src/                   3, 4단계  제안 방법과 베이스라인 코드
results/               4, 5단계  실행 기록과 분석
paper/                 6단계  원고와 검토 의견
LICENSE                도구 라이선스 (문서는 LICENSE-DOCS.md)
CHANGELOG.md           템플릿 변경 기록
reports/               단계별 결과 보고서와 이전 버전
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

- **차단:** 에이전트의 승인 기록, 원본 데이터 수정, 실행 기록 수정, `references.bib` 직접 수정
- **실행 거부:** 승인 없는 실험, 정한 횟수(`max_runs`)를 넘는 실험, 4단계 승인 전의 테스트셋 사용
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
- 학생에게 변경 전달: `CHANGELOG.md` 맨 위에 요약 추가 → 테스트 통과 확인 → `main`에 푸시 → 학생에게 `python tools/update.py` 실행 안내. `main`에 푸시하는 즉시 학생이 받을 수 있으므로 시험 중인 변경은 다른 브랜치에서 작업
- 설치 후 `.claude/`를 커밋하면 학생은 복제 직후부터 사용 가능
- 규칙은 [AGENTS.md](AGENTS.md), 설계 근거와 변경 절차는 [Design.md](Design.md) 참고
- Codex 등 다른 에이전트는 `.agents/skills/`를 사용. 자동 차단 장치는 Claude Code에서만 작동

## License

Copyright (c) 2026 Seonah Lee, SEALAB, Gyeongsang National University

| 대상 | 라이선스 | 상업적 사용 |
|---|---|---|
| 도구, 스킬, 테스트, 예제, 설정, 빈 연구 양식 | [MIT](LICENSE) | 가능 |
| 발표 자료, 공지문, README, 윤리 체크리스트, 설계 문서, 변경 기록 | [CC BY-NC 4.0](LICENSE-DOCS.md) | 불가 |
| 학생이 작성한 논문, 데이터, 결과, 연구 코드 | 적용하지 않음 | 작성자가 결정 |

- 수업과 연구에 자유롭게 사용 가능. 저작권과 출처 표시 필요
- 이 템플릿으로 만든 저장소를 공개할 때는 연구 내용에 적용할 라이선스를 작성자가 따로 정해 표시
- 인용한 논문, 연결한 저장소, 발표 자료에 포함된 글꼴은 각자의 조건을 따름
- 자세한 범위: [LICENSE-DOCS.md](LICENSE-DOCS.md)
