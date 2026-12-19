---
name: paper-writing
description: Draft paper sections from approved evidence with verified citations. Use when writing or revising the manuscript.
---
# paper-writing
## Inputs
results/analysis.md, research/evidence.json, literature/references.bib, the venue's official template and current author rules.
## Procedure
1. Write the contribution in one sentence: what is now known that was not known before. Every section must serve it. If no such sentence follows from results/analysis.md, say so and stop.
2. Plan the first figure and the main results table before the text. Make figures with a saved script that reads results/, never by typing numbers.
3. Draft in this order: method, experiments, results, related work, introduction, limitations, conclusion, abstract. Remove the pending line when drafting starts.
4. Abstract: the problem, why it is hard or matters, what was done, the evidence, the main result with its number. No general opening sentences.
5. After each empirical claim add a comment `% CLAIM: CLAIM1` that names its evidence node. Match the verb to the evidence: "is associated with" is not "improves", and "improves" is not "solves".
6. Copy numbers from results files. Cite only keys in references.bib, and only for what the paper was read to say. Write [CITATION NEEDED] where support is missing.
7. Report attempts, failures, changes of direction and test-set use. Include threats to validity.
8. Draft the AI-use disclosure the venue asks for: tool, version, dates, tasks and how the authors checked the output. Check the venue's current policy instead of relying on memory.
## Output
`paper/manuscript.tex`
## Checks
`python tools/check_paper.py` has no errors, and every number it lists is traced. Nothing in the abstract goes beyond the analysis.
