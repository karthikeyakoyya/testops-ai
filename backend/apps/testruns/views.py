from django.db.models import Count, Q
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Device, TestSuite, TestRun
from .serializers import (
    DeviceSerializer, TestSuiteSerializer,
    TestRunListSerializer, TestRunDetailSerializer, TestRunIngestSerializer,
)


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["device_type", "revision"]


class TestSuiteViewSet(viewsets.ModelViewSet):
    queryset = TestSuite.objects.all()
    serializer_class = TestSuiteSerializer
    permission_classes = [permissions.IsAuthenticated]


class TestRunViewSet(viewsets.ModelViewSet):
    """
    list/retrieve: browse test runs (dashboard + drill-down)
    create: ingestion endpoint — accepts a full test run + steps in one payload
    """
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "device", "suite", "campaign"]

    def get_queryset(self):
        return TestRun.objects.select_related("device", "suite").annotate(
            failed_step_count=Count("steps", filter=Q(steps__passed=False))
        )

    def get_serializer_class(self):
        if self.action == "list":
            return TestRunListSerializer
        if self.action == "create":
            return TestRunIngestSerializer
        return TestRunDetailSerializer

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """Aggregate pass/fail counts — powers the dashboard's top-level stats."""
        qs = self.get_queryset()
        total = qs.count()
        passed = qs.filter(status="passed").count()
        failed = qs.filter(status="failed").count()
        return Response({
            "total_runs": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": round(passed / total * 100, 1) if total else None,
        })
