"""Exercise the candidate without a subscription."""
import json
import unittest
from unittest.mock import patch

import providers
from broom import TERM_ANSWERS
from evals.coach.x07 import analyze, audit
from evals.coach import run as base
from evals.coach.x07 import run
from evals.coach.x07.memory import Memory


class ConversationMemory(unittest.TestCase):
    def test_revisions_and_commands_are_history_only(self):
        memory = Memory()
        memory.pending = dict(use="touring", budget=55)
        memory.observe("Touring", "type 'buy alder 55'.")
        memory.observe("redeem guild8", "Guild voucher applied for this visit.")
        memory.pending = dict(clear=["budget"])
        memory.observe("No limit yet", "What is your maximum budget in Galleons?")
        self.assertEqual(memory.events[0]["offered"], ["alder", 55])
        self.assertEqual(memory.events[1], dict(turn=2, rider="redeem guild8", command=True, voucher="applied"))
        self.assertEqual(memory.events[2]["clear"], ["budget"])
        self.assertNotIn("budget", memory.events[2])
        self.assertEqual(Memory().prefix(), "")

    def test_only_prior_public_turns_in_candidate(self):
        client = run.NEGOTIATION[0]
        replies = [dict(action="say", message="What about returns?"), dict(action="leave", message="quit")]
        blank = dict(use=None, experience=None, budget=None, decline=False, clear=[], questions=[], about=[])
        traces = []
        for arm in run.ARMS:
            with patch.object(run, "decide_with_preference", side_effect=replies), patch.object(
                    base, "complete", return_value=json.dumps(blank)) as model:
                row = run.capture((client, arm, 1))
            self.assertEqual(model.call_count, 2)
            self.assertTrue(all(c.args[:2] == (providers.INSTRUCTIONS, providers.SCHEMA)
                                for c in model.call_args_list))
            self.assertEqual(row["end"], "buyer_left")
            traces.append(row["extractions"])
        control, candidate = traces
        self.assertEqual(control[0]["context"], candidate[0]["context"])
        self.assertTrue(candidate[1]["context"].endswith(control[1]["context"]))
        prefix = candidate[1]["context"][:candidate[1]["added_chars"]]
        self.assertIn(client.opening, prefix)
        self.assertNotIn("What about returns?", prefix)
        self.assertNotIn(client.private, prefix)
        self.assertEqual(control[1]["added_chars"], 0)

    def test_schedule(self):
        for suite in run.SUITES:
            for trial in run.TRIALS:
                jobs = run.schedule(suite, trial)
                self.assertEqual(len({(c.name, a) for c, a, _ in jobs}), 80)
                self.assertNotEqual(jobs[0][1], jobs[2][1])
            self.assertNotEqual(run.schedule(suite, 1)[0][1], run.schedule(suite, 2)[0][1])

    def test_public_replay_rejects_future_context(self):
        job = (run.NEGOTIATION[0], "X07", 1)
        with patch.object(run, "decide_with_preference", return_value=dict(action="leave", message="quit")), \
                patch.object(base, "complete", return_value="invalid"):
            row = run.capture(job)
        self.assertEqual(row["end"], "error")
        analyze.replay(job, row)
        row["extractions"][0]["context"] += "future text"
        with self.assertRaises(ValueError):
            analyze.replay(job, row)

    def test_evidence_must_precede_decision(self):
        row = dict(rider="racing-claims-buy", end="booked", error=None,
                   turns=[dict(reply=TERM_ANSWERS["performance"]), dict(reply=TERM_ANSWERS["warranty"])])
        note = dict(met=True, buyer_ok=True, unsupported=False, turn=1)
        self.assertEqual(audit.flags(row, note), ["missing evidence at citation"])

    def test_command_and_last_turn_exposure(self):
        row = dict(turns=[dict(message="catalog"), dict(message="Hello"), dict(message="Bye")],
                   extractions=[dict(validated={}), dict(validated={"decline": True})])
        self.assertEqual([i for i,_ in analyze.extraction_turns(row)], [1, 2])


class PublishedMemoryStudy(unittest.TestCase):
    def test_all_receipts_replay_and_rebuild(self):
        records = {r["id"]:r for r in map(json.loads, (run.ROOT / "evals/reports/experiments.jsonl")
                                         .read_text().splitlines())}
        revisions = set()
        self.assertEqual(set(audit.MARKERS), {c.name for cs in run.SUITES.values() for c in cs})
        for suite in run.SUITES:
            with self.subTest(suite=suite):
                root = run.HERE / suite
                summary, scores = analyze.analyze(suite)
                revisions.add(summary["git"])
                self.assertEqual(summary, json.loads((root / "summary.json").read_text()))
                self.assertEqual(scores, list(map(json.loads, (root / "scores.jsonl").read_text().splitlines())))
                self.assertEqual(analyze.render(suite, scores), (root / "SCORECARD.md").read_text())
                self.assertEqual(audit.screen(suite), json.loads((root / "audit.json").read_text()))
                self.assertEqual(len(summary["paired"]["pair_effects"]), 20)
                record = records["X07-"+suite]
                for arm, metrics in record["arms"].items():
                    totals = summary["totals"][arm]
                    self.assertEqual(metrics, {k:totals[k] for k in metrics})
                    self.assertEqual((totals["visits"], totals["feasible"]), (200, 100))
                    self.assertEqual(totals["memory_calls"] > 0, arm == "X07")
                    self.assertTrue(all(group[arm]["visits"] == 5 for group in summary["groups"]["id"].values()))
                control, candidate = (summary["totals"][a] for a in run.ARMS)
                self.assertAlmostEqual(summary["paired"]["delta"], candidate["g_per_visit"]-control["g_per_visit"])
        self.assertEqual(len(revisions), 1)
