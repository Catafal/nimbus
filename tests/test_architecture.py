import ast
from pathlib import Path
import unittest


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
