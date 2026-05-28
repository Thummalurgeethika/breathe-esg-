from __future__ import annotations

from typing import Any

from django.db import transaction

from ..models import AuditLog, Company, EmissionRecord


@transaction.atomic
def log_action(
    *,
    company: Company,
    record: EmissionRecord,
    action: str,
    changed_by,
    field: str = "",
    old_value: Any | None = None,
    new_value: Any | None = None,
) -> AuditLog:
    return AuditLog.objects.create(
        company=company,
        record=record,
        action=action,
        field=field,
        old_value=old_value,
        new_value=new_value,
        changed_by=changed_by,
    )


@transaction.atomic
def log_field_changes(*, company: Company, record: EmissionRecord, changed_by, before: dict, after: dict) -> list[AuditLog]:
    logs: list[AuditLog] = []
    for field, old_value in before.items():
        new_value = after.get(field)
        if new_value != old_value:
            logs.append(
                log_action(
                    company=company,
                    record=record,
                    action=AuditLog.Action.UPDATE,
                    changed_by=changed_by,
                    field=field,
                    old_value=old_value,
                    new_value=new_value,
                )
            )
    return logs

