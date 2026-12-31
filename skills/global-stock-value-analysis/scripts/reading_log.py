"""Check the traversal of a frozen roster. Read-only, with no investment logic."""

import argparse
import csv
import json
from datetime import date
from pathlib import Path

BASE = (
    "security",
    "issuer",
    "name",
    "read_on",
    "source",
    "decision",
    "reason",
    "investigate",
)
EVIDENCE = ("asof", "evidence", "ownership", "countercase")
LOG_HEADERS = (
    "security",
    "issuer",
    "name",
    "read_on",
    "source",
    "asof",
    "evidence",
    "ownership",
    "countercase",
    "decision",
    "reason",
    "investigate",
)
DECISIONS = {"deepen", "pass", "uncertain", "special", "missing"}


def read_rows(path, required_headers, required_nonempty=None):
    """Stream validated UTF-8 CSV rows without swallowing missing or extra columns."""
    nonempty = required_headers if required_nonempty is None else required_nonempty
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        names = reader.fieldnames or []
        if (
            not names
            or any(not name for name in names)
            or len(names) != len(set(names))
            or not set(required_headers) <= set(names)
        ):
            raise ValueError(
                f"{path}: need unique headers including {required_headers}"
            )
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(
                    f"{path}:{reader.line_num}: wrong number of columns"
                )
            cleaned = {k: v.strip() for k, v in row.items()}
            if any(not cleaned[k] for k in nonempty):
                raise ValueError(
                    f"{path}:{reader.line_num}: missing required field(s) in {nonempty}"
                )
            yield cleaned


def load_universe(path):
    """Load roster rows in source order, enforcing unique security codes."""
    listings = {}
    for row in read_rows(path, ("security", "issuer")):
        code = row["security"]
        if code in listings:
            raise ValueError(f"{path}: duplicate security {code}")
        listings[code] = row
    if not listings:
        raise ValueError(f"{path}: empty table")
    return listings


def progress(universe, logs):
    """Check a prefix of distinct issuers. Only recorded gaps can be revisited."""
    listings = load_universe(universe)
    first = {}
    for security, record in listings.items():
        first.setdefault(record["issuer"], security)

    order = iter(first)
    seen = set()
    gaps = {}
    last_day = None
    last_attempted = ""

    for path in logs:
        for entry in read_rows(path, LOG_HEADERS, required_nonempty=BASE):
            code, issuer = entry["security"], entry["issuer"]
            if code not in listings or listings[code]["issuer"] != issuer:
                raise ValueError(f"{path}: check listing and issuer for {code}")
            decision = entry["decision"]
            if decision not in DECISIONS:
                raise ValueError(f"{path}: unknown decision for {code}")
            day = date.fromisoformat(entry["read_on"])
            if last_day is not None and day < last_day:
                raise ValueError(
                    f"{path}: chronological order broken before {code}"
                )

            if issuer in seen:
                if issuer not in gaps or day < gaps[issuer][0]:
                    raise ValueError(
                        f"{path}: duplicate or invalid revisit for {code}"
                    )
            elif issuer != next(order, None):
                raise ValueError(
                    f"{path}: gap or change of roster order before {code}"
                )

            seen.add(issuer)
            if decision == "missing":
                if any(entry[k] for k in EVIDENCE):
                    raise ValueError(
                        f"{path}: unsupported evidence fields must be empty for missing {code}"
                    )
                gaps[issuer] = (day, code)
            else:
                if not all(entry[k] for k in EVIDENCE):
                    raise ValueError(f"{path}: incomplete reading for {code}")
                if date.fromisoformat(entry["asof"]) > day:
                    raise ValueError(
                        f"{path}: disclosure after reading for {code}"
                    )
                gaps.pop(issuer, None)

            last_day = day
            last_attempted = code

    return {
        "listings": len(listings),
        "issuers": len(first),
        "attempted": len(seen),
        "read": len(seen) - len(gaps),
        "gaps": len(gaps),
        "untouched": len(first) - len(seen),
        "first_untouched": first.get(next(order, None), ""),
        "last_attempted": last_attempted,
        "open_gaps": ",".join(gaps[i][1] for i in first if i in gaps),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--json",
        action="store_true",
        help="emit bookkeeping counts as UTF-8 JSON",
    )
    cli.add_argument("universe", type=Path)
    cli.add_argument(
        "logs",
        nargs="*",
        type=Path,
        help="optional chronological batches from one pass",
    )
    args = cli.parse_args()
    try:
        summary = progress(args.universe, args.logs)
        if args.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            for key, value in summary.items():
                print(key, value)
    except (ValueError, OSError, csv.Error) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
