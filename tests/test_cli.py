import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "romrefine.py"
SAMPLE = ROOT / "examples" / "firmware"


class Project(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "test project"
        shutil.copytree(SAMPLE, self.root)
        self.cfg = self.read("romrefine.json")

    def read(self, path):
        return json.loads((self.root / path).read_text("utf8"))

    def put(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf8")

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", TOOL, *args],
            cwd=self.root,
            check=False,
            capture_output=True,
            encoding="utf8",
        )
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def bundle(self):
        data = json.loads(
            subprocess.check_output([sys.executable, SAMPLE / "demo.py"], cwd=self.root)
        )
        self.put("input.json", data)
        return data

    def test_init_and_no_overwrite(self):
        (self.root / "romrefine.json").unlink()
        self.cli("init")
        self.assertEqual(json.loads(self.cli("plan"))["mode"], "full")
        self.put("romrefine.json", self.cfg)
        self.cli("init", code=2)
        self.assertEqual(self.cfg, self.read("romrefine.json"))

    def test_config_rejections(self):
        for change in (
            {"mode": "typo"},
            {"files": []},
            {"files": ["../bad.c"]},
            {"files": ["src/sensor.c"] * 2},
            {"extra": 1},
            {"rules": [""]},
            {"ignore": [{"file": "src/sensor.c", "reason": ""}]},
        ):
            with self.subTest(change=change):
                self.put("romrefine.json", self.cfg | change)
                self.cli("plan", code=2)

    def test_exclusions_and_unicode(self):
        (self.root / "温度 sensor.c").write_text("int x;")
        self.put(
            "romrefine.json",
            self.cfg
            | {
                "mode": "full",
                "files": [],
                "ignore": [{"file": "src/sensor.c", "reason": "vendor"}],
            },
        )
        data = json.loads(self.cli("plan"))
        self.assertEqual(data["files"], ["src/sensor.h", "温度 sensor.c"])

    def test_git_increment(self):
        def git(*args):
            subprocess.run(
                ["git", *args], cwd=self.root, check=True, capture_output=True
            )

        git("init")
        git("add", "src")
        git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-m",
            "sample",
        )
        self.assertEqual(json.loads(self.cli("plan", "--base", "HEAD"))["files"], [])
        (self.root / "src/sensor.h").unlink()
        (self.root / "src/sensor.c").write_text("/* edited */")
        self.put("romrefine.json", self.cfg | {"mode": "full", "files": []})
        data = json.loads(self.cli("plan", "--base", "HEAD"))
        self.assertEqual(data["files"], ["src/sensor.c"])
        self.assertEqual(data["removed_in_repo"], ["src/sensor.h"])
        self.cli("plan", "--base", "--invalid", code=2)

    def test_report_and_gate(self):
        data = self.bundle()
        report = self.cli("report", "input.json", "--fail-high", code=1)
        self.assertIn("No previous review supplied.", report)
        self.assertEqual(report, (self.root / "REPORT.md").read_text("utf8"))
        self.assertEqual(data["plan"], json.loads(self.cli("plan")))

    def test_stale_scope(self):
        self.bundle()
        with (self.root / "src/sensor.h").open("a") as f:
            f.write("/* changed */")
        self.cli("report", "input.json", code=2)

    def test_bad_finding(self):
        data = self.bundle()
        item = data["findings"][0]
        for change in (
            {"file": "elsewhere.c"},
            {"line": 0},
            {"line": True},
            {"line": 500},
            {"evidence": "invented"},
            {"severity": "major"},
            {"fix": " "},
            {"id": "a/b"},
        ):
            self.put("bad.json", data | {"findings": [item | change]})
            self.cli("report", "bad.json", code=2)
        self.put("bad.json", data | {"findings": [item, item]})
        self.cli("report", "bad.json", code=2)

    def test_history(self):
        data = self.bundle()
        old = data["findings"][0]
        self.put(
            "old.json",
            {
                "findings": [
                    old | {"severity": "Medium"},
                    old | {"id": "MISSING"},
                    old | {"file": "other.c", "id": "OTHER"},
                ]
            },
        )
        report = self.cli("report", "input.json", "--previous", "old.json")
        self.assertIn("retained, formerly Medium", report)
        self.assertIn("needs confirmation", report)
        self.assertIn("not reviewed", report)

    def lint(self, code):
        return self.cli(
            "lint-diff", "before.json", "after.json", "approvals.json", code=code
        )

    def test_lint_diff(self):
        self.assertEqual(json.loads(self.lint(0))["missing"], [])
        after = self.read("after.json")
        for rows in (after[:1], after + after, self.read("before.json")):
            self.put("after.json", rows)
            self.lint(1)
        self.put("after.json", [])
        self.lint(2)

    def test_lint_authorization(self):
        record = self.read("approvals.json")[0]
        for change in (
            {"until": "2000-01-01"},
            {"scope": "line"},
            {"message": 1000},
            {"file": "../sensor.c"},
            {"owner": ""},
        ):
            self.put("approvals.json", [record | change])
            self.lint(2)

    def test_missing_control(self):
        self.put("before.json", self.read("before.json")[:2])
        self.lint(2)

    def test_duplicate_diagnostics(self):
        before = self.read("before.json")
        self.put("before.json", before + [before[-1]])
        self.assertEqual(len(json.loads(self.lint(1))["missing"]), 1)

    def test_tab_inside_source_line(self):
        path = self.root / "src/sensor.c"
        path.write_text(path.read_text().replace("while (", "while\t("))
        data = self.bundle()
        data["findings"][0]["evidence"] = "while\t((*status & 1u) == 0u) {"
        self.put("input.json", data)
        self.cli("report", "input.json")

    def test_lint_alias_is_not_a_control(self):
        for name in ("before.json", "after.json"):
            items = self.read(name)
            for row in items:
                if row["file"].endswith(".h"):
                    row["file"] = "src/../src/sensor.c"
            self.put(name, items)
        self.lint(2)

    def test_duplicate_config_keys(self):
        (self.root / "romrefine.json").write_text(
            '{"mode":"module","mode":"full","files":[],"rules":[],"ignore":[]}'
        )
        self.cli("plan", code=2)


if __name__ == "__main__":
    unittest.main()
