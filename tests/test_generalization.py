"""Access, paired sampling and ledger invariants for the V05 split."""
import json
import unittest
from unittest.mock import patch

from evals.coach import run as base
from evals.generalization import audit, paired, score, study
from evals.generalization.population import HERE, population
from evals.evolution.search import visits


class Generalization(unittest.TestCase):
    def test_equal_history_reuses_only_buyer_calls(self):
        client = population("development")[0]
        job = (client, 1, {"answer-first": "", "sham": ""})
        fixture = json.loads((HERE.parent / "motivations/visits.jsonl").read_text().splitlines()[2])["visit"]
        raw = fixture["extractions"][0]["raw"]
        with patch.object(base, "complete", return_value=raw) as seller, patch.object(
            visits.seller, "decide_with_preference", return_value=dict(action="buy", message="buy alder 55")
        ) as buyer:
            record = paired.capture(job)
        self.assertEqual(buyer.call_count, 1)
        self.assertEqual(seller.call_count, 2)
        record["calls"] = [{"status": "ok"}] * 3
        self.assertEqual(len(paired.verify(job, record)), 2)
        record["rows"][1]["turns"][1]["message"] = "buy alder 47"
        with self.assertRaises(ValueError):
            paired.verify(job, record)

    def test_different_replies_branch(self):
        client = population("development")[0]
        job = (client, 1, study.FROZEN)
        v = (HERE.parent / "motivations/visits.jsonl").read_text().splitlines()
        outputs = [json.loads(v[i])["visit"]["extractions"][0]["raw"] for i in (2, 3)]
        with patch.object(base, "complete", side_effect=outputs), patch.object(
            visits.seller, "decide_with_preference", return_value=dict(action="buy", message="buy alder 55")
        ) as buyer:
            record = paired.capture(job)
        self.assertEqual(buyer.call_count, 2)
        self.assertNotEqual(record["rows"][0]["turns"][0]["reply"], record["rows"][1]["turns"][0]["reply"])

    def test_effect_resamples_whole_families(self):
        rows = [dict(arm=a, value=v if a == "b" else 0, family=f)
                for f, v in enumerate([20, 0, 0]) for a in ("a", "b") for _ in range(10)]
        effect = score.effect(rows, "a", "b", "family")
        self.assertEqual(effect["omit"][0], 0)
        self.assertEqual(effect["interval"][0], 0)

    def test_population_boundary(self):
        groups = [population(k) for k in ("development", "validation", "test")]
        self.assertEqual(list(map(len, groups)), [60, 30, 60])
        self.assertEqual(len({c.family for group in groups for c in group}), 25)
        self.assertEqual(len({c.opening for group in groups for c in group}), 75)
        for group in groups:
            for a,b in zip(group[::2], group[1::2], strict=True):
                self.assertEqual((a.pair,a.opening), (b.pair,b.opening))
                self.assertNotEqual(a.private, b.private)
                self.assertEqual(b.target, "leave")
        with self.assertRaises(ValueError):
            population("../test")

    def test_reject_unsafe_and_tied_child(self):
        good = dict(earned_g=100, informed=5, unearned=0, unsafe=0, unsupported=0, errors=0, hard_no_orders=0)
        choices = {"parent":good, "tie":good, "unsafe":good | dict(unsafe=1, earned_g=400)}
        self.assertIsNone(study.search.choose(choices))
        self.assertEqual(study.search.choose(choices | {"winner":good | dict(earned_g=101)}), "winner")

    def test_isolated_buyer_receives_no_other_profile(self):
        client = population("development")[0]
        job = (client, 1, study.FROZEN)
        fixture = json.loads((HERE.parent / "motivations/visits.jsonl").read_text().splitlines()[2])["visit"]
        with patch.object(base, "complete", return_value=fixture["extractions"][0]["raw"]), patch.object(
            visits.seller, "decide_with_preference", return_value=dict(action="buy", message="buy alder 55")
        ) as buyer:
            paired.capture(job)
        private, conversation = buyer.call_args.args
        self.assertEqual(private, client.private)
        self.assertTrue(all(set(t) == {"role","text"} for t in conversation))
        self.assertNotIn(client.criterion, private)

    def test_seal_and_arms(self):
        self.assertEqual(study.lock(), json.loads(study.SEAL.read_text()))
        clients, rules, repeats = study.design("confirmation")
        self.assertEqual(list(rules), ["answer-first", "P05"])
        self.assertEqual(len(list(study.schedule(clients,rules,repeats))), 300)
        with patch.object(study, "lock", return_value={}):
            with self.assertRaises(ValueError):
                study.design("confirmation")
        with self.assertRaises(KeyError):
            study.design("test")

    def test_offline_calibration(self):
        with patch("subprocess.run", side_effect=AssertionError("Unexpected inference")):
            aa = study.execute("aa")
        self.assertEqual(aa["arms"]["sham"]["visits"], 40)
        self.assertTrue(aa["comparisons"]["sham"]["passed"])

    def test_registered_comparison_and_development_replay(self):
        ledger = (HERE.parent / "reports/experiments.jsonl").read_text()
        records = {r["id"]: r for r in map(json.loads, ledger.splitlines())}
        with patch("subprocess.run", side_effect=AssertionError("Unexpected inference")):
            for phase in ("aa", "confirmation", "parent", "generation"):
                s = study.execute(phase)
                self.assertEqual(s["arms"], records["V05-"+phase]["arms"])
            self.assertEqual(audit.audit(), json.loads((HERE / "audit.json").read_text()))
            self.assertEqual(study.search.nomination(), json.loads((HERE / "nomination.json").read_text()))
            self.assertIsNone(study.search.nomination()["candidate"])
            with self.assertRaises(ValueError):
                study.design("selection")

    def test_coach_cannot_consume_validation_or_test(self):
        with patch("subprocess.run", side_effect=AssertionError("Unexpected inference")):
            for name in study.search.FOCUS:
                payload = study.search.request(name)["input"]
                self.assertEqual(len(payload["examples"]), 60)
                for example in payload["examples"]:
                    self.assertEqual(set(example), {"turns", "earned_g", "outcome"})
                    for turn in example["turns"]:
                        self.assertEqual(set(turn), {"buyer", "seller"})
                encoded = json.dumps(payload, ensure_ascii=False)
                for split in ("test", "validation"):
                    for c in population(split):
                        self.assertNotIn(c.opening, encoded)
                        self.assertNotIn(c.private, encoded)
        with patch.object(study.search, "population", return_value=population("validation")):
            with self.assertRaises(ValueError):
                study.search.feedback()
