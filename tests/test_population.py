"""Search outcomes must be recoverable without contacting a model."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import providers
from evals.evolution.run import HERE, seller
from evals.evolution.search import coach, study, visits


def child(name, a, b, **extra):
    summary = dict(pairs={"left": a, "right": b}, earned_g=a+b, informed=2,
                   errors=0, unsafe=0, unsupported=0, unearned=0, visits=4)
    summary.update(extra)
    return dict(id=name, rule="comparison", root=name, summary=summary)


class Population(unittest.TestCase):
    def test_specialists_and_unsafe_winner(self):
        a, b = child("A", 90, 0), child("B", 0, 55)
        pool = [a, b, child("C", 55, 0), child("D", 90, 90, unsafe=1)]
        self.assertEqual({c["id"] for c in study.archive(pool)}, {"A", "B"})
        self.assertEqual(study.best(pool)["id"], "A")
        self.assertTrue(study.complementary(a, b))
        self.assertFalse(study.complementary(a, child("E", 55, 0)))

    def test_failed_proposals_never_become_parents(self):
        for flag in ("unsupported", "errors", "unsafe"):
            self.assertFalse(study.eligible(child("bad", 90, 90, **{flag: 1})))
        self.assertFalse(study.eligible(child("bad", 90, 90) | {"invalid": "bad rule"}))

    def test_unchanged_reference(self):
        prompts = visits.prompts({"answer-first": "", "new": "Compare both uses."})
        self.assertEqual(prompts["answer-first"], providers.INSTRUCTIONS)
        self.assertEqual(prompts["new"].replace("Compare both uses. ", ""), providers.INSTRUCTIONS)
        with self.assertRaises(ValueError):
            visits.prompts({"answer-first": "change policy"})

    def test_reserved_splits(self):
        root = HERE / "search"
        seen = {c.opening.casefold() for clients in seller.SUITES.values() for c in clients}
        for path, digest in json.loads((root / "seal.json").read_text()).items():
            self.assertEqual(seller.digest(root / path), digest)
            if path.endswith(".jsonl"):
                cases = list(map(json.loads, (root / path).read_text().splitlines()))
                openings = {c["opening"].casefold() for c in cases}
                self.assertFalse(openings & seen)
                self.assertEqual((len(cases), len(openings)), (12, 6))
                self.assertEqual(sum(c["target"] == "leave" for c in cases), 6)
                seen.update(openings)

    def test_fixed_coach_has_one_treatment(self):
        left = coach._request("logs", [], study.FOCUS)
        right = coach._request("research", [], study.FOCUS)
        self.assertEqual([r["id"] for r in right["input"].pop("principles")], ["P02", "P03", "P05"])
        for key in ("model", "effort", "instructions", "input", "fields"):
            self.assertEqual(left[key], right[key])
        for turn in left["input"]["examples"]:
            self.assertEqual(set(turn), {"turns", "outcome", "earned_g"})

    def test_restart_requires_existing_proof(self):
        with TemporaryDirectory() as folder, patch.object(study.coach, "propose") as propose:
            with self.assertRaises(FileNotFoundError):
                study.proposal(Path(folder), "P01", "search", [], study.FOCUS, True)
            propose.assert_not_called()
