from healthwatch.summary import summarize


def make_row(name, ok=True, latency=100.0):
    return {"name": name, "ok": ok, "latency_ms": latency}


def test_counts_checks_and_failures_per_target():
    rows = [make_row("a"), make_row("a", ok=False, latency=None), make_row("b")]

    assert summarize(rows) == [
        {"name": "a", "checks": 2, "failures": 1, "avg_latency_ms": 100.0},
        {"name": "b", "checks": 1, "failures": 0, "avg_latency_ms": 100.0},
    ]


def test_average_ignores_missing_latency():
    rows = [
        make_row("a", latency=100.0),
        make_row("a", latency=200.0),
        make_row("a", ok=False, latency=None),
    ]

    assert summarize(rows)[0]["avg_latency_ms"] == 150.0


def test_target_with_no_latency_has_none_average():
    rows = [make_row("dead", ok=False, latency=None)]

    assert summarize(rows)[0]["avg_latency_ms"] is None


def test_empty_input_gives_empty_summary():
    assert summarize([]) == []