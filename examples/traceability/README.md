# Traceability example

A tiny invented dataset for practicing stages 4 and 5. Do not use it for research claims.

```bash
python tools/run_experiment.py examples/traceability/RANDOM-DEMO.json --demo
python tools/run_experiment.py examples/traceability/BM25-DEMO.json --demo
python tools/analyze_runs.py --demo summary
python tools/analyze_runs.py --demo compare RANDOM-DEMO BM25-DEMO --metric map
```

Results go to results/demo, which Git ignores. `run.py` shows what an experiment script must do: accept a seed and an output folder, then write `metrics.json` with `metrics` and, if possible, `per_item` values for paired statistics.

For a real project, RQ1 compares a proposed link recovery method with BM25 and SentenceBERT. Define true links, project-level splits, candidate retrieval and ranking metrics before running. No real dataset is supplied.
