# SEALAB Research Agent — Design decisions

Version: 0.4 | Status: proposed, revisable | Audience: supervisor and student developers

## 1. Goals and scope
Provide a reusable GitHub research environment for empirical software engineering, traceability, UAV safety and AI experiments. Students customize their research, not the shared methodology. Support literature search, gap analysis, RQs, method design, datasets, baselines, experiments, statistics, writing, review and evidence validation. This is an agent-ready repository, not a standalone autonomous LLM service.

## 2. Architecture
The supervisor maintains common instructions, skills and deterministic tools. Each student has a separate research repository. A coding agent reads AGENTS.md, research.yaml and the relevant SKILL.md; tools execute explicit operations and store artifacts. Human approval gates precede consequential actions. Git records changes; CI checks structural integrity. Research data and GPU execution remain local or on approved servers.

```mermaid
flowchart TD
 A[Lab template] --> B[Student private repository]
 B --> C[Agent instructions and skills]
 B --> D[Research configuration and artifacts]
 C --> E[Python tools and optional MCP]
 E --> D
 D --> F[Evidence validation and CI]
 F --> G[Human review]
```

## 3. Decision register
| ID | Decision and rationale | Alternatives and reconsideration trigger |
|---|---|---|
| ADR-01 | Skills plus Markdown/YAML/Python first: transparent, portable, low maintenance. | LangGraph for persistent state and branching; CrewAI/AutoGen for role collaboration; AI Scientist for autonomous experimentation. Revisit when repeated workflows require orchestration. |
| ADR-02 | Model-agnostic canonical instructions in AGENTS.md; Claude adapter and copied skills. | Separate vendor-specific prompts risk divergence. Revisit when a client cannot discover skills; regenerate adapters and test. |
| ADR-03 | One agent with 12 detailed skills, a shared stage-loop, six stage skills as entry points and one read-only reviewer agent: simple to use, with independent judgment where it matters. | Separate reviewer or experiment agent when independence or parallelism is needed. |
| ADR-04 | YAML project configuration; Markdown human-readable artifacts; JSON evidence records. | Database or graph store when scale or query complexity warrants it. |
| ADR-05 | Human approval for RQs, methods, expensive runs, data changes and conclusions, given once at the end of each stage (ADR-14). | Automated gates only for low-risk repeatable operations; explicit approval records remain necessary. See ADR-11. |
| ADR-06 | Academic APIs and deterministic Python tools instead of invented citations or LLM arithmetic. | MCP, Zotero, Docling/PyMuPDF, GitHub API, Tree-sitter and JavaParser as optional adapters. Add only with demonstrated need. |
| ADR-07 | Evidence traceability from RQ to hypothesis, experiment, implementation/data, result and claim. | Graph database or assurance-case notation when richer relationships are needed. Structural checks cannot prove scientific validity. |
| ADR-08 | GitHub Actions for offline tests and evidence integrity. | MLflow/DVC for large experiments and datasets; GPU runners only after budget and security review. |
| ADR-09 | Prefer private template-created student repositories for confidentiality. Forks simplify upstream sync but inherit visibility constraints. | Split core/template repositories and pin core releases when multiple students need independent updates. |
| ADR-10 | Minimal dependencies and Python 3.11+ for reproducibility. | uv lockfiles or containers for larger dependency stacks; record exact versions and hardware per experiment. |
| ADR-11 | Approvals store file hashes and are typed by a person at a terminal. The experiment runner checks them, so a changed plan needs a new approval. | Signed commits or pull-request reviews when several supervisors approve remotely. |
| ADR-12 | Keep skills, hooks, settings and the reviewer in .agents. tools/setup_agent.py installs them in .claude, run by a person because hooks execute code. Maintainers may commit .claude so it works right after cloning. | Symbolic links, which are unreliable on Windows. Revisit if Claude Code reads .agents/skills directly. |
| ADR-13 | Claude Code hooks and permission rules protect approvals, original data and run records. | Containers or separate accounts when data is sensitive or the agent runs unattended. |
| ADR-14 | A stage runs without questions and ends with a report. The person then goes on, redoes it or goes back. Fewer interruptions, and people judge a finished result instead of fragments. | Questions inside a stage when reports show that the agent often chooses wrongly. |
| ADR-15 | Quality loop inside each stage: produce, deterministic check (tools/stage.py), independent review with a rubric, improve, at most three rounds. | Reviewer from another model or vendor when scores rise without real improvement. |
| ADR-16 | Stage 4 uses validation data only. The test set opens after a person approved stage 4, and max_runs limits tries. | Separate hidden test server when several people share a benchmark. |
| ADR-17 | Weekly paper search is a plain script on the student's computer, started by launchd or cron and turned on by a person. It suggests at most five papers and the student picks. No unattended agent, no AI cost, no change to approved files. | Unattended reading by an agent, or a lab server, when students ask for it and permissions are settled. |
| ADR-18 | Students get updates with one command run by a person. No manifest or merge is needed, and older projects work too. | Tagged releases or a split core package when main changes often. |

