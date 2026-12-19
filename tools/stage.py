"""Check the result of one stage, or save it with its report so that versions can be compared."""
import argparse
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

if __package__:
    from . import check_paper
    from .approve import PENDING, ROOT
    from .evidence import validate
    from .run_experiment import load
else:
    import check_paper
    from approve import PENDING, ROOT
    from evidence import validate
    from run_experiment import load

FILES = {
    1: ["literature/related-work.md", "research/gap.md", "literature/candidates.bib", "literature/search-log.csv"],
    2: ["research/plan.md", "research/candidates.md"],
    3: ["research/method.md", "datasets/catalog.md", "experiments/protocol.md", "src/baselines/README.md"],
    4: ["results/dev-log.md", "results/run-log.md", "results/summary.json"],
    5: ["results/analysis.md", "research/validation.md", "research/evidence.json"],
    6: ["paper/manuscript.tex", "paper/review.md"],
}
OPTIONAL = {"literature/candidates.bib"}
REPORT = ["Result in brief", "Quality", "Choices made for you", "Weak points", "Check these yourself",
          "Your decision"]
KEY = re.compile(r"\bdoi[0-9a-f]{12}\b")


def text(root, name):
    path = root / name
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def rows(markdown, heading):
    """Body rows of the first table under a heading."""
    found = re.search(rf"(?ms)^## {re.escape(heading)}\b.*?$(.*?)(?=^## |\Z)", markdown)
    lines = [l for l in (found[1] if found else "").splitlines() if l.strip().startswith("|")]
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines[2:]]


def empty_sections(markdown):
    parts = re.split(r"(?m)^## (.+)$", markdown)[1:]
    return [parts[i].strip() for i in range(0, len(parts), 2) if not parts[i + 1].strip()]


def configs(root):
    good, errors = [], []
    for path in sorted((root / "experiments").glob("*.json")):
        try:
            good.append(load(path, root))
        except (ValueError, TypeError) as error:
            errors.append(f"{path.name}: {error}")
    return good, errors


