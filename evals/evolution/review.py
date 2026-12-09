"""Blind first and second reads of X10 conversations. Resume only missing judgments."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json

from evals.evolution import run
from evals.evolution.analyze import audit_keys, invalid_keys, receipts, reviewer


def judge(suite, workers, audit=False):
    root = run.HERE / suite
    first = root / "reviews.jsonl"
    path = root / "audit.jsonl" if audit else first
    triples = [triple for _, _, triple in receipts(suite)]
    with reviewer(suite) as rev:
        unique = {rev.key(row): row for triple in triples for row in triple["arms"].values()}
        required = set(unique)
        if audit:
            notes = rev.read_notes(first)
            if set(notes) != required:
                raise ValueError("Complete the first read before auditing")
            required = audit_keys(suite, triples, notes, invalid_keys(first))
        existing = rev.read_notes(path)
        if not existing.keys() <= required <= unique.keys():
            raise ValueError("Review keys do not match this study")
        # A fresh order prevents the second read from inheriting the first batch composition.
        pending = [unique[k] for k in sorted(required - existing.keys(), key=lambda k: k[::-1] if audit else k)]
        batches = [pending[i:i + 4] for i in range(0, len(pending), 4)]
        missing = len(pending)
        with path.open("a") as out, ThreadPoolExecutor(workers) as pool:
            if not out.tell():
                print(json.dumps(rev.metadata()), file=out, flush=True)
            for records in pool.map(rev.judge, batches):
                for record in records:
                    print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
                    missing -= int("error" not in record)
                print(path.name, len(records), "reviewed", sum("error" in r for r in records), "invalid", flush=True)
        print(path.name, len(required), "required", missing, "missing", flush=True)
        return missing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=run.SUITES)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Use a positive number of workers")
    judge(args.suite, args.workers, args.audit)
