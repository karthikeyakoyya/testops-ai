from rest_framework import serializers
from .models import Device, TestSuite, TestRun, TestStep, FailureRecord


class DeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Device
        fields = ["id", "serial_number", "device_type", "revision", "manufactured_at", "created_at"]


class TestSuiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestSuite
        fields = ["id", "name", "description", "created_at"]


class FailureRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = FailureRecord
        fields = [
            "id", "ai_summary", "routing_action",
            "reviewed_by", "reviewed_at", "override_category", "created_at",
        ]
        read_only_fields = ["ai_summary", "routing_action", "created_at"]


class TestStepSerializer(serializers.ModelSerializer):
    failure_record = FailureRecordSerializer(read_only=True)

    class Meta:
        model = TestStep
        fields = [
            "id", "name", "sequence", "passed", "expected_value", "measured_value",
            "unit", "log_excerpt", "failure_category", "classification_confidence",
            "failure_record",
        ]


class TestRunListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views — avoids nesting all steps."""
    device_serial = serializers.CharField(source="device.serial_number", read_only=True)
    suite_name = serializers.CharField(source="suite.name", read_only=True)
    failed_step_count = serializers.IntegerField(read_only=True)  # annotated in queryset

    class Meta:
        model = TestRun
        fields = [
            "id", "device_serial", "suite_name", "status",
            "started_at", "completed_at", "failed_step_count",
        ]


class TestRunDetailSerializer(serializers.ModelSerializer):
    """Full serializer with nested steps — used for the drill-down view."""
    device = DeviceSerializer(read_only=True)
    suite = TestSuiteSerializer(read_only=True)
    steps = TestStepSerializer(many=True, read_only=True)

    class Meta:
        model = TestRun
        fields = [
            "id", "device", "suite", "campaign", "status",
            "started_at", "completed_at", "operator", "steps",
        ]


class TestRunIngestSerializer(serializers.ModelSerializer):
    """Write serializer for the ingestion endpoint — accepts nested steps in one payload."""
    steps = TestStepSerializer(many=True)

    class Meta:
        model = TestRun
        fields = ["id", "device", "suite", "campaign", "status", "started_at", "completed_at", "steps"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        steps_data = validated_data.pop("steps")
        test_run = TestRun.objects.create(**validated_data)
        for step_data in steps_data:
            TestStep.objects.create(test_run=test_run, **step_data)
        return test_run
