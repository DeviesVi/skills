"""Coverage checks use fictional businesses."""

import csv
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "skills/global-stock-value-analysis/scripts/reading_log.py"
)
FIELDS = "security issuer name read_on source asof evidence ownership countercase decision reason investigate".split()


class ReadingLogTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.roster = self.write(
            "roster",
            ["security", "issuer", "notes"],
            [
                ["Z", "id1", "扣除非经常性损益"],
                ["A", "id2", "旧推荐"],
                ["Z.B", "id1", "另一股类"],
                ["B", "id3", "订阅"],
            ],
        )
        self.reading = [
            "Z",
            "id1",
            "甲",
            "2026-11-05",
            "年报第4页",
            "2026-10-20",
            "最低价中标",
            "买方拥有模具",
            "异地供货可能较慢",
            "pass",
            "客户容易换厂",
            "查交货期",
        ]
        self.gap = [
            "A",
            "id2",
            "乙",
            "2026-11-05",
            "目录第1页",
            "",
            "",
            "",
            "",
            "missing",
            "文档主体不符",
            "找招股书",
        ]

    def write(self, name, header, data):
        path = self.root / name
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(data)
        return path

    def run_logs(self, *batches, error=False):
        paths = [self.write(str(i), FIELDS, batch) for i, batch in enumerate(batches)]
        before = [p.read_bytes() for p in [self.roster, *paths]]
        result = subprocess.run(
            [sys.executable, "-B", SCRIPT, self.roster, *paths],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 2 if error else 0, result.stderr)
        self.assertEqual(before, [p.read_bytes() for p in [self.roster, *paths]])
        return dict(line.partition(" ")[::2] for line in result.stdout.splitlines())

    def test_unread_and_missing_are_separate(self):
        self.assertEqual(self.run_logs([])["first_untouched"], "Z")
        info = self.run_logs([self.reading], [self.gap])
        self.assertEqual(
            info,
            dict(
                listings="4",
                issuers="3",
                attempted="2",
                read="1",
                gaps="1",
                untouched="1",
                first_untouched="B",
            ),
        )

    def test_other_listing_and_documented_resolution(self):
        copy = ["Z.B"] + self.reading[1:]
        final = ["B", "id3", "丙"] + self.reading[3:]
        repair = ["A", "id2", "乙"] + self.reading[3:]
        record = self.run_logs([copy, self.gap, final], [repair])
        self.assertEqual(
            (record["read"], record["gaps"], record["first_untouched"]), ("3", "0", "")
        )
        self.run_logs([copy, self.reading], error=True)

    def test_cannot_skip_or_use_an_unverified_record(self):
        self.run_logs([self.gap], error=True)
        for field, value in [
            ("issuer", "id2"),
            ("decision", "signal"),
            ("source", ""),
            ("evidence", ""),
            ("asof", "2026-12-01"),
        ]:
            bad = self.reading.copy()
            bad[FIELDS.index(field)] = value
            with self.subTest(field=field):
                self.run_logs([bad], error=True)

    def test_no_decision_or_rank_derived_from_inputs(self):
        original = self.run_logs([self.reading])
        self.roster.write_text(
            "security,issuer,notes\nZ,id1,续费 订阅\nA,id2,低价\nZ.B,id1,亏损\nB,id3,\n",
            encoding="utf-8",
        )
        for decision in ["deepen", "uncertain", "special", "pass"]:
            row = self.reading.copy()
            row[FIELDS.index("decision")] = decision
            self.assertEqual(original, self.run_logs([row]))
