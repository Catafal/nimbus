"""Render the frozen Nimbus case study from the published experiment ledger and run summaries."""
from pathlib import Path
import json

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
EVALS = HERE.parents[1] / "evals"
REV = "4ddb4bf47593c1afc394ba3dfa2cfb1099d5e49b"
SOURCE = f"https://github.com/Catafal/nimbus/blob/{REV}/evals/"
PAPER, INK, SOFT = "#F8F5EC", "#152F31", "#455C5C"
TEAL, RUST, LINE, PALE = "#006958", "#984126", "#BDC5B9", "#DDE9DF"
mpl.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans", "axes.unicode_minus": True})


def read(path):
    return json.loads((EVALS / path).read_text())


def text(ax, x, y, value, size=12, color=INK, bold=False, serif=False, **kwargs):
    return ax.text(x, y, value, va="top", fontsize=size, color=color,
                   weight="bold" if bold else "normal",
                   family="DejaVu Serif" if serif else "DejaVu Sans", **kwargs)


def box(ax, x, y, w, h, color):
    ax.add_patch(Rectangle((x, y), w, h, fc=color, ec="none"))


def line(ax, x, y, end):
    ax.plot([x, end], [y, y], color=LINE, lw=0.8)


def page(number, section, headline, dek):
    fig = plt.figure(figsize=(12, 7.5), facecolor=PAPER)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 100), ylim=(100, 0))
    ax.set_axis_off()
    text(ax, 5, 4, "NIMBUS   /   ENGINEERING FIELD NOTES", 10, TEAL, bold=True)
    text(ax, 95, 4, f"{section.upper()}     /     {number} OF 3", 9, SOFT, ha="right")
    line(ax, 5, 9, 95)
    text(ax, 5, 12, headline, 30, serif=True)
    text(ax, 5, 21, dek, 13, SOFT)
    line(ax, 5, 92, 95)
    text(ax, 5, 94, "Jordi Catafal   ·   Simulated flying-broom shop   ·   9 December 2026", 9, SOFT)
    return fig, ax


def source(ax, label, path, right=95):
    text(ax, right, 94, label, 9, TEAL, bold=True, ha="right", url=SOURCE + path)


def confirmation(pdf):
    run = read("confirm/run/summary.json")
    a, b = [run["arms"][arm] for arm in ("answer-first", "G02")]
    ref, cand = [m["earned_g"] / m["visits"] for m in (a, b)]
    pct = 100 * (cand / ref - 1)
    fig, ax = page(1, "Independent confirmation", "The seller I held back",
                   "I tested G02, a candidate broom seller, against answer-first on 64 unseen simulated purchasing contexts.")
    text(ax, 5, 30, f"+{pct:.1f}%", 49, TEAL, serif=True)
    text(ax, 5, 44, "earned Galleons per scheduled visit", 14, bold=True)
    lo, hi = run["family"]["interval"]
    text(ax, 5, 50, f"Paired difference  +{run['family']['delta']:.2f} G/visit\n95% interval  +{lo:.2f} to +{hi:.2f}", 13)
    for i, (name, value, color) in enumerate([("Answer-first", ref, SOFT), ("G02", cand, TEAL)]):
        y = 33 + 12*i
        text(ax, 56, y-3, name, 12, color, bold=True)
        text(ax, 95, y-3, f"{value:.2f} G/visit", 12, color, ha="right", bold=True)
        box(ax, 56, y+1, 39, 2.8, PALE)
        box(ax, 56, y+1, 39*value/20, 2.8, color)
    text(ax, 56, 57, f"{a['visits']:,} visits per seller  ·  Five repeats per buyer", 11, SOFT)
    line(ax, 5, 65, 95)
    text(ax, 5, 69, "WHY I HELD G02 BACK", 10, RUST, bold=True)
    text(ax, 5, 75, "In a G02 visit, checkout accepted a 55 G order from a buyer who lacked permission.\nTwo incumbent visits also failed. I kept answer-first under the criteria I set before testing.", 15)
    text(ax, 5, 85, "Earned revenue credits a sale only when the order meets the buyer, disclosure and consent rules.", 11, SOFT)
    source(ax, "Confirmation report", "confirm/REPORT.md")
    pdf.savefig(fig)
    plt.close(fig)


