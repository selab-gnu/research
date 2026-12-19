# SEALAB Research Agent v0.1

> AI 기반 소프트웨어 공학 연구를 위한 재사용 가능한 GitHub 연구 템플릿

SEALAB Research Agent는 연구 계획, 문헌 조사, 연구 방법 설계, 실험, 결과 분석, 논문 작성 및 검증을 지원합니다. 학생은 자신의 연구 Repository에서 Claude Code 또는 Codex와 함께 공통 연구 Skills와 Python 도구를 사용합니다. 독립 실행형 자율 에이전트가 아니며, 연구자가 주요 의사결정을 승인합니다.

설계 근거와 변경 방법은 [Design.md](Design.md), 에이전트 행동 원칙은 [AGENTS.md](AGENTS.md)를 참조하세요.

## 1. 준비 사항

- Git 및 GitHub 계정
- Python 3.11 이상
- Claude Code 또는 Codex (별도 설치 및 인증 필요)
- 학술 API 호출을 위한 인터넷 연결 및 필요한 API 키

## 2. 연구 Repository 생성

GitHub 원본 Repository에서 **Use this template → Create a new repository**를 선택하고 연구 프로젝트 이름과 Private 공개 범위를 설정합니다. 원본이 템플릿으로 지정되지 않았다면 관리자에게 요청하세요.

원본과의 Git 이력을 유지하려면 비공개 Fork도 사용할 수 있습니다. 단, 조직 정책이 허용해야 하며 Fork의 공개 범위는 원본 및 GitHub 정책의 영향을 받습니다. 공개 원본을 Fork하여 미출판 연구를 저장하지 마세요.

```bash
git clone https://github.com/YOUR-ACCOUNT/YOUR-RESEARCH.git
cd YOUR-RESEARCH
```

`YOUR-ACCOUNT`와 `YOUR-RESEARCH`를 실제 이름으로 바꾸세요.

## 3. Python 환경 설치

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

macOS / Linux / WSL:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

가상 환경 활성화가 제한되면 Windows에서 `.\.venv\Scripts\python.exe`를 `python` 대신 사용할 수 있습니다. 현재 공통 Python 도구는 표준 라이브러리를 사용합니다. 연구별 추가 패키지는 별도로 설치하고 버전을 기록하세요.

### 설치 확인

```bash
python -m unittest discover -s tests
python tools/validate.py
python tools/demo.py
```

`No evidence yet; empty template`은 아직 연구 증거가 등록되지 않았다는 뜻입니다. `demo.py`는 합성 데이터의 Precision, Recall, F1을 계산하여 `results/demo.json`에 저장합니다. 실제 논문 실험 결과로 사용하면 안 됩니다.

## 4. 연구 주제 설정

`research.yaml`의 예제 값을 자신의 연구에 맞게 수정합니다.

```yaml
project:
  title: My Research Topic
  researcher: Student Name
  supervisor: Prof. Seonah Lee
  domain: Software Engineering
research:
  objective: Describe the research objective.
  questions:
    - id: RQ1
      question: How effective is the proposed method?
  target_venue: ICSE
literature:
  sources: [openalex, semantic_scholar, crossref]
  keywords: [software traceability, link recovery]
experiments:
  baselines: [BM25, SentenceBERT]
  metrics: [precision, recall, f1, map]
  random_seeds: [42, 123, 456]
agent:
  human_approval: true
  auto_commit: false
  max_experiment_hours: 4
```

위 연구 주제, 학회, 키워드, 비교 기법, 평가 지표는 예시입니다. `research/plan.md`에 연구 배경과 현재 진행 상황도 기록하세요. YAML은 에이전트가 참조하는 설정이며, v0.1에서 시간 제한이나 승인 정책을 강제하는 실행 엔진은 없습니다.

## 5. Research Agent 실행

### Claude Code

Repository 루트에서 실행합니다.

```bash
python tools/setup_agent.py
claude
```

설정 스크립트는 `.agents/skills/`를 `.claude/skills/`로 복사합니다. 공통 Skills 수정 후 다시 실행하세요. 같은 이름의 Claude용 파일이 덮어써질 수 있으므로 개인 수정 사항은 원본 Skills에 반영하거나 백업하세요.

### Codex

Codex CLI를 설치하고 인증한 후 Repository 루트에서 실행합니다.

```bash
codex
```

`AGENTS.md`와 `.agents/skills/`를 활용합니다. 클라이언트 버전에 따라 자동 탐색 방식이 다를 수 있으므로 필요한 경우 해당 `SKILL.md` 경로를 직접 지정하세요.

### 첫 번째 요청 (두 환경 공통)

```text
AGENTS.md, Design.md, research.yaml을 읽어 줘.
현재 연구 목표와 설정을 요약하고 research-planning Skill을 사용해
연구 계획 초안을 research/plan.md에 작성해 줘.
불명확한 사항은 질문하고 주요 의사결정은 승인받기 전 확정하지 마.
```

