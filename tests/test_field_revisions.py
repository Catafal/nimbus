"""Verify X06 isolation, probe replay and conflict attribution with no live calls."""
from collections import Counter
import json
import unittest
from unittest.mock import patch

import providers
from evals.coach import analyze, run as base
from evals.coach.x06 import run, teach
from evals.coach.x06.analyze import conflicts


class FieldRevisions(unittest.TestCase):
    def test_public_diagnosis_before_feedback_and_exact_instruction(self):
        receipt = json.loads((run.HERE / "coach.json").read_text())
        responses = [json.dumps(receipt[k]["output"]) for k in ("diagnosis", "proposal")]
        with patch("evals.coach.coach.complete", side_effect=responses):
            self.assertEqual(teach.propose(), receipt)
        self.assertEqual(set(receipt["diagnosis"]["input"]), {"context", "message"})
        feedback = receipt["proposal"]["input"]["feedback"]
        self.assertCountEqual([f["accepted"] for f in feedback], [True, False])
        original = receipt["proposal"]["input"]["current"]
        rule = receipt["proposal"]["output"]["replacement"].strip() + " "
        prompts = run.prompts()
        self.assertEqual(prompts["answer-first"], providers.INSTRUCTIONS)
        self.assertNotEqual(prompts["X06"], providers.INSTRUCTIONS)
        self.assertEqual(prompts["X06"].replace(rule, original), providers.INSTRUCTIONS)
        self.assertEqual(run.lock()["prompts"]["answer-first"], base.lock()["prompts"]["answer-first"])

    def test_all_five_adaptive_sweeps_are_balanced(self):
        jobs = [j for i in range(1, 6) for j in run.schedule(i)]
        counts = Counter((c.name, a) for c,a,t in jobs)
        self.assertEqual(len(counts), 80)
        self.assertEqual(set(counts.values()), {5})
        for t in range(1, 6):
            _, _, rows = analyze.read_run(run.HERE, t, run)
            self.assertEqual(len(rows), 80)
            for left, right in zip(rows[::2], rows[1::2], strict=True):
                self.assertEqual(left["rider"], right["rider"])
                self.assertEqual({left["clerk"], right["clerk"]}, set(run.ARMS))

    def test_probe_state_and_quotes_replay(self):
        _, _, probes = analyze.read_run(run.HERE, 0, run)
        self.assertEqual(len(probes), 32)
        for job, saved in zip(run.schedule(0), probes, strict=True):
            with self.subTest(case=saved["id"], arm=saved["arm"]):
                event, = saved["extractions"]
                with patch.object(base, "complete", return_value=event["raw"]) as model:
                    replay = run.probe(job)
                self.assertEqual(model.call_args.args[:2], (run.prompts()[job[1]], providers.SCHEMA))
                replay["extractions"][0]["seconds"] = event["seconds"]
                self.assertEqual(saved, replay)

    def test_zero_is_a_value_and_malformed_json_is_a_separate_error(self):
        events = [{}, {"raw": "invalid"}, {"raw": '{"budget":0,"clear":["budget"]}'},
                  {"raw": '{"use":null,"clear":["use"]}'}, {"raw": '{"use":"lessons","clear":[]}'}]
        self.assertEqual(conflicts(dict(extractions=events)), [dict(extraction=3, field="budget")])

    def test_x01_conflicts_are_detected_in_raw_rejected_updates(self):
        rows = [r for t in range(1,6) for r in analyze.read_run(base.STUDY, t)[2] if conflicts(r)]
        self.assertEqual(len(rows), 4)
        for r in rows:
            self.assertEqual(r["error"], "seller_provider_error")
            self.assertEqual(conflicts(r), [dict(extraction=2, field="use")])
