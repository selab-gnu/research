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
    "rq": ["research/plan.md"],
    "method": ["research/method.md", "datasets/catalog.md", "experiments/protocol.md"],
    "conclusion": ["results/analysis.md"],
}
HEADER = ("# Approvals\n\n"
          "Written only by `python tools/approve.py <gate>` in a person's own terminal.\n"
          "An approval goes stale when an approved file changes.\n\n"
          "| Date (UTC) | Gate | Approver | Files | Note |\n|---|---|---|---|---|\n")


def files_for(gate):
    """rq, method, conclusion, experiment:<ID> or data:<path>."""
    if gate in GATES:
        return GATES[gate]
    kind, _, name = gate.partition(":")
    if kind == "experiment" and re.fullmatch(r"[A-Za-z0-9_-]+", name):
        return [f"experiments/{name}.json"]
    if kind == "data" and name:
        return [name]
    raise ValueError("Gate must be rq, method, conclusion, experiment:<ID> or data:<path>")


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gate", help="status, rq, method, conclusion, experiment:<ID>, data:<path>")
    parser.add_argument("--by", help="approver name")
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    if args.gate == "status":
        gates = list(GATES) + [g for g in read_log() if g not in GATES]
        for gate in gates:
            print(f"{gate}: {state(gate)}")
        return
    try:
        files = snapshot(args.gate)
    except ValueError as error:
        parser.error(str(error))
    if not sys.stdin.isatty():
        parser.error("Approval must be typed by a person in a terminal. "
                     "An agent should ask the researcher to run this command.")
    print("You are approving:", *(f"  {k}" for k in files), sep="\n")
    by = args.by or input("Approver name: ")
    if input("Have you read these files? Type yes to approve: ").strip() != "yes":
        print("Not approved.")
        return
    record(args.gate, by, args.note)
    print(f"Recorded {args.gate} in {LOG}")


if __name__ == "__main__":
    main()
