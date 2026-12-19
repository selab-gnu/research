# SEALAB Research Agent v0.2
A model-independent, human-supervised research repository template.

## Quick start
1. Create a private repository using this template (or fork a private upstream if policy permits). Never put unpublished work in a public fork.
2. Install Python 3.11+ and run `python -m venv .venv`, activate it, then `pip install -e .`.
3. Edit `research.yaml` and `research/plan.md`. Run `python tools/setup_agent.py` to copy skills for Claude Code; Codex can use `.agents/skills`.
4. Open your coding agent in the repository and ask: “Read AGENTS.md and research.yaml; use research-planning to propose a plan.” Review the plan before proceeding.
5. Run `python -m unittest discover -s tests` and `python tools/validate.py`.

## Tools
- `python tools/search.py "software traceability" --limit 10` writes candidate metadata to literature/search.json (OpenAlex and Semantic Scholar; network required).
- `python tools/doi.py 10.2145/1234567` retrieves Crossref metadata; a DOI match does not establish a paper's claims.
- `python tools/validate.py` checks evidence references, paths and hashes where provided.
- `python tools/demo.py` runs a synthetic example, not a publishable experiment.

See [Design.md](Design.md) for rationale, alternatives, update policy and limitations. See [AGENTS.md](AGENTS.md) for research rules. No LLM API key is required by these tools; the chosen coding agent requires its own access. Network APIs may require credentials or impose quotas. Set OPENALEX_API_KEY or SEMANTIC_SCHOLAR_API_KEY as needed.

## Paper review (v0.2)

After upgrading, rerun `python -m pip install -e .` in the virtual environment.

1. Run `python tools/literature.py analyze paper.pdf second.pdf` with one or more local files. Each PDF produces a Git-ignored `literature/private/<sha256>.json` with embedded metadata, numbered page text, empty pages, section headings and DOI candidates with first occurrence. Identical files reuse the same report. Keep these reports private.
2. Compare the report with the original pages. Heading and DOI detection are heuristic. Columns, tables, image-only pages and unusual DOI characters can be missed. Use OCR separately for scans. A failed file yields a nonzero exit after processing the others.
3. Run `python tools/literature.py add 10.1234/example` replacing the example with the paper's DOI. Only this step contacts Crossref and sends the DOI. Check title, authors, year, venue and DOI against the paper. Type `yes` to append to `literature/references.bib`. Other responses cancel. Imports check literal braced or quoted DOI fields and generated keys. Review BibTeX macros and complex names manually. Run imports one at a time.
4. Record page-specific findings, limitations and the citation key in `literature/related-work.md`. Metadata alone cannot substantiate findings.

## Research dashboard

Open [dashboard.html](dashboard.html) locally in a browser. On macOS run `open dashboard.html` from the repository. No server is needed. Click the project title to edit it. Expand each card for notes and suggested artifact paths.

Track literature review, research questions, method design, experiment execution, analysis and manuscript writing. Each of the 18 checkboxes has equal weight. The first unchecked item is suggested next. Progress is self-reported and independent of evidence validation and approvals.

Changes stay in browser storage for this file path. Local file storage varies by browser. Use **JSON 내보내기** to back up before moving the file or changing browsers and **불러오기** to restore. Keep exports private. The dashboard does not read repository files or sync with collaborators.
