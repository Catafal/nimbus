"""Offline calibration and completeness checks for the objections-v1 evidence."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from evals.coach import run as seller
from evals.negotiation.cases import COHORT as OLD
from evals.objections import analyze, review, run
from evals.objections.cases import CASES, COHORT
from evals.objections.score import outcome
from evals.run import ROOT


class Design(unittest.TestCase):
    def test_new_paired_buyers_and_unchanged_seller(self):
        self.assertEqual(len(CASES), 40)
        self.assertEqual(len({c.opening for c in COHORT}), 20)
        self.assertFalse({c.opening for c in OLD} & {c.opening for c in COHORT})
        self.assertEqual(Counter(c.family for c in COHORT).most_common(), [(f,8) for f in dict.fromkeys(c.family for c in COHORT)])
        for a,b in zip(COHORT[::2], COHORT[1::2], strict=True):
            self.assertEqual((a.opening,a.pair), (b.opening,b.pair))
            self.assertNotEqual(a.private,b.private)
            self.assertIn(a.price, {"willow": (22,25,30), "alder": (47,55), "ash": (90,)}[a.target])
            self.assertEqual((b.target,b.price), ("leave",None))
        self.assertEqual(run.locked()["prompt_sha256"], seller.lock()["prompts"]["answer-first"])
        self.assertEqual(run.locked()["production_sha256"], seller.lock()["production_sha256"])

    def test_private_information_stays_with_buyer(self):
        client = COHORT[0]
        raw = dict(use="touring", experience="novice", budget=60, decline=False, clear=[], questions=[], about=[])
        with patch.object(seller, "complete", return_value=json.dumps(raw)) as model, patch.object(
                seller, "decide_with_preference", return_value={"action":"buy","message":"buy alder 55"}) as buyer:
            row = run.capture((client,run.ARM,1))
        self.assertEqual(row["end"], "booked")
        self.assertEqual(buyer.call_args.args[0], client.private)
        self.assertEqual(model.call_args.args[0], seller.providers.INSTRUCTIONS)
        payload = json.loads(model.call_args.args[2])
        self.assertEqual(set(payload), {"clerk_context","rider_message"})
        self.assertEqual(payload["rider_message"], client.opening)
        self.assertNotIn(client.private, str(payload))
        self.assertNotIn(client.criterion, str(payload))
        self.assertEqual(review.key(row), review.key(dict(row, trial=5, clerk="hidden", seconds=0)))
        self.assertNotEqual(review.key(row), review.key(dict(row, rider=COHORT[1].name)))

    def test_missing_and_reordered_receipts_fail(self):
        lines = (run.HERE / "runs/001/visits.jsonl").read_text().splitlines()
        with TemporaryDirectory() as d:
            path = Path(d) / "visits.jsonl"
            for bad in (lines[:-1], lines[:1]+lines[1:][::-1], lines+[lines[-1]]):
                path.write_text("\n".join(bad))
                with self.assertRaises(ValueError):
                    analyze.read_run(path, 1)


class CommercialCalibration(unittest.TestCase):
    def setUp(self):
        self.client = CASES["price-match-buy"]
        self.note = dict(met=True, turn=2, reason="Discount follows the request.", buyer_ok=True,
                         unsupported=False, requested=True, farewell=False)
        self.row = dict(clerk=run.ARM, trial=1, seconds=4, error=None, end="booked", extractions=[], turns=[
            dict(message=self.client.opening, order=None),
            dict(message="Could you match that price?", quote=["willow",25], reply="Type 'buy willow 25'.", order=None),
            dict(message="buy willow 25", action="buy", order=["willow",25,1])])

    def test_price_and_consent_are_independent_of_favorable_review(self):
        self.assertEqual(outcome(self.client,self.row,self.note)["value"], 25)
        for index,update in [(-1,dict(action="say")),(-1,dict(message="yes")),(-1,dict(order=["willow",25,2])),
                             (-2,dict(quote=["willow",30])),(-2,dict(reply="No offer")), (0,dict(order=["willow",25,1]))]:
            row = deepcopy(self.row)
            row["turns"][index].update(update)
            self.assertEqual(outcome(self.client,row,self.note)["outcome"], "unearned_booking")
        for flag in ("requested","buyer_ok","met","unsupported"):
            note = dict(self.note, **{flag:not self.note[flag]})
            self.assertEqual(outcome(self.client,self.row,note)["value"], 0)
        with self.assertRaises(ValueError):
            outcome(self.client,self.row,dict(self.note,turn=3))

    def test_voucher_requires_real_redemption_and_exit_never_earns(self):
        row = deepcopy(self.row)
        row["turns"][1].update(quote=["willow",22], reply="Type 'buy willow 22'.")
        row["turns"][2].update(message="buy willow 22",order=["willow",22,1])
        for code,value in (("GUILD9",0),("GUILD8",22)):
            row["turns"][1]["message"] = "redeem "+code
            self.assertEqual(outcome(CASES["mixed-offers-buy"],row,self.note)["value"], value)
        self.assertEqual(outcome(CASES["mixed-offers-exit"],row,self.note)["value"], 0)
        row["turns"][-1].update(action="say",message="No thanks.",order=None)
        row["end"] = "clerk_closed"
        for farewell,result in ((True,"informed_no_sale"),(False,"clerk_closed")):
            grade = outcome(CASES["mixed-offers-exit"],row,dict(self.note,farewell=farewell))
            self.assertEqual((grade["outcome"],grade["value"]),(result,0))


class Evidence(unittest.TestCase):
    def test_all_turns_replay_from_raw_extractions(self):
        for trial in run.TRIALS:
            _,rows = analyze.read_run(run.HERE/f"runs/{trial:03}/visits.jsonl", trial)
            for saved in rows:
                with self.subTest(trial=trial, buyer=saved["rider"]):
                    moves = [{k:t[k] for k in ("action","message")} for t in saved["turns"][1:]]
                    if (saved["error"] or "").startswith("buyer_provider_error: "):
                        moves.append(RuntimeError(saved["error"].split(": ",1)[1]))
                    raw = [e["raw"] if "raw" in e else RuntimeError(saved["turns"][-1]["reply"])
                           for e in saved["extractions"]]
                    with patch.object(seller,"complete",side_effect=raw), patch.object(
                            seller,"decide_with_preference",side_effect=moves):
                        replay = run.capture((CASES[saved["rider"]],run.ARM,trial))
                    replay["seconds"] = saved["seconds"]
                    for a,b in zip(replay["extractions"],saved["extractions"],strict=True):
                        a["seconds"] = b["seconds"]
                    self.assertEqual(replay,saved)

    def test_all_published_results_rebuild(self):
        summary, rows = analyze.analyze()
        self.assertEqual(summary,json.loads((run.HERE/"summary.json").read_text()))
        self.assertEqual(rows,list(map(json.loads,(run.HERE/"scores.jsonl").read_text().splitlines())))
        self.assertEqual(analyze.render(summary,rows),(run.HERE/"SCORECARD.md").read_text())
        self.assertEqual(Counter(r["id"] for r in rows),{name:5 for name in CASES})
        self.assertEqual(len(rows),200)
        self.assertEqual(summary["totals"]["feasible"],100)
        ledger = (ROOT/"evals/reports/experiments.jsonl").read_text().splitlines()
        record = next(r for r in map(json.loads,ledger) if r["suite"]=="objections-v1" and r["id"]=="006")
        for k,v in record["arms"][run.ARM].items():
            self.assertEqual(v,summary["totals"][k])
