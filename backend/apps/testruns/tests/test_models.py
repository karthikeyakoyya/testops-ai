"""
Model-level tests for the core test data schema. These deliberately test behavior
(defaults, relationships, ordering) rather than just "does Django save a row" —
that's what actually has interview value.
"""
import pytest
from django.utils import timezone

from apps.testruns.models import Device, TestSuite, TestRun, TestStep, FailureRecord


@pytest.mark.django_db
class TestTestStepDefaults:
    def _make_run(self):
        device = Device.objects.create(serial_number="DUT-001", device_type="RF Module")
        suite = TestSuite.objects.create(name="Thermal Qualification")
        return TestRun.objects.create(
            device=device, suite=suite, status=TestRun.Status.FAILED,
            started_at=timezone.now(),
        )

    def test_new_step_defaults_to_unclassified(self):
        run = self._make_run()
        step = TestStep.objects.create(
            test_run=run, name="Max Temp Check", sequence=1, passed=False,
        )
        assert step.failure_category == TestStep.FailureCategory.UNCLASSIFIED
        assert step.classification_confidence is None

    def test_step_ordering_follows_sequence(self):
        run = self._make_run()
        TestStep.objects.create(test_run=run, name="Step B", sequence=2, passed=True)
        TestStep.objects.create(test_run=run, name="Step A", sequence=1, passed=True)

        names = list(run.steps.values_list("name", flat=True))
        assert names == ["Step A", "Step B"]

    def test_failure_record_is_one_to_one_with_step(self):
        run = self._make_run()
        step = TestStep.objects.create(test_run=run, name="Thermal", sequence=1, passed=False)

        FailureRecord.objects.create(
            step=step, ai_summary="Overheated.", routing_action=FailureRecord.RoutingAction.HARDWARE_INSPECTION,
        )

        # A second FailureRecord for the same step should violate the OneToOne constraint
        with pytest.raises(Exception):
            FailureRecord.objects.create(
                step=step, ai_summary="Duplicate.", routing_action=FailureRecord.RoutingAction.RERUN,
            )


@pytest.mark.django_db
class TestCampaignPassRate:
    def test_pass_rate_is_none_with_no_runs(self):
        from apps.campaigns.models import Campaign
        campaign = Campaign.objects.create(name="Q3 Validation")
        assert campaign.pass_rate is None

    def test_pass_rate_computes_correctly(self):
        from apps.campaigns.models import Campaign
        campaign = Campaign.objects.create(name="Q3 Validation")
        device = Device.objects.create(serial_number="DUT-002", device_type="RF Module")
        suite = TestSuite.objects.create(name="RF Conformance")

        TestRun.objects.create(
            device=device, suite=suite, campaign=campaign,
            status=TestRun.Status.PASSED, started_at=timezone.now(),
        )
        TestRun.objects.create(
            device=device, suite=suite, campaign=campaign,
            status=TestRun.Status.FAILED, started_at=timezone.now(),
        )

        assert campaign.pass_rate == 50.0
