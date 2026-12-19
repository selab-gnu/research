"""Run one approved experiment for every seed and keep every attempt, including failures."""
import argparse
import hashlib
import json
import os
import platform
import re
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

if __package__:
    from .approve import ROOT, state
else:
    from approve import ROOT, state

FIELDS = {"id", "rq", "split", "command", "seeds", "timeout_hours"}


def load(path, root=ROOT):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    missing = FIELDS - config.keys()
    if missing:
        raise ValueError("Missing fields: " + ", ".join(sorted(missing)))
    if not re.fullmatch(r"[A-Za-z0-9_-]+", config["id"]):
        raise ValueError("id may use letters, digits, - and _ only")
    if config["split"] not in {"validation", "test"}:
        raise ValueError("split must be validation or test")
    command = config["command"]
    if not isinstance(command, list) or not command or not all(isinstance(c, str) for c in command):
        raise ValueError("command must be a list of strings")
    if not any("{out}" in c for c in command):
        raise ValueError("command must use {out}, the folder where metrics.json is written")
    if not config["seeds"] or not all(isinstance(s, int) for s in config["seeds"]):
        raise ValueError("seeds must be a list of integers")
    most = config.get("max_runs")
    if most is not None and (not isinstance(most, int) or most < len(config["seeds"])):
        raise ValueError("max_runs must be a whole number, at least the number of seeds")
    limit = max_hours(root)
    if not 0 < config["timeout_hours"] <= limit:
        raise ValueError(f"timeout_hours must be above 0 and at most {limit} (research.yaml)")
    return config


def max_hours(root=ROOT):
    path = root / "research.yaml"
    found = re.search(r"^\s*max_experiment_hours:\s*([\d.]+)", path.read_text(encoding="utf-8"), re.M) \
        if path.is_file() else None
    return float(found[1]) if found else 4.0


def blockers(config, path, root=ROOT):
    """Reasons this experiment must not run yet."""
    expected = (root / "experiments" / (config["id"] + ".json")).resolve()
    if Path(path).resolve() != expected:
        return [f"Save the config as experiments/{config['id']}.json"]
    gates = ["rq", "method", "experiment:" + config["id"]]
    if config["split"] == "test":
        gates.append("validation-results")  # a person has seen stage 4 before the test set is used
    reasons = [f"{gate} approval is {state(gate, root)}"
               for gate in gates
               if state(gate, root) != "approved"]
    used = len(list((root / "results/runs" / config["id"]).glob("*/meta.json")))
    if config.get("max_runs") and used + len(config["seeds"]) > config["max_runs"]:
        reasons.append(f"max_runs is {config['max_runs']} and {used} runs were already used")
    return reasons


def test_runs(folder):
    return [m for m in folder.glob("*/meta.json")
            if json.loads(m.read_text(encoding="utf-8")).get("split") == "test"]


