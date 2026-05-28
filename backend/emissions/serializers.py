from __future__ import annotations

from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import AuditLog, Company, DataSource, EmissionRecord


class AuthLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Invalid username/password.")
        attrs["user"] = user
        return attrs


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name", "slug"]


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = [
            "id",
            "company",
            "source_type",
            "filename",
            "uploaded_at",
            "uploaded_by",
            "row_count",
            "valid_count",
            "invalid_count",
            "suspicious_count",
        ]


class EmissionRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmissionRecord
        fields = [
            "id",
            "company",
            "data_source",
            "source_row_index",
            "source_type",
            "raw_row",
            "scope",
            "activity_type",
            "activity_date",
            "facility_code",
            "vendor",
            "currency",
            "quantity",
            "unit",
            "normalized_quantity",
            "normalized_unit",
            "emission_factor",
            "total_emission",
            "status",
            "locked",
            "is_suspicious",
            "validation_errors",
            "validation_warnings",
            "created_at",
            "updated_at",
        ]


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "company",
            "record",
            "action",
            "field",
            "old_value",
            "new_value",
            "changed_by",
            "changed_at",
        ]


class RecordEditSerializer(serializers.Serializer):
    activity_type = serializers.CharField(required=False)
    activity_date = serializers.DateField(required=False)
    facility_code = serializers.CharField(required=False, allow_blank=True)
    vendor = serializers.CharField(required=False, allow_blank=True)
    currency = serializers.CharField(required=False, allow_blank=True)
    quantity = serializers.DecimalField(required=False, max_digits=18, decimal_places=6)
    unit = serializers.CharField(required=False, allow_blank=True)
    scope = serializers.ChoiceField(required=False, choices=EmissionRecord.Scope.choices)

