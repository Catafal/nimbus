"""Bind the existing blinded reviewer to the new cases and rubric in a dedicated process."""
from unittest.mock import patch

from evals.coach import review
from evals.objections.cases import CASES
from evals.objections.run import HERE, locked

RUBRIC = HERE / "rubric.md"


def key(row):
    with patch.object(review, "CASES", CASES):
        return review.key(row)


def read_notes(path):
    with patch.object(review, "RUBRIC", RUBRIC):
        return review.read_notes(path)


if __name__ == "__main__":
    locked()
    with patch.object(review, "CASES", CASES), patch.object(review, "RUBRIC", RUBRIC), patch.object(review, "STUDY", HERE):
        review.main()
