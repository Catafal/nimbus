"""Blind and deduplicate public transcripts. Resume only missing judgments."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
from unittest.mock import patch

from evals.coach import review
from evals.validation.run import HERE, cases


@contextmanager
def reviewer(phase):
    with (
        patch.object(review, "CASES", {c.name: c for c in cases(phase)}),
        patch.object(review, "RUBRIC", HERE / "rubric.md"),
    ):
        yield review


def receipts(phase):
    for trial in range(1, 6):
        source = HERE / phase / f"{trial:03}.jsonl"
        for line, raw in enumerate(source.read_text().splitlines()[1:], 2):
            yield trial, line, json.loads(raw)


def judge(phase, workers):
    path = HERE / phase / "reviews.jsonl"
    with reviewer(phase) as rev:
        existing = rev.read_notes(path)
        unique = {rev.key(row): row for _, _, pair in receipts(phase) for row in pair["arms"].values()}
        pending = [unique[k] for k in sorted(unique.keys() - existing.keys())]
        groups = [pending[i : i + 4] for i in range(0, len(pending), 4)]
        with path.open("a") as f, ThreadPoolExecutor(workers) as pool:
            if not f.tell():
                print(json.dumps(rev.metadata()), file=f, flush=True)
            for batch in pool.map(rev.judge, groups):
                for record in batch:
                    print(json.dumps(record), file=f, flush=True)
                print(len(batch), "reviewed", sum("error" in r for r in batch), "invalid", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["aa", "holdout"])
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    judge(args.phase, args.workers)
