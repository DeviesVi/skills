"""Reconcile UTF-8 screening CSVs without assigning investment judgments."""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

STAGES = ("excluded", "inventory", "lead", "checked", "valued")


def rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        names = reader.fieldnames or []
        if len(names) != len(set(names)) or not set(required) <= set(names):
            raise ValueError(f"{path}: need unique headers including {required}")
        for row in reader:
            if None in row or any(not (row[k] or "").strip() for k in required):
                raise ValueError(f"{path}:{reader.line_num}: extra fields or missing {required}")
            yield {k: (v or "").strip() for k, v in row.items()}


def index(path, *required):
    result = {}
    for row in rows(path, ("security", *required)):
        key = row["security"]
        if key in result:
            raise ValueError(f"{path}: duplicate security {key}")
        result[key] = row
    if not result:
        raise ValueError(f"{path}: empty table")
    return result


def audit(universe, decisions, prior=None):
    stocks = index(universe, "issuer", "market", "group")
    results = index(decisions, "stage", "reason")
    errors = []
    previous = {x["issuer"] for x in rows(prior, ("issuer",))} if prior else set()
    for key in sorted(stocks.keys() ^ results.keys()):
        errors.append(f"{key}: {'missing decision' if key in stocks else 'outside universe'}")
    counts = defaultdict(Counter)
    issuers = {}
    for key, stock in stocks.items():
        if key not in results:
            continue
        row = results[key]
        stage = row["stage"]
        if stage not in STAGES:
            errors.append(f"{key}: unknown stage {stage}")
            continue
        required = []
        if stage in ("lead", "checked", "valued"):
            required += ["mechanism", "test"]
        if stage in ("checked", "valued"):
            required += ["evidence", "quality"]
        elif row.get("quality"):
            errors.append(f"{key}: quality verdict before operating check")
        if stage == "valued":
            required += ["price_view", "valuation_basis"]
        elif row.get("price_view"):
            errors.append(f"{key}: price verdict before valuation")
        for field in required:
            if not row.get(field):
                errors.append(f"{key}: missing {field}")
        issuer = stock["issuer"]
        if row.get("prior_update"):
            previous.discard(issuer)
        issuers[issuer] = max(STAGES.index(stage), issuers.get(issuer, 0))
        for group in ("all", "market/" + stock["market"], "group/" + stock["group"]):
            counts[group][stage] += 1
    errors += [f"{issuer}: prior issuer missing update" for issuer in sorted(previous)]
    print("securities", *STAGES, sep="\t")
    for group, dist in sorted(counts.items()):
        print(group, *(dist[k] for k in STAGES), sep="\t")
        if not dist["checked"] + dist["valued"]:
            print("REVIEW no operating check:", group)
    if counts["all"]["inventory"]:
        print("REVIEW untouched securities:", counts["all"]["inventory"])
    levels = Counter(STAGES[level] for level in issuers.values())
    print("issuers by deepest stage", len(issuers), dict(levels))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("universe", type=Path)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("--prior", type=Path)
    args = parser.parse_args()
    try:
        errors = audit(args.universe, args.decisions, args.prior)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")


if __name__ == "__main__":
    main()
