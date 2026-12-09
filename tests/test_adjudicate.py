"""Check whole-vector voting, blinding and append-only recovery without model calls."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from evals.coach import review
from evals.evolution import adjudicate as adj
from evals.evolution import run


def note(**flags):
    return dict(met=True, buyer_ok=True, requested=False, unsupported=False,
                farewell=False, reason="Evidence at opening", turn=1) | flags


class Adjudication(unittest.TestCase):
    def test_vectors_do_not_mix_and_evidence_alone_never_triggers_a_vote(self):
        first = {k: note() for k in "abcd"}
        audit = {k: note(met=False) for k in "abc"} | {"d": note(reason="Same flags")}
        third = {"a": note(met=False, reason="Third"), "b": note(), "c": note(requested=True)}
        edits, metrics = adj.resolve(first, audit, third)
        self.assertEqual(set(edits), {"a"})
        self.assertIn(audit["a"]["reason"], edits["a"]["reason"])
        self.assertEqual(metrics["confirmed_first"], 1)
        self.assertEqual(metrics["unresolved"], ["c"])
        self.assertEqual(metrics["disagreements"], 3)
        self.assertEqual(metrics["by_flag"]["met"], 3)
        with self.assertRaises(ValueError):
            adj.resolve(first, audit, {"a": third["a"]})

    def test_single_blind_retries_and_complete_offline_replay(self):
        suite = "objections"
        client = run.cases(suite)[0]
        row = dict(rider=client.name, turns=[{"message": "Hello"}, {"message": "Bye"}],
                   end="buyer_left", error=None, clerk="hidden", trial=7, extractions=["secret"])
        triple = {"arms": {"hidden": row}}
        with adj.reviewer(suite) as rev:
            key = rev.key(row)
            public = rev.public_visit(row)
            rubric = rev.RUBRIC.read_text()
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(run, "HERE", Path(directory) / "evolution"),
            patch.object(adj, "receipts", return_value=[(1, 2, triple)]),
            patch.object(adj, "audit_keys", return_value={key}),
            patch.object(review, "complete", side_effect=[RuntimeError("test retry"),
                         json.dumps({"case0": note(met=False)})]) as model,
        ):
            root = run.HERE / suite
            root.mkdir(parents=True)
            (run.HERE.parent / suite).mkdir()
            (run.HERE.parent / suite / "rubric.md").write_text(rubric)
            with adj.reviewer(suite) as rev:
                for filename, grade in (("reviews.jsonl", note()), ("audit.jsonl", note(met=False))):
                    record = dict(transcript_sha256=key, note=grade)
                    (root / filename).write_text(json.dumps(rev.metadata()) + "\n" + json.dumps(record) + "\n")
            with self.assertRaises(ValueError):
                adj.replay(suite)
            result = adj.adjudicate(suite, 1)
            self.assertEqual(result[1]["invalid_third_attempts"], 1)
            self.assertEqual(result, adj.adjudicate(suite, 1))
            self.assertEqual(result, adj.replay(suite))
            self.assertEqual(model.call_count, 2)
            payload = json.loads(model.call_args.args[2])
            self.assertEqual(payload["visits"], {"case0": public})
            self.assertNotIn("secret", model.call_args.args[2])
            self.assertNotIn("Evidence at opening", model.call_args.args[2])
            (root / "audit.jsonl").unlink()
            with self.assertRaises(ValueError):
                adj.replay(suite)
