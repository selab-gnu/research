---
name: baseline-implementation
description: Choose fair baselines, implement and test them. Use when preparing comparison methods.
---
# baseline-implementation
## Inputs
research/method.md, datasets/catalog.md, `experiments.baselines` in research.yaml.
## Procedure
1. Justify each baseline: one simple method, one strong recent method, and what practitioners use if it differs.
2. Prefer the original authors' code, but do not clone or install it on your own. Write a faithful version if the method is small. Otherwise finish everything else and list the exact repository, commit and license for the researcher to install.
3. Give baselines the same data, splits and tuning budget as the proposed method.
4. Write each as a script that takes a seed and an output folder and writes metrics.json. See examples/traceability/run.py.
5. Test on a tiny hand-checked input. Compare with published numbers and explain any difference.
## Output
Code in `src/baselines/`, notes in `src/baselines/README.md`
## Checks
Same metric code for every method. Tuning used validation data only.
