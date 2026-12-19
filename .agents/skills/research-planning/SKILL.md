---
name: research-planning
description: Write research questions, hypotheses and scope that can be tested and refuted. Use when defining or revising the research plan.
---
# research-planning
## Inputs
research.yaml, research/gap.md, research/candidates.md.
## Procedure
1. Write the recommended question with an ID (RQ1) and a hypothesis (H1) that names the comparison, the metric, the expected direction and the smallest difference that matters. Add further questions only if the first cannot be understood without them.
2. State what result would refute the hypothesis, and what you would conclude then.
3. Set scope: included, excluded, assumptions, data and compute needed, main risks with a fallback for each.
4. Update `research.questions` in research.yaml and add nodes: `python tools/evidence.py RQ1 rq "<question>"`, then `python tools/evidence.py H1 hypothesis "<hypothesis>" --depends RQ1`. On a redo, replace the old nodes in research/evidence.json.
5. Remove the pending line from the file.
## Output
`research/plan.md`
## Checks
Every RQ links to a gap. Every hypothesis can fail. The plan waits for the stage2 approval.
