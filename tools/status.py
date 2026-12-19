"""Show where the project stands in the six research stages."""
import argparse
import json
import re
from pathlib import Path

if __package__:
    from .approve import PENDING, ROOT, read_log, state
else:
    from approve import PENDING, ROOT, read_log, state


def filled(root, name):
    path = root / name
    return path.is_file() and PENDING not in path.read_text(encoding="utf-8")


def collect(root=ROOT):
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in (root / "results/runs").glob("*/*/meta.json")]
    bib = root / "literature/references.bib"
    has_refs = bib.is_file() and bool(re.search(r"(?m)^\s*@\w+\s*[{(]", bib.read_text(encoding="utf-8")))
    paper = root / "paper/manuscript.tex"
    drafted = paper.is_file() and PENDING not in paper.read_text(encoding="utf-8")
    ok = sum(r["status"] == "ok" for r in runs)
    stages = [
        ("Literature review", "/stage1-literature", [
            ("Verified references", has_refs),
            ("literature/related-work.md", filled(root, "literature/related-work.md")),
            ("research/gap.md", filled(root, "research/gap.md"))]),
        ("Research question", "/stage2-question", [
            ("research/plan.md", filled(root, "research/plan.md")),
            ("Approval: rq", state("rq", root) == "approved")]),
        ("Method design", "/stage3-method", [
            ("research/method.md", filled(root, "research/method.md")),
            ("datasets/catalog.md", filled(root, "datasets/catalog.md")),
            ("experiments/protocol.md", filled(root, "experiments/protocol.md")),
            ("Approval: method", state("method", root) == "approved")]),
        ("Experiment", "/stage4-experiment", [
            ("Approved experiment", any(g.startswith("experiment:") and state(g, root) == "approved"
                                        for g in read_log(root))),
            (f"Successful runs ({ok} of {len(runs)} attempts)", ok > 0)]),
        ("Analysis", "/stage5-analysis", [
            ("results/analysis.md", filled(root, "results/analysis.md")),
            ("research/validation.md", filled(root, "research/validation.md")),
            ("Approval: conclusion", state("conclusion", root) == "approved")]),
        ("Paper writing", "/stage6-writing", [
            ("paper/manuscript.tex", drafted),
            ("paper/review.md", filled(root, "paper/review.md"))]),
    ]
    stale = [g for g in read_log(root) if state(g, root) == "stale"]
    return stages, stale


def report(root=ROOT):
    stages, stale = collect(root)
    lines, following = ["Research status"], None
    for number, (name, command, checks) in enumerate(stages, 1):
        done = sum(ok for _, ok in checks)
        lines.append(f"{number}. {name}: {done}/{len(checks)}")
        lines += [f"   [{'x' if ok else ' '}] {label}" for label, ok in checks]
        if done < len(checks) and following is None:
            following = command
    for gate in stale:
        lines.append(f"Approved files changed after approval, approve again: {gate}")
    lines.append(f"Next: {following}" if following else "All stages have their artifacts. Finish with human review.")
    return "\n".join(lines)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(report())
