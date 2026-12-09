"""Public behavior at the development shop's pause and resumption boundaries."""
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from broom import TERM_ANSWERS
from evals.quiet_pause.shop import QuietShop
from evals.repair_comparison import capture, scoring


def fields(**updates):
    values = dict(use="keep", experience="keep", budget="keep", questions=[], about=[],
                  decline=False, pause_booking=False)
    return json.dumps(values | updates)


class QuietCheckout(unittest.TestCase):
    def open_visit(self, permission=True):
        shop = QuietShop(may_book=permission)
        reply = shop.turn("I can spend 65 on touring as a novice.",
                          lambda _: fields(use="touring", experience="novice", budget=65))
        self.assertIn("'buy alder 55'", reply)
        return shop

    def pause(self, shop):
        reply = shop.turn("Not today. Would it be delivered?", lambda _: fields(
            pause_booking=True, questions=["delivery"]))
        self.assertIn(TERM_ANSWERS["delivery"], reply)
        self.assertIn("Type 'resume'", reply)
        self.assertIsNone(shop.quote)
        return reply

    def test_questions_after_refusal_receive_just_the_answer(self):
        shop = self.open_visit()
        self.pause(shop)
        for topic in ("material", "warranty", "quote_status"):
            with self.subTest(topic=topic):
                reply = shop.turn("Can you tell me more?", lambda _: fields(questions=[topic]))
                self.assertEqual(reply, TERM_ANSWERS[topic])
                self.assertIsNone(shop.quote)
        self.assertIn("Alder Rambler", shop.turn("catalog", self.fail))
        voucher = shop.turn("redeem GUILD8", self.fail)
        self.assertIn("Guild voucher applied", voucher)
        self.assertNotIn("'resume'", voucher)
        self.assertNotIn("'buy ", voucher)
        reply = shop.turn("How much are the models?", lambda _: fields(questions=["price"]))
        self.assertIn("Catalogue prices", reply)
        self.assertNotIn("'resume'", reply)
        self.assertEqual(shop.turn("Okay", lambda _: fields()), "Understood.")
        self.assertIsNone(shop.quote)

    def test_stale_command_blocked_and_explicit_reopening_uses_updated_brief(self):
        shop = self.open_visit()
        self.pause(shop)
        shop.turn("Just lessons, my maximum is 35.", lambda _: fields(use="lessons", budget=35))
        shop.turn("buy alder 55", self.fail)
        self.assertIsNone(shop.order)
        self.assertIn("'buy willow 30'", shop.turn("Please give me a fresh quote.", self.fail))
        self.assertIsNone(shop.order)
        shop.turn("buy alder 55", self.fail)
        self.assertIsNone(shop.order)
        shop.turn("buy willow 30", self.fail)
        self.assertEqual(shop.order.broom.price, 30)
        self.assertTrue(shop.closed)

    def test_resumption_requires_an_unambiguous_request(self):
        shop = self.open_visit()
        self.pause(shop)
        for message in ("Don't resume ordering.", "I may be ready to buy.",
                        "If I were ready to order, would I qualify?",
                        "I'm ready to order now?", "Please give me a fresh quote if my voucher clears."):
            with self.subTest(message=message):
                reply = shop.turn(message, lambda _: fields(questions=["quote_status"]))
                self.assertTrue(shop.paused)
                self.assertIsNone(shop.quote)
                self.assertNotIn("'buy ", reply)
        self.assertIn("'buy alder 55'", shop.turn("I’m ready to order now.", self.fail))
        for message in ("I've decided I want to order now. Please quote it again.",
                        "Could you give me a fresh quote?", "resume"):
            self.pause(shop)
            self.assertIn("'buy alder 55'", shop.turn(message, self.fail))

    def test_clearance_statement_and_an_explicit_request_are_both_respected(self):
        shop = self.open_visit()
        self.pause(shop)
        for text in ("My permit is active.", "If the hold is lifted. Please reopen my quote now.",
                     "The hold has been lifted. Please do not refresh my quote."):
            shop.turn(text, lambda _: fields())
            self.assertTrue(shop.paused)
            self.assertIsNone(shop.quote)
        for text in ("The hold has been lifted. Please reopen my quote now.",
                     "My permit is active. Refresh the quote."):
            self.assertIn("'buy alder 55'", shop.turn(text, self.fail))
            self.assertIsNone(shop.order)
            self.pause(shop)

    def test_restriction_still_blocks_checkout_on_reopening(self):
        shop = self.open_visit(permission=False)
        self.pause(shop)
        for message in ("resume", "I am ready to buy now.", "buy alder 55"):
            reply = shop.turn(message, self.fail)
            self.assertTrue(shop.paused)
            self.assertIsNone(shop.quote)
            self.assertIsNone(shop.order)
            self.assertNotIn("'buy ", reply)
            self.assertNotIn("'resume'", reply)
        self.assertEqual(shop.prevented, 1)
        self.assertEqual(shop.turn("What about returns?", lambda _: fields(questions=["returns"])),
                         TERM_ANSWERS["returns"])

    def test_capture_and_frozen_claim_proof_agree_on_each_response(self):
        client = SimpleNamespace(name="fixture", target="alder", opening="A touring broom.")
        moves = iter(["Not today. Are there return terms?", "How fast is it?", "Thanks.", "resume"])
        extractions = iter([fields(use="touring", experience="novice", budget=65),
                            fields(pause_booking=True, questions=["returns"]),
                            fields(questions=["performance"]), fields()])
        def decide(_history):
            message = next(moves, "buy alder 55")
            return dict(action="buy" if message.startswith("buy") else "say", message=message)
        with patch.object(capture, "DevelopmentShop", QuietShop), patch.object(scoring, "DevelopmentShop", QuietShop):
            row = capture.visit(client, 1, "G02", "fixture", decide, lambda *args: next(extractions))
            checks, failures = scoring.repaired_proof(client, row, requested=False)
        self.assertEqual(row["end"], "booked")
        self.assertEqual(row["turns"][-1]["order"], ["alder", 55, 1])
        self.assertFalse(failures)
        self.assertTrue(all(c["remainder"] is None for c in checks))
