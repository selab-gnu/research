# SEALAB Research Agent v0.3

A repository template for doing research with Claude Code in six stages, from literature review to paper. The agent helps with the work. People approve the important decisions.

한국어 안내: [README.md](README.md)

| Stage | Claude Code command | Main outputs | Human approval |
|---|---|---|---|
| 1. Literature review | `/stage1-literature <topic>` | `literature/related-work.md`, `research/gap.md` | Check each reference |
| 2. Research question | `/stage2-question` | `research/plan.md` | `rq` |
| 3. Method design | `/stage3-method` | `research/method.md`, `experiments/protocol.md` | `method` |
| 4. Experiment | `/stage4-experiment <ID>` | `results/runs/`, `results/run-log.md` | `experiment:<ID>` |
| 5. Analysis | `/stage5-analysis <A> <B>` | `results/analysis.md`, `research/validation.md` | `conclusion` |
| 6. Paper writing | `/stage6-writing <section>` | `paper/manuscript.tex`, `paper/review.md` | Final text and submission |

Type `/research-status` to see where you are and what comes next.

## Setup

### 1. Tools you need (once per computer)

| Tool | Check | If missing |
|---|---|---|
| Python 3.11 or later | `python3 --version` | Install from [python.org](https://www.python.org/downloads/) |
| Git | `git --version` | Install from [git-scm.com](https://git-scm.com/downloads) |
| Claude Code | `claude --version` | Use the command below |

Install Claude Code on macOS, Linux or WSL, then open a new terminal:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

You need a paid Claude account or a Console account that includes Claude Code. On Windows, work inside WSL 2, because the safeguards are written for Bash. Other options are in the [setup guide](https://code.claude.com/docs/en/setup).

### 2. Get the repository (once per project)

Create a **private** repository from this template. Never put unpublished work in a public fork.

```bash
git clone <your repository address>
cd <repository folder>
```

### 3. Install (once per project)

```bash
python3 -m venv .venv                  # create a virtual environment
source .venv/bin/activate              # turn it on
python -m pip install -e .             # install packages
python tools/setup_agent.py            # install Claude Code commands and safeguards
python -m unittest discover -s tests   # check the installation
```

`setup_agent.py` should print `Claude Code setup is ready`, and the last command should end with `OK`.

### 4. Describe your project

Fill in `research.yaml`: title, names, objective, keywords and target venue.

Before the first run, go through "Before you start" in the [research ethics checklist](ETHICS.en.md). Return to the checklist at the end of each stage.

> ⚠️ **Avoid putting material that is not public in this folder.** Claude Code reads files here and sends them to an outside server, and material is hard to take back once it has been entered.

### 5. First run

```bash
claude
```

1. Log in through the browser if asked.
2. Claude Code asks whether you trust the folder. Review it, then accept. Without this the safeguards do not run.
3. Type `/research-status`. You are ready when six stages appear.
4. Start with `/stage1-literature <your topic>`.

New here? Try the [practice experiment](examples/traceability/README.md) first.

### Every time you return

```bash
cd <repository folder>
source .venv/bin/activate
claude
```

Then type `/research-status` to see the next step.

### Troubleshooting

| What you see | What to do |
|---|---|
| `requires a different Python` | Install Python 3.11 or later and create `.venv` again |
| `No module named pypdf` or `python: command not found` | Run `source .venv/bin/activate` and try again |
| `claude: command not found` | Open a new terminal. If it continues, see [installation help](https://code.claude.com/docs/en/troubleshoot-install) |
| `/stage1-literature` is not listed | Run `python tools/setup_agent.py`, then restart `claude` |
| `Kept your .claude/settings.json` | Your settings were kept and the safeguards are not installed. Compare the two files, then run `python tools/setup_agent.py --replace-settings` |
| `Approval must be typed by a person` | Run the approval command in a separate terminal, outside Claude Code |

## Approvals

The agent only asks. A person records each approval in a separate terminal, for example `python tools/approve.py rq`. If an approved file changes, the approval goes stale and must be given again. The experiment runner refuses to start without current `rq`, `method` and `experiment:<ID>` approvals.

## What happens in each stage

1. **Literature review.** Agree on search terms and criteria. Search, read PDFs with page numbers, and describe the gap, including searches that try to disprove it. You decide what the key papers mean. Add references yourself with `python tools/literature.py add <DOI>`.
2. **Research question.** Compare three to five candidate questions and choose one. Every hypothesis needs a metric and a result that would refute it. You decide the question and why it matters.
3. **Method design.** Fix the method, data, baselines, metrics, splits and stopping rule before seeing results. An independent reviewer agent looks for leakage and unfair comparisons. You decide the baselines, metrics and splits.
4. **Experiment.** Each experiment has a config, `experiments/<ID>.json`. Run `python tools/run_experiment.py experiments/<ID>.json`. Every attempt is kept, including failures. Develop on validation data. Use the test set once.
5. **Analysis.** `python tools/analyze_runs.py summary` counts all attempts. `python tools/analyze_runs.py compare <A> <B> --metric map` gives the paired difference, a 95% interval and a p-value. Report negative results and changes of direction. You decide what the results mean.
6. **Paper writing.** Link each claim to evidence with `% CLAIM: CLAIM1`. Run `python tools/check_paper.py --online`. The reviewer agent reports problems in `paper/review.md`. You decide the contribution, wording and submission, and disclose AI use as the venue requires.

## Safeguards and limits

Claude Code is blocked from recording approvals, editing original data or run records, and adding references. It must ask before commits, pushes, installing outside code or reusing the test set. These rules reduce mistakes. They are not a security boundary, so keep sensitive data out of this folder.

Rules for agents are in [AGENTS.md](AGENTS.md). Design reasons are in [Design.md](Design.md).
