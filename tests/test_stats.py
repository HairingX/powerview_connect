"""Counting how long requests took, in bands of seconds."""
import pytest

from powerview_connect._stats import ResponseTimes, band


@pytest.mark.parametrize(("seconds", "name"), [
    (0.0, "<2 s"), (1.99, "<2 s"), (2.0, "2-5 s"), (9.9, "5-10 s"), (25.0, "20-30 s"),
    (59.9, "30-60 s"), (60.0, ">=60 s"), (600.0, ">=60 s")])
def test_a_time_falls_in_the_band_below_its_upper_edge(seconds: float, name: str) -> None:
    assert band(seconds) == name


def test_requests_are_counted_by_kind_the_shortest_band_first() -> None:
    times = ResponseTimes()
    for kind, seconds in [("move", 25.0), ("move", None), ("move", 1.0), ("read", 0.5),
                          ("move", 1.5)]:
        times.add(kind, seconds)
    assert list(times.snapshot()["move"].items()) == [
        ("<2 s", 2), ("20-30 s", 1), ("timed out", 1)]
    assert times.snapshot()["read"] == {"<2 s": 1}


def test_nothing_is_counted_at_first() -> None:
    assert ResponseTimes().snapshot() == {}
