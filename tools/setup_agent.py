"""Install the Claude Code setup: copy .agents/skills and .agents/claude into .claude."""
import argparse
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
SKIP = {".DS_Store", "__pycache__"}


def wanted(base=root):
    """Installed path inside .claude and its source file."""
    files = {}
    for folder, prefix in ((base / ".agents/skills", "skills/"), (base / ".agents/claude", "")):
        for path in sorted(folder.rglob("*")):
            if path.is_file() and not SKIP & set(path.parts):
                files[prefix + path.relative_to(folder).as_posix()] = path
    return files


def differences(base=root):
    target = base / ".claude"
    return [name for name, source in wanted(base).items()
            if not (target / name).is_file() or (target / name).read_bytes() != source.read_bytes()]


def install(base=root, replace_settings=False):
    """Copy everything. A settings.json that someone changed is kept unless asked otherwise."""
    kept = []
    for name in differences(base):
        target = base / ".claude" / name
        if name == "settings.json" and target.is_file() and not replace_settings:
            kept.append(name)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(wanted(base)[name], target)
    return kept


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report files that differ, change nothing")
    parser.add_argument("--replace-settings", action="store_true", help="overwrite an existing .claude/settings.json")
    args = parser.parse_args()
    if args.check:
        changed = differences()
        print("\n".join(["Run python tools/setup_agent.py. Missing or different:"] + changed) if changed
              else "Claude Code setup is up to date.")
        raise SystemExit(bool(changed))
    if install(replace_settings=args.replace_settings):
        print("Kept your .claude/settings.json. Compare it with .agents/claude/settings.json: "
              "without its hooks the research safeguards do not run.")
        raise SystemExit(1)
    print("Claude Code setup is ready. Start claude in this folder, accept the trust prompt, "
          "then type /research-status.")
