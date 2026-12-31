"""Coverage checks use fictional businesses."""

import csv
import json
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

    def run_cli(self, *log_paths, error=False):
        before = [p.read_bytes() for p in [self.roster, *log_paths]]
        result = subprocess.run(
            [sys.executable, "-B", SCRIPT, self.roster, *log_paths],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 2 if error else 0, result.stderr)
        self.assertEqual(before, [p.read_bytes() for p in [self.roster, *log_paths]])
        return dict(line.partition(" ")[::2] for line in result.stdout.splitlines())

    def run_logs(self, *batches, error=False):
        paths = [self.write(str(i), FIELDS, batch) for i, batch in enumerate(batches)]
        return self.run_cli(*paths, error=error)

    def test_zero_logs_and_unread_vs_missing(self):
        day0 = self.run_cli()
        self.assertEqual(
            day0,
            dict(
                listings="4",
                issuers="3",
                attempted="0",
                read="0",
                gaps="0",
                untouched="3",
                first_untouched="Z",
                last_attempted="",
                open_gaps="",
            ),
        )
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
                last_attempted="A",
                open_gaps="A",
            ),
        )
        # Verify optional --json output matches cleanly (Day-0 and post-batch).
        j0 = subprocess.run(
            [sys.executable, "-B", SCRIPT, "--json", self.roster],
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        self.assertEqual(
            json.loads(j0.stdout),
            dict(
                listings=4,
                issuers=3,
                attempted=0,
                read=0,
                gaps=0,
                untouched=3,
                first_untouched="Z",
                last_attempted="",
                open_gaps="",
            ),
        )

    def test_other_listing_followup_gap_and_documented_resolution(self):
        copy = ["Z.B"] + self.reading[1:]
        second_gap = self.gap.copy()
        second_gap[FIELDS.index("read_on")] = "2026-11-06"
        second_gap[FIELDS.index("source")] = "交易所存档"
        second_gap[FIELDS.index("investigate")] = "查注册地公告"
        final = ["B", "id3", "丙", "2026-11-06"] + self.reading[4:]
        repair = ["A", "id2", "乙", "2026-11-07"] + self.reading[4:]
        record = self.run_logs([copy, self.gap], [second_gap, final], [repair])
        self.assertEqual(
            (
                record["read"],
                record["gaps"],
                record["first_untouched"],
                record["last_attempted"],
                record["open_gaps"],
            ),
            ("3", "0", "", "A", ""),
        )
        # Re-reading an already completed issuer (even via another listing) fails.
        self.run_logs([copy, self.reading], error=True)
        # Re-reading an issuer after its gap was already resolved fails.
        self.run_logs([copy, self.gap, final, repair, repair], error=True)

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

    def test_missing_row_hygiene_chronology_and_malformed_csv(self):
        # Missing row must not populate unsupported evidence fields.
        for field, value in [
            ("asof", "2026-10-20"),
            ("evidence", "未经核实摘录"),
            ("ownership", "猜测结论"),
            ("countercase", "反例"),
        ]:
            bad_gap = self.gap.copy()
            bad_gap[FIELDS.index(field)] = value
            with self.subTest(missing_field=field):
                self.run_logs([self.reading, bad_gap], error=True)

        # Chronological read_on cannot go backward across rows or batches.
        earlier_gap = self.gap.copy()
        earlier_gap[FIELDS.index("read_on")] = "2026-11-04"
        self.run_logs([self.reading], [earlier_gap], error=True)

        # Missing evidence header column must be rejected even for missing-only logs.
        short_header = [f for f in FIELDS if f != "countercase"]
        short_gap = [v for k, v in zip(FIELDS, self.gap) if k != "countercase"]
        bad_header_path = self.write("bad_header", short_header, [short_gap])
        self.run_cli(bad_header_path, error=True)

        # Truncated CSV row (fewer columns than header) must be rejected.
        truncated = self.root / "truncated.csv"
        truncated.write_text(
            ",".join(FIELDS) + "\n" + ",".join(self.gap[:-2]) + "\n",
            encoding="utf-8",
        )
        self.run_cli(self.write("ok0", FIELDS, [self.reading]), truncated, error=True)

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


if __name__ == "__main__":
    unittest.main()
