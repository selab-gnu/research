"""Record and check human approvals. Recording needs a person at a terminal."""
import argparse
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = "logs/approvals.md"
PENDING = "Pending researcher input"
GATES = {
    "literature": ["literature/related-work.md", "research/gap.md"],
    "rq": ["research/plan.md"],
    "method": ["research/method.md", "datasets/catalog.md", "experiments/protocol.md"],
    "validation-results": ["reports/stage4.md"],
    "conclusion": ["results/analysis.md"],
}
STAGES = {"stage1": ["literature"], "stage2": ["rq"], "stage3": ["method"],
          "stage4": ["validation-results"], "stage5": ["conclusion"]}
HEADER = ("# Approvals\n\n"
          "Written only by `python tools/approve.py <stage or gate>` in a person's own terminal.\n"
          "An approval goes stale when an approved file changes.\n\n"
          "| Date (UTC) | Gate | Approver | Files | Note |\n|---|---|---|---|---|\n")


def expand(name, root=ROOT):
    """Gates covered by one end-of-stage decision. Stage 3 also covers every experiment config."""
    if name not in STAGES:
        return [name]
    gates = list(STAGES[name])
    if name == "stage3":
        gates += experiments(root)
    return gates


def experiments(root=ROOT):
    return ["experiment:" + p.stem for p in sorted((root / "experiments").glob("*.json"))]


def stage_state(name, root=ROOT):
    """approved, stale or missing for everything a stage decision covers."""
    states = {state(gate, root) for gate in expand(name, root)}
    if name == "stage3" and not experiments(root):
        states.add("missing")
    return next(s for s in ("stale", "missing", "approved") if s in states)


def files_for(gate):
    """literature, rq, method, validation-results, conclusion, experiment:<ID> or data:<path>."""
    if gate in GATES:
        return GATES[gate]
    kind, _, name = gate.partition(":")
    if kind == "experiment" and re.fullmatch(r"[A-Za-z0-9_-]+", name):
        return [f"experiments/{name}.json"]
    if kind == "data" and name:
        return [name]
    raise ValueError("Use stage1 to stage5, a single gate (" + ", ".join(GATES)
                     + ", experiment:<ID>) or data:<path>")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def snapshot(gate, root=ROOT):
    result = {}
    for name in files_for(gate):
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            raise ValueError(f"Missing file: {name}")
        if path.suffix == ".md" and PENDING in path.read_text(encoding="utf-8"):
            raise ValueError(f"Not filled in yet: {name}")
        result[name] = digest(path)
    return result


def read_log(root=ROOT):
    """Latest approval for each gate."""
    log = root / LOG
    latest = {}
    for line in log.read_text(encoding="utf-8").splitlines() if log.is_file() else []:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.match(r"\d{4}-\d\d-\d\d", cells[0]):
            files = dict(re.findall(r"`([^`]+)@([0-9a-f]{16})`", cells[3]))
            latest[cells[1]] = dict(date=cells[0], approver=cells[2], files=files, note=cells[4])
    return latest


def state(gate, root=ROOT):
    """approved, stale or missing."""
    entry = read_log(root).get(gate)
    if not entry:
        return "missing"
    try:
        return "approved" if snapshot(gate, root) == entry["files"] else "stale"
    except ValueError:
        return "stale"


def record(gate, approver, note="", root=ROOT, now=None):
    clean = lambda s: " ".join(s.replace("|", "/").split())
    approver = clean(approver)
    if not approver:
        raise ValueError("Approver name is required")
    files = " ".join(f"`{k}@{v}`" for k, v in snapshot(gate, root).items())
    date = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d %H:%M")
    log = root / LOG
    log.parent.mkdir(exist_ok=True)
    text = log.read_text(encoding="utf-8") if log.is_file() else ""
    if "| Date (UTC) |" not in text:
        kept = text.replace("# Approvals", "").replace(PENDING + ".", "").strip()
        text = (kept + "\n\n" if kept else "") + HEADER
    log.write_text(text.rstrip("\n") + f"\n| {date} | {gate} | {approver} | {files} | {clean(note)} |\n",
                   encoding="utf-8")


def new_references():
    try:
        from .literature import new_candidates
    except ImportError:
        from literature import new_candidates
    return new_candidates()


def accept_references():
    try:
        from .literature import accept
    except ImportError:
        from literature import accept
    accept()


def offer_weekly():
    """Once, after stage 1: a person decides about the Monday search."""
    try:
        from . import weekly
    except ImportError:
        import weekly
    if "on" in weekly.read_state():
        return
    print("\nA weekly search can look for a few new papers close to your list, every Monday at 9:00\n"
          "or when this computer is next on. You choose which ones to read.")
    answer = input("Turn it on? yes or no: ").strip().lower()
    if answer not in {"yes", "no"}:
        print("Not changed. Turn it on later with: python tools/weekly.py on")
        return
    try:
        weekly.turn(answer == "yes")
        print("On. Stop it with: python tools/weekly.py off" if answer == "yes"
              else "Off. Turn it on later with: python tools/weekly.py on")
    except Exception as error:
        print(f"The timer could not be set: {error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gate", help="status, stage1 to stage5, or one gate such as rq, experiment:<ID>, data:<path>")
    parser.add_argument("--by", help="approver name")
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    if args.gate == "status":
        for stage in STAGES:
            print(f"{stage}: {stage_state(stage)}")
            for gate in expand(stage):
                print(f"  {gate}: {state(gate)}")
        for gate in read_log():
            if gate.startswith("data:"):
                print(f"{gate}: {state(gate)}")
        return
    if args.gate == "stage6":
        parser.error("Stage 6 needs no approval here. The authors decide about submission.")
    try:
        gates = expand(args.gate)
        if args.gate == "stage3" and not experiments():
            raise ValueError("No experiments/<ID>.json yet")
        files = [f for gate in gates for f in snapshot(gate)]
        references = new_references() if "literature" in gates else []
    except ValueError as error:
        parser.error(str(error))
    if not sys.stdin.isatty():
        parser.error("Approval must be typed by a person in a terminal. "
                     "An agent should ask the researcher to run this command.")
    if re.fullmatch("stage[1-5]", args.gate) and (ROOT / f"reports/{args.gate}.md").is_file():
        print(f"Report to read first: reports/{args.gate}.md")
    print("You are approving:", *(f"  {k}" for k in files), sep="\n")
    if references:
        print(f"and adding {len(references)} references to literature/references.bib:",
              *(f"  {title} ({doi})" for title, doi in references), sep="\n")
    by = args.by or input("Approver name: ")
    if input("Have you read these files? Type yes to approve: ").strip() != "yes":
        print("Not approved.")
        return
    if not by.strip():
        parser.error("Approver name is required")
    for gate in gates:
        record(gate, by, args.note)
    if references:
        accept_references()
    print(f"Recorded {', '.join(gates)} in {LOG}")
    if args.gate == "stage1":
        offer_weekly()


if __name__ == "__main__":
    main()
