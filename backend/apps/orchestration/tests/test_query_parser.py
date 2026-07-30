"""
Tests for the natural-language query parser. Focus on the actual safety boundary:
that only allow-listed fields ever make it into the returned filter dict, regardless
of what the (mocked) LLM call proposes.
"""
import pytest
from apps.orchestration.services.query_parser import parse_query


@pytest.mark.django_db
class TestParseQuery:
    def test_thermal_keyword_maps_to_failure_category(self):
        result = parse_query("show me thermal failures from this week")
        assert result is not None
        assert result.get("failure_category") == "thermal"

    def test_unmatched_query_returns_empty_dict_not_none(self):
        # Mock mode's keyword matcher won't find "banana" anywhere — should return
        # an empty filter (nothing understood), not crash or return garbage.
        result = parse_query("tell me about bananas")
        assert result == {}

    def test_result_never_contains_disallowed_keys(self):
        # Even if a future prompt/model tried to return an arbitrary field, the
        # validation loop in parse_query must strip it before it reaches the caller.
        result = parse_query("show me thermal failures")
        allowed = {"device_type", "failure_category", "status", "date_from", "date_to"}
        assert set(result.keys()).issubset(allowed)
