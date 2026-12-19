"""Every Monday, find a few new papers close to the ones already collected. The researcher picks which to read."""
import argparse
import hashlib
import json
import math
import os
import plistlib
import re
import shlex
import shutil
import subprocess
import sys
import urllib.parse
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

if __package__:
    from .search import ROOT, abstract, get, log_search
else:
    from search import ROOT, abstract, get, log_search

SHOWN = 5  # papers per week; change with weekly_papers in research.yaml
FIELDS = ("id,doi,display_name,publication_date,cited_by_count,referenced_works,best_oa_location,biblio,"
          "primary_location,abstract_inverted_index,type")
STOP = set("a an and are as at based be by for from has have in into is it its of on or our paper propose proposed show "
           "that the their these this to toward towards use used using via was we were which with approach study".split())


# ---- when to run ---------------------------------------------------------------------------------

def last_monday(now):
    """The latest Monday 9:00 that has passed."""
    point = (now - timedelta(days=now.weekday())).replace(hour=9, minute=0, second=0, microsecond=0)
    return point if point <= now else point - timedelta(days=7)


def folder(root=ROOT):
    return root / "literature/weekly"


def read_state(root=ROOT):
    path = folder(root) / "state.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def write_state(state, root=ROOT):
    folder(root).mkdir(parents=True, exist_ok=True)
    (folder(root) / "state.json").write_text(json.dumps(state, indent=1), encoding="utf-8")


def due(state, now=None):
    last = state.get("last")
    return not last or datetime.fromisoformat(last) < last_monday(now or datetime.now())


# ---- which papers are close ----------------------------------------------------------------------

def tokens(text):
    words = re.findall(r"[^\W\d_]{3,}", (text or "").lower())
    return [re.sub(r"(?<=\w{3})(?:ies|s)$", lambda m: "y" if m[0] == "ies" else "", w) for w in words if w not in STOP]


def vectors(texts):
    """TF-IDF vectors of unit length."""
    counts = [Counter(tokens(t)) for t in texts]
    seen = Counter(w for c in counts for w in c)
    result = []
    for c in counts:
        v = {w: (1 + math.log(n)) * math.log((1 + len(texts)) / (1 + seen[w]) + 1) for w, n in c.items()}
        size = math.sqrt(sum(x * x for x in v.values())) or 1
        result.append({w: x / size for w, x in v.items()})
    return result


def cosine(a, b):
    return sum(x * b.get(w, 0) for w, x in a.items())


def top(values, n=3):
    best = sorted(values, reverse=True)[:n]
    return sum(best) / len(best) if best else 0


