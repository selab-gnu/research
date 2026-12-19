"""Claude Code PreToolUse hook: keep approvals and raw records out of the agent's hands.

This reduces mistakes. It is not a security boundary: see Design.md, section 7.
"""
import json
import re
import shlex
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "research.yaml").is_file())
LOCKED = {
    "logs/approvals.md": "Approvals are recorded by a person with: python tools/approve.py <stage>",
    "datasets/raw": "Original data stays unchanged. Work on a copy in datasets/processed.",
    "literature/references.bib": "Keep new references with: python tools/literature.py candidate <doi>. A person accepts them.",
    "results/runs": "Run records are written only by tools/run_experiment.py.",
    "results/run-log.md": "The run log is written only by tools/run_experiment.py.",
}
REVIEW = {
    ".claude/settings.json": "This file controls the research safeguards.",
    ".claude/hooks": "This file controls the research safeguards.",
    ".agents/claude": "This file controls the research safeguards.",
    "tools/approve.py": "This file controls approvals.",
    "tools/run_experiment.py": "This file enforces approvals and run limits.",
}
DESTROY = {"rm", "rmdir", "mv", "unlink", "shred", "truncate", "tee", "touch", "chmod", "dd"}
COPY = {"cp", "rsync", "ln", "install"}
CODE_WRITES = re.compile(r"write_text|write_bytes|open\(|unlink\(|rmtree|rename\(|shutil")


def inside(path, places):
    for place, reason in places.items():
        if path == place or path.startswith(place + "/"):
            return reason
    return None


def relative(word, root):
    """Project-relative form of a path written in a command."""
    path = Path(word.split("=", 1)[-1].rstrip("*") or ".")
    path = (path if path.is_absolute() else root / path).resolve()
    return path.relative_to(root.resolve()).as_posix() if path.is_relative_to(root.resolve()) else None


def changed_paths(command, root):
    """Paths that a shell command would probably create, change or remove."""
    for part in re.split(r"\|\||&&|[;|\n]", command):
        part = re.sub(r"(?:\d|&)?>&?\s*(?:/dev/null|\d)", " ", part)
        for target in re.findall(r">>?\s*[\"']?([^\s\"'<>&]+)", part):
            yield relative(target, root), False
        try:
            words = shlex.split(re.sub(r">>?\s*\S+", " ", part))
        except ValueError:
            words = part.split()
        while words and (re.fullmatch(r"\w+=.*", words[0]) or words[0] in {"sudo", "env", "command", "xargs", "time"}):
            words = words[1:]
        if not words:
            continue
        program, rest = Path(words[0]).name, [w for w in words[1:] if not w.startswith("-") or "=" in w]
        options = [w for w in words[1:] if w.startswith("-")]
        if program in DESTROY:
            yield from ((relative(w, root), True) for w in rest)
        elif program in COPY and rest:
            yield relative(rest[-1], root), False
        elif program in {"sed", "perl"} and any(re.match(r"-\w*i|--in-place", o) for o in options):
            yield from ((relative(w, root), False) for w in rest)
        elif program == "git" and {"checkout", "restore", "clean", "reset", "stash", "rm", "mv"} & set(rest):
            yield from ((relative(w, root), True) for w in rest)
        elif program == "find" and {"-delete", "-exec"} & set(options):
            yield from ((relative(w, root), True) for w in rest)


def decide(tool, data, root=ROOT):
    """Return (decision, reason) or None for the normal permission flow."""
    if tool in {"Write", "Edit", "MultiEdit", "NotebookEdit"}:
        raw = data.get("file_path") or data.get("notebook_path") or ""
        path = Path(raw)
        path = (path if path.is_absolute() else root / path).resolve()
        if not path.is_relative_to(root.resolve()):
            return None
        name = path.relative_to(root.resolve()).as_posix()
        if inside(name, LOCKED):
            return "deny", inside(name, LOCKED)
        if inside(name, REVIEW):
            return "ask", inside(name, REVIEW)
        return None
    if tool != "Bash":
        return None
    command = data.get("command", "")
    if re.search(r"\bapprove\.py\b", command) and not re.fullmatch(
            r"\s*\S*python[\d.]*\s+(?:\./)?tools/approve\.py\s+(?:status|--help|-h)\s*", command) \
            and not re.match(r"\s*(?:cat|grep|head|less|git (?:diff|log|show))\b[^|;&>]*$", command):
        return "deny", LOCKED["logs/approvals.md"]
    if re.search(r"literature\.py\s+(?:add|accept)\b", command):
        return "deny", "A person accepts references. Keep them with: python tools/literature.py candidate <doi>"
    changed = list(changed_paths(command, root))
    for places, decision in ((LOCKED, "deny"), (REVIEW, "ask")):
        for place, reason in places.items():
            for name, removes in changed:
                if name and (inside(name, {place: reason}) or removes and (name == "." or place.startswith(name + "/"))):
                    return decision, reason
            if place in command and CODE_WRITES.search(command):
                return decision, reason
    if re.search(r"--rerun-test\b", command):
        return "ask", "Reusing the test set must be justified and reported in the paper."
    if re.search(r"\bgit\b[^;&|]*\b(?:push|commit)\b|\bgh\s+(?:pr|release|repo|gist)\s+create\b", command):
        return "ask", "Commits and publishing need the researcher's approval."
    if re.search(r"\b(?:pip3?|uv|conda|npm)\b[^;&|]*\b(?:install|add)\b|\b(?:npx|uvx)\s|\bgit\s+clone\b", command):
        return "ask", "Installing outside code needs review first."
    return None


def main():
    try:
        event = json.load(sys.stdin)
        result = decide(event.get("tool_name", ""), event.get("tool_input") or {})
    except Exception as error:
        print(f"Research guard could not read the request: {error}", file=sys.stderr)
        raise SystemExit(2)
    if result:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": result[0],
                                                 "permissionDecisionReason": result[1]}}))


if __name__ == "__main__":
    main()
