---
name: paper-writing
description: Draft paper sections from approved evidence with verified citations. Use when writing or revising the manuscript.
---
# paper-writing
## Inputs
results/analysis.md, research/evidence.json, literature/references.bib, the venue's official template and current author rules.
## Procedure
1. Agree on the contribution and the outline with the researcher first.
2. Draft section by section in paper/manuscript.tex. Remove the pending line when drafting starts.
3. After each empirical claim add a comment `% CLAIM: CLAIM1` that names its evidence node.
4. Copy numbers from results files. Cite only keys in references.bib, and only for what the paper was read to say. Write [CITATION NEEDED] where support is missing.
5. Report attempts, failures, changes of direction and test-set use. Include threats to validity.
6. Draft the AI-use disclosure the venue asks for: tool, version, dates, tasks and how the authors checked the output. Check the venue's current policy instead of relying on memory.
## Output
`paper/manuscript.tex`
## Checks
`python tools/check_paper.py` has no errors. Nothing in the abstract goes beyond the analysis.
