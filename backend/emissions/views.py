from __future__ import annotations

from datetime import date

from django.contrib.auth.models import AnonymousUser
from django.db.models import Count, Sum
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from django.http import Http404

from .models import AnalystReview, AuditLog, Company, CompanyMembership, DataSource, EmissionRecord
from .permissions import IsAnalystOrAdmin, IsCompanyMember
from .serializers import (
    AuditLogSerializer,
    AuthLoginSerializer,
    CompanySerializer,
    EmissionRecordSerializer,
    RecordEditSerializer,
)
from .services.audit import log_action, log_field_changes
from .services.ingestion import ingest_csv


class AuthLoginView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = AuthLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})


class MeView(APIView):
    def get(self, request):
        user = request.user
        if isinstance(user, AnonymousUser):
            return Response({"detail": "Not authenticated."}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({"id": user.id, "username": user.username, "email": user.email})


class CompanyListView(APIView):
    def get(self, request):
        companies = Company.objects.filter(memberships__user=request.user).order_by("name").distinct()
        return Response(CompanySerializer(companies, many=True).data)

    def post(self, request):
        name = (request.data.get("name") or "").strip()
        slug = (request.data.get("slug") or "").strip()
        if not name or not slug:
            return Response({"detail": "name and slug are required."}, status=status.HTTP_400_BAD_REQUEST)
        company = Company.objects.create(name=name, slug=slug)
        CompanyMembership.objects.create(company=company, user=request.user, role=CompanyMembership.Role.ADMIN)
        return Response(CompanySerializer(company).data, status=status.HTTP_201_CREATED)


class UploadSapView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def post(self, request):
        company_id = request.data.get("company_id")
        f = request.FILES.get("file")
        if not company_id or not f:
            return Response({"detail": "company_id and file are required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            company = Company.objects.get(id=company_id)
        except Company.DoesNotExist as e:
            raise Http404 from e
        summary = ingest_csv(
            company=company,
            source_type="SAP",
            filename=f.name,
            uploaded_by=request.user,
            csv_bytes=f.read(),
        )
        return Response(summary, status=status.HTTP_201_CREATED)


class UploadUtilityView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def post(self, request):
        company_id = request.data.get("company_id")
        f = request.FILES.get("file")
        if not company_id or not f:
            return Response({"detail": "company_id and file are required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            company = Company.objects.get(id=company_id)
        except Company.DoesNotExist as e:
            raise Http404 from e
        summary = ingest_csv(
            company=company,
            source_type="UTILITY",
            filename=f.name,
            uploaded_by=request.user,
            csv_bytes=f.read(),
        )
        return Response(summary, status=status.HTTP_201_CREATED)


class UploadTravelView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def post(self, request):
        company_id = request.data.get("company_id")
        f = request.FILES.get("file")
        if not company_id or not f:
            return Response({"detail": "company_id and file are required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            company = Company.objects.get(id=company_id)
        except Company.DoesNotExist as e:
            raise Http404 from e
        summary = ingest_csv(
            company=company,
            source_type="TRAVEL",
            filename=f.name,
            uploaded_by=request.user,
            csv_bytes=f.read(),
        )
        return Response(summary, status=status.HTTP_201_CREATED)


class RecordListView(APIView):
    permission_classes = [IsCompanyMember]

    def get(self, request):
        company_id = request.query_params["company_id"]
        qs = EmissionRecord.objects.filter(company_id=company_id).order_by("-created_at")
        status_filter = request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
        scope_filter = request.query_params.get("scope")
        if scope_filter:
            qs = qs.filter(scope=scope_filter)
        source_type = request.query_params.get("source_type")
        if source_type:
            qs = qs.filter(source_type=source_type)
        search = request.query_params.get("search")
        if search:
            qs = qs.filter(activity_type__icontains=search)
        page = int(request.query_params.get("page", "1"))
        page_size = int(request.query_params.get("page_size", "25"))
        offset = (page - 1) * page_size
        total = qs.count()
        items = qs[offset : offset + page_size]
        return Response({"count": total, "results": EmissionRecordSerializer(items, many=True).data})


class RecordApproveView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def patch(self, request, record_id):
        company_id = request.data.get("company_id") or request.query_params.get("company_id")
        record = EmissionRecord.objects.get(id=record_id, company_id=company_id)
        if record.locked:
            return Response({"detail": "Record is locked."}, status=status.HTTP_400_BAD_REQUEST)
        record.status = EmissionRecord.Status.APPROVED
        record.locked = True
        record.save(update_fields=["status", "locked", "updated_at"])
        AnalystReview.objects.create(record=record, reviewed_by=request.user, decision=AnalystReview.Decision.APPROVED)
        company = Company.objects.get(id=company_id)
        log_action(company=company, record=record, action=AuditLog.Action.APPROVE, changed_by=request.user)
        log_action(company=company, record=record, action=AuditLog.Action.LOCK, changed_by=request.user)
        return Response(EmissionRecordSerializer(record).data)


class RecordRejectView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def patch(self, request, record_id):
        company_id = request.data.get("company_id") or request.query_params.get("company_id")
        record = EmissionRecord.objects.get(id=record_id, company_id=company_id)
        if record.locked:
            return Response({"detail": "Record is locked."}, status=status.HTTP_400_BAD_REQUEST)
        record.status = EmissionRecord.Status.REJECTED
        record.save(update_fields=["status", "updated_at"])
        AnalystReview.objects.create(record=record, reviewed_by=request.user, decision=AnalystReview.Decision.REJECTED)
        company = Company.objects.get(id=company_id)
        log_action(company=company, record=record, action=AuditLog.Action.REJECT, changed_by=request.user)
        return Response(EmissionRecordSerializer(record).data)


class ApproveRecordByBodyView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def patch(self, request):
        record_id = request.data.get("record_id")
        if not record_id:
            return Response({"detail": "record_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        return RecordApproveView().patch(request, record_id=record_id)


class RejectRecordByBodyView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def patch(self, request):
        record_id = request.data.get("record_id")
        if not record_id:
            return Response({"detail": "record_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        return RecordRejectView().patch(request, record_id=record_id)


class RecordEditView(APIView):
    permission_classes = [IsAnalystOrAdmin]

    def patch(self, request, record_id):
        company_id = request.data.get("company_id") or request.query_params.get("company_id")
        record = EmissionRecord.objects.get(id=record_id, company_id=company_id)
        if record.locked:
            return Response({"detail": "Record is locked."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = RecordEditSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data

        before = {field: getattr(record, field) for field in payload.keys()}
        for field, value in payload.items():
            setattr(record, field, value)
        record.save()
        after = {field: getattr(record, field) for field in payload.keys()}

        company = Company.objects.get(id=company_id)
        log_field_changes(company=company, record=record, changed_by=request.user, before=before, after=after)
        return Response(EmissionRecordSerializer(record).data)


class AuditLogListView(APIView):
    permission_classes = [IsCompanyMember]

    def get(self, request):
        company_id = request.query_params["company_id"]
        qs = AuditLog.objects.filter(company_id=company_id).order_by("-changed_at")
        record_id = request.query_params.get("record_id")
        if record_id:
            qs = qs.filter(record_id=record_id)
        page = int(request.query_params.get("page", "1"))
        page_size = int(request.query_params.get("page_size", "50"))
        offset = (page - 1) * page_size
        total = qs.count()
        items = qs[offset : offset + page_size]
        return Response({"count": total, "results": AuditLogSerializer(items, many=True).data})


class AnalyticsView(APIView):
    permission_classes = [IsCompanyMember]

    def get(self, request):
        company_id = request.query_params["company_id"]
        qs = EmissionRecord.objects.filter(company_id=company_id)

        kpis = {
            "total_uploads": DataSource.objects.filter(company_id=company_id).count(),
            "pending_reviews": qs.filter(status=EmissionRecord.Status.PENDING).count(),
            "failed_validations": qs.filter(status=EmissionRecord.Status.FAILED_VALIDATION).count(),
            "approved_records": qs.filter(status=EmissionRecord.Status.APPROVED).count(),
            "suspicious_records": qs.filter(is_suspicious=True).count(),
            "total_emissions_kgco2e": float(qs.filter(status=EmissionRecord.Status.APPROVED).aggregate(s=Sum("total_emission"))["s"] or 0),
        }

        by_scope = list(
            qs.filter(status=EmissionRecord.Status.APPROVED)
            .values("scope")
            .annotate(total=Sum("total_emission"), count=Count("id"))
            .order_by("scope")
        )

        by_source = list(
            qs.filter(status=EmissionRecord.Status.APPROVED)
            .values("source_type")
            .annotate(total=Sum("total_emission"), count=Count("id"))
            .order_by("source_type")
        )

        trend = (
            qs.filter(status=EmissionRecord.Status.APPROVED, activity_date__isnull=False)
            .values("activity_date")
            .annotate(total=Sum("total_emission"))
            .order_by("activity_date")
        )
        trend_out = [{"date": str(row["activity_date"] or date.today()), "total": float(row["total"] or 0)} for row in trend]

        return Response({"kpis": kpis, "by_scope": by_scope, "by_source": by_source, "trend": trend_out})
