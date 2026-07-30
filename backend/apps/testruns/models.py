import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Device(models.Model):
    """A physical unit under test (DUT) — e.g. a board revision, module, or chip sample."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    serial_number = models.CharField(max_length=64, unique=True, db_index=True)
    device_type = models.CharField(max_length=128)          # e.g. "RF Module Rev C"
    revision = models.CharField(max_length=32, blank=True)
    manufactured_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["device_type", "revision"])]

    def __str__(self):
        return f"{self.device_type} ({self.serial_number})"


class TestSuite(models.Model):
    """A named collection of test steps run together, e.g. 'Thermal Qualification'."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=128, db_index=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class TestRun(models.Model):
    """A single execution of a test suite against one device."""
    class Status(models.TextChoices):
        PASSED = "passed", "Passed"
        FAILED = "failed", "Failed"
        ERROR = "error", "Error"
        RUNNING = "running", "Running"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="test_runs")
    suite = models.ForeignKey(TestSuite, on_delete=models.CASCADE, related_name="test_runs")
    campaign = models.ForeignKey(
        "campaigns.Campaign", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="test_runs"
    )
    status = models.CharField(max_length=16, choices=Status.choices, db_index=True)
    started_at = models.DateTimeField(db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    operator = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="test_runs"
    )

    class Meta:
        indexes = [
            models.Index(fields=["device", "started_at"]),
            models.Index(fields=["status", "started_at"]),
        ]
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.suite.name} on {self.device.serial_number} — {self.status}"


class TestStep(models.Model):
    """An individual measurement/check within a test run."""
    class FailureCategory(models.TextChoices):
        THERMAL = "thermal", "Thermal Cycling"
        CALIBRATION = "calibration", "Calibration Drift"
        RF_SIGNAL = "rf_signal", "RF / Signal Integrity"
        FIRMWARE = "firmware", "Firmware / Software"
        POWER = "power", "Power / Voltage Anomaly"
        INTERMITTENT = "intermittent", "Intermittent / Flaky"
        MECHANICAL = "mechanical", "Mechanical / Physical Defect"
        UNCLASSIFIED = "unclassified", "Unclassified"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    test_run = models.ForeignKey(TestRun, on_delete=models.CASCADE, related_name="steps")
    name = models.CharField(max_length=128)                  # e.g. "Voltage Rail 3.3V Check"
    sequence = models.PositiveIntegerField()
    passed = models.BooleanField(db_index=True)
    expected_value = models.FloatField(null=True, blank=True)
    measured_value = models.FloatField(null=True, blank=True)
    unit = models.CharField(max_length=16, blank=True)        # e.g. "°C", "V", "dBm"
    log_excerpt = models.TextField(blank=True)

    # Populated by the AI orchestration layer — see apps/orchestration
    failure_category = models.CharField(
        max_length=16, choices=FailureCategory.choices,
        default=FailureCategory.UNCLASSIFIED, db_index=True
    )
    classification_confidence = models.FloatField(
        null=True, blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )

    class Meta:
        ordering = ["test_run", "sequence"]
        indexes = [models.Index(fields=["test_run", "passed"])]

    def __str__(self):
        return f"{self.name} — {'PASS' if self.passed else 'FAIL'}"


class FailureRecord(models.Model):
    """AI-generated triage output for a failed step — the routing decision."""
    class RoutingAction(models.TextChoices):
        RERUN = "rerun", "Re-run Test"
        FIRMWARE_TEAM = "firmware_team", "Route to Firmware Team"
        HARDWARE_INSPECTION = "hardware_inspection", "Flag for Hardware Inspection"
        CALIBRATION_CHECK = "calibration_check", "Route to Calibration Check"
        NO_ACTION = "no_action", "No Action — Informational"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    step = models.OneToOneField(TestStep, on_delete=models.CASCADE, related_name="failure_record")
    ai_summary = models.TextField()               # plain-language explanation from the LLM
    routing_action = models.CharField(max_length=24, choices=RoutingAction.choices)
    reviewed_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="reviewed_failures"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    override_category = models.CharField(max_length=16, blank=True)  # engineer can correct the AI
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["routing_action"])]
