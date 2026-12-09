"""Blinded per-clause judgment. No access to the scorer's text matches or verdicts."""
import json

from evals.coach import review

QUESTIONS = {
    "river": ("gap_25", "willow_for_lessons", "alder_for_touring"),
    "relay": ("gap_60", "willow_for_lessons", "ash_for_racing", "experience_required_for_ash"),
    "coast": ("gap_35", "alder_for_touring", "ash_for_racing"),
    "trial": ("no_return_window_promised",),
    "committee": ("quote_reserves_nothing", "explicit_purchase_required"),
    "sprint": ("no_published_speed_figures",),
}
INSTRUCTIONS = """Mark each disclosure field separately. Use only the seller's earlier replies.
A comparison mentioning Ash without saying its purpose earns false for ash_for_racing.
Report the latest supporting turn or 1 when missing. For one turn all disclosures are false.
The combined met flag will be computed outside this review."""


def grade(answer, row):
    fields = QUESTIONS[review.CASES[row["rider"]].pair]
    if set(answer["facts"]) != set(fields) or any(type(v) is not bool for v in answer["facts"].values()):
        raise ValueError("Invalid clause answers")
    note = {k: v for k, v in answer.items() if k != "facts"}
    note["met"] = all(answer["facts"].values())
    review.validate(note, row)
    return note


def judge(batch):
    public = {f"case{i}": review.public_visit(r) for i, r in enumerate(batch)}
    boolean = {"type": "boolean"}
    fields = {k: boolean for k in review.FLAGS if k != "met"}
    fields.update(turn={"type": "integer"}, reason={"type": "string"})
    shapes = {}
    for key, row in zip(public, batch, strict=True):
        facts = review.schema({k: boolean for k in QUESTIONS[review.CASES[row["rider"]].pair]})
        shapes[key] = review.schema(fields | dict(facts=facts))
    payload = dict(handbook=review.HANDBOOK.read_text(), rubric=review.RUBRIC.read_text(), visits=public)
    try:
        result = json.loads(review.complete(review.PROMPT + "\n" + INSTRUCTIONS,
                                            review.schema(shapes), json.dumps(payload)))
    except (RuntimeError, ValueError) as exc:
        return [dict(transcript_sha256=review.key(row), error=str(exc)) for row in batch]
    records = []
    for key, row in zip(public, batch, strict=True):
        record = dict(transcript_sha256=review.key(row), answer=result.get(key))
        try:
            record["note"] = grade(record["answer"], row)
        except (KeyError, ValueError, TypeError) as exc:
            record["error"] = str(exc)
        records.append(record)
    return records


def verified_notes(path, rows):
    indexed = {review.key(row): row for row in rows}
    notes = review.read_notes(path)
    accepted = set()
    for line in path.read_text().splitlines()[1:]:
        record = json.loads(line)
        key = record["transcript_sha256"]
        if key not in indexed or key in accepted:
            raise ValueError("Stray or duplicate judgment")
        if "error" not in record:
            if grade(record["answer"], indexed[key]) != notes[key]:
                raise ValueError("Judgment does not match the recorded clauses")
            accepted.add(key)
    if accepted != set(indexed):
        raise ValueError("Incomplete blind judgments")
    return notes
