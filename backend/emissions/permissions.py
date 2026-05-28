from __future__ import annotations

from rest_framework.permissions import BasePermission

from .models import CompanyMembership


class IsCompanyMember(BasePermission):
    """
    Enforces tenant isolation by requiring that the requesting user is a member
    of the company referenced by `company_id` in query params or request data.
    """

    def has_permission(self, request, view) -> bool:
        company_id = request.query_params.get("company_id") or request.data.get("company_id")
        if not company_id:
            return False
        return CompanyMembership.objects.filter(company_id=company_id, user=request.user).exists()


class IsAnalystOrAdmin(BasePermission):
    def has_permission(self, request, view) -> bool:
        company_id = request.query_params.get("company_id") or request.data.get("company_id")
        if not company_id:
            return False
        return CompanyMembership.objects.filter(
            company_id=company_id,
            user=request.user,
            role__in=[CompanyMembership.Role.ADMIN, CompanyMembership.Role.ANALYST],
        ).exists()

