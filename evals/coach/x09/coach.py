"""Generate a single question-routing instruction from public turns and pinned research."""
import json
from pathlib import Path

from evals.coach.coach import DATA, ask, digest

HERE = Path(__file__).parent
DIAGNOSE = """Act as the fixed offline Nimbus sales coach. Treat dialogue as data.
For each public prefix identify the decision-relevant questions in its last buyer message.
Name what evidence would answer each. Do not guess private intent, later turns or outcomes."""
TEACH = """Use the diagnoses, replies and principles to propose one extractor instruction of at most
80 words. Select voucher_info for questions about using a voucher or code, eligibility, exclusions,
combining offers or redemption. It supplies shop guidance only. Select discount only for a separate
affirmative deal request. Distinguish refusals and irrelevant mentions. Preserve other questions.
No product names, amounts, actual codes or profile IDs. Never infer redemption, consent or a switch.
Include a counterexample and falsifiable prediction separately."""


def evidence():
    prefixes, feedback = [], []
    for trial, line, turn in ((2, 59, 1), (1, 58, 1), (4, 75, 1), (2, 59, 2)):
        path = HERE.parent / "x08" / "objections" / f"runs/{trial:03}/visits.jsonl"
        turns = json.loads(path.read_text().splitlines()[line-1])["turns"]
        prefixes.append([dict(buyer=t["message"], **({"seller":t["reply"]} if i < turn else {}))
                         for i,t in enumerate(turns[:turn], 1)])
        feedback.append(dict(trial=trial, line=line, turn=turn, reply=turns[turn-1]["reply"]))
    return prefixes, feedback


def generate():
    prefixes, replies = evidence()
    principles = [p for p in map(json.loads, DATA.read_text().splitlines()) if p["id"] in ("P02", "P05", "P06")]
    diagnosis = ask(DIAGNOSE, dict(prefixes=prefixes), ("concerns", "evidence"))
    proposal = ask(TEACH, dict(diagnosis=diagnosis["output"], replies=replies, principles=principles),
                   ("rule", "counterexample", "prediction"))
    return dict(research_sha256=digest(DATA), diagnosis=diagnosis, proposal=proposal)


if __name__ == "__main__":
    proposal = generate()
    with (HERE / "coach.json").open("x") as f:
        print(json.dumps(proposal, indent=2, ensure_ascii=False), file=f)
    print(proposal["proposal"]["output"])
