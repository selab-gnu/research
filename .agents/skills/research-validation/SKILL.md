---
name: research-validation
description: Check the evidence chain, repeatability and whether results really support the claims. Use before approving conclusions or submitting.
---
# research-validation
## Inputs
research/evidence.json, results/analysis.md, results/runs.
## Procedure
1. Run `python tools/validate.py` and `python -m unittest discover -s tests`.
2. Repeat one finished validation run and compare the metrics. If they differ, find out why.
3. For each claim, follow the chain from claim to result, code, data, experiment, hypothesis and question. Judge the meaning as well: a valid chain only proves that the files exist.
4. List claims that should be weakened or removed.
## Output
`research/validation.md`
## Checks
Each claim is marked supported, partly supported or unsupported, with the reason.
