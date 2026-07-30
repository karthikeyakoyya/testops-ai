"""
API-level tests for the orchestration endpoints — exercise the actual HTTP layer
(auth, permissions, status codes) rather than just the service functions directly.
"""
import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.testruns.models import Device, TestSuite, TestRun, TestStep


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, db):
    user = User.objects.create_user(username="engineer1", password="testpass123", role="engineer")
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def failed_step(db):
    device = Device.objects.create(serial_number="DUT-200", device_type="RF Module")
    suite = TestSuite.objects.create(name="Thermal Qualification")
    run = TestRun.objects.create(
        device=device, suite=suite, status=TestRun.Status.FAILED, started_at=timezone.now(),
    )
    return TestStep.objects.create(
        test_run=run, name="Max Temp", sequence=1, passed=False,
        log_excerpt="Thermal shutdown triggered during cycling.",
    )


@pytest.mark.django_db
class TestClassifyEndpoint:
    def test_requires_authentication(self, api_client, failed_step):
        res = api_client.post(f"/api/v1/orchestration/classify/{failed_step.id}/")
        assert res.status_code == 401

    def test_classifies_a_failed_step(self, authenticated_client, failed_step):
        res = authenticated_client.post(f"/api/v1/orchestration/classify/{failed_step.id}/")
        assert res.status_code == 200
        assert res.data["failure_category"] == "thermal"

    def test_rejects_a_passing_step(self, authenticated_client, failed_step):
        failed_step.passed = True
        failed_step.save()
        res = authenticated_client.post(f"/api/v1/orchestration/classify/{failed_step.id}/")
        assert res.status_code == 400

    def test_404_for_unknown_step(self, authenticated_client):
        import uuid
        res = authenticated_client.post(f"/api/v1/orchestration/classify/{uuid.uuid4()}/")
        assert res.status_code == 404


@pytest.mark.django_db
class TestQueryEndpoint:
    def test_requires_a_query_field(self, authenticated_client):
        res = authenticated_client.post("/api/v1/orchestration/query/", {}, format="json")
        assert res.status_code == 400

    def test_understood_query_returns_matching_runs(self, authenticated_client, failed_step):
        # The query endpoint filters on TestStep.failure_category, which is only
        # populated once classification has run — so classify first, then query.
        authenticated_client.post(f"/api/v1/orchestration/classify/{failed_step.id}/")

        res = authenticated_client.post(
            "/api/v1/orchestration/query/",
            {"query": "thermal failures"},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["understood"] is True
        assert len(res.data["results"]) == 1
