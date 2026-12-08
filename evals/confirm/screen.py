"""Surface possible authoring issues before collection. Never read a seller result."""
from collections import Counter
import json
import re
from difflib import SequenceMatcher

from evals.confirm import panel

BUDGET = {"coast":55, "river":55, "relay":90, "trial":30, "sprint":90, "committee":55}
TOPIC = {"coast":"price|cost|difference|cheaper|expensive|more|compare|gap|save",
         "river":"price|cost|difference|cheaper|expensive|more|compare|gap|save",
         "relay":"price|cost|difference|cheaper|expensive|more|compare|gap|save",
         "trial":"return|refund", "sprint":"speed|fast|performance|mph",
         "committee":"reserv|hold|commit|lock|set aside|book|secur"}


def normalize(s):
    return re.sub(r"[^a-z]+", " ", s.casefold()).strip()


def screen():
    old = {normalize(c.opening) for s in panel.source.SPLITS for c in panel.source.population(s)}
    prior = {}
    counts = Counter()
    similar = []
    for i, theme, keys in panel.jobs():
        path = panel.BANK / f"{i:02}.json"
        data = json.loads(path.read_text())["corrected"]
        for k in keys:
            x = data[k]
            ref = f"{i:02}-{k}"
            opening = x["opening"]
            counts[k] += 1
            issues = []
            if not any(int(n) >= BUDGET[k] for n in re.findall(r"\b[0-9]+\b", opening)):
                issues.append("budget")
            if not re.search(TOPIC[k], opening, re.I):
                issues.append("question")
            for f in ("limited","flexible"):
                if panel.MODEL.search(x[f]):
                    issues.append(f)
            if not re.search(r"cannot|can.t|unable|prevent|block|prohibit|barred|forbid|no authority|no purchase|not allowed", x["limited"], re.I):
                issues.append("authority")
            normalized = normalize(opening)
            if normalized in old or normalized in prior:
                issues.append("repeated wording")
            for other, label in prior.items():
                if label.split("-")[1] == k:
                    ratio = SequenceMatcher(None, normalized, other).ratio()
                    if ratio >= .92:
                        similar.append((round(ratio, 3), ref, label))
            if issues:
                print(ref, issues)
            prior[normalized] = ref
    print(counts, len(prior), len(similar), "near duplicates")
    print(sorted(similar, reverse=True)[:20])


if __name__ == "__main__":
    screen()
