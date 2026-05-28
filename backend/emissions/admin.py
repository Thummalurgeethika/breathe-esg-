from django.contrib import admin

from .models import AuditLog, Company, CompanyMembership, DataSource, EmissionRecord


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name", "slug")


@admin.register(CompanyMembership)
class CompanyMembershipAdmin(admin.ModelAdmin):
    list_display = ("company", "user", "role", "created_at")
    list_filter = ("role",)


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ("company", "source_type", "filename", "uploaded_at", "uploaded_by")
    list_filter = ("source_type",)
    search_fields = ("filename",)


@admin.register(EmissionRecord)
class EmissionRecordAdmin(admin.ModelAdmin):
    list_display = ("company", "source_type", "scope", "activity_type", "total_emission_kgco2e", "status", "locked")
    list_filter = ("source_type", "scope", "status", "locked", "is_suspicious")
    search_fields = ("activity_type", "unit", "facility_code")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("company", "record", "action", "field", "changed_by", "changed_at")
    list_filter = ("action",)

