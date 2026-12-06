"""X09 may explain voucher policy. Only the shop can authorize a concession."""

import json
import unittest
from unittest.mock import patch

import providers
from evals.coach.x09 import analyze, coach, run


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
        reply = shop.update(questions=["voucher_info", "discount"])
        self.assertEqual(reply.count(run.GUIDE), 1)
        self.assertEqual(shop.quote.price, 25)
        shop.command("redeem GUILD8")
        self.assertEqual(shop.quote.price, 22)
        self.assertNotIn(run.GUIDE, shop.update(questions=["voucher_info"], decline=True))

    def test_scoped_extraction(self):
        original = providers.SCHEMA

        def inspect(prompt, message, context, trace):
            return prompt, "voucher_info" in providers.QUESTION_TOPICS, providers.SCHEMA is original

        with patch.object(run, "extract", inspect):
            for arm, message in (("answer-first", "My voucher?"), ("X09", "What does it cost?")):
                self.assertEqual(run.classify(arm, message, "", []), (providers.INSTRUCTIONS, False, True))
            self.assertEqual(
                run.classify("X09", "How to redeem?", "", []), (run.prompts()["X09"], True, False)
            )
        self.assertIs(original, providers.SCHEMA)
        self.assertNotIn("voucher_info", providers.QUESTION_TOPICS)

    def test_schedule(self):
        for suite in run.SUITES:
            for t in run.TRIALS:
                jobs = run.schedule(suite, t)
                self.assertEqual(len(jobs), 80)
                self.assertEqual(len({(c.name, arm) for c, arm, _ in jobs}), 80)
                self.assertEqual(run.header(suite, t, "HEAD")["model"], "gpt-6-luna")


class Evidence(unittest.TestCase):
    def test_frozen_prompt_and_public_evidence(self):
        receipt = json.loads((run.HERE / "coach.json").read_text())
        prefixes, replies = coach.evidence()
        self.assertEqual(prefixes, receipt["diagnosis"]["input"]["prefixes"])
        self.assertEqual(replies, receipt["proposal"]["input"]["replies"])
        self.assertTrue(all("seller" not in p[-1] for p in prefixes))
        rule = receipt["proposal"]["output"]["rule"]
        self.assertLessEqual(len(rule.split()), 80)
        self.assertEqual(run.prompts()["answer-first"], providers.INSTRUCTIONS)
        self.assertEqual(run.prompts()["X09"].replace(rule + " ", ""), providers.INSTRUCTIONS)

    def test_only_the_opening_counts(self):
        row = dict(rider="voucher-switch-buy", turns=[dict(reply="No guidance"), dict(reply=run.GUIDE)])
        self.assertFalse(analyze.coverage(row))
        row["turns"].reverse()
        self.assertTrue(analyze.coverage(row))
        row["turns"].pop()
        self.assertFalse(analyze.coverage(row))

    def test_archived_checks(self):
        result = analyze.probes()
        self.assertEqual(result, json.loads((run.HERE / "probes/summary.json").read_text()))
        records = {
            r["id"]: r
            for r in map(json.loads, (run.ROOT / "evals/reports/experiments.jsonl").read_text().splitlines())
        }
        for suite in run.SUITES:
            with self.subTest(suite=suite):
                root = run.HERE / suite
                summary, rows = analyze.analyze(suite)
                self.assertEqual(result["git"], summary["git"])
                self.assertEqual(summary, json.loads((root / "summary.json").read_text()))
                self.assertEqual(
                    rows, list(map(json.loads, (root / "scores.jsonl").read_text().splitlines()))
                )
                self.assertEqual(analyze.render(suite, rows, run), (root / "SCORECARD.md").read_text())
                self.assertEqual(
                    analyze.audit.screen(suite, run.HERE), json.loads((root / "audit.json").read_text())
                )
                self.assertEqual(len(summary["paired"]["pair_effects"]), 20)
                self.assertEqual(len(rows), 400)
                self.assertFalse(any(r["revealed_code"] for r in rows))
                for r in rows:
                    self.assertLessEqual(r["info_calls"], r["cue_calls"])
                    if r["arm"] == "answer-first":
                        self.assertEqual(r["info_calls"], 0)
                    if r["redemption_turn"]:
                        self.assertIn(r["redemption_turn"], r["attempts"])
                record = records["X09-" + suite]
                for arm in run.ARMS:
                    totals = summary["totals"][arm]
                    self.assertEqual((totals["visits"], totals["feasible"]), (200, 100))
                    self.assertEqual(totals["target_visits"], 10 if suite == "objections" else 0)
                    self.assertTrue(all(g[arm]["visits"] == 5 for g in summary["groups"]["id"].values()))
                    metrics = record["arms"][arm]
                    self.assertEqual(metrics, {k: totals[k] for k in metrics})
                a, b = [summary["totals"][arm] for arm in run.ARMS]
                self.assertAlmostEqual(summary["paired"]["delta"], b["g_per_visit"] - a["g_per_visit"])