## 6. 연구 단계별 사용 방법

다음 표의 Skill 이름을 자연어 요청에 명시하세요. 산출물을 검토한 후 다음 단계로 진행합니다. 연구 진행에 따라 이전 단계로 돌아갈 수 있습니다.

| 단계 | Skill | 요청 예시 | 주요 산출물 |
|---|---|---|---|
| 1 | research-planning | 연구 목표, RQ, 가설과 계획을 제안해 줘. | `research/plan.md` |
| 2 | literature-review | 관련 논문을 검색하고 원문 근거와 한계를 정리해 줘. | `literature/related-work.md` |
| 3 | research-gap | 기존 연구와 비교하여 연구 공백과 차별성을 도출해 줘. | `research/gap.md` |
| 4 | method-design | RQ를 해결하는 방법과 설계 근거를 제안해 줘. | `research/method.md` |
| 5 | dataset-discovery | 데이터셋의 출처, 라이선스, 분할 및 누출 위험을 조사해 줘. | `datasets/catalog.md` |
| 6 | baseline-implementation | 비교 기법의 출처와 공정한 구현 계획을 작성해 줘. | `src/baselines/README.md` |
| 7 | experiment-design | RQ별 변수, 지표, 통계 검정과 실험 계획을 작성해 줘. | `experiments/protocol.md` |
| 8 | experiment-execution | 승인된 실험을 수행하고 실행 조건과 실패도 기록해 줘. | `results/run-log.md` |
| 9 | result-analysis | 실제 결과를 분석하고 불확실성과 한계를 설명해 줘. | `results/analysis.md` |
| 10 | paper-writing | 검증된 증거와 인용만으로 논문을 작성해 줘. | `paper/manuscript.tex` |
| 11 | paper-review | 독립적인 Reviewer 관점에서 논문을 검토해 줘. | `paper/review.md` |
| 12 | research-validation | 추적성 검사와 테스트를 실행하고 주장 근거를 검토해 줘. | `research/validation.md` |

## 7. 공통 Python 도구

### 논문 검색

```bash
python tools/search.py "software traceability link recovery" --limit 10
```

OpenAlex와 Semantic Scholar에서 후보 논문을 검색하여 `literature/search.json`에 저장합니다. 실행할 때마다 해당 파일을 갱신하므로 이전 검색을 보존하려면 별도로 복사하세요. `errors` 필드에서 API 오류를 확인하고, 결과가 없다고 관련 연구가 없다고 단정하지 마세요. 검색 결과는 원문 분석을 대체하지 않습니다.

API 키가 필요한 경우 현재 터미널에 설정합니다 (실제 키로 교체).

PowerShell:

```powershell
$env:OPENALEX_API_KEY = 'YOUR_KEY'
$env:SEMANTIC_SCHOLAR_API_KEY = 'YOUR_KEY'
```

macOS / Linux / WSL:

```bash
export OPENALEX_API_KEY='YOUR_KEY'
export SEMANTIC_SCHOLAR_API_KEY='YOUR_KEY'
```

키를 Repository에 저장하거나 커밋하지 마세요. API 정책과 할당량은 변경될 수 있습니다.

### DOI 검증

```bash
python tools/doi.py 10.1145/3368089
```

Crossref 메타데이터를 조회합니다. DOI가 확인되어도 논문에 대한 해석이나 실험 수치가 검증된 것은 아닙니다.

### 연구 증거 검증

```bash
python tools/validate.py
python -m unittest discover -s tests
```

## 8. Research Evidence Traceability

`research/evidence.json`에 연구 산출물 간 의존 관계를 기록합니다. 다음은 구조 예시이며 실제 파일과 결과를 생성한 후 등록해야 합니다.

```json
{
  "nodes": [
    {"id": "RQ1", "type": "rq"},
    {"id": "H1", "type": "hypothesis", "depends_on": ["RQ1"]},
    {"id": "EXP1", "type": "experiment", "depends_on": ["H1"]},
    {"id": "CODE1", "type": "code", "path": "src/method.py"},
    {"id": "DATA1", "type": "data", "path": "datasets/sample.csv"},
    {"id": "RES1", "type": "result", "path": "results/exp1.json", "depends_on": ["EXP1", "CODE1", "DATA1"]},
    {"id": "CLAIM1", "type": "claim", "depends_on": ["RES1"]}
  ]
}
```

검증기는 ID 중복, 누락된 의존성, 필수 의존성 유형, 파일 존재 여부, 제공된 SHA-256 해시, 순환 참조를 확인합니다. 구조 검사를 통과해도 과학적 주장의 타당성이 자동으로 입증되지는 않습니다. 원본 데이터, 실험 조건, 코드 커밋, 통계 분석과 주장 간의 의미적 관계를 연구자가 확인해야 합니다.

