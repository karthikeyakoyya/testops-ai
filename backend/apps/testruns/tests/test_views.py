"""API-level tests for the testruns endpoints."""
import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.testruns.models import Device, TestSuite, TestRun


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, db):
    user = User.objects.create_user(username="engineer2", password="testpass123", role="engineer")
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestTestRunSummary:
    def test_requires_authentication(self, api_client):
        res = api_client.get("/api/v1/testruns/runs/summary/")
        assert res.status_code == 401

    def test_summary_counts_are_correct(self, authenticated_client):
        device = Device.objects.create(serial_number="DUT-300", device_type="RF Module")
        suite = TestSuite.objects.create(name="RF Conformance")

        TestRun.objects.create(device=device, suite=suite, status="passed", started_at=timezone.now())
        TestRun.objects.create(device=device, suite=suite, status="passed", started_at=timezone.now())
        TestRun.objects.create(device=device, suite=suite, status="failed", started_at=timezone.now())

        res = authenticated_client.get("/api/v1/testruns/runs/summary/")

        assert res.status_code == 200
        assert res.data["total_runs"] == 3
        assert res.data["passed"] == 2
        assert res.data["failed"] == 1
        assert res.data["pass_rate"] == pytest.approx(66.7, abs=0.1)

    def test_summary_pass_rate_is_none_with_no_runs(self, authenticated_client):
        res = authenticated_client.get("/api/v1/testruns/runs/summary/")
        assert res.data["total_runs"] == 0
        assert res.data["pass_rate"] is None


@pytest.mark.django_db
class TestTestRunIngestion:
    def test_can_ingest_a_run_with_nested_steps(self, authenticated_client):
        device = Device.objects.create(serial_number="DUT-400", device_type="RF Module")
        suite = TestSuite.objects.create(name="Power-On Self Test")

        payload = {
            "device": str(device.id),
            "suite": str(suite.id),
            "status": "failed",
            "started_at": timezone.now().isoformat(),
            "steps": [
                {
                    "name": "3.3V Rail Check", "sequence": 1, "passed": False,
                    "expected_value": 3.3, "measured_value": 2.1, "unit": "V",
                    "log_excerpt": "Voltage rail undervoltage detected.",
                }
            ],
        }

        res = authenticated_client.post("/api/v1/testruns/runs/", payload, format="json")

        assert res.status_code == 201
        run = TestRun.objects.get(id=res.data["id"])
        assert run.steps.count() == 1
        assert run.steps.first().name == "3.3V Rail Check"
