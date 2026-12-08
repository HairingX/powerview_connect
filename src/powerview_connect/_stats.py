"""How long requests to the gateway took, counted by kind in a few bands of seconds."""
from __future__ import annotations

BANDS = (2.0, 5.0, 10.0, 20.0, 30.0, 60.0)
"""The upper edge of each band, in seconds; anything longer falls in one band above them all."""
TIMED_OUT = "timed out"


def band(seconds: float) -> str:
    """The name of the band `seconds` falls in, such as "2-5 s"."""
    lower = 0.0
    for upper in BANDS:
        if seconds < upper:
            return f"<{upper:.0f} s" if lower == 0.0 else f"{lower:.0f}-{upper:.0f} s"
        lower = upper
    return f">={lower:.0f} s"


class ResponseTimes:
    """Counts of how long requests took, by kind, kept in memory from the start."""

    def __init__(self) -> None:
        """No request counted yet."""
        self._counts: dict[str, dict[str, int]] = {}

    def add(self, kind: str, seconds: float | None) -> None:
        """Count one request of `kind` that took `seconds`, or timed out where None."""
        counts = self._counts.setdefault(kind, {})
        name = TIMED_OUT if seconds is None else band(seconds)
        counts[name] = counts.get(name, 0) + 1

    def snapshot(self) -> dict[str, dict[str, int]]:
        """The counts of each kind, by band, the shortest band first."""
        order = [band(0.0), *(band(upper) for upper in BANDS), TIMED_OUT]
        return {kind: {name: counts[name] for name in order if name in counts}
                for kind, counts in self._counts.items()}
