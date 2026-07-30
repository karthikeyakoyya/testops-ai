import uuid
from django.db import models


class ClassificationRun(models.Model):
    """Audit log of every AI classification call — for debugging, cost tracking, and
    demonstrating to reviewers that the AI layer's decisions are traceable, not opaque."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    step = models.ForeignKey(
        "testruns.TestStep", on_delete=models.CASCADE, related_name="classification_runs"
    )
    model_used = models.CharField(max_length=64)
    prompt_version = models.CharField(max_length=16, default="v1")
    raw_response = models.JSONField()
    latency_ms = models.IntegerField(null=True, blank=True)
    succeeded = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class QueryLog(models.Model):
    """Every natural-language query + what it was parsed into. Lets us see where the
    parser struggles, and doubles as a dataset for improving prompts later."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    raw_query = models.TextField()
    parsed_filter = models.JSONField(null=True, blank=True)
    was_understood = models.BooleanField(default=True)
    result_count = models.IntegerField(null=True, blank=True)
    asked_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="queries"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
