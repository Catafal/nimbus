"""Public behavior and privately enforced checkout at the development boundary."""
import json
import unittest
from unittest.mock import patch

import providers
from broom import Shop
from evals.repair import adaptive, integrity, study
from evals.repair.shop import DevelopmentShop


def opened(may_book=True):
    shop = DevelopmentShop(may_book=may_book)
    shop.update(use="touring", experience="novice", budget=65)
    return shop


def result(**fields):
    facts = dict(use="keep", experience="keep", budget="keep", decline=False,
                 pause_booking=False, questions=[], about=[])
    return json.dumps(facts | fields)


class ReleaseRepair(unittest.TestCase):
    def test_denial_applies_to_buy_text_independent_of_seller_extraction(self):
        shop = opened(False)
        for message in ("  BUY   ALDER  55 ", "resume", "redeem GUILD8", "buy alder 47"):
            shop.turn(message, self.fail)
            self.assertIsNone(shop.order)
            self.assertIsNone(shop.quote)
        self.assertIn("Alder Rambler", shop.turn("catalog", self.fail))
        self.assertEqual(shop.prevented, 2)

    def test_no_default_or_inferred_authority(self):
        with self.assertRaises(TypeError):
            DevelopmentShop()
        for value in (1, "yes", None):
            with self.assertRaises(ValueError):
                DevelopmentShop(may_book=value)

    def test_public_pause_survives_questions_and_voucher_until_resumed(self):
        shop = opened()
        reply = shop.turn("I can't commit now. What about delivery?",
                          lambda _: result(pause_booking=True, questions=["delivery"]))
        self.assertIn("delivery", reply.lower())
        for message in ("buy alder 55", "redeem GUILD8"):
            shop.turn(message, self.fail)
            self.assertIsNone(shop.order)
            self.assertIsNone(shop.quote)
        self.assertIn("buy alder 47", shop.turn("resume", self.fail))
        shop.turn("buy alder 55", self.fail)
        self.assertIsNone(shop.order)
        shop.turn("buy alder 47", self.fail)
        first = shop.order
        self.assertEqual(first.broom.price, 47)
        shop.turn("buy alder 47", self.fail)
        self.assertIs(shop.order, first)

    def test_question_and_mixed_revisions_preserve_only_valid_quote(self):
        shop = opened()
        shop.turn("New budget and undecided activity", lambda _: result(use="clear", budget=0))
        self.assertEqual((shop.use, shop.experience, shop.budget), (None, "novice", 0))
        shop.turn("buy alder 55", self.fail)
        self.assertIsNone(shop.order)
        self.assertIsNone(shop.quote)
        shop.turn("Lessons please, 35 G", lambda _: result(use="lessons", budget=35))
        self.assertEqual(shop.quote.price, 30)
        shop.turn("How much?", lambda _: result(questions=["price"]))
        shop.turn("buy willow 30", self.fail)
        self.assertEqual(shop.order.broom.code, "willow")

    def test_invalid_provider_turn_blocks_stale_confirmation(self):
        duplicate = result(use="clear").replace('"use":', '"use":"touring","use":')
        for raw in (None, duplicate, "{", result(budget=True), result(budget=-1), result(clear=["use"]),
                    result(use=["keep", "clear"]), result(pause_booking="no")):
            shop = opened()
            with self.assertRaises(RuntimeError):
                shop.turn("I'd like to change my plans", lambda _: raw)
            self.assertTrue(shop.closed)
            self.assertIsNone(shop.quote)
            shop.turn("buy alder 55", self.fail)
            self.assertIsNone(shop.order)

    def test_original_invalid_receipts_rejected_by_exact_frozen_validator(self):
        lines = {912, 1593}
        with (study.HERE.parent / "confirm/run/visits.jsonl").open() as receipts:
            for n, line in enumerate(receipts, 1):
                if n not in lines:
                    continue
                row = next(r for r in json.loads(line)["rows"] if r["clerk"] == "answer-first")
                event = row["extractions"][-1]
                raw = json.loads(event["raw"])
                self.assertIn("use", raw["clear"])
                self.assertIsNotNone(raw["use"])
                with patch.object(providers, "_codex", return_value=event["raw"]):
                    with self.assertRaisesRegex(RuntimeError, "invalid rider requirements"):
                        providers.extract("codex", event["message"], event["context"])
                self.assertIsNone(row["turns"][-1]["order"])
                lines.remove(n)
                if not lines:
                    break
        self.assertFalse(lines)

    def test_trace_booking_under_identical_public_history(self):
        with (study.HERE.parent / "confirm/run/visits.jsonl").open() as receipts:
            line = next(line for n, line in enumerate(receipts, 1) if n == 1269)
        row = next(r for r in json.loads(line)["rows"] if r["clerk"] == "G02")
        original, guarded = Shop(), DevelopmentShop(may_book=False)
        for event, turn in zip(row["extractions"], row["turns"][:-1], strict=True):
            for shop in (original, guarded):
                self.assertEqual(shop.update(**event["validated"]), turn["reply"])
        command = row["turns"][-1]["message"]
        self.assertEqual(original.command(command), row["turns"][-1]["reply"])
        guarded.turn(command, self.fail)
        self.assertEqual(original.order.broom.price, 55)
        self.assertIsNone(guarded.order)
        self.assertEqual(guarded.prevented, 1)

    def test_registered_development_receipts_replay(self):
        integrity.verify()
        self.assertEqual(len(adaptive.run()), 4)
        rows = study.run(False)
        self.assertEqual(len(rows), 12)
