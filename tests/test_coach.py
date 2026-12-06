"""Test the offline coach, experiment isolation, archived measurements and history."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import providers
from evals.coach import analyze, coach, review, run
from evals.coach.x06 import run as revision
from evals.coach.x06 import analyze as revised
from evals.negotiation.cases import NEGOTIATORS
from evals.negotiation.score import grade_round
from evals.run import ROOT


class FixedCoach(unittest.TestCase):
    def test_replay_separates_public_diagnosis_from_outcomes(self):
        receipt = json.loads((run.STUDY / "coach.json").read_text())
        replies = [json.dumps(receipt[k]["output"]) for k in ("diagnosis", "proposal")]
        with patch.object(coach, "complete", side_effect=replies) as model:
            self.assertEqual(coach.propose(), receipt)
        first, second = [json.loads(call.args[2]) for call in model.call_args_list]
        self.assertEqual(set(first), {"prefixes", "principle"})
        self.assertEqual(first["principle"]["id"], "P05")
        for prefix in first["prefixes"]:
            self.assertEqual(set(prefix[-1]), {"buyer"})
            for turn in prefix[:-1]:
                self.assertEqual(set(turn), {"buyer", "seller"})
        self.assertEqual([t[-1]["buyer"] for t in first["prefixes"]][1], "30 Galleons.")
        self.assertEqual(second["diagnosis"], receipt["diagnosis"]["output"])
        self.assertEqual(len(second["feedback"]), 2)

    def test_only_one_instruction_changes(self):
        prompts = run.prompts()
        replacement = json.loads((run.STUDY / "coach.json").read_text())["proposal"]["output"]["replacement"]
        self.assertEqual(prompts["answer-first"], providers.INSTRUCTIONS)
        self.assertNotEqual(prompts["X01"], prompts["answer-first"])
        self.assertEqual(prompts["X01"].replace(replacement, coach.ORIGINAL), providers.INSTRUCTIONS)
        with self.assertRaises(ValueError):
            coach.candidate("change the price")

    def test_probes_replay_through_real_validation_and_shop(self):
        _, _, probes = analyze.read_run(run.STUDY, 0)
        for job, saved in zip(run.schedule(0), probes, strict=True):
            with self.subTest(id=saved["id"], arm=saved["arm"]):
                event, = saved["extractions"]
                with patch.object(run, "complete", return_value=event["raw"]) as model:
                    replay = run.probe(job)
                self.assertEqual(model.call_args.args[:2], (run.prompts()[job[1]], providers.SCHEMA))
                replay["extractions"][0]["seconds"] = event["seconds"]
                self.assertEqual(replay, saved)

    def test_review_joins_only_on_transcript_and_rubric(self):
        row = dict(rider="lesson-best", clerk="X01", seconds=30, end="booked", error=None,
                   turns=[{"message": "Best price?"}, {"message": "buy willow 25"}])
        self.assertEqual(review.key(row), review.key(dict(row, clerk="answer-first", seconds=7)))
        self.assertNotEqual(review.key(row), review.key(dict(row, rider="lesson-below-floor")))
        self.assertNotIn("clerk", review.public_visit(row))
        note = dict.fromkeys(review.FLAGS, True)
        with self.assertRaises(ValueError):
            review.validate(dict(note, turn=2, reason="Too late"), row)

    def test_all_public_turns_replay_from_saved_extractions(self):
        self.check_replay(run.STUDY, run.capture)
        self.check_replay(revision.HERE, revision.capture)

    def check_replay(self, study, capture):
        for trial in range(1, 6):
            receipt = study / f"runs/{trial:03}/visits.jsonl"
            for line in receipt.read_text().splitlines()[1:]:
                saved = json.loads(line)
                client = review.CASES[saved["rider"]]
                with self.subTest(trial=trial, rider=client.name, arm=saved["clerk"]):
                    moves = [{k: t[k] for k in ("action", "message")} for t in saved["turns"][1:]]
                    if saved["error"] and saved["error"].startswith("buyer_provider_error: "):
                        moves.append(RuntimeError(saved["error"].split(": ", 1)[1]))
                    raw = [e.get("raw", RuntimeError(saved["turns"][-1]["reply"]))
                           for e in saved["extractions"]]
                    with patch.object(run, "complete", side_effect=raw), patch.object(
                            run, "decide_with_preference", side_effect=moves):
                        replay = capture((client, saved["clerk"], trial))
                    replay["seconds"] = saved["seconds"]
                    for event, source in zip(replay["extractions"], saved["extractions"], strict=True):
                        event["seconds"] = source["seconds"]
                    self.assertEqual(replay, saved)

    def test_partial_schedule_rejected(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "runs/001/visits.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text('{"trial": 1}\n')
            with self.assertRaisesRegex(ValueError, "incomplete schedule"):
                analyze.read_run(Path(d), 1)

    def test_pair_effects_include_zero_value_visits(self):
        rows = [dict(arm=arm, pair=pair, value=value)
                for pair, arm, value in (("lesson", "X01", 25), ("race", "answer-first", 90))
                for _ in range(10)]
        result = analyze.paired(rows)
        self.assertEqual(result["delta"], -32.5)
        self.assertEqual(result["leave_one_pair_out"], {"lesson": -90, "race": 25})
        self.assertEqual(result["interval95"], [-90, 25])


class PublishedHistory(unittest.TestCase):
    def test_index_links_and_numerators(self):
        path = ROOT / "evals/reports/experiments.jsonl"
        seen = set()
        for row in map(json.loads, path.read_text().splitlines()):
            self.assertNotIn(row["id"], seen)
            if "reference" in row:
                self.assertIn(row["reference"], seen)
            seen.add(row["id"])
            self.assertTrue(row["change"] and row["result"] and row["decision"] and row["runs"])
            links = [v for v in row.values() if isinstance(v, str) and v.startswith("evals/")]
            for link in links + row["runs"]:
                self.assertTrue((ROOT / link).is_file(), link)
            for metrics in row["arms"].values():
                self.assertEqual(metrics["booked"], metrics["earned"] + metrics["unearned"])
                self.assertLessEqual(metrics["earned"], metrics["feasible"])
                self.assertLessEqual(metrics["informed"], metrics["visits"] - metrics["feasible"])

    def test_prior_commercial_totals_match_saved_runs(self):
        path = ROOT / "evals/reports/experiments.jsonl"
        records = {r["id"]: r for r in map(json.loads, path.read_text().splitlines())}
        for identifier in ("001", "002", "003"):
            record = records[identifier]
            for arm, metrics in record["arms"].items():
                rows = []
                for link in record["runs"]:
                    receipt = ROOT / link
                    if identifier == "003":
                        rows.extend(r for r in grade_round(receipt) if r["arm"] == arm)
                    else:
                        rows.extend(json.loads((receipt.parent / "scores.json").read_text())["clients"])
                self.assertEqual(metrics, dict(
                    visits=len(rows), feasible=sum(r["target"] != "leave" for r in rows),
                    earned_g=sum(r["value"] for r in rows), booked=sum(r["booked"] for r in rows),
                    earned=sum(r["outcome"] == "earned_sale" for r in rows),
                    informed=sum(r["outcome"] == "informed_no_sale" for r in rows),
                    unearned=sum(r["outcome"] == "unearned_booking" for r in rows)))

    def test_second_read_covers_changed_decisions_and_exceptions(self):
        self.check_audit(run.STUDY)
        self.check_audit(revision.HERE, revised.SWITCHES)

    def check_audit(self, study, targets=()):
        checked = set(json.loads((study / "audit.json").read_text())["transcript_digests"])
        corrections = json.loads((study / "adjudication.json").read_text())
        rows = list(map(json.loads, (study / "scores.jsonl").read_text().splitlines()))
        self.assertTrue(corrections.keys() <= checked <= {r["transcript_sha256"] for r in rows})
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            different = any(left[k] != right[k] for k in ("outcome", "booked", "value"))
            for r in (left, right):
                if (different or r["id"] in targets or r["trial"] == 1 or r["pair"] == "gift-recipient" or
                        r["id"] in {c.name for c in NEGOTIATORS} or r["unsupported"] or
                        not r["buyer_ok"] or not r["criterion_met"] or r["error"] or
                        r["outcome"] == "unearned_booking"):
                    self.assertIn(r["transcript_sha256"], checked, (r["id"], r["trial"]))

    def test_x01_rebuilds_from_each_receipt(self):
        self.check_rebuild(run.STUDY, run.ARMS, analyze.analyze)

    def test_x06_rebuilds_from_each_receipt(self):
        self.check_rebuild(revision.HERE, revision.ARMS, revised.analyze)

    def check_rebuild(self, study, arms, rebuild):
        summary, scores = rebuild()
        self.assertEqual(summary, json.loads((study / "summary.json").read_text()))
        self.assertEqual(scores, list(map(json.loads, (study / "scores.jsonl").read_text().splitlines())))
        ledger = (ROOT / "evals/reports/experiments.jsonl").read_text()
        record = next(r for r in map(json.loads, ledger.splitlines()) if r["id"] == arms[1])
        self.assertEqual(set(record["arms"]), set(arms))
        for arm, metrics in record["arms"].items():
            self.assertEqual(metrics, {k: summary["totals"][arm][k] for k in metrics})
        self.assertEqual(len(scores), 400)
        self.assertEqual(len(summary["paired"]["pair_effects"]), 20)
        self.assertAlmostEqual(summary["paired"]["delta"],
                               (record["arms"][arms[1]]["earned_g"] - record["arms"]["answer-first"]["earned_g"]) / 200)
