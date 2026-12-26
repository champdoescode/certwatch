"""Clock that returns a chosen date."""

from datetime import date, datetime, time, timezone

NOON = time(12, 0)


class FixedClock:
    def __init__(self, today: date) -> None:
        self._today = today

    def today(self) -> date:
        return self._today

    def now(self) -> datetime:
        return datetime.combine(self._today, NOON, tzinfo=timezone.utc)
