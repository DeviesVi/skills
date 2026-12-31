"""Check the traversal of a frozen roster. Read-only, with no investment logic."""

import argparse
import csv
from datetime import date
from pathlib import Path

from audit_screen import index, rows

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
DECISIONS = {"deepen", "pass", "uncertain", "special", "missing"}


def progress(universe, logs):
    """Check a prefix of distinct issuers. Only a recorded gap can be revisited."""
    listings = index(universe, "issuer")
    first = {}
    for security, record in listings.items():
        first.setdefault(record["issuer"], security)
    order = iter(first)
    seen = set()
    gaps = {}
    for path in logs:
        for entry in rows(path, BASE):
            code, issuer = entry["security"], entry["issuer"]
            if code not in listings or listings[code]["issuer"] != issuer:
                raise ValueError(f"{path}: check listing and issuer for {code}")
            decision = entry["decision"]
            if decision not in DECISIONS:
                raise ValueError(f"{path}: unknown decision for {code}")
            day = date.fromisoformat(entry["read_on"])
            if issuer in seen:
                if issuer not in gaps or decision == "missing" or day < gaps[issuer]:
                    raise ValueError(f"{path}: duplicate or invalid revisit for {code}")
            elif issuer != next(order, None):
                raise ValueError(f"{path}: gap or change of roster order before {code}")
            seen.add(issuer)
            if decision == "missing":
                gaps[issuer] = day
            else:
                if not all(entry.get(k) for k in EVIDENCE):
                    raise ValueError(f"{path}: incomplete reading for {code}")
                if date.fromisoformat(entry["asof"]) > day:
                    raise ValueError(f"{path}: disclosure after reading for {code}")
                gaps.pop(issuer, None)
    return {
        "listings": len(listings),
        "issuers": len(first),
        "attempted": len(seen),
        "read": len(seen) - len(gaps),
        "gaps": len(gaps),
        "untouched": len(first) - len(seen),
        "first_untouched": first.get(next(order, None), ""),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("universe", type=Path)
    cli.add_argument(
        "logs", nargs="+", type=Path, help="chronological batches from one pass"
    )
    args = cli.parse_args()
    try:
        for key, value in progress(args.universe, args.logs).items():
            print(key, value)
    except (ValueError, OSError, csv.Error) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
