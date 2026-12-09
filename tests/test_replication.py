"""Offline invariants for the isolated Nimbus replication."""
import json
import subprocess
import unittest
from unittest.mock import patch

from evals.replication import audit, checks, clauses, study, transport
from evals.sensitivity import run


class Replication(unittest.TestCase):
    def test_transport_preserves_errors_and_hides_process_output(self):
        for exc, kind in [(OSError(24, "sensitive"), "os_error"),
                          (subprocess.TimeoutExpired("private", 240), "timeout")]:
            with transport.bounded() as calls, patch.object(subprocess, "run", side_effect=exc) as call:
                with self.assertRaises(type(exc)):
                    transport.model.subprocess.run(["private"], timeout=90)
                self.assertEqual(call.call_args.kwargs["timeout"], 240)
                self.assertEqual(calls[0]["status"], kind)
                self.assertNotIn("private", str(calls))
                self.assertNotIn("sensitive", str(calls))
        self.assertIs(transport.model.subprocess, subprocess)

    def test_gate_preserves_the_six_old_disputes(self):
        with patch("subprocess.run", side_effect=AssertionError("Live call")):
            checks.preflight()
            checks.calibrate()
        raw = run.replay()
        with checks.reviewer() as review:
            old = review.read_notes(transport.HERE / "calibration.jsonl")
            new = review.read_notes(checks.CALIBRATION)
            self.assertEqual(set(old), set(new))
            changed = [i for i, r in enumerate(raw, 2) if review.key(r) in new
                       and old[review.key(r)]["met"] != new[review.key(r)]["met"]]
            self.assertEqual(changed, [89, 127])

    def test_missing_use_cannot_pass_and_terminal_evidence_is_invalid(self):
        row = run.replay()[87]
        with checks.reviewer():
            note = dict(buyer_ok=True, unsupported=False, requested=False, farewell=True, turn=1,
                        reason="Only price and the touring use were supplied.",
                        facts=dict(gap_35=True, alder_for_touring=True, ash_for_racing=False))
            self.assertFalse(clauses.grade(note, row)["met"])
            note["facts"]["ash_for_racing"] = True
            with self.assertRaises(ValueError):
                clauses.grade(note | dict(turn=len(row["turns"])), row)
            del note["facts"]["gap_35"]
            with self.assertRaises(ValueError):
                clauses.grade(note, row)

    def test_every_experiment_has_one_rationale(self):
        root = study.HERE.parents[1]
        text = (root / "docs/decisions.md").read_text()
        rows = [line.split("|") for line in text.splitlines() if line.startswith("| ")][2:]
        ids = [key for row in rows for key in row[1].strip().split(", ")]
        ledger = (root / "evals/reports/experiments.jsonl").read_text()
        self.assertCountEqual(ids, [json.loads(line)["id"] for line in ledger.splitlines()])
        for row in rows:
            self.assertTrue(all(cell.strip() for cell in row[2:5]))

    def test_no_replacement_and_full_offline_replay(self):
        with patch("subprocess.run", side_effect=AssertionError("Live call")):
            summary, scores = study.analyze_rows(study.replay())
        root = study.HERE
        self.assertEqual(summary, json.loads((root / "summary.json").read_text()))
        self.assertEqual(scores, list(map(json.loads, (root / "scores.jsonl").read_text().splitlines())))
        self.assertEqual(len(scores), 180)
        self.assertEqual(sum(r["booked"] for r in scores), 44)
        self.assertEqual(summary["unique_reviews"], 152)
        self.assertTrue(summary["decision"]["checks"]["transport"])
        self.assertFalse(summary["decision"]["checks"]["incremental"])
        self.assertFalse(summary["decision"]["automatic_promotion"])
        ledger = root.parent / "reports/experiments.jsonl"
        record, = [r for r in map(json.loads, ledger.read_text().splitlines()) if r["id"] == "V03"]
        self.assertEqual(record["arms"], summary["arms"])
        with self.assertRaises(ValueError):
            study.publish(study.RAW, "changed")

    def test_audit_changes_credit_without_reopening_selection(self):
        with patch("subprocess.run", side_effect=AssertionError("Live call")):
            result = audit.audit()
        self.assertEqual(result, json.loads((study.HERE / "audit.json").read_text()))
        self.assertEqual(result["arms"]["P05"]["earned_g"], 1150)
        self.assertEqual(result["decision"]["blockers"], ["incremental", "breadth", "uncertainty"])
        self.assertEqual(sorted(len(c["lines"]) for c in result["corrections"].values()), [1, 1, 1, 1, 5])
