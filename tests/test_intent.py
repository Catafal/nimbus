"""The buyer must change use before accepting a new offer."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from evals.generalization import score
from evals.intent import diagnostic, intent, study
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

    def test_registered_audit_and_fresh_nomination(self):
        with patch("subprocess.run", side_effect=AssertionError("offline only")):
            audit = study.execute("audit")
            development = study.execute("development")
        self.assertNotIn("candidate", audit)
        self.assertEqual(audit["arms"]["G02"]["earned_g"] - audit["static_arms"]["G02"]["earned_g"], 30)
        self.assertEqual(development["candidate"], "G02")
        self.assertEqual(development["arms"], development["static_arms"])
        self.assertEqual(development["arms"]["G01"]["errors"], 1)
        self.assertEqual(study.nomination(development), json.loads((intent.HERE / "nomination.json").read_text()))
        with patch.object(study, "nomination", return_value={"candidate": "G01"}), self.assertRaises(ValueError):
            study.design("validation")

    def test_validation_and_ledger_replay(self):
        with patch("subprocess.run", side_effect=AssertionError("offline only")):
            validation = study.execute("validation")
            buyers, findings = diagnostic.reports()
        root = intent.HERE
        self.assertEqual(list(validation["arms"]), ["answer-first", "G02"])
        self.assertFalse(validation["passed"])
        self.assertEqual([k for k,v in validation["comparisons"]["G02"]["checks"].items() if not v],
                         ["commercial"])
        self.assertEqual(len(buyers), 60)
        self.assertEqual(buyers, list(map(json.loads, (root / "development/buyers.jsonl").read_text().splitlines())))
        self.assertEqual(findings, json.loads((root / "development/diagnostic.json").read_text()))
        ledger = list(map(json.loads, (root.parent / "reports/experiments.jsonl").read_text().splitlines()))
        for phase, count in (("development", 900), ("validation", 300)):
            record, = [r for r in ledger if r["id"] == "V07-" + phase]
            target = json.loads((root / phase / "summary.json").read_text())
            self.assertEqual(record["arms"], target["arms"])
            self.assertEqual(sum(m["visits"] for m in target["arms"].values()), count)
            for a, m in target["arms"].items():
                for field in ("booked", "earned", "earned_g", "informed", "unearned", "errors"):
                    self.assertEqual(m[field], sum(t[a][field] for t in target["sweeps"].values()))
