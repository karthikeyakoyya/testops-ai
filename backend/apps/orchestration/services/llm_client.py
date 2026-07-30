"""
Thin wrapper around the Anthropic API. Every AI call in this app goes through
`structured_call()` below — centralizing this means:
  1. Swapping models/providers later only touches this one file.
  2. We can enforce "JSON-only, schema-validated" as a hard rule at the boundary.
  3. We can transparently fall back to a MOCK mode for local development without
     burning API credits — controlled by settings.LLM_MOCK_MODE (see below).
"""
import json
import re
import time
import logging

from django.conf import settings
from anthropic import Anthropic

logger = logging.getLogger(__name__)

_client = None


def get_client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.LLM_API_KEY)
    return _client


class LLMCallResult:
    def __init__(self, data: dict | None, raw_text: str, latency_ms: int,
                 succeeded: bool, error_message: str = "", mocked: bool = False):
        self.data = data
        self.raw_text = raw_text
        self.latency_ms = latency_ms
        self.succeeded = succeeded
        self.error_message = error_message
        self.mocked = mocked


# --- Mock mode -------------------------------------------------------------
# Keyword -> failure category, checked against the user prompt text (which includes
# the step name and log excerpt). Lets local development/demoing work with zero API
# cost, while still producing plausible, varied output instead of one hardcoded answer.
_MOCK_CATEGORY_KEYWORDS = {
    "thermal": ["thermal", "temperature", "overheat", "°c", "cooling"],
    "calibration": ["calibration", "drift", "offset", "reference"],
    "rf_signal": ["rf ", "signal", "dbm", "frequency", "attenuation"],
    "firmware": ["firmware", "software", "exception", "crash", "null pointer"],
    "power": ["voltage", "power", "current", "brownout", "rail"],
    "mechanical": ["mechanical", "physical", "connector", "solder", "vibration"],
    "intermittent": ["intermittent", "flaky", "sporadic", "random"],
}
_MOCK_ROUTING_BY_CATEGORY = {
    "thermal": "hardware_inspection",
    "calibration": "calibration_check",
    "rf_signal": "hardware_inspection",
    "firmware": "firmware_team",
    "power": "hardware_inspection",
    "mechanical": "hardware_inspection",
    "intermittent": "rerun",
}


def _mock_structured_call(system_prompt: str, user_prompt: str) -> LLMCallResult:
    text = user_prompt.lower()
    matched_category = None
    for category, keywords in _MOCK_CATEGORY_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            matched_category = category
            break

    # The two real callers need different behavior on "no match": the classifier
    # must always propose *some* category (falling back to unclassified, at low
    # confidence) since every failed step needs a triage decision. The query parser
    # must return nothing when it doesn't understand — an unmatched query is not
    # the same as "the user asked about unclassified failures". We tell them apart
    # by which system prompt was passed in, since each module's prompt is distinct.
    is_query_parser_context = "translate a test engineer's" in system_prompt.lower()

    if is_query_parser_context:
        if matched_category is None:
            return LLMCallResult({}, "{}", latency_ms=5, succeeded=True, mocked=True)
        data = {"failure_category": matched_category}
        return LLMCallResult(data, json.dumps(data), latency_ms=5, succeeded=True, mocked=True)

    # Classifier context
    resolved_category = matched_category or "unclassified"
    action = _MOCK_ROUTING_BY_CATEGORY.get(resolved_category, "no_action")
    data = {
        "failure_category": resolved_category,
        "routing_action": action,
        "confidence": 0.75 if matched_category is not None else 0.2,
        "summary": (
            f"[MOCK MODE — no live API call made] Matched keywords suggest a "
            f"{resolved_category.replace('_', ' ')} issue based on the step description."
            if matched_category is not None
            else "[MOCK MODE — no live API call made] No clear keyword match; "
                 "defaulting to unclassified with low confidence."
        ),
    }
    return LLMCallResult(data, json.dumps(data), latency_ms=5, succeeded=True, mocked=True)


def structured_call(system_prompt: str, user_prompt: str, max_tokens: int = 512) -> LLMCallResult:
    """
    Calls the LLM with a system prompt that MUST instruct it to return only JSON.
    Parses the response as JSON; on failure returns succeeded=False rather than raising.

    If settings.LLM_MOCK_MODE is True (or no API key is configured), returns a
    simulated response instead of calling the real API — see _mock_structured_call.
    """
    if getattr(settings, "LLM_MOCK_MODE", False) or not settings.LLM_API_KEY:
        logger.info("LLM_MOCK_MODE active — simulating classification/query response")
        return _mock_structured_call(system_prompt, user_prompt)

    start = time.monotonic()
    try:
        response = get_client().messages.create(
            model=settings.LLM_MODEL,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        raw_text = "".join(
            block.text for block in response.content if block.type == "text"
        ).strip()
        latency_ms = int((time.monotonic() - start) * 1000)

        cleaned = raw_text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.warning("LLM returned non-JSON response: %s", raw_text[:200])
            return LLMCallResult(None, raw_text, latency_ms, False, f"JSON parse error: {e}")

        return LLMCallResult(data, raw_text, latency_ms, True)

    except Exception as e:
        latency_ms = int((time.monotonic() - start) * 1000)
        logger.error("LLM call failed: %s", e)
        return LLMCallResult(None, "", latency_ms, False, str(e))
