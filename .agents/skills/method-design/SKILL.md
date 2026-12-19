---
name: method-design
description: Specify the proposed method, its assumptions and the reasons for each choice. Use before implementing a method.
---
# method-design
## Inputs
Approved research/plan.md, literature/related-work.md.
## Procedure
1. Describe input, output, steps, models with exact versions, prompts and parameters in enough detail to reimplement.
2. For each main choice give one alternative and why it was not chosen.
3. Name the component expected to cause the improvement, and the ablation that would show it.
4. For language models, record model ID, date, temperature, prompt text, cost per run and whether the model may have seen the data.
## Output
`research/method.md`, code in `src/`
## Checks
Each step maps to an RQ. A later change needs a note in logs/decisions.md and a new `method` approval.