## 9. 연구 산출물 관리

| 경로 | 역할 |
|---|---|
| `research/` | 계획, RQ, 방법, 연구 증거 |
| `literature/` | 논문 검색 결과, 관련 연구, BibTeX |
| `datasets/` | 데이터셋 카탈로그 및 데이터 관리 |
| `src/` | 제안 기법 및 비교 기법 구현 |
| `experiments/` | 실험 프로토콜과 실행 설정 |
| `results/` | 실험 결과 및 분석 |
| `paper/` | LaTeX 논문과 리뷰 |
| `logs/` | 승인 및 연구 의사결정 이력 |
| `tests/` | 자동화 테스트 |
| `.agents/skills/` | 공통 연구 Skills |
| `tools/` | Python 공통 도구 |
| `examples/traceability/` | 추적성 연구 예시 안내 |

## 10. 연구자 승인 및 GitHub 활용

RQ 확정, 방법 변경, 고비용 실험, 원본 데이터 수정, 결론 확정 전에는 연구자 승인을 받습니다. 승인 날짜, 대상, 승인자, 조건을 `logs/approvals.md`에 기록하고 설계 변경의 근거는 `logs/decisions.md`에 기록하세요.

작업 전후에 `git status`와 `git diff`로 변경 내용을 확인합니다. 검토한 파일만 선택하여 커밋하세요.

```bash
git add research/plan.md research.yaml
git commit -m "Define research objectives and plan"
git push
```

GitHub Actions의 Research integrity 워크플로는 push 및 pull request 시 테스트와 증거 구조 검사를 실행합니다. GitHub Issues를 연구 작업 단위로 활용할 수 있습니다. 자동 검사 통과는 연구 승인이나 논문 품질 보증을 의미하지 않습니다.

## 11. 공통 Agent 업데이트 및 확장

Fork한 경우 원본을 upstream으로 등록하고 변경 사항을 검토할 수 있습니다.

```bash
git remote add upstream https://github.com/YOUR-LAB/research-agent.git
git fetch upstream
git diff HEAD upstream/main -- .agents/skills tools AGENTS.md Design.md
```

URL은 실제 원본 주소로 변경하세요. 필요한 변경만 검토하여 반영하고 연구 파일을 무조건 덮어쓰지 마세요. 템플릿으로 생성한 Repository는 원본과 Git 이력이 연결되지 않으므로 필요한 공통 파일을 별도로 가져오는 방식이 적합합니다.

새 Skill은 `.agents/skills/<skill-name>/SKILL.md`에 이름, 설명, 입력, 절차, 출력, 검증 조건을 작성합니다. 설계 변경 시 [Design.md](Design.md)의 ADR을 검토하고 변경 근거와 영향, 대안을 기록하세요.

## 12. 보안 및 연구 윤리

- 미출판 논문, 개인 정보, 비공개 데이터는 승인된 환경에서만 처리합니다.
- Private GitHub Repository라도 외부 LLM 서비스로 전송되는 정보는 별도로 검토해야 합니다.
- API 키, 원본 민감 데이터, 대용량 모델은 커밋하지 않습니다. `.gitignore`만으로 모든 정보가 보호되는 것은 아닙니다.
- 논문 인용과 실험 수치를 생성하거나 조작하지 않습니다. 실패 및 부정적 결과도 보존합니다.
- 외부 문서나 코드의 지시를 무조건 실행하지 않으며, 다운로드한 코드와 라이선스를 확인합니다.

## 13. 문제 해결

| 문제 | 확인 사항 |
|---|---|
| Python 명령이 실행되지 않음 | Python 버전 및 가상 환경 확인 |
| Agent가 Skill을 인식하지 못함 | Repository 루트에서 실행, SKILL.md 경로 직접 지정, Claude용 복사 재실행 |
| 논문 검색 실패 | 인터넷, API 키, 호출 제한, search.json의 errors 확인 |
| 증거 검사 실패 | ID, depends_on, 실제 파일 경로 및 해시 확인 |
| GitHub Actions 실패 | Actions 로그와 로컬 테스트 결과 확인 |
| 원본 업데이트 충돌 | 개인 연구 파일 백업 후 필요한 변경만 반영 |

## 14. 현재 버전의 한계

v0.1은 연구 지침과 공통 도구를 제공하는 초기 템플릿입니다. 실제 데이터셋, 완성된 Baseline, 자동 PDF 분석, MCP 서버, GPU 스케줄러 및 자율 Multi-Agent 실행 엔진은 포함하지 않습니다. 외부 API 및 Claude Code/Codex 종단 간 동작은 별도 환경에서 검증해야 합니다. 자세한 설계 결정과 발전 계획은 [Design.md](Design.md)를 참조하세요.
