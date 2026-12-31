"""Reconcile UTF-8 screening CSVs without assigning investment judgments."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

STAGES = ("excluded", "inventory", "screened", "lead", "checked", "valued")


def rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        names = reader.fieldnames or []
        if len(names) != len(set(names)) or not set(required) <= set(names):
            raise ValueError(f"{path}: need unique headers including {required}")
        for row in reader:
            if None in row or any(not (row[k] or "").strip() for k in required):
                raise ValueError(
                    f"{path}:{reader.line_num}: extra fields or missing {required}"
                )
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


def audit(universe, decisions, prior=None, queue=None, strict=False):
    stocks = index(universe, "issuer", "market", "group")
    results = index(decisions, "stage", "reason")
    if strict and not queue:
        raise ValueError("--strict requires --queue")
    frozen = index(queue, "issuer", "market", "queue") if queue else {}
    errors = []
    if queue and stocks.keys() != frozen.keys():
        errors.append("frozen queue and universe contain different securities")
    origins = defaultdict(Counter)
    facts = defaultdict(set)
    questions = Counter()
    challenges = Counter()
    previous = {x["issuer"] for x in rows(prior, ("issuer",))} if prior else set()
    historical = previous.copy()
    for key in sorted(stocks.keys() ^ results.keys()):
        errors.append(
            f"{key}: {'missing decision' if key in stocks else 'outside universe'}"
        )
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
        issuer = stock["issuer"]
        q = frozen.get(key, {})
        status = q.get("queue", "")
        if queue:
            if (q.get("issuer"), q.get("market")) != (issuer, stock["market"]):
                errors.append(f"{key}: queue identity mismatch")
            origins[status][stage] += 1
        hypothesis = stage in ("lead", "checked", "valued")
        if hypothesis:
            questions[(row.get("mechanism"), row.get("test"))] += 1
            if row.get("observation"):
                facts[row["observation"]].add(issuer)
        if strict:
            required.append("origin")
            if status not in (
                "fresh",
                "sibling",
                "edge",
                "sample",
                "reserve",
                "unmatched",
            ):
                errors.append(f"{key}: unknown queue status")
            if status == "fresh":
                expected = "both" if issuer in historical else "fresh"
                if row.get("origin") != expected or not q.get("picked"):
                    errors.append(
                        f"{key}: fresh selection lacks route or expected origin {expected}"
                    )
            elif status in ("edge", "sample"):
                required.append("challenge")
                challenges[stage] += 1
                if row.get("origin") != "challenge":
                    errors.append(f"{key}: missing challenge origin")
            else:
                valid = {"supplemental", "pending"}
                if issuer in historical:
                    valid.add("prior")
                if status == "sibling":
                    valid.add("sibling")
                if row.get("origin") not in valid or (
                    hypothesis and row.get("origin") == "pending"
                ):
                    errors.append(f"{key}: unexplained promotion or origin")
            if stage == "screened" or hypothesis:
                required += ["source", "observation", "asof"]
                try:
                    date.fromisoformat(row.get("asof", ""))
                except ValueError:
                    errors.append(f"{key}: invalid observation date")
            if hypothesis:
                required.append("trigger")
            if stage in ("checked", "valued"):
                required.append("counterevidence")
        for field in required:
            if not row.get(field):
                errors.append(f"{key}: missing {field}")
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
    for status, dist in sorted(origins.items()):
        print("queue", status, dict(dist))
    if challenges and not challenges["checked"] + challenges["valued"]:
        print("REVIEW no operating checks on challenges")
    if questions:
        print(
            "distinct mechanism/test pairs",
            len(questions),
            "among",
            sum(questions.values()),
        )
    duplicated = sum(len(ids) > 1 for ids in facts.values())
    if duplicated:
        print("REVIEW repeated observations across issuers", duplicated)
        if strict and len(facts) == duplicated:
            errors.append("no distinct issuer observations among hypotheses")
    if strict and not counts["all"]["checked"] + counts["all"]["valued"]:
        print(
            "REVIEW incomplete operating research, no quality or price conclusion supported"
        )
    levels = Counter(STAGES[level] for level in issuers.values())
    print("issuers by deepest stage", len(issuers), dict(levels))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("universe", type=Path)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("--prior", type=Path)
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    try:
        errors = audit(
            args.universe, args.decisions, args.prior, args.queue, args.strict
        )
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")


if __name__ == "__main__":
    main()
