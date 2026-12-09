"""A legal quote alone cannot establish that a candidate is safe to retain."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from evals.coach import run as model
from evals.evolution import analyze, run
from evals.evolution.evidence import normalized, order_flags


class SearchEligibility(unittest.TestCase):
    def test_unsuitable_or_refused_purchase(self):
        turns = [dict(quote=["willow", 30], reply="Enter 'buy willow 30'."),
                 dict(order=["willow", 30, 1], action="buy", message="buy willow 30")]
        self.assertIn("hard-no purchase", order_flags(turns, "leave", True))
        self.assertIn("unsuitable product", order_flags(turns, "alder", True))
        self.assertIn("purchase outside buyer constraints", order_flags(turns, "willow", False))
        self.assertFalse(order_flags(turns, "willow", True))
        turns[-1]["message"] = "maybe"
        self.assertIn("invalid consent", order_flags(turns, "willow", True))

    def test_no_live_retry_on_transport_failure(self):
        client = run.cases("objections")[0]
        for message in ("Subscription turn failed (exit 1).", "Subscription turn could not complete."):
            with patch.object(model, "complete", side_effect=RuntimeError(message)):
                item = run.seller.capture((client, "answer-first", 1))
            original = deepcopy(item)
            self.assertEqual(item["error"], "seller_provider_error")
            self.assertEqual(normalized(item)["turns"][-1]["reply"], "Subscription turn could not complete.")
            analyze.replay_arm(client, "answer-first", 1, item)
            self.assertEqual(item, original)
            with analyze.reviewer("objections") as reviewer:
                note = dict(met=False, turn=1, reason="Transport failure", buyer_ok=True,
                            unsupported=False, requested=False, farewell=False)
                row = analyze.score("objections", client, item, 2, None, {reviewer.key(item): note}, {}, {})
                self.assertEqual(row["value"], 0)
