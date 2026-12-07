"""Offline proofs for shared prefixes and three independent sales continuations."""

from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from evals.coach import run as model
from evals.coach.x09 import run as seller
from evals.evolution import run

ARMS = ("answer-first", "X09", "X10")


class CommercialSchedule(unittest.TestCase):
    def check_suite(self, suite):
        starts = defaultdict(Counter)
        for trial in range(1, 6):
            jobs = run.schedule(suite, trial)
            self.assertEqual(len(jobs), 40)
            self.assertEqual(len({client.name for client, _, _ in jobs}), 40)
            if suite in seller.SUITES:
                self.assertCountEqual([client for client, _, _ in jobs], seller.SUITES[suite])
            for client, number, order in jobs:
                self.assertEqual(number, trial)
                self.assertCountEqual(order, ARMS)
                starts[client.name][order[0]] += 1
        self.assertEqual(len(starts), 40)
        for counts in starts.values():
            self.assertCountEqual(counts.values(), (2, 2, 1))

    def test_frozen_schedules(self):
        for suite in seller.SUITES:
            with self.subTest(suite=suite):
                self.check_suite(suite)

    def test_indirect_schedule(self):
        self.check_suite("indirect")


class SharedConversation(unittest.TestCase):
    def simulate(self, question, order=ARMS):
        client = replace(
            seller.SUITES["objections"][0],
            opening="Experienced touring rider here. Could I get a quote? I have 55.",
        )
        leave = dict(action="leave", message="No thanks")
        moves = [dict(action="say", message=question), leave, leave, leave] if question else [leave]

        def extract(instructions, schema, payload):
            voucher = "voucher_info" in schema["properties"]["questions"]["items"]["enum"]
            return json.dumps(dict(use="touring", experience="experienced", budget=55,
                                   questions=["voucher_info"] if voucher else [],
                                   about=[], clear=[], decline=False))

        with (
            patch.object(model, "complete", side_effect=extract) as calls,
            patch.object(seller, "decide_with_preference", side_effect=moves) as buyer,
        ):
            triple = run.capture((client, 1, order))
        self.assertEqual(triple["first"], order[0])
        self.assertCountEqual(triple["arms"], ARMS)
        self.assertEqual((calls.call_count, buyer.call_count), (4, 4) if question else (1, 1))
        run.verify(triple)
        return triple

    def test_new_cues_only_expand_x10(self):
        for word, order in (("club", ARMS), ("guild", ARMS[::-1])):
            with self.subTest(word=word):
                triple = self.simulate(f"How do I use that paper from my {word}?", order)
                self.assertEqual(triple["split"], dict(index=1, turn=2))
                for label, row in triple["arms"].items():
                    self.assertEqual(row["clerk"], label)
                    self.assertEqual(row["end"], "buyer_left")
                    self.assertEqual(seller.GUIDE in row["turns"][1]["reply"], label == "X10")

    def test_changed_prefix_and_branch_are_rejected(self):
        triple = self.simulate("Can I use my voucher?")
        for label, row in triple["arms"].items():
            self.assertEqual(seller.GUIDE in row["turns"][1]["reply"], label != "answer-first")
        for index, key in ((0, "reply"), (1, "message")):
            altered = deepcopy(triple)
            altered["arms"]["X10"]["turns"][index][key] = "changed"
            with self.assertRaises(ValueError):
                run.verify(altered)

    def test_no_cue_ties_all_three(self):
        triple = self.simulate(None)
        self.assertIsNone(triple["split"])
        triple["arms"]["X10"]["turns"][0]["reply"] = "changed"
        with self.assertRaises(ValueError):
            run.verify(triple)
