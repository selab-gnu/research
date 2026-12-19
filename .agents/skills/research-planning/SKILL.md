---
name: research-planning
description: Write research questions, hypotheses and scope that can be tested and refuted. Use when defining or revising the research plan.
---
# research-planning
## Inputs
research.yaml, research/gap.md, the researcher's chosen questions.
## Procedure
1. Write each question with an ID (RQ1) and a hypothesis (H1) that names the comparison, the metric, the expected direction and the smallest difference that matters.
2. State what result would refute the hypothesis.
3. Set scope: included, excluded, assumptions, data and compute needed, main risks.
4. After the researcher agrees, update `research.questions` in research.yaml and add nodes: `python tools/evidence.py RQ1 rq "<question>"`, then `python tools/evidence.py H1 hypothesis "<hypothesis>" --depends RQ1`.
5. Remove the pending line from the file.
## Output
`research/plan.md`
## Checks
Every RQ links to a gap. Every hypothesis can fail. The plan waits for the `rq` approval.
