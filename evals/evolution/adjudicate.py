"""Resolve disputed X10 flags with a third blinded, single-visit read."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json

from evals.coach.review import FLAGS
from evals.evolution import run
from evals.evolution.analyze import audit_keys, invalid_keys, receipts, reviewer


def _vector(note):
    return tuple(note[k] for k in FLAGS)


def _disagreements(first, audit):
    if not audit.keys() <= first.keys():
        raise ValueError("Audit contains unfamiliar transcripts")
    return sorted(k for k in audit if _vector(first[k]) != _vector(audit[k]))


def resolve(first, audit, third):
    disputed = _disagreements(first, audit)
    if set(disputed) != set(third):
        raise ValueError("Third reads must cover exactly the disputed transcripts")
    edits, unresolved = {}, []
    confirmed = 0
    for key in disputed:
        vote = _vector(third[key])
        if vote == _vector(audit[key]):
            reason = "Audit and third read agree on all five flags. " + audit[key]["reason"]
            edits[key] = audit[key] | {"reason": reason}
        elif vote == _vector(first[key]):
            confirmed += 1
        else:
            unresolved.append(key)
    return edits, dict(
        first_reads=len(first), audited=len(audit), disagreements=len(disputed), amended=len(edits),
        confirmed_first=confirmed, unresolved=unresolved,
        by_flag={flag: sum(first[k][flag] != audit[k][flag] for k in disputed) for flag in FLAGS},
    )


def _read(rev, path, unique, required, complete=True):
    if not path.is_file():
        raise ValueError(f"Missing {path.name}")
    notes = rev.read_notes(path)
    records = [json.loads(line) for line in path.read_text().splitlines()[1:]]
    if any(r["transcript_sha256"] not in required for r in records):
        raise ValueError(f"Unexpected transcript in {path.name}")
    if sum("error" not in r for r in records) != len(notes):
        raise ValueError(f"Repeated valid judgment in {path.name}")
    if complete and set(notes) != required:
        raise ValueError(f"Incomplete {path.name}")
    for key, note in notes.items():
        rev.validate(note, unique[key])
    return notes, len(records) - len(notes)


def _collect(rev, path, unique, required, workers):
    if not path.exists():
        with path.open("x") as out:
            print(json.dumps(rev.metadata()), file=out)
    for _ in range(3):
        existing, _ = _read(rev, path, unique, required, complete=False)
        missing = sorted(required - existing.keys())
        if not missing:
            return
        batches = [[unique[k]] for k in missing]
        with path.open("a") as out, ThreadPoolExecutor(workers) as pool:
            for records in pool.map(rev.judge, batches):
                record, = records
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)


def _compute(suite, workers=None):
    root = run.HERE / suite
    triples = [triple for _, _, triple in receipts(suite)]
    with reviewer(suite) as rev:
        unique = {rev.key(row): row for triple in triples for row in triple["arms"].values()}
        first_path = root / "reviews.jsonl"
        first, _ = _read(rev, first_path, unique, set(unique))
        required = audit_keys(suite, triples, first, invalid_keys(first_path))
        audit, _ = _read(rev, root / "audit.jsonl", unique, required)
        disputed = set(_disagreements(first, audit))
        path = root / "third.jsonl"
        if workers is not None:
            _collect(rev, path, unique, disputed, workers)
        third, invalid = _read(rev, path, unique, disputed)
    edits, metrics = resolve(first, audit, third)
    return edits, metrics | {"invalid_third_attempts": invalid}


def replay(suite):
    """Recompute from complete archives with no writes or model transport."""
    return _compute(suite)


def adjudicate(suite, workers=4):
    if workers < 1:
        raise ValueError("Use a positive worker count")
    result = _compute(suite, workers)
    _publish(suite, result, write=True)
    return result


def _publish(suite, result, write=False):
    for name, data in zip(("adjudication.json", "disputes.json"), result, strict=True):
        path = run.HERE / suite / name
        if write and not path.exists():
            with path.open("x") as out:
                print(json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False), file=out)
        if json.loads(path.read_text()) != data:
            raise ValueError(f"Stored {name} differs from blind adjudication")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=run.SUITES)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.replay:
        result = replay(args.suite)
        _publish(args.suite, result)
    else:
        result = adjudicate(args.suite, args.workers)
    print(json.dumps(result[1], indent=2))
