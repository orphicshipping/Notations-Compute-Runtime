from pathlib import Path

from instruments.validated.qualify import parse_enclosure, parse_roots


def test_enclosure_protocol():
    assert parse_enclosure(["enclosure 2 5"]) == [2.0, 5.0]


def test_root_protocol_unique():
    rows = parse_roots(["count 1", "root unique converged 1.4 1.5"])
    assert rows == [{"status": "unique", "convergence": "converged", "lo": 1.4, "hi": 1.5}]


def test_zero_roots():
    assert parse_roots(["count 0"]) == []


def test_pins_are_exact():
    text = (Path(__file__).parent / "Project.toml").read_text()
    assert 'IntervalArithmetic = "=1.0.12"' in text
    assert 'IntervalRootFinding = "=0.7.2"' in text