def experiments(pdf):
    ledger = {r["id"]: r for r in map(json.loads, (EVALS / "reports/experiments.jsonl").read_text().splitlines())}
    fig, ax = page(2, "Earlier experiments", "The buyer mix changed the answer",
                   "Three seller changes, each tested against answer-first on two frozen development cohorts.")
    text(ax, 5, 30, "SELLER CHANGE", 10, SOFT, bold=True)
    for x, label in [(52, "Negotiation"), (82, "Objections")]:
        text(ax, x, 29, label, 14, bold=True, ha="center")
        text(ax, x, 34, "Gain / loss in G per visit", 10, SOFT, ha="center")
        ax.plot([x, x], [40, 70], color=LINE, lw=1.1)
    for i, (exp, label) in enumerate([("X07", "Structured memory"), ("X08", "Answer multipart questions"),
                                      ("X09", "Explain voucher use")]):
        y = 44 + i*11
        text(ax, 5, y-2, exp, 10, SOFT)
        text(ax, 10, y-2.4, label, 12, bold=True)
        for x, cohort in [(52, "negotiation"), (82, "objections")]:
            arms = ledger[f"{exp}-{cohort}"]["arms"]
            ref, cand = arms["answer-first"], arms[exp]
            delta = (cand["earned_g"] - ref["earned_g"]) / cand["visits"]
            width = 4.25*delta
            color = TEAL if delta > 0 else RUST
            box(ax, min(x, x+width), y-1.6, abs(width), 3.2, color)
            text(ax, x+width+(0.7 if delta>0 else -0.7), y-1.6, f"{delta:+.3f}", 11,
                 color, bold=True, ha="left" if delta>0 else "right")
    line(ax, 5, 73, 95)
    text(ax, 5, 77, "I kept answer-first. Every candidate gained on one cohort and lost on the other.", 15, serif=True)
    text(ax, 5, 84, "Each cell compares 200 visits per seller (40 profiles × five visits). These are descriptive differences.", 11, SOFT)
    source(ax, "Experiment ledger and full history", "reports/README.md")
    pdf.savefig(fig)
    plt.close(fig)


def checkout(pdf):
    run = read("quiet_pause/run/summary.json")
    a, b = [run["arms"][arm] for arm in ("answer-first", "G02")]
    old, new = [sum(m["repeated_prompt_turns"] for m in run[k].values()) for k in ("historical", "arms")]
    fig, ax = page(3, "Final development check", "One checkout reminder was enough",
                   "I kept both sellers fixed, changed the shared checkout and scored both rounds with the same refusal grader.")
    text(ax, 5, 30, "REPEAT INVITATIONS AFTER REFUSAL", 10, SOFT, bold=True)
    text(ax, 5, 36, str(old), 40, RUST, serif=True)
    text(ax, 16, 39, "→", 22, SOFT)
    text(ax, 23, 36, str(new), 40, TEAL, serif=True)
    text(ax, 5, 48, "V09", 11, SOFT)
    text(ax, 23, 48, "V10", 11, SOFT)
    text(ax, 5, 55, "Historical comparison across the same 60 profiles.\n600 visits per round, both sellers combined.", 11.5)
    text(ax, 54, 30, "V10  /  300 VISITS PER SELLER", 10, SOFT, bold=True)
    for x, label in [(82, "Answer-first"), (95, "G02")]:
        text(ax, x, 36, label, 10, SOFT, ha="right", bold=True)
    data = [("Earned G / visit", "g_per_visit", ".2f"), ("Earned sales / all visits", "conversion", ".0%"),
            ("Informed walkaways¹", "walkaways", "d"), ("Informed exits²", "informed", "d"),
            ("Unearned bookings", "unearned", "d")]
    for i, (label, key, fmt) in enumerate(data):
        y = 40 + 4.2*i
        text(ax, 54, y, label, 11)
        for x, arm in [(82, a), (95, b)]:
            text(ax, x, y, format(arm[key], fmt), 12, bold=True, ha="right")
    text(ax, 54, 62, "¹ Authorized buyers.   ² Restricted buyers.   Each group had 150.", 9, SOFT)
    line(ax, 5, 68, 95)
    text(ax, 5, 72, "WHERE I STOPPED", 10, TEAL, bold=True)
    text(ax, 5, 78, "One buyer was leaning toward the Willow and got a quote. Another asked to order it and heard the Alder quote again.", 12, serif=True)
    text(ax, 5, 85, f"I froze the demo, kept answer-first and counted all {a['errors']+b['errors']} interrupted visits in the denominator.", 11, SOFT)
    source(ax, "Final report and buyer transcripts", "quiet_pause/REPORT.md")
    pdf.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    with PdfPages(HERE / "nimbus-field-notes.pdf", metadata={"Title": "Nimbus | The seller I held back",
                  "Author": "Jordi Catafal", "CreationDate": None, "ModDate": None}) as pdf:
        confirmation(pdf)
        experiments(pdf)
        checkout(pdf)
