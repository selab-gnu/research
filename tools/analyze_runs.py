"""Summarize all runs and compare two experiments with paired statistics."""
import argparse
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_runs(base):
    runs = []
    for path in sorted(Path(base).glob("runs/*/*/meta.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        meta["folder"] = path.parent
        if meta["status"] == "ok":
            meta["result"] = json.loads((path.parent / "metrics.json").read_text(encoding="utf-8"))
        runs.append(meta)
    return runs


def summarize(runs):
    """Attempts and successes per experiment and split, with mean and standard deviation."""
    groups = {}
    for run in runs:
        groups.setdefault((run["experiment"], run["split"]), []).append(run)
    rows = []
    for (name, split), items in sorted(groups.items()):
        good = [r for r in items if r["status"] == "ok"]
        metrics = {}
        for key in sorted({k for r in good for k in r["result"]["metrics"]}):
            values = [r["result"]["metrics"][key] for r in good if key in r["result"]["metrics"]]
            metrics[key] = dict(mean=statistics.fmean(values), n=len(values),
                                sd=statistics.stdev(values) if len(values) > 1 else None)
        rows.append(dict(experiment=name, split=split, attempts=len(items), ok=len(good), metrics=metrics))
    return rows


def units(runs, experiment, split, metric):
    """Values per item averaged over seeds, or per seed when no item values exist."""
    good = [r for r in runs if (r["experiment"], r["split"], r["status"]) == (experiment, split, "ok")]
    if not good:
        raise ValueError(f"No successful {split} runs for {experiment}")
    items, seeds = {}, {}
    for run in good:
        for item, values in (run["result"].get("per_item") or {}).items():
            if metric in values:
                items.setdefault(item, []).append(values[metric])
        if metric in run["result"]["metrics"]:
            seeds.setdefault(str(run["seed"]), []).append(run["result"]["metrics"][metric])
    chosen, unit = (items, "item") if items else (seeds, "seed")
    if not chosen:
        raise ValueError(f"{experiment} has no values for {metric}")
    return {k: statistics.fmean(v) for k, v in chosen.items()}, unit


def compare(a, b, samples=10000, seed=0):
    """Paired difference b - a: mean, 95% bootstrap interval, sign-flip p-value, effect size dz."""
    if a.keys() != b.keys():
        raise ValueError("The two experiments cover different items or seeds, so they cannot be paired")
    differences = [b[k] - a[k] for k in sorted(a)]
    n = len(differences)
    if n < 2:
        raise ValueError("At least two pairs are needed")
    rng = random.Random(seed)
    mean = statistics.fmean(differences)
    boots = sorted(statistics.fmean(rng.choices(differences, k=n)) for _ in range(samples))
    extreme = sum(abs(statistics.fmean(d if rng.random() < .5 else -d for d in differences))
                  >= abs(mean) - 1e-12 for _ in range(samples))
    sd = statistics.stdev(differences)
    return dict(pairs=n, mean_difference=mean, ci95=[boots[int(.025 * samples)], boots[int(.975 * samples) - 1]],
                p_value=(extreme + 1) / (samples + 1), effect_size_dz=mean / sd if sd else None,
                improved=sum(d > 0 for d in differences), worse=sum(d < 0 for d in differences))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="read results/demo instead of results")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("summary")
    pair = commands.add_parser("compare", help="B minus A")
    pair.add_argument("a")
    pair.add_argument("b")
    pair.add_argument("--metric", required=True)
    pair.add_argument("--split", choices=["validation", "test"], default="validation")
    args = parser.parse_args()
    base = ROOT / ("results/demo" if args.demo else "results")
    runs = load_runs(base)
    if not runs:
        parser.error(f"No runs in {base.relative_to(ROOT)}")
    if args.command == "summary":
        rows = summarize(runs)
        (base / "summary.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
        for row in rows:
            print(f"{row['experiment']} ({row['split']}): {row['ok']} of {row['attempts']} attempts succeeded")
            for key, m in row["metrics"].items():
                spread = f" ± {m['sd']:.4f} SD" if m["sd"] is not None else ""
                print(f"  {key}: {m['mean']:.4f}{spread} (n={m['n']})")
        return
    try:
        a, unit_a = units(runs, args.a, args.split, args.metric)
        b, unit_b = units(runs, args.b, args.split, args.metric)
        if unit_a != unit_b:
            raise ValueError("One experiment has per-item values and the other does not")
        result = dict(a=args.a, b=args.b, metric=args.metric, split=args.split, unit=unit_a, **compare(a, b))
    except ValueError as error:
        parser.error(str(error))
    target = base / f"compare-{args.a}-{args.b}-{args.metric}-{args.split}.json"
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    low, high = result["ci95"]
    print(f"{args.b} - {args.a}, {args.metric}, {args.split}: {result['mean_difference']:+.4f} "
          f"(95% CI {low:+.4f} to {high:+.4f}), p = {result['p_value']:.4f}, "
          f"{result['pairs']} paired {unit_a}s, {result['improved']} better and {result['worse']} worse")
    if result["pairs"] < 10:
        print("Few pairs: treat the interval and p-value as rough.")
    if unit_a == "seed":
        print("Pairs are seeds, so this shows variation from randomness, not across data items.")


if __name__ == "__main__":
    main()
