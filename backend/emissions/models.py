from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models


class Company(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=80, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class CompanyMembership(models.Model):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        ANALYST = "ANALYST", "Analyst"
        VIEWER = "VIEWER", "Viewer"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="company_memberships")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ANALYST)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("company", "user")

    def __str__(self) -> str:
        return f"{self.user_id} @ {self.company_id}"


class DataSource(models.Model):
    class SourceType(models.TextChoices):
        SAP = "SAP", "SAP"
        UTILITY = "UTILITY", "Utility"
        TRAVEL = "TRAVEL", "Travel"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="data_sources")
    source_type = models.CharField(max_length=20, choices=SourceType.choices)
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    row_count = models.IntegerField(default=0)
    valid_count = models.IntegerField(default=0)
    invalid_count = models.IntegerField(default=0)
    suspicious_count = models.IntegerField(default=0)

    def __str__(self) -> str:
        return f"{self.company.slug}:{self.source_type}:{self.filename}"


class EmissionRecord(models.Model):
    class Scope(models.TextChoices):
        SCOPE_1 = "SCOPE_1", "Scope 1"
        SCOPE_2 = "SCOPE_2", "Scope 2"
        SCOPE_3 = "SCOPE_3", "Scope 3"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        FAILED_VALIDATION = "FAILED_VALIDATION", "Failed validation"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="emission_records")
    data_source = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name="records")
    source_row_index = models.IntegerField()
    source_type = models.CharField(max_length=20, choices=DataSource.SourceType.choices)

    raw_row = models.JSONField(default=dict)

    scope = models.CharField(max_length=20, choices=Scope.choices)
    activity_type = models.CharField(max_length=120)
    activity_date = models.DateField(null=True, blank=True)

    facility_code = models.CharField(max_length=80, blank=True, default="")
    vendor = models.CharField(max_length=255, blank=True, default="")
    currency = models.CharField(max_length=16, blank=True, default="")

    quantity = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    unit = models.CharField(max_length=40, blank=True, default="")

    normalized_quantity = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    normalized_unit = models.CharField(max_length=16, default="kgCO2e")
    emission_factor = models.DecimalField(max_digits=18, decimal_places=10, null=True, blank=True)
    total_emission = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)

    status = models.CharField(max_length=30, choices=Status.choices, default=Status.PENDING)
    locked = models.BooleanField(default=False)
    is_suspicious = models.BooleanField(default=False)
    validation_errors = models.JSONField(default=list)
    validation_warnings = models.JSONField(default=list)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["company", "status"]),
            models.Index(fields=["company", "scope"]),
            models.Index(fields=["company", "source_type"]),
        ]
        unique_together = ("data_source", "source_row_index")

    def __str__(self) -> str:
        return f"{self.company.slug}:{self.scope}:{self.activity_type}"

    @property
    def total_emission_kgco2e(self):
        return self.total_emission


class AnalystReview(models.Model):
    class Decision(models.TextChoices):
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    record = models.ForeignKey(EmissionRecord, on_delete=models.CASCADE, related_name="reviews")
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comment = models.TextField(blank=True, default="")
    reviewed_at = models.DateTimeField(auto_now_add=True)


class AuditLog(models.Model):
    class Action(models.TextChoices):
        CREATE = "CREATE", "Create"
        UPDATE = "UPDATE", "Update"
        APPROVE = "APPROVE", "Approve"
        REJECT = "REJECT", "Reject"
        LOCK = "LOCK", "Lock"
        UNLOCK = "UNLOCK", "Unlock"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="audit_logs")
    record = models.ForeignKey(EmissionRecord, on_delete=models.CASCADE, related_name="audit_logs")
    action = models.CharField(max_length=20, choices=Action.choices)
    field = models.CharField(max_length=120, blank=True, default="")
    old_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

