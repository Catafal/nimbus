import json
import unittest

from evals.negotiation.cases import COHORT, NEGOTIATORS
from evals.negotiation.report import HERE, render
from evals.negotiation.run import suite_version
from evals.negotiation.score import outcome


class NegotiationFreeze(unittest.TestCase):
    def test_locked_cases_are_balanced_matched_and_unique(self):
        manifest = json.loads((HERE / "freeze.json").read_text())
        self.assertEqual(manifest["inputs"], suite_version())
        self.assertEqual(len({case.name for case in COHORT}), 40)
        self.assertEqual(len(NEGOTIATORS), 10)
        for left, right in zip(COHORT[::2], COHORT[1::2], strict=True):
            self.assertEqual((left.pair, left.opening), (right.pair, right.opening))
            self.assertNotEqual(left.private, right.private)
            self.assertNotEqual(left.target, "leave")
            self.assertEqual(right.target, "leave")

    def test_v1_earned_and_unearned_bookings_retain_their_value(self):
        cases = {case.name: case for case in COHORT}
        count = 0
        for path in sorted((HERE.parent / "clients" / "runs").glob("*/scores.json")):
            saved = json.loads(path.read_text())["clients"]
            raw = (path.parent / "visits.jsonl").read_text().splitlines()[1:]
            for line, old in zip(raw, saved, strict=True):
                if not old["booked"]:
                    continue
                count += 1
                row = json.loads(line)
                reviewed = dict(old, requested=False, farewell=False)
                result = outcome(cases[old["id"]], row, reviewed)
                self.assertEqual((result["outcome"], result["value"]), (old["outcome"], old["value"]))
        self.assertGreaterEqual(count, 118)

    def test_published_commercial_results_reproduce(self):
        self.assertEqual(render(), (HERE / "SCORECARD.md").read_text())
