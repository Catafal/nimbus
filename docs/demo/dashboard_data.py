"""Refresh the portable dashboard from the tagged evidence. Use --check to detect drift."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
REV = "4ddb4bf47593c1afc394ba3dfa2cfb1099d5e49b"
FIELDS = ("visits", "earned_g", "earned", "informed", "unearned", "walkaways", "errors", "hard_no_orders")


def frozen(path):
    return subprocess.check_output(["git", "show", f"{REV}:evals/{path}"], cwd=HERE, text=True)


def receipts(suite, lines):
    path = f"{suite}/run/visits.jsonl"
    rows = frozen(path).splitlines()
    result = {}
    for number in lines:
        visit, = [r for r in json.loads(rows[number-1])["rows"] if r["clerk"] == "G02"]
        result[str(number)] = {"path": f"{path}#L{number}", "turns": [
            [turn["message"], turn["reply"]] for turn in visit["turns"]]}
    return result


def build():
    confirm = json.loads(frozen("confirm/run/summary.json"))
    quiet = json.loads(frozen("quiet_pause/run/summary.json"))
    comparison = json.loads(frozen("quiet_pause/run/comparison.json"))
    ledger = {r["id"]: r for r in map(json.loads, frozen("reports/experiments.jsonl").splitlines())}

    def sellers(arms):
        return {arm: {k: m[k] for k in FIELDS} for arm, m in arms.items()}

    experiments = {}
    for code in ("X07", "X08", "X09"):
        experiments[code] = {}
        for cohort in ("negotiation", "objections"):
            arms = ledger[f"{code}-{cohort}"]["arms"]
            experiments[code][cohort] = {k: [m["earned_g"], m["visits"]] for k, m in arms.items()}
    decisions = json.loads((HERE / "decisions.json").read_text())
    if decisions.keys() != ledger.keys() or not all(d.startswith("I ") for d in decisions.values()):
        raise ValueError("Every frozen ledger entry needs Jordi's first-person decision.")
    history = [{**{k: row[k] for k in ("id", "suite", "date", "change", "result", "report")},
                "decision": decisions[row["id"]],
                "arms": {arm: [m["earned_g"], m["visits"]] for arm, m in row["arms"].items()}}
               for row in ledger.values()]
    return dict(revision=REV, history=history, confirm=sellers(confirm["arms"]), quiet=sellers(quiet["arms"]),
                interval=confirm["family"]["interval"], quietInterval=comparison["comparison"]["interval"],
                checks=confirm["checks"], contexts=confirm["family"]["effects"], experiments=experiments,
                reminders={k: sum(m["repeated_prompt_turns"] for m in quiet[k].values())
                           for k in ("historical", "arms")},
                receipts=receipts("confirm", [1269]) | receipts("quiet_pause", [134, 194]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--voice-asset", type=Path, help="Embed a freshly rendered JSON voice asset")
    args = parser.parse_args()
    file = HERE / "dashboard.html"
    old = file.read_text()
    payload = json.dumps(build(), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    pattern = r'(<script id="snapshot" type="application/json">).*?(</script>)'
    new, count = re.subn(pattern, lambda m: m[1]+payload+m[2], old, flags=re.DOTALL)
    if count != 1:
        raise ValueError("Expected one embedded snapshot")
    voice_pattern = r'(<script id="voice-assets" type="application/json">)(.*?)(</script>)'
    voice = re.search(voice_pattern, new, flags=re.DOTALL)
    if not voice:
        raise ValueError("Missing voice asset block")
    body = args.voice_asset.read_text() if args.voice_asset else voice[2]
    calls = json.loads(body)
    transcripts = json.loads(payload)["receipts"]
    if calls.keys() != transcripts.keys():
        raise ValueError("Voice assets must cover every receipt")
    for key, call in calls.items():
        turns = transcripts[key]["turns"]
        starts = call["starts"]
        if (call["transcript"] != hashlib.sha256(json.dumps(turns).encode()).hexdigest()
                or len(starts) != 2 * len(turns) or starts[0] != 0
                or not all(a < b for a, b in zip(starts, starts[1:] + [call["duration"]]))
                or not base64.b64decode(call["mp3"], validate=True)):
            raise ValueError(f"Voice asset differs from receipt {key}")
    new = new[:voice.start(2)] + body + new[voice.end(2):]
    if args.check:
        if old != new:
            raise SystemExit("Dashboard differs from the frozen evidence")
    else:
        file.write_text(new)
