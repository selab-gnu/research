"""A made-up project goes through all six stages. Nothing here needs the network."""
import json
import plistlib
import sys
import tempfile
import unittest
import urllib.parse
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from tools import analyze_runs, approve, check_paper, evidence, literature, run_experiment, search, stage, status, update, weekly

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/claude/hooks"))
import guard  # noqa: E402

ITEM = {"DOI": "10.1234/a", "title": ["A Study of Links"], "author": [{"family": "Lee", "given": "S"}],
        "issued": {"date-parts": [[2025]]}, "type": "journal-article", "container-title": ["Journal"]}
CODE = ("import sys,json;s=int(sys.argv[2]);v=float(sys.argv[3])+s/100;"
        "json.dump({'metrics':{'map':v},'per_item':{str(i):{'map':v+i/1000} for i in range(12)}},"
        "open(sys.argv[1]+'/metrics.json','w'))")


def table(*rows):
    width = rows[0].count("|") - 1
    return "|" + " h |" * width + "\n|" + "---|" * width + "\n" + "".join(r + "\n" for r in rows)


class Stages(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.write("research.yaml", "agent:\n  max_experiment_hours: 1\n")
        self.write("literature/references.bib", "% Verified references only.\n")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def report(self, number):
        self.write(f"reports/stage{number}.md", "".join(f"## {h}\ntext\n\n" for h in stage.REPORT))

    def approve(self, number):
        for gate in approve.expand(f"stage{number}", self.root):
            approve.record(gate, "Lee", "", self.root)

    def literature(self):
        with patch("tools.literature.get", return_value={"message": ITEM}):
            key, _ = literature.add_candidate("10.1234/a", self.root / "literature")
            literature.add_candidate("https://doi.org/10.1234/A", self.root / "literature")
        papers = table(*(f"| {key} | RQ1 | found | data | small | p. {i} | full text |" for i in range(1, 11)))
        self.write("literature/related-work.md",
                   f"## Papers\n{papers}\n## Evidence by theme\n" + table(f"| t | {key} | none | weak |"))
        self.write("research/gap.md", f"## Candidate gaps\nWe found no study that does this ({key}).\n")
        self.write("literature/search-log.csv", "h\n1\n2\n3\n")
        return key

    def config(self, ident, value, split="validation"):
        self.write(f"experiments/{ident}.json", json.dumps(dict(
            id=ident, rq="RQ1", split=split, seeds=[1, 2], timeout_hours=.05, max_runs=4,
            command=["python", "-c", CODE, "{out}", "{seed}", str(value)])))

    def blocked(self, ident):
        path = self.root / f"experiments/{ident}.json"
        return run_experiment.blockers(run_experiment.load(path, self.root), path, self.root)

    def run_config(self, ident):
        self.assertEqual(self.blocked(ident), [])
        config = run_experiment.load(self.root / f"experiments/{ident}.json", self.root)
        for seed in config["seeds"]:
            _, meta = run_experiment.run_seed(config, seed, self.root / "results/runs" / ident, 30, self.root)
            self.assertEqual(meta["status"], "ok")

    def test_whole_project(self):
        key = self.literature()
        self.assertEqual(stage.check(1, self.root), ([], []))
        self.assertEqual(literature.new_candidates(self.root / "literature"), [("A Study of Links", "10.1234/a")])
        self.report(1)
        self.assertIn("redo:", status.report(self.root))
        self.approve(1)
        self.assertEqual([literature.accept(self.root / "literature") for _ in "ab"], [1, 0])

        self.write("research/plan.md", "## Questions and hypotheses\n"
                   + table(f"| RQ1 | q | {key} | h | map | 0.02 | no gain |"))
        self.write("research/candidates.md", "## Candidates\n" + table("| 1 |", "| 2 |", "| 3 |"))
        self.assertEqual(stage.check(2, self.root), ([], []))
        self.report(2)
        self.approve(2)

        for name in stage.FILES[3]:
            self.write(name, "## S\ntext\n")
        self.assertTrue(stage.check(3, self.root)[0])
        self.assertEqual(approve.stage_state("stage3", self.root), "missing")
        self.config("BASE", .5)
        self.config("PROP", .6)
        self.config("PROP-TEST", .6, "test")
        self.assertEqual(stage.check(3, self.root), ([], []))
        self.report(3)
        self.approve(3)
        self.assertEqual(approve.stage_state("stage3", self.root), "approved")

        self.run_config("BASE")
        self.run_config("PROP")
        self.assertEqual(self.blocked("PROP-TEST"), ["validation-results approval is missing"])
        self.run_config("BASE")
        self.assertIn("max_runs", self.blocked("BASE")[0])
        runs = analyze_runs.load_runs(self.root / "results")
        self.write("results/dev-log.md", "## Tries on validation data\nnone\n")
        self.write("results/run-log.md", "log\n")
        self.write("results/summary.json", json.dumps(analyze_runs.summarize(runs)))
        self.assertEqual(stage.check(4, self.root), ([], []))
        self.report(4)
        self.approve(4)

        self.run_config("PROP-TEST")
        a, b = (analyze_runs.units(runs, n, "validation", "map")[0] for n in ("BASE", "PROP"))
        self.write("results/compare-BASE-PROP.json", json.dumps(analyze_runs.compare(a, b, 500)))
        self.write("src/m.py", "x = 1\n")
        nodes = []
        for item in (("RQ1", "rq", "q"), ("H1", "hypothesis", "h", ["RQ1"]), ("EXP1", "experiment", "e", ["H1"]),
                     ("CODE1", "code", "c", [], "src/m.py"), ("DATA1", "data", "d", [], "research.yaml"),
                     ("RESULT1", "result", "r", ["EXP1", "CODE1", "DATA1"], "results/compare-BASE-PROP.json"),
                     ("CLAIM1", "claim", "c", ["RESULT1"])):
            nodes = evidence.add(nodes, *item, root=self.root)
        self.write("research/evidence.json", json.dumps({"nodes": nodes}))
        self.write("research/validation.md", "## Claims\nok\n")
        self.write("results/analysis.md", "## Planned comparisons\n" + table("| RQ1 | 0.1000 |", "| RQ1 | 0.7777 |"))
        self.assertEqual(stage.check(5, self.root),
                         ([], ["Number in results/analysis.md not found in results/: 0.7777"]))
        self.report(5)
        self.approve(5)

        self.write("paper/manuscript.tex", "MAP rose by 0.100 \\cite{" + key + "}. % CLAIM: CLAIM1\n")
        self.write("paper/review.md", "## Open problems\nnone\n")
        self.assertEqual(stage.check(6, self.root), ([], []))
        self.report(6)
        self.assertIn("All stages have their artifacts", status.report(self.root))

    def test_redo_is_visible(self):
        self.literature()
        self.report(1)
        self.assertTrue((stage.save(1, self.root) / "literature/related-work.md").is_file())
        self.approve(1)
        self.write("research/gap.md", "## Candidate gaps\nnew\n")
        self.assertIn("approve again: stage1", status.report(self.root))
        self.write("reports/stage1.md", "## Result in brief\nx\n")
        with self.assertRaises(ValueError):
            stage.save(1, self.root)

    def test_invented_key_is_found(self):
        self.literature()
        self.write("research/gap.md", "## Candidate gaps\nSee doi0123456789ab.\n")
        self.assertTrue(any("doi0123456789ab" in e for e in stage.check(1, self.root)[0]))


class ToolTests(unittest.TestCase):
    def test_numbers(self):
        text = r"0.69, 68.7\% and 12.5; p < 0.05; \includegraphics[width=0.83\textwidth]{a} v1.2.3 \cite{k-0.77}"
        self.assertEqual(check_paper.unmatched_numbers(text, [.6874]), ["12.5"])

    def test_search_fields(self):
        work = dict(display_name="T", doi="https://doi.org/10.1/X", publication_year=2025, id="https://openalex.org/W1",
                    cited_by_count=3, best_oa_location=None, abstract_inverted_index={"links": [1], "Find": [0]})
        other = dict(title="T", externalIds={"DOI": "10.1/x"}, openAccessPdf={"url": "https://a/b.pdf"})
        with patch("tools.search.get", side_effect=[{"results": [work]}, {"data": [other]}]):
            found = search.search("q", 5)["candidates"]
        self.assertEqual([(f["abstract"], f["pdf"]) for f in found], [("Find links", "https://a/b.pdf")])
        with self.assertRaises(ValueError):
            search.follow("not-an-id", "cites", 5)
        with self.assertRaises(ValueError):
            literature.fetch("file:///etc/passwd")

    def test_decisions_stay_with_people(self):
        for command in ("python tools/approve.py stage1", "yes yes | python tools/literature.py accept",
                        "cp x.bib literature/references.bib"):
            self.assertEqual(guard.decide("Bash", {"command": command})[0], "deny", command)
        self.assertEqual(guard.decide("Write", {"file_path": str(ROOT / "literature/references.bib")})[0], "deny")
        for command in ("python tools/literature.py candidate 10.1/x", "python tools/stage.py check 1",
                        "grep doi literature/references.bib"):
            self.assertIsNone(guard.decide("Bash", {"command": command}), command)


class WeeklyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        (self.root / "literature").mkdir()
        (self.root / "research.yaml").write_text(
            "project:\n  title: Traceability link recovery\nliterature:\n  keywords: [traceability link recovery]\n")
        (self.root / "literature/references.bib").write_text(
            "".join(f"@misc{{k{i},\n doi = {{10.1/{i}}}\n}}\n" for i in range(6)))

    def work(self, ident, title, references=(), when="2026-12-01", **more):
        words = title.split()
        return dict(id=f"https://openalex.org/W{ident}", doi=f"https://doi.org/10.1/{ident}", display_name=title,
                    publication_date=when, referenced_works=[f"https://openalex.org/W{r}" for r in references],
                    abstract_inverted_index={w: [i] for i, w in enumerate(words)}, type="article", **more)

    def answer(self, url, headers=None):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
        condition = query["filter"]
        if condition.startswith("doi:"):
            names = ["requirements code", "issue commit", "test cases", "architecture models", "design documents", "bug reports"]
            found = [self.work(i, f"Traceability link recovery between software {n}", [90, 91]) for i, n in enumerate(names)]
        elif condition.startswith("openalex:"):
            found = [self.work(90, "Information retrieval for software traceability link recovery", when="2005-01-01")]
        else:
            found = [self.work(100 + i, f"Language models for traceability link recovery in software variant{chr(97 + i)}", [0, 1],
                               biblio={"first_page": "1", "last_page": "12"}) for i in range(8)]
            found += [self.work(200, "Deep learning for crop disease recovery in software farms", [0])]
        return {"results": found}

    def test_few_close_papers(self):
        with patch("tools.weekly.get", side_effect=self.answer):
            path, papers = weekly.run(self.root, datetime(2026, 12, 21, 9))
            self.assertEqual(len(papers), 5)
            self.assertEqual(sum(p["date"] < "2020" for p in papers), 1)
            self.assertFalse(any("crop" in p["title"] for p in papers))
            self.assertIn("12 pages", path.read_text())
            self.assertIn("New papers", weekly.reminder(self.root))
            _, second = weekly.run(self.root, datetime(2026, 12, 28, 9))
        self.assertFalse({p["id"] for p in papers} & {p["id"] for p in second})
        self.assertEqual(len(second), 4)

    def test_failure_stays_due(self):
        with patch("tools.weekly.get", side_effect=OSError), self.assertRaises(OSError):
            weekly.run(self.root, datetime(2026, 12, 21, 9))
        self.assertEqual(weekly.read_state(self.root), {})

    def test_monday(self):
        saturday = {"last": "2026-12-19T15:00:00"}
        for now, expected in ((datetime(2026, 12, 20, 23), False), (datetime(2026, 12, 21, 8, 59), False),
                              (datetime(2026, 12, 21, 9), True), (datetime(2026, 12, 23, 14), True)):
            self.assertEqual(weekly.due(saturday, now), expected, now)
        self.assertFalse(weekly.due({"last": "2026-12-23T14:00:00"}, datetime(2026, 12, 27)))

    def test_timer_files(self):
        data = plistlib.loads(weekly.plist(self.root))
        self.assertEqual((data["StartCalendarInterval"], data["RunAtLoad"]), ({"Minute": 0}, True))
        once = weekly.cron_lines("5 5 * * * mine\n", self.root)
        self.assertEqual(weekly.cron_lines(once, self.root), once)
        self.assertEqual(weekly.cron_lines(once, self.root, on=False), "5 5 * * * mine\n")


class UpdateTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.template, self.project = Path(folder.name) / "template", Path(folder.name) / "project"
        for base in (self.template, self.project):
            base.mkdir()
            update.git(base, "init", "-q")
        self.release({"tools/a.py": "1", "tools/b.py": "1", "tools/gone.py": "1", "README.md": "1",
                      "research/plan.md": "empty", "ETHICS.md": "- [ ] x", "logs/approvals.md": "none",
                      "CHANGELOG.md": "# C\n\n## 1\nfirst\n"})
        for path in update.current(self.template):
            (self.project / path).parent.mkdir(parents=True, exist_ok=True)
            (self.project / path).write_text((self.template / path).read_text())

    def release(self, files, remove=()):
        for name, content in files.items():
            (self.template / name).parent.mkdir(parents=True, exist_ok=True)
            (self.template / name).write_text(content)
        for name in remove:
            (self.template / name).unlink()
        update.git(self.template, "add", "-A")
        update.git(self.template, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "r")

    def test_edits_and_research_are_kept(self):
        self.release({"tools/a.py": "2", "tools/b.py": "2"})  # a release the student skipped
        self.release({"tools/a.py": "3", "tools/b.py": "3", "tools/new.py": "1", "research/plan.md": "empty v2",
                      "ETHICS.md": "- [ ] y", "logs/approvals.md": "none v2", "index.html": "x",
                      "CHANGELOG.md": "# C\n\n## 2\nsecond\n\n## 1\nfirst\n"}, ["tools/gone.py"])
        (self.project / "tools/b.py").write_text("mine")
        (self.project / "research/plan.md").write_text("my plan")
        (self.project / "ETHICS.md").write_text("- [x] x")
        replace, add, remove, kept = update.plan(self.template, self.project)
        self.assertEqual((replace, add, remove, kept),
                         (["CHANGELOG.md", "tools/a.py"], ["tools/new.py"], ["tools/gone.py"], ["ETHICS.md", "tools/b.py"]))
        self.assertEqual(update.news(self.template, self.project), ["## 2\nsecond"])
        update.apply(self.template, replace, add, remove, self.project)
        read = lambda name: (self.project / name).read_text()
        self.assertEqual([read(n) for n in ("tools/a.py", "tools/b.py", "research/plan.md", "ETHICS.md", "logs/approvals.md")],
                         ["3", "mine", "my plan", "- [x] x", "none"])
        self.assertFalse((self.project / "tools/gone.py").exists())
        self.assertEqual(update.plan(self.template, self.project)[:3], ([], [], []))

    def test_unsaved_files_are_reported(self):
        self.assertEqual(update.uncommitted(["tools/a.py"], self.project), ["tools/a.py"])
