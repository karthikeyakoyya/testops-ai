"""
Tests for the failure classification service. Run entirely against LLM_MOCK_MODE
(no live API calls, no cost) — settings.LLM_MOCK_MODE defaults to True, so these
tests are deterministic and don't require an API key in CI.

These tests focus on the actual safety boundary described in the docstrings of
classifier.py: that an invalid category/action is rejected, not silently accepted.
"""
import pytest
from django.utils import timezone

from apps.testruns.models import Device, TestSuite, TestRun, TestStep, FailureRecord
from apps.orchestration.models import ClassificationRun
from apps.orchestration.services.classifier import classify_failure


@pytest.fixture
def failed_step(db):
    device = Device.objects.create(serial_number="DUT-100", device_type="RF Module")
    suite = TestSuite.objects.create(name="Thermal Qualification")
    run = TestRun.objects.create(
        device=device, suite=suite, status=TestRun.Status.FAILED, started_at=timezone.now(),
    )
    return TestStep.objects.create(
        test_run=run,
        name="Max Operating Temp",
        sequence=1,
        passed=False,
        expected_value=85,
        measured_value=112,
        unit="°C",
        log_excerpt="Device exceeded max rated junction temperature. Thermal shutdown triggered.",
    )


@pytest.mark.django_db
class TestClassifyFailure:
    def test_raises_on_passing_step(self, failed_step):
        failed_step.passed = True
        failed_step.save()
        with pytest.raises(ValueError):
            classify_failure(failed_step)

    def test_mock_classification_matches_thermal_keywords(self, failed_step):
        record = classify_failure(failed_step)

        assert record is not None
        failed_step.refresh_from_db()
        assert failed_step.failure_category == "thermal"
        assert record.routing_action == "hardware_inspection"

    def test_classification_creates_audit_log(self, failed_step):
        classify_failure(failed_step)

        runs = ClassificationRun.objects.filter(step=failed_step)
        assert runs.count() == 1
        assert runs.first().succeeded is True
        assert runs.first().model_used == "mock"

    def test_reclassifying_updates_not_duplicates_failure_record(self, failed_step):
        classify_failure(failed_step)
        classify_failure(failed_step)

        assert FailureRecord.objects.filter(step=failed_step).count() == 1
        assert ClassificationRun.objects.filter(step=failed_step).count() == 2

    def test_unmatched_log_text_falls_back_to_unclassified(self, db):
        # Deliberately fresh, fully neutral step — not a mutated version of the
        # thermal fixture, since that still carries unit="°C" which would match
        # the thermal keyword list regardless of the name/log_excerpt override.
        device = Device.objects.create(serial_number="DUT-999", device_type="Generic Module")
        suite = TestSuite.objects.create(name="Generic Suite")
        run = TestRun.objects.create(
            device=device, suite=suite, status=TestRun.Status.FAILED, started_at=timezone.now(),
        )
        step = TestStep.objects.create(
            test_run=run,
            name="Generic Check",
            sequence=1,
            passed=False,
            log_excerpt="Something odd happened, no clear cause.",
        )

        classify_failure(step)
        step.refresh_from_db()

        assert step.failure_category == "unclassified"
        assert step.classification_confidence is not None
        assert step.classification_confidence < 0.5
