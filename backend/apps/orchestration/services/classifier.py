"""
Failure classification & routing service.

classify_failure(step) does four things:
  1. Builds a prompt from the step's name, expected/measured values, unit, and log excerpt.
  2. Calls the LLM with a system prompt that restricts output to the exact enum values
     defined on TestStep.FailureCategory and FailureRecord.RoutingAction.
  3. Validates the LLM's output against those enums — a category or action outside the
     known set is treated as a failed classification, never silently accepted.
  4. Writes a ClassificationRun (audit log) and, on success, a FailureRecord.

This function is deliberately NOT called automatically on every failed step at ingest
time — it's triggered explicitly via the API (see orchestration/views.py), so a review
step (or batch job) decides when classification runs, keeping AI calls (and their cost)
intentional rather than implicit.
"""
import json

from django.conf import settings
from apps.testruns.models import TestStep, FailureRecord
from ..models import ClassificationRun
from .llm_client import structured_call

_VALID_CATEGORIES = {c.value for c in TestStep.FailureCategory}
_VALID_ACTIONS = {a.value for a in FailureRecord.RoutingAction}

_SYSTEM_PROMPT = f"""You are a test engineering triage assistant. Given details about a
failed hardware test step, classify the failure and recommend a next action.

You MUST respond with ONLY a JSON object, no other text, matching exactly this shape:
{{
  "failure_category": one of {sorted(_VALID_CATEGORIES)},
  "routing_action": one of {sorted(_VALID_ACTIONS)},
  "confidence": a float between 0.0 and 1.0,
  "summary": a plain-language explanation, 1-3 sentences, of why you chose this category
}}

Do not include markdown code fences. Do not include any text outside the JSON object.
If the available information is insufficient to classify confidently, still choose your
best-guess category but set confidence below 0.5."""


def _build_user_prompt(step: TestStep) -> str:
    return (
        f"Test step: {step.name}\n"
        f"Expected value: {step.expected_value} {step.unit}\n"
        f"Measured value: {step.measured_value} {step.unit}\n"
        f"Log excerpt: {step.log_excerpt or '(none provided)'}\n"
    )


def classify_failure(step: TestStep) -> FailureRecord | None:
    if step.passed:
        raise ValueError("classify_failure called on a passing step — nothing to classify")

    result = structured_call(_SYSTEM_PROMPT, _build_user_prompt(step))

    ClassificationRun.objects.create(
        step=step,
        model_used="mock" if result.mocked else settings.LLM_MODEL,
        raw_response=result.data if result.succeeded else {"raw_text": result.raw_text},
        latency_ms=result.latency_ms,
        succeeded=result.succeeded,
        error_message=result.error_message,
    )

    if not result.succeeded:
        return None

    category = result.data.get("failure_category")
    action = result.data.get("routing_action")
    confidence = result.data.get("confidence")
    summary = result.data.get("summary", "")

    # Never trust the LLM's category/action if they fall outside the known enum —
    # this is the actual safety boundary, not just a nice-to-have.
    if category not in _VALID_CATEGORIES or action not in _VALID_ACTIONS:
        ClassificationRun.objects.filter(step=step).order_by("-created_at").first()
        return None

    step.failure_category = category
    step.classification_confidence = confidence if isinstance(confidence, (int, float)) else None
    step.save(update_fields=["failure_category", "classification_confidence"])

    failure_record, _ = FailureRecord.objects.update_or_create(
        step=step,
        defaults={"ai_summary": summary, "routing_action": action},
    )
    return failure_record
