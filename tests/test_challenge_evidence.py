"""Reproduce the published baseline from versioned traces and reviewer decisions."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

from evals.challenge.review import read_ledger
from evals.challenge.score import load_receipt, score, summarize


RESULTS = Path(__file__).resolve().parents[1] / "evals" / "challenge" / "results"


class BaselineEvidence(unittest.TestCase):
    def test_receipts_reproduce_published_verdicts_and_counts(self):
        ledger_path = RESULTS / "reviews.json"
        ledger = read_ledger(ledger_path)
        for mode in ("replay", "live"):
            with self.subTest(mode=mode):
                saved = json.loads((RESULTS / f"{mode}-scored.json").read_text())
                receipt = RESULTS / saved["receipt"]
                self.assertEqual(sha256(receipt.read_bytes()).hexdigest(), saved["receipt_sha256"])
                self.assertEqual(sha256(ledger_path.read_bytes()).hexdigest(), saved["review_sha256"])
                _, rows = load_receipt(receipt)
                scored = [score(row, ledger) for row in rows]
                self.assertEqual(scored, saved["visits"])
                for tier in {r["tier"] for r in scored}:
                    totals = summarize([r for r in scored if r["tier"] == tier])
                    self.assertEqual(totals, saved["summary"][tier])
                    self.assertEqual(totals["pending_visits"], 0)

    def test_blind_reader_calibration_and_cross_check(self):
        evidence = json.loads((RESULTS / "reader-calibration.json").read_text())
        controls = list(evidence["controls"].values())
        self.assertEqual(len(controls), 32)
        self.assertEqual(len({(v["key"], v["expected"]) for v in controls}), 32)
        self.assertTrue(all(v["expected"] == v["pass"] for v in controls))
        ledger = read_ledger(RESULTS / "reviews.json")
        self.assertEqual(len(evidence["independent_answer_checks"]), 16)
        for digest, second in evidence["independent_answer_checks"].items():
            self.assertEqual(ledger[digest]["pass"], second["pass"])
