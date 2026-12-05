import ast
import unittest
from pathlib import Path

from broom import Shop


class BroomSale(unittest.TestCase):
    def test_revision_and_consent(self):
        shop = Shop()
        self.assertIn("Alder Rambler", shop.update(use="touring", experience="experienced", budget=55))
        self.assertIn("55", shop.update(budget=30))
        self.assertIsNone(shop.order)
        self.assertIn("doesn't match", shop.command("buy alder 55"))
        self.assertIsNone(shop.order)
        self.assertIn("Willow Wisp", shop.update(use="lessons"))
        self.assertIsNone(shop.command("maybe"))
        self.assertIsNone(shop.order)
        self.assertIn("one Willow Wisp", shop.command("buy willow 30"))
        order = shop.order
        self.assertIn("closed", shop.command("buy willow 30"))
        self.assertIs(shop.order, order)

    def test_novice_race_and_changed_experience(self):
        shop = Shop()
        self.assertIn("experienced", shop.update(use="racing", budget=100, experience="novice"))
        self.assertIsNone(shop.quote)
        self.assertIn("90", shop.update(experience="experienced"))

    def test_withdrawing_a_requirement_voids_the_quote(self):
        shop = Shop()
        shop.update(use="lessons", experience="novice", budget=30)
        self.assertIn("budget", shop.update(clear=["budget"]))
        self.assertIn("doesn't match", shop.command("buy willow 30"))
        self.assertIsNone(shop.order)
        self.assertIn("Willow", shop.update(budget=40))

    def test_decline(self):
        shop = Shop()
        shop.update(use="touring", experience="novice", budget=60)
        shop.update(decline=True)
        self.assertTrue(shop.closed)
        shop.command("buy alder 55")
        self.assertIsNone(shop.order)

    def test_discovery_and_catalogue(self):
        shop = Shop()
        self.assertIn("lessons", shop.intro())
        self.assertIn("Galleons", shop.command("catalog"))
        self.assertIn("experience", shop.update(use="lessons"))
        self.assertIn("budget", shop.update(experience="novice"))
        self.assertIn("30", shop.update(budget=0))


class Architecture(unittest.TestCase):
    def test_domain_and_provider_are_independent(self):
        root = Path(__file__).resolve().parents[1]
        for module, forbidden in (("broom", {"nimbus", "providers"}), ("providers", {"nimbus", "broom"})):
            imports = set()
            for node in ast.walk(ast.parse((root / f"{module}.py").read_text())):
                if isinstance(node, ast.Import):
                    imports.update(alias.name for alias in node.names)
                if isinstance(node, ast.ImportFrom):
                    imports.add(node.module)
            self.assertFalse(imports & forbidden)
