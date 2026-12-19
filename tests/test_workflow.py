import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from tools import analyze_runs, approve, check_paper, evidence, run_experiment, setup_agent, status

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/claude/hooks"))
import guard  # noqa: E402


class Project(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        for name in ("research/plan.md", "research/method.md", "datasets/catalog.md", "experiments/protocol.md"):
            self.write(name, "ready")
        self.write("research.yaml", "agent:\n  max_experiment_hours: 1\n")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def config(self, code, **changes):
        data = dict(id="E1", rq="RQ1", split="validation", seeds=[1, 2], timeout_hours=.01,
                    command=["python", "-c", code, "{out}", "{seed}"], inputs=["research.yaml"])
        data.update(changes)
        return self.write("experiments/E1.json", json.dumps(data))


class ApprovalTests(Project):
    def test_life_cycle(self):
        self.assertEqual(approve.state("rq", self.root), "missing")
        approve.record("rq", "Prof | Lee", "ok", self.root)
        self.assertEqual(approve.state("rq", self.root), "approved")
        self.write("research/plan.md", "changed")
        self.assertEqual(approve.state("rq", self.root), "stale")
        approve.record("rq", "Lee", "", self.root)
        self.assertEqual(approve.state("rq", self.root), "approved")

    def test_template_is_refused(self):
        self.write("research/plan.md", approve.PENDING)
        with self.assertRaises(ValueError):
            approve.record("rq", "Lee", "", self.root)

    def test_outside_path(self):
        with self.assertRaises(ValueError):
            approve.snapshot("data:../x", self.root)


class RunTests(Project):
    GOOD = "import sys,json;json.dump({'metrics':{'f1':float(sys.argv[2])}},open(sys.argv[1]+'/metrics.json','w'))"

    def test_needs_approval(self):
        path = self.config(self.GOOD)
        config = run_experiment.load(path, self.root)
        self.assertEqual(len(run_experiment.blockers(config, path, self.root)), 3)
        for gate in ("rq", "method", "experiment:E1"):
            approve.record(gate, "Lee", "", self.root)
        self.assertEqual(run_experiment.blockers(config, path, self.root), [])
        self.config(self.GOOD, seeds=[9])
        self.assertTrue(run_experiment.blockers(config, path, self.root))

    def run_one(self, code, budget=20, **changes):
        config = run_experiment.load(self.config(code, **changes), self.root)
        return run_experiment.run_seed(config, 1, self.root / "results/runs/E1", budget, self.root)

    def test_outcomes_are_kept(self):
        for code, budget, expected in ((self.GOOD, 20, "ok"), ("raise SystemExit(3)", 20, "failed"),
                                       ("pass", 20, "no-metrics"), ("import time;time.sleep(30)", .5, "timeout")):
            out, meta = self.run_one(code, budget)
            self.assertEqual(meta["status"], expected)
            self.assertTrue((out / "meta.json").is_file())
            run_experiment.log_run(self.root / "results/run-log.md", out, meta, self.root)
        self.assertEqual((self.root / "results/run-log.md").read_text().count("| E1 |"), 4)
        self.assertEqual(len(analyze_runs.load_runs(self.root / "results")), 4)

    def test_test_split_is_detected(self):
        self.run_one(self.GOOD, split="test")
        self.assertEqual(len(run_experiment.test_runs(self.root / "results/runs/E1")), 1)

    def test_bad_configs(self):
        for changes in (dict(timeout_hours=5), dict(split="dev"), dict(id="../x"), dict(command=["python"])):
            with self.assertRaises(ValueError):
                run_experiment.load(self.config(self.GOOD, **changes), self.root)


class AnalysisTests(unittest.TestCase):
    def test_compare(self):
        a = {str(i): i / 100 for i in range(30)}
        result = analyze_runs.compare(a, {k: v + .1 + (int(k) % 3) / 100 for k, v in a.items()}, 2000)
        self.assertAlmostEqual(result["mean_difference"], .11)
        self.assertLess(result["p_value"], .01)
        self.assertGreater(result["ci95"][0], .1)
        self.assertGreater(analyze_runs.compare(a, a, 500)["p_value"], .99)

    def test_unpaired(self):
        with self.assertRaises(ValueError):
            analyze_runs.compare({"a": 1, "b": 2}, {"a": 1, "c": 2})


class PaperTests(unittest.TestCase):
    BIB = "@article{k1,\n  title = {{A Study}},\n  doi = {10.1234/x}\n}\n@misc{k2,\n  title = {B}\n}\n"

    def test_citations_and_claims(self):
        tex = r"Text \citep[p.~3]{k1, ghost} % CLAIM: C1" + "\n% \\cite{hidden}\n50\\% \\cite{k2} % CLAIM: C9"
        errors, warnings = check_paper.check(tex, self.BIB, [dict(id="C1", type="claim"), dict(id="C2", type="claim")])
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("C2" in w for w in warnings))
        self.assertTrue(any("k2" in w for w in warnings))
        self.assertEqual(check_paper.entries(self.BIB)["k1"]["title"], "A Study")


