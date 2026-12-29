import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


SCRIPT = (Path(__file__).resolve().parents[2] / "skills" / "global-stock-value-analysis"
          / "scripts" / "audit_screen.py")


class CoverageTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.write("universe", "security,issuer,market,group\na.SH,a,SH,pumps\na.HK,a,HK,pumps\nb.US,b,US,other")
        self.write("prior", "issuer\na")
        self.rows = [
            "security,stage,reason,mechanism,test,evidence,quality,price_view,valuation_basis,prior_update",
            "a.SH,checked,unpriced,parts,renewal,source,watch",
            "a.HK,valued,repriced,parts,renewal,source,watch,cheap,cash,cheaper",
            "b.US,inventory,no data",
        ]

    def write(self, name, body):
        (self.cwd / name).write_text(body, encoding="utf-8-sig", newline="\n")

    def check_run(self):
        self.write("decisions", "\n".join(self.rows))
        return subprocess.run([sys.executable, SCRIPT, "universe", "decisions", "--prior", "prior"],
                              cwd=self.cwd, capture_output=True, text=True)

    def test_splits_and_gaps(self):
        result = self.check_run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("issuers by deepest stage 2", result.stdout)
        self.assertIn("REVIEW no operating check: market/US", result.stdout)

    def test_missing_and_forgotten(self):
        self.rows.pop(2)
        result = self.check_run()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing decision", result.stderr)
        self.assertIn("prior issuer missing update", result.stderr)

    def test_duplicate(self):
        self.rows.append(self.rows[-1])
        self.assertIn("duplicate security", self.check_run().stderr)

    def test_unsupported_promotions(self):
        self.rows[1] = self.rows[1].replace("checked", "valued")
        self.rows[2] = self.rows[2].replace("valued", "lead")
        result = self.check_run()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing valuation_basis", result.stderr)
        self.assertIn("price verdict before valuation", result.stderr)


if __name__ == "__main__":
    unittest.main()
