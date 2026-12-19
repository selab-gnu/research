---
name: research-gap
description: Compare verified studies and describe what is missing, with the evidence against the gap. Use after the literature review.
---
# research-gap
## Inputs
literature/related-work.md, literature/references.bib.
## Procedure
1. Build a table: study, task, data, method, metric, result, limitation. Leave unknown cells empty.
2. State each candidate gap in one sentence and cite the studies that show it.
3. Try to disprove each gap: run two or three new searches with other terms and record them. If a study already fills it, drop the gap and say so.
4. Write "we found no study that" rather than "no study exists".
## Output
`research/gap.md`
## Checks
Each gap cites verified keys, lists the counter-searches and says what would be learned by filling it.
