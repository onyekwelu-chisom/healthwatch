from healthwatch.checker import CheckResult
from healthwatch.storage import append_result, load_results


def make_result(name="example"):
    return CheckResult(
        name=name,
        url="https://example.com",
        timestamp="2026-12-17T00:00:00+00:00",
        status_code=200,
        latency_ms=100.0,
        ok=True,
        error=None,
    )


def test_append_then_load_round_trip(tmp_path):
    path = str(tmp_path / "data" / "results.jsonl")

    append_result(make_result("a"), path)
    append_result(make_result("b"), path)

    results = load_results(path)
    assert [r["name"] for r in results] == ["a", "b"]


def test_load_skips_corrupt_lines(tmp_path):
    path = tmp_path / "results.jsonl"
    append_result(make_result(), str(path))
    with open(path, "a") as f:
        f.write("garbage\n")

    assert len(load_results(str(path))) == 1


def test_load_missing_file_returns_empty_list(tmp_path):
    assert load_results(str(tmp_path / "nope.jsonl")) == []