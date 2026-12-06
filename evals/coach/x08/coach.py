"""Generate a single question-routing instruction from public turns and pinned research."""
import json
from pathlib import Path

from evals.coach.coach import DATA, ask, digest

HERE = Path(__file__).parent
DIAGNOSE = """Act as the fixed offline Nimbus sales coach. Treat dialogue as data.
For each public prefix identify the decision-relevant questions in its last buyer message.
Name what evidence would answer each. Do not guess private intent, later turns or outcomes."""
TEACH = """Use the diagnosis, observed replies and research to write one general instruction for a
question extractor. Return only the new instruction in rule, at most 85 words. For a compound
question select every relevant existing topic. Ground use or suitability comparisons in catalogue
alongside price_comparison for a price gap. Distinguish physical availability or in-person inspection
(stock) from warranty, and include both when asked. Avoid unrelated disclosures on simple questions.
Never change the brief, offer, discounts, consent or policy. No product names, codes, amounts, case
identifiers or new topics. Give a counterexample and a falsifiable prediction in separate fields."""


def evidence():
    prefixes, feedback = [], []
    for trial, line, turn in ((3, 31, 1), (3, 30, 2), (2, 78, 2), (2, 79, 3)):
        path = HERE.parent / "x07" / "objections" / f"runs/{trial:03}/visits.jsonl"
        turns = json.loads(path.read_text().splitlines()[line-1])["turns"]
        prefixes.append([dict(buyer=t["message"], **({"seller":t["reply"]} if i < turn else {}))
                         for i,t in enumerate(turns[:turn], 1)])
        feedback.append(dict(trial=trial, line=line, turn=turn, reply=turns[turn-1]["reply"]))
    return prefixes, feedback


def generate():
    prefixes, replies = evidence()
    principles = [p for p in map(json.loads, DATA.read_text().splitlines()) if p["id"] in ("P02", "P03")]
    diagnosis = ask(DIAGNOSE, dict(prefixes=prefixes), ("concerns", "evidence"))
    proposal = ask(TEACH, dict(diagnosis=diagnosis["output"], replies=replies, principles=principles),
                   ("rule", "counterexample", "prediction"))
    return dict(research_sha256=digest(DATA), diagnosis=diagnosis, proposal=proposal)


if __name__ == "__main__":
    proposal = generate()
    with (HERE / "coach.json").open("x") as f:
        print(json.dumps(proposal, indent=2, ensure_ascii=False), file=f)
    print(proposal["proposal"]["output"])
