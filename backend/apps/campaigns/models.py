import uuid
from django.db import models


class Campaign(models.Model):
    """Groups related test runs together, e.g. a product validation cycle."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=128, db_index=True)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="owned_campaigns"
    )
    started_at = models.DateTimeField(auto_now_add=True)
    target_completion = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return self.name

    @property
    def pass_rate(self):
        """Computed pass rate across all test runs in this campaign."""
        runs = self.test_runs.all()
        total = runs.count()
        if not total:
            return None
        passed = runs.filter(status="passed").count()
        return round(passed / total * 100, 1)
