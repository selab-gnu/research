"""Bring this project's tools, skills and guides up to date with the lab template.

A file is replaced only when it is identical to some earlier version in the template, which means
nobody edited it here. Edited files and research content stay as they are."""
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = "https://github.com/selab-gnu/research.git"
SHARED = ("LICENSE", ".agents/", "tools/", "tests/", "examples/traceability/", ".github/")  # new files are added only here
GUIDES = {"AGENTS.md", "CLAUDE.md", "Design.md", "README.md", "README.en.md", "ETHICS.md", "ETHICS.en.md",
          "CHANGELOG.md", "pyproject.toml", ".gitignore"}
NEVER = ("logs/", "reports/", "Claude outputs/", ".DS_Store")


def git(folder, *args, text=True):
    done = subprocess.run(["git", *args], cwd=folder, capture_output=True, text=text,
                          env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if done.returncode:
        message = done.stderr if text else done.stderr.decode(errors="replace")
        raise OSError(message.strip().splitlines()[-1] if message.strip() else "git failed")
    return done.stdout


def blob(data):
    """Git's own ID for a file, so local files can be compared with the template's history."""
    data = data.replace(b"\r\n", b"\n") if b"\0" not in data[:8000] else data
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def current(template):
    files = {}
    for entry in git(template, "ls-tree", "-r", "-z", "HEAD").split("\0"):
        info, _, name = entry.partition("\t")
        if name and info.startswith("100"):
            files[name] = info.split()[2]
    return files


def history(template):
    """Every version each path ever had in the template."""
    versions = {}
    parts = git(template, "log", "--format=", "--raw", "--no-abbrev", "--no-renames", "-z", "HEAD").split("\0")
    for info, name in zip(parts[::2], parts[1::2]):
        versions.setdefault(name, set()).update(info.split()[2:4])
    return versions


def plan(template, root=ROOT):
    """Return (replace, add, remove, kept)."""
    now, before = current(template), history(template)
    replace, add, remove, kept = [], [], [], []
    for name in sorted(set(now) | set(before)):
        if name.startswith(NEVER) or name.endswith(".DS_Store"):
            continue
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            continue
        shared = name.startswith(SHARED)
        if not path.is_file():
            if shared and name in now:
                add.append(name)
            continue
        here = blob(path.read_bytes())
        if here == now.get(name):
            continue
        untouched = here in before.get(name, ())
        if name in now and untouched:
            replace.append(name)
        elif name not in now and untouched and shared:
            remove.append(name)
        elif name in now and (shared or name in GUIDES):
            kept.append(name)
    return replace, add, remove, kept


def news(template, root=ROOT):
    """Sections of the template's CHANGELOG.md that this project does not have yet."""
    local = root / "CHANGELOG.md"
    have = local.read_text(encoding="utf-8") if local.is_file() else ""
    sections = git(template, "show", "HEAD:CHANGELOG.md").split("\n## ")[1:] if "CHANGELOG.md" in current(template) else []
    return ["## " + s.strip() for s in sections if s.splitlines()[0] not in have]


def apply(template, replace, add, remove, root=ROOT):
    for name in replace + add:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(git(template, "show", f"HEAD:{name}", text=False))
    for name in remove:
        (root / name).unlink()


def uncommitted(names, root=ROOT):
    """Files of the update with changes Git has not saved, so that every update can be undone."""
    lines = git(root, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all").split("\0")
    return sorted({line[3:] for line in lines if line} & set(names))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="show what would change, change nothing")
    args = parser.parse_args()
    try:
        origin = git(ROOT, "remote", "get-url", "origin").strip()
    except OSError:
        origin = ""
    if origin.removesuffix(".git").lower().endswith("selab-gnu/research"):
        parser.error("This is the lab template itself. Use git pull here.")
    with tempfile.TemporaryDirectory() as folder:
        template = Path(folder) / "template"
        try:
            git(folder, "clone", "--quiet", "--bare", "--single-branch", TEMPLATE, str(template))
            replace, add, remove, kept = plan(template)
            for section in news(template):
                print(section + "\n")
            for title, names in (("Update", replace), ("Add", add), ("Remove", remove),
                                 ("Keep your edited version", kept)):
                if names:
                    print(f"{title}:", *(f"  {n}" for n in names), sep="\n")
            changed = replace + add + remove
            if kept:
                print("See the new version of a kept file at https://github.com/selab-gnu/research")
            if not changed:
                print("Up to date.")
                return
            if args.check:
                print("Nothing was changed. To update: python tools/update.py")
                return
            if not sys.stdin.isatty():
                parser.error("The update changes the safeguards too, so a person runs it in their own terminal.")
            dirty = uncommitted(changed)
            if dirty:
                parser.error("Commit these files first, so the update can be undone: " + ", ".join(dirty))
            if input("Update these files? Type yes: ").strip() != "yes":
                print("Nothing was changed.")
                return
            settings, source = ROOT / ".claude/settings.json", ROOT / ".agents/claude/settings.json"
            same = settings.is_file() and source.is_file() and settings.read_bytes() == source.read_bytes()
            apply(template, replace, add, remove)
        except OSError as error:
            parser.error(str(error))
    subprocess.run([sys.executable, str(ROOT / "tools/setup_agent.py"), *(["--replace-settings"] if same else [])])
    if "pyproject.toml" in changed:
        print("Packages may have changed. Run: python -m pip install -e .")
    print("Updated. Check with: python -m unittest discover -s tests\n"
          "Then commit. To undo before committing: git restore . (this also drops your other unsaved changes)")


if __name__ == "__main__":
    main()
