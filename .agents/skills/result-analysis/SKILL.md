---
name: result-analysis
description: Compute results from recorded runs with uncertainty, effect sizes and negative findings. Use when interpreting experiments.
---
# result-analysis
## Inputs
results/runs, experiments/protocol.md.
## Procedure
1. Run `python tools/analyze_runs.py summary`. Report attempts as well as successes.
2. For each planned comparison run `python tools/analyze_runs.py compare <baseline> <method> --metric <name>`. It reports B minus A with a 95% interval, a sign-flip p-value and an effect size. Say whether the pairs are items or seeds.
3. Use only numbers from these files or from a saved script. Never calculate in your head.
4. Separate planned analyses from ideas that came after seeing the results, and label the second kind exploratory. Correct for multiple comparisons as the protocol says.
5. Read at least twenty errors, or all if fewer. Group their causes, count each group and show one example of each. Say that AI did the grouping, so the researcher can check a sample.
6. Debate the interpretation before writing the conclusion. Ask the independent-reviewer subagent three times, separately: once for the strongest reading the data allow, once for the strongest case that the effect is not real or not due to the method, once for flaws in the measurement and statistics. Test what can be tested with the existing runs. Record the points and answers under `## Debate`.
7. Report what went against the hypothesis, and threats to construct, internal, external and conclusion validity.
8. Add evidence nodes for code, data, results and claims with `python tools/evidence.py`.
## Output
`results/analysis.md`
## Checks
Every number names its file. Percentage points and relative change are not mixed. Negative results are included.
