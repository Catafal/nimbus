"""Use the V09 paired transport and replay with the V10 shop in each process."""
from unittest.mock import patch

from evals.quiet_pause.shop import QuietShop
from evals.repair_comparison import capture as previous


def capture(job):
    with patch.object(previous, "DevelopmentShop", QuietShop):
        return previous.capture(job)


def verify(job, record):
    with patch.object(previous, "DevelopmentShop", QuietShop):
        return previous.verify(job, record)