def git(root, *args):
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def file_hashes(names, root):
    result = {}
    for name in names:
        path = root / name
        if not path.is_file():
            raise ValueError(f"Missing input file: {name}")
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def run_seed(config, seed, folder, budget, root=ROOT, note=""):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    out = folder / f"{stamp}-{config['split']}-seed{seed}"
    number = 2
    while out.exists():
        out = folder / f"{stamp}-{config['split']}-seed{seed}-{number}"
        number += 1
    out.mkdir(parents=True)
    command = [c.replace("{out}", str(out)).replace("{seed}", str(seed)) for c in config["command"]]
    if command[0] in {"python", "python3"}:
        command[0] = sys.executable
    meta = dict(experiment=config["id"], rq=config["rq"], split=config["split"], seed=seed,
                command=command, started=stamp, note=note, config=config,
                inputs=file_hashes(config.get("inputs", []), root),
                git_commit=git(root, "rev-parse", "HEAD"),
                git_dirty=bool(git(root, "status", "--porcelain")),
                python=platform.python_version(), platform=platform.platform())
    start = time.monotonic()
    status = "failed"
    with open(out / "stdout.txt", "w") as stdout, open(out / "stderr.txt", "w") as stderr:
        try:
            process = subprocess.Popen(command, cwd=root, stdout=stdout, stderr=stderr,
                                       start_new_session=os.name == "posix")
            try:
                meta["exit_code"] = process.wait(timeout=max(budget, 0.01))
                if meta["exit_code"] == 0:
                    status = "ok" if valid_metrics(out / "metrics.json") else "no-metrics"
            except BaseException as error:
                if os.name == "posix":
                    os.killpg(process.pid, signal.SIGKILL)
                else:
                    process.kill()
                process.wait()
                status = "timeout" if isinstance(error, subprocess.TimeoutExpired) else "interrupted"
        except OSError as error:
            stderr.write(str(error))
        finally:
            meta.update(status=status, seconds=round(time.monotonic() - start, 2))
            (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return out, meta


def valid_metrics(path):
    try:
        metrics = json.loads(path.read_text(encoding="utf-8"))["metrics"]
        return bool(metrics) and all(isinstance(v, (int, float)) for v in metrics.values())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def log_run(path, out, meta, root):
    if not path.is_file() or "| Started (UTC) |" not in path.read_text(encoding="utf-8"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Run log\n\nEvery attempt, written by tools/run_experiment.py. Do not remove rows.\n\n"
                        "| Started (UTC) | Experiment | Split | Seed | Status | Seconds | Folder | Note |\n"
                        "|---|---|---|---|---|---|---|---|\n", encoding="utf-8")
    note = " ".join(meta["note"].replace("|", "/").split())
    with path.open("a", encoding="utf-8") as file:
        file.write(f"| {meta['started']} | {meta['experiment']} | {meta['split']} | {meta['seed']} | "
                   f"{meta['status']} | {meta['seconds']} | `{out.relative_to(root)}` | {note} |\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="experiments/<ID>.json")
    parser.add_argument("--check", action="store_true", help="show the plan and blockers without running")
    parser.add_argument("--demo", action="store_true",
                        help="practice run for configs in examples/ only; results go to results/demo")
    parser.add_argument("--rerun-test", metavar="REASON", help="repeat a test-set run and record why")
    args = parser.parse_args()
    try:
        config = load(args.config)
        file_hashes(config.get("inputs", []), ROOT)
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    if args.demo:
        if not args.config.resolve().is_relative_to(ROOT / "examples") or config.get("synthetic") is not True:
            parser.error("--demo works only for synthetic configs in examples/")
        base, reasons = ROOT / "results/demo", []
    else:
        base, reasons = ROOT / "results", blockers(config, args.config)
    folder = base / "runs" / config["id"]
    if config["split"] == "test" and test_runs(folder) and not args.rerun_test:
        reasons.append("the test set was already used for this experiment; "
                       "a repeat needs --rerun-test with a reason to report in the paper")
    print(f"{config['id']}: {config['split']} split, {len(config['seeds'])} seeds, "
          f"at most {config['timeout_hours']} h in total")
    if reasons:
        print("Cannot run yet:", *("  - " + r for r in reasons), sep="\n")
        raise SystemExit(1)
    if args.check:
        print("Ready to run.")
        return
    deadline = time.monotonic() + config["timeout_hours"] * 3600
    failed = False
    for seed in config["seeds"]:
        out, meta = run_seed(config, seed, folder, deadline - time.monotonic(), note=args.rerun_test or "")
        log_run(base / "run-log.md", out, meta, ROOT)
        failed |= meta["status"] != "ok"
        print(f"seed {seed}: {meta['status']} ({meta['seconds']} s) {out.relative_to(ROOT)}")
        if meta["status"] == "interrupted":
            raise SystemExit(130)
        if time.monotonic() >= deadline:
            print("Time budget used up. Remaining seeds were not run.")
            failed = True
            break
    raise SystemExit(int(failed))


if __name__ == "__main__":
    main()
