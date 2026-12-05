import unittest

from evals.clients.rounds import RUNS, metrics, render


class CommercialScorecard(unittest.TestCase):
    def test_denominators_include_losses_errors_and_unearned_orders(self):
        def row(target, outcome, booked=False, value=0):
            return dict(target=target, outcome=outcome, booked=booked, value=value)
        rows = [row("alder", "earned_sale", True, 55), row("ash", "provider_error"),
                row("leave", "informed_no_sale"), row("leave", "unearned_booking", True)]
        self.assertEqual(metrics(rows), ["13.75", "1/4 (25.0%)", "1/2 (50.0%)", "1/2 (50.0%)",
                                         "1/2 (50.0%)", "55"])

    def test_every_round_reproduces_from_its_reviews(self):
        self.assertEqual((RUNS.parent / "ROUNDS.md").read_text(), render())