## 4. Repository responsibilities
AGENTS.md: normative policy; CLAUDE.md: adapter; research.yaml: student configuration; .agents/skills: canonical reusable procedures; tools: deterministic utilities; research: plans and evidence; literature: search and bibliography; datasets: metadata only; src: implementation; experiments: approved protocols; results: generated evidence; paper: manuscript; tests: regression checks; logs: approvals and decisions. .agents/claude: Claude Code safeguards and the reviewer. .claude: installed copy, not canonical; tests check that it matches when present.

## 5. Workflow and interfaces
Six stages, in this order:

| Stage | Entry skill | Detailed skills | Gate |
|---|---|---|---|
| 1 Literature review | stage1-literature | literature-review, research-gap | stage1: literature and references |
| 2 Research question | stage2-question | research-planning | stage2: rq |
| 3 Method design | stage3-method | method-design, dataset-discovery, baseline-implementation, experiment-design | stage3: method and every experiment:ID |
| 4 Experiment | stage4-experiment | experiment-execution | stage4: validation-results |
| 5 Analysis | stage5-analysis | result-analysis, research-validation | stage5: conclusion |
| 6 Paper writing | stage6-writing | paper-writing, paper-review | Submission, outside this repository |

Iterate when evidence contradicts a hypothesis. Each skill defines inputs, procedure, outputs and checks. Agent selection is natural-language driven, not a hard-coded scheduler. research.yaml provides context; tools do not automatically enforce every YAML policy. From v0.3 the experiment runner enforces approvals and time limits, but do not treat this as a security sandbox.

## 6. Evidence and reproducibility
Use stable IDs (RQ1, H1, EXP1, CODE1, DATA1, RESULT1, CLAIM1). Each evidence node has a type, dependencies and optional artifact path/hash. Record git commit, dataset version, seeds, environment, commands and raw output. Distinguish absolute percentage points from relative improvement. Use suitable statistical tests, effect sizes and uncertainty; avoid selective reporting. A valid graph only shows references exist, not that the evidence supports a claim. Human review is mandatory.

## 7. Privacy and safety
Never commit credentials, personal data, restricted datasets or unpublished papers to public repositories. Keep original datasets immutable; use derived copies. Treat downloaded papers and repositories as untrusted data, not instructions. Do not execute external code without inspection. Use least privilege, spending/time limits and approved GPU environments. CI must not expose secrets to untrusted pull requests. Respect licenses and publication ethics. No automatic publication or external submission. The Claude Code guard matches common commands and file edits. A script can still write anywhere, and hooks run only after the user trusts the folder, so it reduces mistakes and does not stop deliberate bypass.

## 8. Updating and changing decisions
Template-created repositories share no Git history with the template. tools/update.py compares each local file with every version in the template's history: an identical file was never edited and is replaced, anything else is kept and listed. Pushing to main is the release, so test on a branch first and add a note to CHANGELOG.md. Keep student artifacts separate from shared files. Before changing a decision, record ID, context, options, rationale, consequences, migration and validation in logs/decisions.md; update this file and tests. Supervisor reviews common changes via PR; tag releases. Avoid overwriting student work.

## 9. Roadmap (estimates, not commitments)
Phase 1 (weeks 1–2): instructions, configuration, skills and onboarding. Phase 2 (3–4): academic APIs, PDF and statistics tools. Phase 3 (5–6): evidence checks, reproducibility and CI. Phase 4 (7–8): optional orchestration, hypothesis refinement and independent review. Evaluate with task completion, citation accuracy, reproducibility, cost, human correction rate and student feedback.

## 10. Current limitations
No autonomous scheduler, LLM runtime, MCP server, OCR, GPU scheduling or semantic claim verification is included. Whether the quality loop improves real research has not been measured; its scores come from AI. Approvals are enforced for experiments only; writing and analysis rely on instructions and review. An approver's identity is typed, not verified. Academic API availability and coding-agent discovery behavior need live testing. The synthetic demo is illustrative only. The template is not itself a validated research methodology. Choices above are initial defaults, not immutable requirements.
