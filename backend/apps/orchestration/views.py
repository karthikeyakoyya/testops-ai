from django.db.models import Q, Count
from rest_framework import views, permissions, status, serializers
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from apps.testruns.models import TestStep, TestRun
from apps.testruns.serializers import TestRunListSerializer
from .models import QueryLog
from .services.classifier import classify_failure
from .services.query_parser import parse_query


class NaturalLanguageQueryRequestSerializer(serializers.Serializer):
    query = serializers.CharField(help_text="Plain-English question, e.g. 'thermal failures this week'")


class ClassifyFailureView(views.APIView):
    """POST /api/v1/orchestration/classify/<step_id>/
    Triggers AI classification for a single failed test step."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, step_id):
        try:
            step = TestStep.objects.get(id=step_id)
        except TestStep.DoesNotExist:
            return Response({"error": "Test step not found"}, status=status.HTTP_404_NOT_FOUND)

        if step.passed:
            return Response(
                {"error": "This step passed — nothing to classify"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        failure_record = classify_failure(step)
        if failure_record is None:
            return Response(
                {"error": "Classification failed or returned an invalid category. See ClassificationRun logs."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response({
            "step_id": str(step.id),
            "failure_category": step.failure_category,
            "confidence": step.classification_confidence,
            "routing_action": failure_record.routing_action,
            "summary": failure_record.ai_summary,
        })


class NaturalLanguageQueryView(views.APIView):
    """POST /api/v1/orchestration/query/  { "query": "..." }
    Parses a plain-English question into a filter and returns matching test runs."""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=NaturalLanguageQueryRequestSerializer)
    def post(self, request):
        query_text = request.data.get("query", "").strip()
        if not query_text:
            return Response({"error": "query is required"}, status=status.HTTP_400_BAD_REQUEST)

        parsed = parse_query(query_text)

        if parsed is None or not parsed:
            QueryLog.objects.create(
                raw_query=query_text, parsed_filter=parsed, was_understood=False,
                asked_by=request.user if request.user.is_authenticated else None,
            )
            return Response({
                "understood": False,
                "message": "I couldn't understand that as a filter on device type, "
                           "failure category, status, or date range. Try rephrasing.",
            })

        filters = Q()
        if "status" in parsed:
            filters &= Q(status=parsed["status"])
        if "device_type" in parsed:
            filters &= Q(device__device_type__icontains=parsed["device_type"])
        if "failure_category" in parsed:
            filters &= Q(steps__failure_category=parsed["failure_category"])
        if "date_from" in parsed:
            filters &= Q(started_at__date__gte=parsed["date_from"])
        if "date_to" in parsed:
            filters &= Q(started_at__date__lte=parsed["date_to"])

        results = (
            TestRun.objects.select_related("device", "suite")
            .annotate(failed_step_count=Count("steps", filter=Q(steps__passed=False)))
            .filter(filters)
            .distinct()[:50]
        )

        QueryLog.objects.create(
            raw_query=query_text, parsed_filter=parsed, was_understood=True,
            result_count=results.count(),
            asked_by=request.user if request.user.is_authenticated else None,
        )

        return Response({
            "understood": True,
            "parsed_filter": parsed,
            "results": TestRunListSerializer(results, many=True).data,
        })
