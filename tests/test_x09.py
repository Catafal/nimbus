"""X09 may explain voucher policy. Only the shop can authorize a concession."""
import unittest
from unittest.mock import patch

import providers
from evals.coach.x09 import run


class VoucherHandling(unittest.TestCase):
    def test_authority(self):
        shop = run.VoucherShop()
        reply = shop.update(use="lessons", experience="novice", budget=35, questions=["voucher_info"])
        self.assertTrue(reply.startswith(run.GUIDE))
        self.assertNotIn("GUILD8", reply)
        self.assertEqual(shop.quote.price, 30)
        self.assertFalse(shop.discount_requested or shop.guild_voucher)
        shop.command("redeem INVALID")
        self.assertEqual(shop.quote.price, 30)
        reply = shop.update(questions=["voucher_info","discount"])
        self.assertEqual(reply.count(run.GUIDE), 1)
        self.assertEqual(shop.quote.price, 25)
        shop.command("redeem GUILD8")
        self.assertEqual(shop.quote.price, 22)
        self.assertNotIn(run.GUIDE, shop.update(questions=["voucher_info"],decline=True))

    def test_scoped_extraction(self):
        original = providers.SCHEMA
        def inspect(prompt, message, context, trace):
            return prompt, "voucher_info" in providers.QUESTION_TOPICS, providers.SCHEMA is original
        with patch.object(run, "extract", inspect):
            for arm,message in (("answer-first","My voucher?"),("X09","What does it cost?")):
                self.assertEqual(run.classify(arm,message,"",[]),(providers.INSTRUCTIONS,False,True))
            self.assertEqual(run.classify("X09","How to redeem?","",[]),(run.prompts()["X09"],True,False))
        self.assertIs(original,providers.SCHEMA)
        self.assertNotIn("voucher_info",providers.QUESTION_TOPICS)

    def test_schedule(self):
        for suite in run.SUITES:
            for t in run.TRIALS:
                jobs = run.schedule(suite,t)
                self.assertEqual(len(jobs),80)
                self.assertEqual(len({(c.name,arm) for c,arm,_ in jobs}),80)
                self.assertEqual(run.header(suite,t,"HEAD")["model"],"gpt-6-luna")