class EvidenceTests(Project):
    def test_chain(self):
        nodes = evidence.add([], "RQ1", "rq", "q", root=self.root)
        nodes = evidence.add(nodes, "H1", "hypothesis", "h", ["RQ1"], root=self.root)
        with self.assertRaises(ValueError):
            evidence.add(nodes, "C1", "claim", "c", ["H1"], root=self.root)
        with self.assertRaises(ValueError):
            evidence.add(nodes, "D1", "data", "d", [], "none.csv", self.root)


class GuardTests(unittest.TestCase):
    def decision(self, tool, **data):
        result = guard.decide(tool, data)
        return result and result[0]

    def test_files(self):
        self.assertEqual(self.decision("Write", file_path=str(ROOT / "logs/approvals.md")), "deny")
        self.assertEqual(self.decision("Edit", file_path=str(ROOT / "research/../datasets/raw/a.csv")), "deny")
        self.assertEqual(self.decision("Edit", file_path=str(ROOT / "results/runs/E1/x/metrics.json")), "deny")
        self.assertEqual(self.decision("Edit", file_path=str(ROOT / ".claude/settings.json")), "ask")
        self.assertIsNone(self.decision("Write", file_path=str(ROOT / "research/plan.md")))

    def test_commands(self):
        for command in ("python tools/approve.py rq --by Lee", "echo yes | python tools/approve.py rq",
                        "python tools/approve.py status && python tools/approve.py rq",
                        "echo x >> logs/approvals.md", "rm -rf datasets/raw", "cp a results/runs/E1/metrics.json",
                        "rm -rf results", "cd x; mv logs old", "sed -i s/a/b/ results/run-log.md",
                        "git checkout -- logs/approvals.md", "cat a >logs/approvals.md 2>/dev/null",
                        "python -c \"open('datasets/raw/a.csv','w')\"",
                        "yes yes | python tools/literature.py add 10.1234/x",
                        "python -c \"from tools import approve; approve.record('rq','x')\" > logs/approvals.md"):
            self.assertEqual(self.decision("Bash", command=command), "deny", command)
        for command in ("git -C . push", "git commit -m x", "pip install foo", "git clone https://x",
                        "python tools/run_experiment.py experiments/E.json --rerun-test bug"):
            self.assertEqual(self.decision("Bash", command=command), "ask", command)
        for command in ("python tools/approve.py status", "cat logs/approvals.md", "ls datasets/raw",
                        "python tools/run_experiment.py experiments/E1.json", "git status",
                        "python tools/status.py", "cat tools/approve.py",
                        "cp datasets/raw/a.csv datasets/processed/a.csv",
                        "python prep.py datasets/raw/a.csv > datasets/processed/b.csv",
                        "grep rq logs/approvals.md 2>/dev/null", "rm results/summary.json"):
            self.assertIsNone(self.decision("Bash", command=command), command)


class TemplateTests(unittest.TestCase):
    def test_installed_copy_matches(self):
        if not (ROOT / ".claude/settings.json").is_file():
            self.skipTest("Claude Code setup not installed: python tools/setup_agent.py")
        self.assertEqual([d for d in setup_agent.differences() if d != "settings.json"], [])

    def test_install(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            shutil.copytree(ROOT / ".agents", base / ".agents")
            self.assertEqual(setup_agent.install(base), [])
            self.assertEqual(setup_agent.differences(base), [])
            settings = base / ".claude/settings.json"
            hooks = json.loads(settings.read_text(encoding="utf-8"))["hooks"]
            self.assertIn("guard.py", hooks["PreToolUse"][0]["hooks"][0]["command"])
            settings.write_text("{}", encoding="utf-8")
            self.assertEqual(setup_agent.install(base), ["settings.json"])
            self.assertEqual(settings.read_text(encoding="utf-8"), "{}")

    def test_stage_commands_exist(self):
        for _, command, _ in status.collect()[0]:
            text = (ROOT / ".agents/skills" / command[1:] / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: " + command[1:]))

    def test_status(self):
        self.assertIn("Next:", status.report() + "Next:")

    def test_example(self):
        sys.path.insert(0, str(ROOT / "examples/traceability"))
        import run
        self.assertGreater(run.evaluate("bm25", 1)["metrics"]["map"], run.evaluate("random", 1)["metrics"]["map"])
        self.assertAlmostEqual(run.average_precision(["a", "b", "c"], {"a", "c"}), (1 + 2 / 3) / 2)
