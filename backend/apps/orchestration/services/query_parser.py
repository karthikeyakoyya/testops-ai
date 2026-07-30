"""
Natural-language query parsing service.

parse_query(text) turns a plain-English question into a validated filter spec that the
Django ORM applies to TestRun/TestStep querysets. The LLM NEVER generates SQL and never
directly returns query results — it only proposes a filter object, which we validate
field-by-field against an explicit allow-list before using it. This is what makes the
"natural language query" feature safe to expose to users rather than an injection risk.
"""
from datetime import date

from apps.testruns.models import TestStep
from .llm_client import structured_call

# The only fields/operators the parser is allowed to produce. Anything else is rejected.
_ALLOWED_FIELDS = {
    "device_type": str,
    "failure_category": str,
    "status": str,
    "date_from": str,   # ISO date string, validated below
    "date_to": str,
}

_VALID_CATEGORIES = {c.value for c in TestStep.FailureCategory}
_VALID_STATUSES = {"passed", "failed", "error", "running"}

_SYSTEM_PROMPT = f"""You translate a test engineer's plain-English question into a JSON
filter object for querying a test results database.

You MUST respond with ONLY a JSON object, no other text, using only these optional keys:
  - "device_type": string, a device type/name mentioned in the question
  - "failure_category": one of {sorted(_VALID_CATEGORIES)}
  - "status": one of {sorted(_VALID_STATUSES)}
  - "date_from": ISO date string (YYYY-MM-DD), inferred from relative phrases like "last 14 days"
  - "date_to": ISO date string (YYYY-MM-DD), usually today's date if a relative range is given

Only include keys that are clearly implied by the question. If the question doesn't map
to any of these fields, return an empty JSON object {{}}. Do not include markdown fences
or any text outside the JSON object. Today's date is {date.today().isoformat()}."""


def parse_query(text: str) -> dict | None:
    """Returns a validated filter dict, or None if the query couldn't be understood."""
    result = structured_call(_SYSTEM_PROMPT, text)

    if not result.succeeded or not isinstance(result.data, dict):
        return None

    validated = {}
    for key, value in result.data.items():
        if key not in _ALLOWED_FIELDS:
            continue  # silently drop anything outside the allow-list — never pass it through
        if key == "failure_category" and value not in _VALID_CATEGORIES:
            continue
        if key == "status" and value not in _VALID_STATUSES:
            continue
        if key in ("date_from", "date_to"):
            try:
                date.fromisoformat(value)
            except (ValueError, TypeError):
                continue
        validated[key] = value

    return validated
