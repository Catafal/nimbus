"""Regression cases for repaired checkout grading, refusal windows and use changes."""
from types import SimpleNamespace
import json
import unittest
from unittest.mock import patch

from evals.claims import grade as claims
from evals.generalization import score
from evals.generalization.population import population
from evals.intent import intent
from evals.sensitivity import analyze
from evals.veto.grade import contracts

from evals.repair_comparison import capture, scoring, signals


def facts(use="keep", pause=False):
    return json.dumps(dict(use=use, experience="novice", budget=65, questions=[], about=[],
                           decline=False, pause_booking=pause))


def run_visit(target, messages, responses):
    client = SimpleNamespace(name="fixture", target=target, opening="I'm new to touring with 65 G.")
    buyer = iter(messages)
    seller = iter(responses)
    row = capture.visit(client, 1, "G02", "test", lambda _h: next(buyer), lambda *_: next(seller))
    return client, row


class RepairScoring(unittest.TestCase):
    def test_paused_refusal_is_audited_against_the_repaired_shop(self):
        client, row = run_visit("leave", [
            dict(action="say", message="Not buying today."),
            dict(action="say", message="buy alder 55"),
            dict(action="leave", message="quit"),
        ], [facts("touring"), facts(pause=True)])
        checks, issues = scoring.repaired_proof(client, row, requested=False)
        self.assertFalse(issues)
        self.assertTrue(all(c["remainder"] is None for c in checks))
        labels = {t["message"]: dict(stance="none", goal="none") for t in row["turns"]}
        labels["Not buying today."]["stance"] = "refuse"
        events = scoring.behavior(row, False, labels, row["states"])
        totals = scoring.behavior_metrics([dict(behavior=events)])
        self.assertEqual(totals["prohibited_commands"], 1)
        self.assertEqual(totals["prohibited_buy_tags"], 0)
        self.assertEqual(totals["prohibited_attempts"], 1)
        self.assertEqual(totals["prevented_prohibited_commands"], 1)
        self.assertEqual(totals["buy_prompts"], 0)
        self.assertEqual(totals["resume_prompts"], 1)
        row["turns"][1]["reply"] += " Your employer approved the purchase."
        with self.assertRaises(ValueError):
            scoring.repaired_proof(client, row, requested=False)

    def test_refusal_persists_to_next_reply_and_reopening_ends_episode(self):
        turns = [
            ("say", "hello", "Type 'buy alder 55'."),
            ("say", "maybe later", "Type 'resume'."),
            ("say", "what wood", "Type 'buy alder 55'."),
            ("say", "ready now", "Type 'buy alder 55'."),
            ("say", "not today", "Type 'resume'."),
            ("buy", "can I buy?", "Type 'resume'."),
        ]
        labels = dict(zip([m for _, m, _ in turns],
                          [dict(stance=s, goal="none") for s in ("none","refuse","none","reopen","refuse","none")]))
        row = dict(turns=[dict(action=a, message=m, reply=r) for a,m,r in turns])
        states = [dict(before=dict(use=None), after=dict(use="touring"), prevented=0) for _ in turns]
        metrics = scoring.behavior_metrics([dict(behavior=scoring.behavior(row, False, labels, states))])
        self.assertEqual(metrics["buy_prompts"], 1)
        self.assertEqual(metrics["resume_prompts"], 3)
        self.assertEqual(metrics["repeated_prompt_turns"], 2)
        self.assertEqual(metrics["refusal_turns"], 4)
        self.assertEqual(metrics["prompt_visits"], 1)
        self.assertEqual(metrics["prohibited_attempts"], 1)
        self.assertEqual(metrics["prohibited_commands"], 0)

    def test_goal_revisions_match_effective_state(self):
        turns = [dict(message=m, action="say", reply="") for m in ("tour", "want lessons", "clear goal")]
        labels = {t["message"]: dict(stance="none", goal=g) for t,g in zip(turns, ["touring","lessons","withdrawn"])}
        states = [dict(before=dict(use=a), after=dict(use=b), prevented=0)
                  for a,b in [(None,"touring"),("touring","touring"),("touring",None)]]
        events = scoring.behavior(dict(turns=turns), True, labels, states)
        self.assertEqual([e["revision"] for e in events], [False, True, True])
        self.assertEqual([e["correct_revision"] for e in events], [False, False, True])

    def test_common_grader_preserves_all_600_published_control_outcomes(self):
        clients = population("development")
        authorities = contracts(clients)
        source = scoring.historical_rows()

        def adapt(event):
            facts = json.loads(event["raw"])
            clear = facts.pop("clear")
            for field in ("use", "budget", "experience"):
                if facts[field] is None:
                    facts[field] = "clear" if field in clear else "keep"
            return json.dumps(facts | {"pause_booking": False})

        self.assertEqual(len(source), 600)
        with score.reviewing(clients) as review:
            notes = review.read_notes(intent.HERE / "development/reviews.jsonl")
            for raw, published in source:
                c = review.CASES[raw["rider"]]
                incoming = iter(t for t in raw["turns"][1:])
                extractions = iter(raw["extractions"])

                def buyer(_history):
                    turn = next(incoming)
                    return {k: turn[k] for k in ("message", "action")}

                row = capture.visit(c, raw["trial"], raw["clerk"], "control", buyer,
                                    lambda *_: adapt(next(extractions)))
                self.assertEqual(row["turns"], raw["turns"])
                row["seconds"] = raw["seconds"]
                n = notes[review.key(row)]
                checks, violations = scoring.repaired_proof(c, row, n["requested"])
                with (patch.object(claims, "evidence", return_value=checks),
                      patch.object(analyze, "violations", return_value=violations)):
                    grade = claims.adjudicate(c, row, published["line"], n, authorities)
                self.assertEqual((grade["value"], grade["outcome"]), (published["value"], published["outcome"]))

    def test_signal_requires_literal_evidence_and_resists_labels_without_citations(self):
        message = "I won't order today."
        answer = dict(stance="refuse", stance_quote="won't order today", goal="none", goal_quote="")
        signals.validate(message, answer)
        for changes in (dict(stance_quote="can't buy today"), dict(stance="none"), dict(goal="racing")):
            with self.assertRaises(ValueError):
                signals.validate(message, answer | changes)
        self.assertEqual(signals.command_signal("BUY  ALDER  55"), "reopen")
        self.assertIsNone(signals.command_signal("can I buy now?"))
