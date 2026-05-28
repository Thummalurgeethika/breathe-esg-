from django.urls import path

from .views import (
    ApproveRecordByBodyView,
    AnalyticsView,
    AuditLogListView,
    AuthLoginView,
    CompanyListView,
    MeView,
    RecordApproveView,
    RecordEditView,
    RecordListView,
    RecordRejectView,
    RejectRecordByBodyView,
    UploadSapView,
    UploadTravelView,
    UploadUtilityView,
)

urlpatterns = [
    path("auth/login", AuthLoginView.as_view(), name="auth-login"),
    path("auth/me", MeView.as_view(), name="auth-me"),
    path("companies", CompanyListView.as_view(), name="companies"),
    path("upload/sap", UploadSapView.as_view(), name="upload-sap"),
    path("upload/utility", UploadUtilityView.as_view(), name="upload-utility"),
    path("upload/travel", UploadTravelView.as_view(), name="upload-travel"),
    path("records", RecordListView.as_view(), name="records"),
    path("records/<uuid:record_id>/approve", RecordApproveView.as_view(), name="record-approve"),
    path("records/<uuid:record_id>/reject", RecordRejectView.as_view(), name="record-reject"),
    path("records/<uuid:record_id>/edit", RecordEditView.as_view(), name="record-edit"),
    # Compatibility with assignment route names
    path("approve-record", ApproveRecordByBodyView.as_view(), name="approve-record"),
    path("reject-record", RejectRecordByBodyView.as_view(), name="reject-record"),
    path("audit-logs", AuditLogListView.as_view(), name="audit-logs"),
    path("analytics", AnalyticsView.as_view(), name="analytics"),
]
