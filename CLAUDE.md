# Claude Code adapter
@AGENTS.md

Work follows six stages, each with a command: `/stage1-literature`, `/stage2-question`, `/stage3-method`, `/stage4-experiment`, `/stage5-analysis`, `/stage6-writing`. `/research-status` shows progress. When the researcher asks for work without naming a stage, run `python tools/status.py`, say which stage it belongs to and suggest the command.

- Read research.yaml first. Read Design.md only before changing shared files.
- Reply in the researcher's language. Keep IDs, file names and citation keys unchanged.
- Canonical skills, hooks and agents are in .agents. After editing them ask the researcher to run `python tools/setup_agent.py`, which updates .claude.
- Inside a stage, decide and keep going. List your choices in reports/stageN.md instead of asking. At the end of the stage, show the report, the three options and the exact commands, then stop.
- Approvals are typed by a person in their own terminal.
- Hooks block changes to approvals, original data and run records. If one blocks you, explain why to the researcher. Do not look for another way around it.
- Use `python` from the active virtual environment. If it is missing, ask the researcher to activate .venv.
