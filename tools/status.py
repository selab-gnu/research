"""Show where the project stands in the six research stages."""
import argparse
import json
from pathlib import Path

if __package__:
    from . import weekly
    from .approve import PENDING, ROOT, STAGES, read_log, stage_state, state
else:
    import weekly
    from approve import PENDING, ROOT, STAGES, read_log, stage_state, state


def filled(root, name):
    path = root / name
    return path.is_file() and PENDING not in path.read_text(encoding="utf-8")


def collect(root=ROOT):
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in (root / "results/runs").glob("*/*/meta.json")]
    decided = lambda n: (f"Your decision: approve stage{n}", stage_state(f"stage{n}", root) == "approved")
    report = lambda n: (f"reports/stage{n}.md", filled(root, f"reports/stage{n}.md"))
    paper = root / "paper/manuscript.tex"
    drafted = paper.is_file() and PENDING not in paper.read_text(encoding="utf-8")
    ok = sum(r["status"] == "ok" for r in runs)
    stages = [
        ("Literature review", "/stage1-literature", [
            ("literature/related-work.md", filled(root, "literature/related-work.md")),
            ("research/gap.md", filled(root, "research/gap.md")),
            report(1), decided(1)]),
        ("Research question", "/stage2-question", [
            ("research/plan.md", filled(root, "research/plan.md")),
            report(2), decided(2)]),
        ("Method design", "/stage3-method", [
            ("research/method.md", filled(root, "research/method.md")),
            ("datasets/catalog.md", filled(root, "datasets/catalog.md")),
            ("experiments/protocol.md", filled(root, "experiments/protocol.md")),
            report(3), decided(3)]),
        ("Experiment", "/stage4-experiment", [
            (f"Successful runs ({ok} of {len(runs)} attempts)", ok > 0),
            report(4), decided(4)]),
        ("Analysis", "/stage5-analysis", [
            ("results/analysis.md", filled(root, "results/analysis.md")),
            ("research/validation.md", filled(root, "research/validation.md")),
            report(5), decided(5)]),
        ("Paper writing", "/stage6-writing", [
            ("paper/manuscript.tex", drafted),
            ("paper/review.md", filled(root, "paper/review.md")), report(6)]),
    ]
    stale = [s for s in STAGES if stage_state(s, root) == "stale"]
    stale += [g for g in read_log(root) if g.startswith("data:") and state(g, root) == "stale"]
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
            if [label for label, ok in checks if not ok] == [f"Your decision: approve stage{number}"]:
                following = (f"read reports/stage{number}.md, then choose one\n"
                             f"   go on:   python tools/approve.py stage{number}   (in your own terminal)\n"
                             f"   redo:    {command} redo: <what to change>\n"
                             f"   go back: an earlier stage command with the reason")
    for gate in stale:
        lines.append(f"Approved files changed after approval, approve again: {gate}")
    lines.append(f"Next: {following}" if following else "All stages have their artifacts. Finish with human review.")
    if weekly.reminder(root):
        lines.append(weekly.reminder(root))
    return "\n".join(lines)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(report())
