---
name: dataset-discovery
description: Find and document datasets with source, license, splits and leakage risks. Use when choosing or preparing data.
---
# dataset-discovery
## Inputs
Approved research/plan.md.
## Procedure
1. Record name, source, version or commit, license, size, how the ground truth was made and its known errors.
2. Prefer datasets that earlier studies used, so results can be compared. Download only from the official source, only when the license allows it and no login or agreement is needed, and list it in the stage report. Otherwise tell the researcher what to download. Originals go in datasets/raw, which is never edited. Derived copies go in datasets/processed with the script that made them.
3. Define splits by project or time when items from one project are related. Save split lists as files.
4. List leakage risks: duplicates across splits, near-copies, and public data a language model may have been trained on.
5. Do not send personal, confidential or restricted data to any outside service.
## Output
`datasets/catalog.md`
## Checks
License allows this use. Splits are fixed in a file. The test split has not been inspected for tuning.