def rank(mine, others, topic):
    """Score other works by text, citations and shared references. Off-topic works are left out.

    The limits follow from how close the collected papers are to each other. A work with a citation
    link to the list needs a looser match in wording. One without such a link must be as close as a
    typical paper of the list and share words with the topic."""
    text = lambda w: f"{w['title']} {w['title']} {w['abstract'] or ''}"
    vecs = vectors([text(w) for w in mine] + [topic] + [text(w) for w in others])
    seeds, theme, rest = vecs[:len(mine)], vecs[len(mine)], vecs[len(mine) + 1:]
    own = sorted(top([cosine(v, s) for j, s in enumerate(seeds) if j != i]) for i, v in enumerate(seeds))
    typical = own[len(own) // 2] if len(own) > 4 else 0
    ids, references = {w["id"] for w in mine}, {r for w in mine for r in w["references"]}
    cited_by_mine = Counter(r for w in mine for r in w["references"])
    result = []
    for work, v in zip(others, rest):
        near = [cosine(v, s) for s in seeds]
        close, on_topic = top(near), cosine(v, theme)
        cites = len(ids & set(work["references"]))
        shared = len(references & set(work["references"]))
        used = cited_by_mine[work["id"]]
        linked = cites or used >= 3 or shared >= 3
        if close < (.5 if linked else 1) * typical or not (linked or on_topic):
            continue
        score = (.5 * close + .15 * on_topic + .2 * min(max(cites, used), 3) / 3 + .1 * min(shared, 10) / 10
                 + (.05 if work["pdf"] else 0))
        result.append(dict(work, score=round(score, 3), cites=cites, shared=shared, used=used,
                           nearest=mine[near.index(max(near))]["title"]))
    return sorted(result, key=lambda w: -w["score"])


# ---- OpenAlex ------------------------------------------------------------------------------------

def works(condition, limit=50, **more):
    params = dict({"filter": condition, "per-page": limit, "select": FIELDS}, **more)
    if os.getenv("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    result = []
    for x in get("https://api.openalex.org/works?" + urllib.parse.urlencode(params))["results"]:
        page = x.get("biblio") or {}
        try:
            pages = int(page["last_page"]) - int(page["first_page"]) + 1
        except (KeyError, TypeError, ValueError):
            pages = 0
        result.append(dict(
            id=x["id"], doi=(x.get("doi") or "").replace("https://doi.org/", ""), title=x.get("display_name") or "",
            date=x.get("publication_date") or "", citations=x.get("cited_by_count") or 0,
            references=x.get("referenced_works") or [], pages=pages if 0 < pages < 200 else None,
            pdf=(x.get("best_oa_location") or {}).get("pdf_url"),
            venue=((x.get("primary_location") or {}).get("source") or {}).get("display_name"),
            abstract=abstract(x.get("abstract_inverted_index")), type=x.get("type")))
    return result


def in_parts(items, size):
    items = list(items)
    return [items[i:i + size] for i in range(0, len(items), size)]


def known_dois(root=ROOT):
    text = "".join(p.read_text(encoding="utf-8") for p in (root / "literature/references.bib",
                                                          root / "literature/candidates.bib") if p.is_file())
    return sorted({re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d.strip().lower())
                   for d in re.findall(r'\bdoi\s*=\s*[{"]([^}"]+)', text, re.I)})


def settings(root=ROOT):
    """Keywords, topic text and papers per week from research.yaml."""
    text = (root / "research.yaml").read_text(encoding="utf-8")
    one = lambda key: (re.search(rf"^\s*{key}:\s*(.+)$", text, re.M) or ["", ""])[1].strip().strip("\"'")
    keywords = [k.strip().strip("\"'") for k in one("keywords").strip("[]").split(",") if k.strip()]
    questions = re.findall(r"^\s*(?:- )?question:\s*(.+)$", text, re.M)
    number = int(one("weekly_papers") or SHOWN)
    return keywords, " ".join([one("title"), one("objective"), *keywords * 2, *questions]), max(1, min(number, 20))


def find(root, state, today):
    """Return (chosen papers, number examined, errors)."""
    keywords, topic, number = settings(root)
    dois = known_dois(root)
    if not dois:
        raise ValueError("No papers collected yet. Run /stage1-literature first.")
    mine = [w for part in in_parts(dois, 40) for w in works("doi:" + "|".join(part))]
    if not mine:
        raise ValueError("None of the collected papers was found in OpenAlex.")
    # New work is indexed late, so look back 90 days. The first time, look back one year.
    start = date.fromisoformat(state["last"][:10]) - timedelta(days=90) if state.get("searched") \
        else today - timedelta(days=365)
    period = f"from_publication_date:{start},to_publication_date:{today}"
    ids = [w["id"].rsplit("/", 1)[-1] for w in mine]
    calls = [(f"cites:{'|'.join(part)},{period}", {"sort": "publication_date:desc"}, 100) for part in in_parts(ids, 40)]
    calls += [(period, {"search": k}, 50) for k in keywords[:6]]
    often = [r for r, n in Counter(r for w in mine for r in set(w["references"])).most_common(50) if n >= 3]
    if often:
        calls.append(("openalex:" + "|".join(r.rsplit("/", 1)[-1] for r in often), {}, 50))
    others, errors = {}, []
    for condition, more, limit in calls:
        try:
            others.update((w["id"], w) for w in works(condition, limit, **more))
        except Exception as error:
            errors.append(type(error).__name__)
    if len(errors) == len(calls):
        raise OSError("OpenAlex could not be reached")
    skip = {w["id"] for w in mine} | set(state.get("shown", []))
    titles = {" ".join(tokens(w["title"])) for w in mine}
    pool = {}
    for w in others.values():
        name = " ".join(tokens(w["title"]))
        if w["id"] not in skip and w["doi"] not in dois and name and name not in titles \
                and w["type"] not in {"paratext", "erratum", "retraction", "peer-review", "editorial"}:
            pool.setdefault(name, w)
    ranked = rank(mine, list(pool.values()), topic)
    new = [w for w in ranked if w["date"] >= str(start)]
    old = [w for w in ranked if w["date"] < str(start)][:1]  # at most one earlier paper the list seems to miss
    chosen = (new[:number - len(old)] + old) if number > 1 else (new or old)[:1]
    return chosen, len(pool), errors


# ---- the weekly list -----------------------------------------------------------------------------

def reason(w, start_hint=""):
    parts = []
    if w["cites"]:
        parts.append(f"cites {w['cites']} of your papers")
    if w["used"] >= 3:
        parts.append(f"cited by {w['used']} of your papers but not in your list")
    if w["shared"] >= 3:
        parts.append(f"shares {w['shared']} references with them")
    parts.append(f"closest to \"{w['nearest']}\"")
    return "; ".join(parts)


def markdown(papers, examined, errors, day):
    lines = [f"# Papers to choose from, week of {day}", "",
             "Pick what you can read this week. One or two is fine, and so is none.", ""]
    for i, w in enumerate(papers, 1):
        size = f"{w['pages']} pages" if w["pages"] else "length unknown"
        access = f"[free PDF]({w['pdf']})" if w["pdf"] else "no free PDF found"
        link = f"https://doi.org/{w['doi']}" if w["doi"] else w["id"]
        lines += [f"## {i}. {w['title']}", "", f"- {w['date'][:4]}, {w['venue'] or 'venue unknown'}, {size}, {access}",
                  f"- Why: {reason(w)}", f"- {link}", ""]
    if papers:
        lines += ["To read and add your choice, type in Claude Code: `/stage1-literature update 1 3`", ""]
    else:
        lines += ["Nothing new was close enough this week.", ""]
    lines.append(f"{examined} works were compared with your list by wording, citations and shared references. "
                 "A computer chose these, so a good paper can be missing.")
    if errors:
        lines.append(f"{len(errors)} of the searches failed, so this list may be incomplete.")
    return "\n".join(lines) + "\n"


def run(root=ROOT, now=None):
    now = now or datetime.now()
    state = read_state(root)
    papers, examined, errors = find(root, state, now.date())
    target = folder(root)
    target.mkdir(parents=True, exist_ok=True)
    name = now.strftime("%Y-%m-%d")
    (target / f"{name}.md").write_text(markdown(papers, examined, errors, name), encoding="utf-8")
    (target / f"{name}.json").write_text(json.dumps(papers, indent=1, ensure_ascii=False), encoding="utf-8")
    state.update(last=now.isoformat(timespec="seconds"), searched=True, latest=name, waiting=bool(papers),
                 shown=state.get("shown", []) + [w["id"] for w in papers])
    write_state(state, root)
    log_search({"query": "weekly: close to the collected papers", "candidates": papers, "errors": errors},
               len(papers), root / "literature/search-log.csv")
    return target / f"{name}.md", papers


def reminder(root=ROOT):
    """One line for the status report, or None."""
    state = read_state(root)
    if state.get("waiting"):
        return (f"New papers to choose from: literature/weekly/{state['latest']}.md "
                "(then /stage1-literature update <numbers>)")
    if state.get("on") and due(state):
        return "The weekly paper search is due. It runs by itself, or use: python tools/weekly.py run"
    return None


# ---- the timer on this computer ------------------------------------------------------------------

def label(root=ROOT):
    return "sealab.weekly-papers." + hashlib.sha256(str(root.resolve()).encode()).hexdigest()[:8]


def command(root=ROOT):
    return [sys.executable, str(root / "tools/weekly.py"), "run", "--if-due"]


def plist(root=ROOT):
    """Checks every full hour and at login. Monday 9:00 is the first check that finds work to do."""
    log = str(folder(root) / "weekly.log")
    return plistlib.dumps(dict(Label=label(root), ProgramArguments=command(root), WorkingDirectory=str(root),
                               StartCalendarInterval={"Minute": 0}, RunAtLoad=True, ProcessType="Background",
                               StandardOutPath=log, StandardErrorPath=log))


def cron_lines(old, root=ROOT, on=True):
    kept = [line for line in old.splitlines() if label(root) not in line]
    if on:
        words = " ".join(shlex.quote(c) for c in command(root)).replace("%", r"\%")
        log = shlex.quote(str(folder(root) / "weekly.log")).replace("%", r"\%")
        kept.append(f"0 * * * * {words} >> {log} 2>&1 # {label(root)}")
    return "\n".join(kept) + "\n" if kept else ""


def timer(on, root=ROOT):
    """Turn the timer of this project on or off for the current user."""
    folder(root).mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        path = Path.home() / "Library/LaunchAgents" / (label(root) + ".plist")
        domain = f"gui/{os.getuid()}"
        subprocess.run(["launchctl", "bootout", f"{domain}/{label(root)}"], capture_output=True)
        if on:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(plist(root))
            subprocess.run(["launchctl", "bootstrap", domain, str(path)], check=True)
        elif path.is_file():
            path.unlink()
    elif shutil.which("crontab"):
        old = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        subprocess.run(["crontab", "-"], input=cron_lines(old, root, on), text=True, check=True)
    elif on:
        raise OSError("No timer found on this computer. /research-status will remind you every week instead.")


def turn(on, root=ROOT):
    state = read_state(root)
    state["on"] = on
    state.setdefault("last", datetime.now().isoformat(timespec="seconds"))  # first search: the coming Monday
    write_state(state, root)
    timer(on, root)


def notify(count):
    if sys.platform == "darwin":
        subprocess.run(["osascript", "-e", f'display notification "{count} papers to choose from" '
                        'with title "Weekly paper search"'], capture_output=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["on", "off", "run", "done"],
                        help="on or off: the Monday timer. run: search now. done: this week's choice was handled")
    parser.add_argument("--if-due", action="store_true", help="run only when Monday 9:00 has passed since the last search")
    args = parser.parse_args()
    if args.action in {"on", "off"}:
        if not sys.stdin.isatty():
            parser.error("This changes a timer on the computer, so a person runs it in their own terminal.")
        try:
            turn(args.action == "on")
        except (OSError, subprocess.CalledProcessError) as error:
            parser.error(str(error))
        print("On: every Monday at 9:00, or when the computer is next on. Stop it with: python tools/weekly.py off"
              if args.action == "on" else "Off.")
        return
    if args.action == "done":
        write_state(dict(read_state(), waiting=False))
        return
    if args.if_due and not due(read_state()):
        return
    try:
        path, papers = run()
    except Exception as error:  # stays due, so the next hourly check tries again
        print(f"{datetime.now():%Y-%m-%d %H:%M} search failed: {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"{datetime.now():%Y-%m-%d %H:%M} {len(papers)} papers: {path.relative_to(ROOT)}")
    if args.if_due and papers:
        notify(len(papers))


if __name__ == "__main__":
    main()
