# SEALAB Research Agent v0.4

A repository template for doing research with Claude Code in six stages, from literature review to paper. AI works through a whole stage and improves its own result. A person reads the report and decides what comes next.

한국어 안내: [README.md](README.md)

| Stage | Claude Code command | Main outputs | Approve after reading |
|---|---|---|---|
| 1. Literature review | `/stage1-literature <topic>` | `literature/related-work.md`, `research/gap.md` | `stage1` |
| 2. Research question | `/stage2-question` | `research/plan.md`, `research/candidates.md` | `stage2` |
| 3. Method design | `/stage3-method` | `research/method.md`, `experiments/protocol.md`, code | `stage3` |
| 4. Experiment | `/stage4-experiment` | `results/runs/`, `results/dev-log.md` | `stage4` |
| 5. Analysis | `/stage5-analysis` | `results/analysis.md`, `research/validation.md` | `stage5` |
| 6. Paper writing | `/stage6-writing` | `paper/manuscript.tex`, `paper/review.md` | Final text and submission |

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

### Getting template updates

When the lab announces a change, finish your current stage and commit, then run:

```bash
python tools/update.py --check   # only shows what would change
python tools/update.py           # type yes to apply
```

Only tools, skills and guides you never edited are replaced. Your edits, research, approvals and results stay. Changes are listed in [CHANGELOG.md](CHANGELOG.md) (Korean).

### Troubleshooting

| What you see | What to do |
|---|---|
| `requires a different Python` | Install Python 3.11 or later and create `.venv` again |
| `No module named pypdf` or `python: command not found` | Run `source .venv/bin/activate` and try again |
| `claude: command not found` | Open a new terminal. If it continues, see [installation help](https://code.claude.com/docs/en/troubleshoot-install) |
| `/stage1-literature` is not listed | Run `python tools/setup_agent.py`, then restart `claude` |
| `Kept your .claude/settings.json` | Your settings were kept and the safeguards are not installed. Compare the two files, then run `python tools/setup_agent.py --replace-settings` |
| `Approval must be typed by a person` | Run the approval command in a separate terminal, outside Claude Code |

## How it works

You type one command. The agent works through the whole stage without stopping to ask. It writes, runs automatic checks, has an independent reviewer agent score the result, and improves the weakest parts, up to three rounds. Then it writes a one-page report, `reports/stageN.md`.

Read the report and choose one:

| Choice | How |
|---|---|
| Go on | Run `python tools/approve.py stage1` in a separate terminal, then type the next stage command |
| Redo | `/stage1-literature redo: add papers from the last three years and make gap 2 more specific` |
| Go back | Type an earlier stage command with the reason |

Look first at **Choices made for you**, **Weak points** and **Check these yourself**. Earlier versions are kept in `reports/history/`. If an approved file changes, the approval goes stale and must be given again. The scores come from AI and do not guarantee quality, so judge for yourself.

The agent stops early only when an approval is missing, when there is a cost or disclosure risk, when outside code must be installed, or when it needs a file only you have.

Claude Code may still ask you to allow a command. Check it, and if you trust it you can choose not to be asked again.

## What happens in each stage

1. **Literature review.** Searches in rounds until nothing new appears, follows citations both ways, reads open-access PDFs and compares evidence by theme. It then tries to disprove each gap. Put paywalled PDFs in `literature/private/` first. Approving adds the reference candidates to `references.bib`.
   **A few new papers each week.** When you approve stage 1, you are asked once whether to turn on a weekly search. It runs every Monday at 9:00, or when the computer is next on, and suggests at most five papers closest to your list, with length, free PDF and the reason. Look at `literature/weekly/<date>.md`, choose what you can read that week, and type for example `/stage1-literature update 1 3`. Only those are read and added. The search itself uses no AI. Change the number with `weekly_papers` in `research.yaml`, or use `python tools/weekly.py on` and `off` in your own terminal. On macOS keep the repository outside Desktop, Documents and Downloads. On Windows it runs only while WSL is on, and Claude Code reminds you otherwise.
2. **Research question.** Develops five different candidates, searches for work that already answers them, improves and ranks them. The best becomes `research/plan.md`. The others stay in `research/candidates.md`, so you can type `/stage2-question redo: use candidate 3`.
3. **Method design.** Starts from the simplest experiment that answers the question, argues for and against the plan, fixes data, baselines, metrics and number of tries, records predictions, and writes tested code and configs. One approval covers the method and all configs.
4. **Experiment.** Runs baselines first, then changes one thing at a time on validation data. Every attempt is kept. Going on uses the test set once, so redo first if anything is wrong.
5. **Analysis.** Runs the final test once, computes paired differences with 95% intervals, groups at least twenty errors, and debates the strongest reading, the strongest doubt and measurement problems.
6. **Paper writing.** Fixes the contribution in one sentence, then writes a full draft. Checks citations, evidence links and whether each number exists in the results. Rewrite the draft from your own point of view. Authors decide about submission.

The methods draw on [academic-research-skills](https://github.com/Imbad0202/academic-research-skills), [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2), [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory), [autoresearch](https://github.com/karpathy/autoresearch), [AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw) and [AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-research-SKILLs). No text or code was copied.

## Safeguards and limits

Claude Code is blocked from recording approvals, editing original data, run records or `references.bib`. The experiment runner refuses unapproved experiments, more runs than `max_runs`, and the test set before stage 4 is approved. It must ask before commits, pushes, installing outside code or reusing the test set. These rules reduce mistakes. They are not a security boundary, so keep sensitive data out of this folder.

Rules for agents are in [AGENTS.md](AGENTS.md). Design reasons are in [Design.md](Design.md).

## License

Copyright (c) 2026 Seonah Lee, SEALAB, Gyeongsang National University

| What | License | Commercial use |
|---|---|---|
| Tools, skills, tests, examples, settings, blank research templates | [MIT](LICENSE) | Allowed |
| Slides, announcement, README, ethics checklist, design document, change log | [CC BY-NC 4.0](LICENSE-DOCS.md) | Not allowed |
| Papers, data, results and research code written by students | Not covered | The authors decide |

Teaching and research use is welcome with credit. Before you publish a project made from this template, choose and state a license for your own research. Details are in [LICENSE-DOCS.md](LICENSE-DOCS.md).
