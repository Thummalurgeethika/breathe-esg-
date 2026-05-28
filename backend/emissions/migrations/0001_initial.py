# Generated manually for the assignment scaffold.
from __future__ import annotations

import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Company",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=255)),
                ("slug", models.SlugField(max_length=80, unique=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="DataSource",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("source_type", models.CharField(choices=[("SAP", "SAP"), ("UTILITY", "Utility"), ("TRAVEL", "Travel")], max_length=20)),
                ("filename", models.CharField(max_length=255)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("row_count", models.IntegerField(default=0)),
                ("valid_count", models.IntegerField(default=0)),
                ("invalid_count", models.IntegerField(default=0)),
                ("suspicious_count", models.IntegerField(default=0)),
                ("company", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="data_sources", to="emissions.company")),
                ("uploaded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="EmissionRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("source_row_index", models.IntegerField()),
                ("source_type", models.CharField(choices=[("SAP", "SAP"), ("UTILITY", "Utility"), ("TRAVEL", "Travel")], max_length=20)),
                ("raw_row", models.JSONField(default=dict)),
                ("scope", models.CharField(choices=[("SCOPE_1", "Scope 1"), ("SCOPE_2", "Scope 2"), ("SCOPE_3", "Scope 3")], max_length=20)),
                ("activity_type", models.CharField(max_length=120)),
                ("activity_date", models.DateField(blank=True, null=True)),
                ("facility_code", models.CharField(blank=True, default="", max_length=80)),
                ("vendor", models.CharField(blank=True, default="", max_length=255)),
                ("currency", models.CharField(blank=True, default="", max_length=16)),
                ("quantity", models.DecimalField(blank=True, decimal_places=6, max_digits=18, null=True)),
                ("unit", models.CharField(blank=True, default="", max_length=40)),
                ("normalized_quantity", models.DecimalField(blank=True, decimal_places=6, max_digits=18, null=True)),
                ("normalized_unit", models.CharField(default="kgCO2e", max_length=16)),
                ("emission_factor", models.DecimalField(blank=True, decimal_places=10, max_digits=18, null=True)),
                ("total_emission", models.DecimalField(blank=True, decimal_places=6, max_digits=18, null=True)),
                ("status", models.CharField(choices=[("PENDING", "Pending"), ("APPROVED", "Approved"), ("REJECTED", "Rejected"), ("FAILED_VALIDATION", "Failed validation")], default="PENDING", max_length=30)),
                ("locked", models.BooleanField(default=False)),
                ("is_suspicious", models.BooleanField(default=False)),
                ("validation_errors", models.JSONField(default=list)),
                ("validation_warnings", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("company", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="emission_records", to="emissions.company")),
                ("data_source", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="records", to="emissions.datasource")),
            ],
            options={
                "indexes": [
                    models.Index(fields=["company", "status"], name="emissions_em_company__5b39d7_idx"),
                    models.Index(fields=["company", "scope"], name="emissions_em_company__142492_idx"),
                    models.Index(fields=["company", "source_type"], name="emissions_em_company__f7567c_idx"),
                ],
                "unique_together": {("data_source", "source_row_index")},
            },
        ),
        migrations.CreateModel(
            name="CompanyMembership",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("role", models.CharField(choices=[("ADMIN", "Admin"), ("ANALYST", "Analyst"), ("VIEWER", "Viewer")], default="ANALYST", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("company", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="memberships", to="emissions.company")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="company_memberships", to=settings.AUTH_USER_MODEL)),
            ],
            options={"unique_together": {("company", "user")}},
        ),
        migrations.CreateModel(
            name="AnalystReview",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("decision", models.CharField(choices=[("APPROVED", "Approved"), ("REJECTED", "Rejected")], max_length=20)),
                ("comment", models.TextField(blank=True, default="")),
                ("reviewed_at", models.DateTimeField(auto_now_add=True)),
                ("record", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reviews", to="emissions.emissionrecord")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="AuditLog",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("action", models.CharField(choices=[("CREATE", "Create"), ("UPDATE", "Update"), ("APPROVE", "Approve"), ("REJECT", "Reject"), ("LOCK", "Lock"), ("UNLOCK", "Unlock")], max_length=20)),
                ("field", models.CharField(blank=True, default="", max_length=120)),
                ("old_value", models.JSONField(blank=True, null=True)),
                ("new_value", models.JSONField(blank=True, null=True)),
                ("changed_at", models.DateTimeField(auto_now_add=True)),
                ("changed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ("company", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="audit_logs", to="emissions.company")),
                ("record", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="audit_logs", to="emissions.emissionrecord")),
            ],
        ),
    ]

