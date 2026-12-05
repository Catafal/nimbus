"""List matched gains and regressions without pooling distinct riders or cohorts."""
import argparse
import json
from pathlib import Path


def compare(before, after):
    for key in ("mode", "suite_inputs", "scoring_inputs"):
        if before[key] != after[key]:
            raise ValueError(f"Different {key}. Regrade both receipts with the same suite.")
    def index(report):
        rows = {(r["pair"], r["rider"], r["trial"]): r for r in report["visits"]}
        if len(rows) != len(report["visits"]) or any(r["pending"] for r in rows.values()):
            raise ValueError("Duplicate visits or pending answer reviews")
        return rows

    baseline, candidate = index(before), index(after)
    if baseline.keys() != candidate.keys():
        raise ValueError("Unmatched rider trials")
    results = {}
    for key, old in baseline.items():
        new = candidate[key]
        tier = results.setdefault(old["tier"], {"gains": [], "regressions": [], "still_failing": [],
                                               "preserved_passes": 0, "candidate_invalid_bookings": 0,
                                               "candidate_provider_errors": 0, "simulated_value_change": 0})
        if old["passed"] and new["passed"]:
            tier["preserved_passes"] += 1
        else:
            field = "gains" if new["passed"] else ("regressions" if old["passed"] else "still_failing")
            tier[field].append(key)
        tier["candidate_invalid_bookings"] += new["invalid_bookings"]
        tier["candidate_provider_errors"] += bool(new["error"])
        tier["simulated_value_change"] += new["valid_value"] - old["valid_value"]
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(json.loads(args.baseline.read_text()), json.loads(args.candidate.read_text())), indent=2))


if __name__ == "__main__":
    main()