def runs(root):
    result = []
    for path in sorted((root / "results/runs").glob("*/*/meta.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        if meta["status"] == "ok":
            meta["metrics"] = json.loads((path.parent / "metrics.json").read_text(encoding="utf-8"))["metrics"]
        result.append(meta)
    return result


def check(number, root=ROOT):
    """Return (errors, warnings). Errors must be fixed, warnings need a reason in the report."""
    errors, warnings = [], []
    for name in FILES[number]:
        if not text(root, name):
            if name not in OPTIONAL:
                errors.append(f"Missing: {name}")
        elif PENDING in text(root, name):
            errors.append(f"Not filled in: {name}")
        elif name.endswith(".md"):
            errors += [f"Empty section in {name}: {s}" for s in empty_sections(text(root, name))]
    bib = text(root, "literature/references.bib") + text(root, "literature/candidates.bib")
    keys = set(check_paper.entries(bib))

    if number in (1, 2):
        for name in FILES[number]:
            if name.endswith(".md"):
                errors += [f"Citation key without a checked record in {name}: {k}"
                           for k in sorted(set(KEY.findall(text(root, name))) - keys)]
    if number == 1:
        papers = rows(text(root, "literature/related-work.md"), "Papers")
        if len(papers) < 10:
            warnings.append(f"Only {len(papers)} papers are recorded")
        for row in papers:
            source = " ".join(row[-2:]).lower()
            if not re.search(r"\d", source) and not re.search("abstract|초록", source):
                errors.append(f"No page number and not marked abstract-only: {row[0]}")
        abstract = sum(bool(re.search("abstract|초록", r[-1].lower())) for r in papers)
        if papers and abstract > len(papers) / 2:
            warnings.append(f"{abstract} of {len(papers)} papers were read only as abstracts")
        if text(root, "literature/search-log.csv").count("\n") < 4:
            warnings.append("Fewer than 3 searches are logged")
        if not rows(text(root, "literature/related-work.md"), "Evidence by theme"):
            errors.append("The theme table in literature/related-work.md is empty")
    if number == 2:
        questions = rows(text(root, "research/plan.md"), "Questions and hypotheses")
        if not questions:
            errors.append("No question in research/plan.md")
        errors += [f"Incomplete row in research/plan.md: {r[0] or '?'}" for r in questions if not all(r)]
        if len(rows(text(root, "research/candidates.md"), "Candidates")) < 3:
            errors.append("Compare at least 3 candidate questions in research/candidates.md")
    if number in (3, 4):
        found, bad = configs(root)
        errors += bad
        validation = [c for c in found if c["split"] == "validation"]
        if len(validation) < 2:
            errors.append("At least a baseline and a proposed method need a validation config")
        if not any(c["split"] == "test" for c in found):
            warnings.append("No config for the final test run")
        warnings += [f"{c['id']}: no max_runs, so the number of tries has no limit"
                     for c in validation if not c.get("max_runs")]
        seeds = {tuple(sorted(c["seeds"])) for c in found if not c.get("development")}
        if len(seeds) > 1:
            warnings.append("Experiments use different seeds, so they cannot be paired by seed")
    if number == 4:
        done = runs(root)
        for c in validation:
            ok = {r["seed"] for r in done if (r["experiment"], r["status"], r["split"]) == (c["id"], "ok", "validation")}
            if set(c["seeds"]) - ok:
                errors.append(f"{c['id']}: no successful run for seeds {sorted(set(c['seeds']) - ok)}")
        latest = {}
        for r in done:
            if r["status"] == "ok" and r["split"] == "validation":
                latest.setdefault(r["experiment"], {})[r["seed"]] = r["metrics"]
        names = sorted(latest)
        warnings += [f"{a} and {b} have identical metrics. Check that they run different code."
                     for i, a in enumerate(names) for b in names[i + 1:] if latest[a] == latest[b]]
        warnings += [f"{n}: every seed gives the same metrics. Check that the seed is used, or say it is deterministic."
                     for n, values in latest.items()
                     if len(values) > 1 and len({json.dumps(v, sort_keys=True) for v in values.values()}) == 1]
        failed = sum(r["status"] != "ok" for r in done)
        if failed:
            warnings.append(f"{failed} of {len(done)} runs failed. Explain them in the report.")
        if any(r["split"] == "test" for r in done):
            warnings.append("The test set was already used")
    if number == 5:
        analysis = text(root, "results/analysis.md")
        if not rows(analysis, "Planned comparisons"):
            errors.append("No planned comparison in results/analysis.md")
        warnings += [f"Number in results/analysis.md not found in results/: {n}"
                     for n in check_paper.unmatched_numbers(analysis, check_paper.result_values(root))]
        errors += validate(json.loads(text(root, "research/evidence.json") or '{"nodes": []}')["nodes"], root)
    if number == 6:
        tex = text(root, "paper/manuscript.tex")
        nodes = json.loads(text(root, "research/evidence.json") or '{"nodes": []}')["nodes"]
        more, notes = check_paper.check(tex, text(root, "literature/references.bib"), nodes)
        errors += more
        warnings += notes
        warnings += [f"Number not found in results/: {n}" for n in check_paper.unmatched_numbers(
            check_paper.strip_comments(tex), check_paper.result_values(root))]
        errors += [f"Placeholder left in the paper: {p}" for p in ("[CITATION NEEDED]", "TODO") if p in tex]
    return errors, warnings


def save(number, root=ROOT, now=None):
    """Copy the stage files and report to reports/history. Returns the new folder."""
    name = f"reports/stage{number}.md"
    report = text(root, name)
    missing = [h for h in REPORT if not re.search(rf"(?m)^## {re.escape(h)}\s*$", report)]
    missing += [f"{h} (empty)" for h in empty_sections(report)]
    if missing:
        raise ValueError(f"{name} is missing: " + ", ".join(missing))
    base = root / f"reports/history/stage{number}"
    folder = base / (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%S")
    folder.mkdir(parents=True)
    for source in [name, *FILES[number], *(["experiments"] if number == 3 else [])]:
        path = root / source
        for item in (sorted(path.glob("*.json")) if path.is_dir() else [path] if path.is_file() else []):
            target = folder / item.relative_to(root)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(item, target)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "save"])
    parser.add_argument("stage", type=int, choices=range(1, 7))
    args = parser.parse_args()
    if args.action == "save":
        try:
            folder = save(args.stage)
        except (ValueError, FileExistsError) as error:
            parser.error(str(error))
        print(f"Saved version {len(list(folder.parent.iterdir()))} in {folder.relative_to(ROOT)}")
        return
    errors, warnings = check(args.stage)
    for line in errors:
        print("ERROR", line)
    for line in warnings:
        print("CHECK", line)
    print(f"Stage {args.stage}: {len(errors)} errors, {len(warnings)} items to explain. "
          "These checks find missing and inconsistent parts, not weak ideas.")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
