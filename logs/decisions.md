# Decisions

ADR-07 (v0.2) — Use pypdf locally and explicit Crossref lookup instead of a hosted parser to keep full text private. Require review before appending BibTeX. No existing records need migration. Install project dependencies and run the offline tests. Scans need separate OCR.

ADR-03 revised, ADR-11, ADR-12, ADR-13 (v0.3) — Organize work in six stages with one Claude Code command each. Context: the twelve skills had no clear starting point, stages 4 and 5 had no tools, and approvals were text only. Consequences: approvals carry file hashes, experiments run through tools/run_experiment.py, and .claude is installed from .agents by tools/setup_agent.py. Migration: existing folders keep their names; run `python tools/setup_agent.py` once and again after editing .agents; earlier approval notes must be given again with tools/approve.py. Validation: tests/test_workflow.py and the practice experiment.
