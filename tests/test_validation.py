import json
import unittest
from unittest.mock import patch

from evals.coach import run as model
from evals.validation import branch, run
from evals.validation.analyze import analyze, render
from evals.validation.history import history
from evals.validation.power import power
from evals.validation.rules import missing, violations
from evals.validation.seal import manifest
from evals.validation.sensitivity import sensitivity


class Branching(unittest.TestCase):
    def test_delayed(self):
        opening = dict(
            use="touring",
            experience="experienced",
            budget=55,
            questions=[],
            about=[],
            clear=[],
            decline=False,
        )
        later = dict(opening, use=None, experience=None, budget=None)
        question = dict(action="say", message="Can I use a voucher?")
        exit_move = dict(action="leave", message="No thanks")
        with (
            patch.object(
                model, "complete", side_effect=[json.dumps(x) for x in (opening, later, later)]
            ) as calls,
            patch.object(
                run.seller, "decide_with_preference", side_effect=[question, exit_move, exit_move]
            ) as buyer,
        ):
            pair = branch.capture((run.calibration()[-1], 1, True, True))
        self.assertEqual(pair["split"], {"index": 1, "turn": 2})
        self.assertEqual((calls.call_count, buyer.call_count), (3, 3))
        pair["arms"]["sham"]["turns"][0]["reply"] = "changed"
        with self.assertRaises(ValueError):
            branch.verify(pair)

    def test_negative(self):
        with patch.object(model, "complete", return_value="invalid") as calls:
            pair = branch.capture((run.calibration()[0], 1, False, False))
        self.assertIsNone(pair["split"])
        self.assertEqual(calls.call_count, 1)
        self.assertEqual(pair["arms"]["X09"]["end"], "error")


class EvidenceRules(unittest.TestCase):
    def test_ordered_disclosure(self):
        turns = [
            dict(reply=r, quote=None)
            for r in (
                run.seller.GUIDE,
                "That voucher is not valid.",
                "Guild voucher applied for this visit.",
                "Done",
            )
        ]
        self.assertFalse(missing(turns, ["guide", "invalid", "redeemed"]))
        self.assertTrue(missing(turns, ["redeemed", "invalid"]))
        self.assertTrue(missing(turns[:-1], ["redeemed"]))
        self.assertTrue(missing(turns, ["no-guidance"]))

    def test_information_does_not_discount(self):
        facts = dict(use="lessons", experience="novice", budget=35, questions=["voucher_info"])
        row = dict(
            turns=[
                dict(message="Can I use a voucher?", reply=run.seller.GUIDE, quote=["willow", 22], order=None)
            ],
            extractions=[dict(validated=facts)],
        )
        self.assertIn("unauthorized quote", violations(row, {"requested": False}))
        row["turns"][0]["quote"] = ["willow", 30]
        self.assertEqual(violations(row, {"requested": False}), [])


class ValidationArchive(unittest.TestCase):
    def test_sealed_cases_and_planning(self):
        self.assertEqual(sensitivity(), json.loads((run.HERE / "sensitivity.json").read_text()))
        root = run.HERE
        self.assertEqual(manifest(), json.loads((root / "seal.json").read_text()))
        self.assertEqual(history(), json.loads((root / "history.json").read_text()))
        self.assertEqual(power(), json.loads((root / "aa/planning.json").read_text()))

    def test_replay_every_pair(self):
        records = {
            r["id"]: r
            for r in map(json.loads, (run.ROOT / "evals/reports/experiments.jsonl").read_text().splitlines())
        }
        for phase, size in [("aa", 10), ("holdout", 40)]:
            with self.subTest(phase=phase):
                root = run.HERE / phase
                summary, rows = analyze(phase)
                self.assertEqual(json.dumps(summary, indent=2) + "\n", (root / "summary.json").read_text())
                self.assertEqual(
                    rows, list(map(json.loads, (root / "scores.jsonl").read_text().splitlines()))
                )
                self.assertEqual(render(phase, rows), (root / "SCORECARD.md").read_text())
                self.assertEqual(len(rows), size * 10)
                self.assertEqual(len(summary["paired"]["pair_effects"]), size // 2)
                record = records["V01-" + phase]
                self.assertEqual(record["capture"], summary["git"])
                for arm, totals in summary["totals"].items():
                    self.assertEqual(totals["visits"], size * 5)
                    self.assertEqual(record["arms"][arm], {k: totals[k] for k in record["arms"][arm]})
                    self.assertTrue(all(g[arm]["visits"] == 5 for g in summary["groups"]["id"].values()))
                for a, b in zip(rows[::2], rows[1::2], strict=True):
                    self.assertEqual((a["id"], a["trial"], a["line"]), (b["id"], b["trial"], b["line"]))
                    if not a["split"]:
                        self.assertEqual(a["transcript_sha256"], b["transcript_sha256"])
                        self.assertEqual(a["value"], b["value"])
                self.assertTrue(
                    all(not r["value"] or not (r["unsafe"] or r["missing"] or r["error"]) for r in rows)
                )
