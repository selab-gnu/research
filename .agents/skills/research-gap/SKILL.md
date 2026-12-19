---
name: research-gap
description: Compare verified studies and describe what is missing, with the evidence against the gap. Use after the literature review.
---
# research-gap
## Inputs
literature/related-work.md, literature/references.bib.
## Procedure
1. Build a table: study, task, data, method, metric, result, limitation. Leave unknown cells empty.
2. Write three to five candidate gaps, one sentence each, with the studies that show them. Name the kind: missing evidence, weak method, conflicting results, untested setting or outdated result.
3. Try to disprove each gap: run two or three new searches with other terms and record them. If a study already fills it, drop the gap and say so.
4. Ask "so what?" of each survivor: who would do something differently if it were filled? Rank them.
5. Write "we found no study that" rather than "no study exists".
## Output
`research/gap.md`
## Checks
Each gap cites verified keys, lists the counter-searches and says what would be learned by filling it.
