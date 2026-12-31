import csv
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPTS = (
    Path(__file__).resolve().parents[2] / "skills/global-stock-value-analysis/scripts"
)


class QueueTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.rows = [
            [
                "a",
                "one",
                "US",
                "service",
                "Recurring shareholder communications and proxy voting",
                "filing-1",
                "2026-10-30",
            ],
            [
                "b",
                "two",
                "US",
                "service",
                "A stationery distributor",
                "filing-2",
                "2026-10-30",
            ],
            [
                "c",
                "three",
                "US",
                "other",
                "Refrigeration systems",
                "filing-3",
                "2026-10-30",
            ],
            ["d", "four", "US", "other", "Distribution", "filing-4", "2026-10-30"],
        ]
        self.write("u", "security issuer market group product source asof", self.rows)
        self.write(
            "s",
            "security route priority observation source asof",
            [
                [k, "cash", level, fact, "report" + k, "2026-10-30"]
                for k, level, fact in [
                    ("a", 3, "cash fell"),
                    ("b", 1, "cash and payout up"),
                    ("c", 2, "net distributions stable"),
                ]
            ],
        )

    def write(self, path, header, rows):
        with (self.dir / path).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(header.split())
            w.writerows(rows)

    def run_script(self, script, *args):
        return subprocess.run(
            [sys.executable, "-B", SCRIPTS / script, *args],
            check=False,
            cwd=self.dir,
            capture_output=True,
            text=True,
        )

    def discover(self, path="q"):
        a = self.run_script(
            "discover.py",
            "u",
            "s",
            path,
            "--depth",
            "1",
            "--sample",
            "1",
            "--seed",
            "test",
        )
        self.assertEqual(a.returncode, 0, a.stderr)
        with (self.dir / path).open(encoding="utf-8") as h:
            return {r["issuer"]: r for r in csv.DictReader(h)}

    def test_hidden_workflow_and_controls(self):
        q = self.discover()
        self.assertEqual(q["one"]["picked"], "workflow")
        self.assertEqual(q["two"]["picked"], "cash")
        self.assertEqual(q["three"]["queue"], "edge")
        self.assertEqual(q["four"]["queue"], "sample")
        self.assertNotEqual(
            self.run_script(
                "discover.py",
                "u",
                "s",
                "q",
                "--depth",
                "1",
                "--sample",
                "1",
                "--seed",
                "test",
            ).returncode,
            0,
        )
        self.write(
            "u",
            "security issuer market group product source asof old price",
            [r + ["favored" if r[0] == "c" else "", 20] for r in reversed(self.rows)],
        )
        self.assertEqual(q, self.discover("q2"))
        self.rows[0][0] = "masked"
        self.write("u", "security issuer market group product source asof", self.rows)
        self.write("s", "security route priority observation source asof", [])
        self.assertEqual("workflow", self.discover("q3")["one"]["picked"])

    def test_audit(self):
        self.discover()
        fields = "security stage reason mechanism test observation source asof trigger origin challenge"
        d = [
            [
                x,
                "lead",
                "check",
                "repeat",
                "switch",
                "distinct " + x,
                "filing-" + x,
                "2026-10-30",
                "check renewals",
                "fresh" if x in "ab" else "challenge",
                "terms unresolved",
            ]
            for x in "abcd"
        ]

        def check():
            self.write("d", fields, d)
            return self.run_script(
                "audit_screen.py", "u", "d", "--queue", "q", "--strict"
            )

        self.assertEqual(check().returncode, 0)
        d[3][-1] = ""
        d[1][-2] = "prior"
        for row in d:
            row[5] = "generic"
        a = check()
        self.assertNotEqual(a.returncode, 0)
        for problem in ("missing challenge", "expected origin", "distinct issuer"):
            self.assertIn(problem, a.stderr)


if __name__ == "__main__":
    unittest.main()
