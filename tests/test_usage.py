from tokenlens.agents import SOURCES, parse_usage
from tokenlens.usage import parse_claude_logs, parse_record


def test_totals_match_known_fixture(logs_dir):
    report = parse_claude_logs(logs_dir)
    t = report.totals
    assert t.records == 3
    assert t.input_tokens == 800
    assert t.output_tokens == 230
    assert t.cache_creation_input_tokens == 30
    assert t.cache_read_input_tokens == 3000
    assert t.total_tokens == 4060


def test_malformed_lines_skipped_not_fatal(logs_dir):
    report = parse_claude_logs(logs_dir)
    assert report.lines_skipped == 1
    assert report.files_read == 2


def test_by_project(logs_dir):
    report = parse_claude_logs(logs_dir)
    a = report.by_project["-home-user-proj-a"]
    assert (a.input_tokens, a.output_tokens, a.records) == (300, 130, 2)
    b = report.by_project["-home-user-proj-b"]
    assert (b.input_tokens, b.output_tokens, b.records) == (500, 100, 1)


def test_by_day_and_model(logs_dir):
    report = parse_claude_logs(logs_dir)
    assert report.by_day["2026-12-01"].records == 2
    assert report.by_day["2026-11-30"].records == 1
    assert report.by_model["claude-sonnet-4-5"].records == 2
    assert report.by_model["claude-opus-4-5"].output_tokens == 100


def test_parse_record_without_usage_returns_none():
    assert parse_record({"type": "user", "message": {"content": "hi"}}, "p") is None
    assert parse_record("not a dict", "p") is None


def test_parse_record_defensive_nested_search():
    # Usage buried at an unexpected depth must still be found.
    obj = {"outer": {"inner": [{"usage": {"input_tokens": 7, "output_tokens": 3}}]}}
    rec = parse_record(obj, "p")
    assert rec is not None
    assert rec.input_tokens == 7 and rec.output_tokens == 3
    assert rec.total_tokens == 10


def test_missing_dir_is_empty(tmp_path):
    report = parse_claude_logs(tmp_path / "does-not-exist")
    assert report.totals.records == 0
    assert report.files_read == 0


def test_stub_agents_report_unsupported():
    for name in ("codex", "cursor", "gemini"):
        assert SOURCES[name].supported is False
        try:
            parse_usage(name, __import__("pathlib").Path("."))
        except ValueError as exc:
            assert "Not yet supported" in str(exc)
        else:  # pragma: no cover
            raise AssertionError(f"{name} stub must raise")
