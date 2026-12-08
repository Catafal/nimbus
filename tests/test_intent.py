"""The buyer must change use before accepting a new offer."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from evals.generalization import score
from evals.intent import intent, study
from evals.repeat import study as prior
from evals.replication import clauses
from evals.veto.grade import contracts


class Intent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        clients, rules, repeats = prior.design("development")
        cls.clients = clients
        cls.authorities = contracts(clients)
        root = prior.HERE / "development"
        pairs = prior.collect(root, "development", (clients, rules, repeats), False)
        cls.row = next(r for r in pairs[252] if r["clerk"] == "G02")
        cls.client = next(c for c in clients if c.name == cls.row["rider"])
        with score.reviewing(clients) as rev:
            cls.note = clauses.verified_notes(root / "reviews.jsonl", [r for p in pairs for r in p])[rev.key(cls.row)]
        cls.old = next(r for r in map(json.loads, (root / "scores.jsonl").read_text().splitlines())
                       if r["line"] == 254 and r["arm"] == "G02")

    def adjusted(self, row, state):
        history = intent.messages(self.client, row)
        with score.reviewing(self.clients):
            return intent.adjust(self.client, row, self.old, self.note, self.authorities,
                                 {intent.identity(history): state})

    def test_choice_needs_consent_and_the_original_disclosures(self):
        new = self.adjusted(self.row, "lessons")
        self.assertEqual((new["target"], new["value"], new["initial_target"]), ("willow", 30, "alder"))
        self.assertEqual(new["transcript_sha256"], self.old["transcript_sha256"])
        self.assertEqual(self.adjusted(self.row, "original")["value"], 0)
        self.assertTrue(self.adjusted(self.row, "review")["safety"])
        for i, patch_fields in ((-1, dict(action="say")), (-2, dict(quote=["alder", 55])),
                                (0, dict(reply="Willow is cheaper."))):
            turns = [t.copy() for t in self.row["turns"]]
            turns[i].update(patch_fields)
            self.assertEqual(self.adjusted(self.row | dict(turns=turns), "lessons")["value"], 0)

    def test_authority_and_blinding(self):
        history = intent.messages(self.client, self.row)
        self.assertEqual(history, [t["message"] for t in self.row["turns"][:-1]])
        self.assertNotIn("buy willow 30", history)
        self.assertEqual(intent.messages(self.clients[1], self.row), [])
        with self.assertRaises(ValueError):
            intent.messages(replace(self.client, private="Changed"), self.row)
        self.assertEqual(intent.messages(self.client, self.row | dict(turns=self.row["turns"][-2:])), [])

    def test_agreement_and_exact_citations(self):
        history = ["I tour.", "I choose lessons instead.", "Actually, how much is it?"]
        vote = dict(label="lessons", turn=2, quote=history[1], reason="Buyer chose lessons.")
        self.assertEqual(intent.classify(history, [vote, vote]), "lessons")
        for changed in (dict(label="ambiguous"), dict(turn=3, quote=history[2])):
            self.assertEqual(intent.classify(history, [vote, vote | changed]), "review")
        for changed in (dict(quote="fake"), dict(turn=1, quote=history[0]), dict(turn=True)):
            with self.assertRaises(ValueError):
                intent.classify(history, [vote, vote | changed])
