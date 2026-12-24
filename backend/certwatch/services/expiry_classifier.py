"""Apply an expiry policy using today's date."""

from datetime import date

from certwatch.clock import Clock
from certwatch.domain.expiry import ExpiryClassification
from certwatch.policies.expiry_policy import ExpiryPolicy


class ExpiryClassifier:
    def __init__(self, policy: ExpiryPolicy, clock: Clock) -> None:
        self._policy = policy
        self._clock = clock

    def classify(self, expiry_date: str) -> ExpiryClassification:
        return self._policy.classify(
            date.fromisoformat(expiry_date),
            self._clock.today(),
        )
