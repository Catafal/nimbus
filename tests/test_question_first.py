from pathlib import Path
import unittest

from broom import CATALOG, Shop


class QuestionFirst(unittest.TestCase):
    def test_handbook_lists_exact_shop_catalogue(self):
        handbook = (Path(__file__).resolve().parents[1] / "docs" / "ontology.md").read_text()
        rows = [line for line in handbook.splitlines() if line.startswith("| `")]
        expected = []
        for broom in CATALOG:
            eligible = "Experienced only" if broom.minimum_experience == "experienced" else "Novice or experienced"
            expected.append(f"| `{broom.code}` | {broom.name} | {broom.use.title()} | {eligible} | {broom.price} Galleons |")
        self.assertEqual(rows, expected)

    def test_comparison_uses_catalogue_and_precedes_current_quote(self):
        shop = Shop()
        reply = shop.update("racing", "experienced", 95, questions=["price_comparison"], about=["alder", "ash"])
        self.assertLess(reply.index("35 Galleons more"), reply.index("I recommend"))
        self.assertIsNone(shop.order)
        self.assertIsNotNone(shop.command("buy ash 90"))
        self.assertIsNotNone(shop.order)

    def test_multiple_terms_before_discovery_without_speculation(self):
        shop = Shop()
        reply = shop.update(questions=["delivery", "warranty"])
        self.assertLess(reply.index("no shipment"), reply.index("What kind of flying"))
        self.assertIn("can't confirm warranty", reply)
        self.assertIsNone(shop.quote)

    def test_quote_status_and_revised_budget(self):
        shop = Shop()
        shop.update("touring", "novice", 60)
        reply = shop.update(budget=50, questions=["quote_status"])
        self.assertIn("reserves nothing", reply)
        self.assertIn("Your limit is 50", reply)
        self.assertIsNone(shop.quote)
        shop.command("buy alder 55")
        self.assertIsNone(shop.order)
